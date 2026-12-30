#!/usr/bin/env python3
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(command, **kwargs):
    return subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True, **kwargs)


def validate_gx_color_format():
    source = (ROOT / "program" / "source" / "main.c").read_text(encoding="utf-8")
    match = re.search(
        r"GX_SetVtxAttrFmt\(\s*GX_VTXFMT0\s*,\s*GX_VA_CLR0\s*,\s*"
        r"(GX_CLR_[A-Z]+)\s*,\s*(GX_[A-Z0-9]+)\s*,\s*0\s*\)",
        source,
    )
    if match is None or match.groups() != ("GX_CLR_RGB", "GX_RGB8"):
        raise RuntimeError("GX_VA_CLR0 skal bruge GX_CLR_RGB og 24 bit GX_RGB8 til GX_Color3u8")


def validate_controller_assignment_order():
    source = (ROOT / "program" / "source" / "main.c").read_text(encoding="utf-8")
    assignment = source.index("assignment_ms = diff_msec(boot_start, gettime())")
    initialization = source.index("if (!initialize_gx() || !allocate_samples())")
    if initialization < assignment:
        raise RuntimeError("Controllertildelingen skal registreres før GX-initialiseringen")
    if "if (gx_ready && !disc_io_pending && any_button_down(WPAD_BUTTON_HOME))" not in source:
        raise RuntimeError("HOME skal være blokeret, indtil GX er klar")


def main():
    validate_gx_color_format()
    validate_controller_assignment_order()
    with tempfile.TemporaryDirectory(prefix="stopport-tests-") as temporary:
        base = Path(temporary)
        first = base / "first"
        second = base / "second"
        generator = [sys.executable, str(ROOT / "scripts" / "pak_stopport_data.py")]
        source = ROOT / "program" / "data"
        run(generator + [str(source), str(first)])
        run(generator + [str(source), str(second)])
        names = ["level.bin", "graphics.bin", "audio.bin"]
        for name in names:
            if (first / name).read_bytes() != (second / name).read_bytes():
                raise RuntimeError(f"Ikke-deterministisk output: {name}")
        expected = {"level.bin": 512, "graphics.bin": 80, "audio.bin": 153632}
        for name, size in expected.items():
            actual = (first / name).stat().st_size
            if actual != size:
                raise RuntimeError(f"{name}: forventede {size} byte, fik {actual}")
        compiler = shlex.split(os.environ.get("CC", "cc"))
        executable = base / "test_stopport"
        run(compiler + [
            "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic",
            "-I", str(ROOT / "program" / "source"),
            str(ROOT / "tests" / "test_stopport.c"),
            str(ROOT / "program" / "source" / "fst.c"),
            str(ROOT / "program" / "source" / "data.c"),
            "-o", str(executable),
        ])
        result = run([str(executable)] + [str(first / name) for name in names])
        camera_executable = base / "test_camera"
        run(compiler + [
            "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic",
            "-I", str(ROOT / "program" / "source"),
            str(ROOT / "tests" / "test_camera.c"),
            str(ROOT / "program" / "source" / "data.c"),
            str(ROOT / "program" / "source" / "camera.c"),
            "-lm", "-o", str(camera_executable),
        ])
        camera_result = run([str(camera_executable), str(first / "level.bin")])
        invalid = base / "invalid"
        shutil.copytree(source, invalid)
        audio = invalid / "audio.txt"
        audio.write_text(audio.read_text(encoding="utf-8").replace("voices 16", "voices 15"), encoding="utf-8")
        rejected = subprocess.run(
            generator + [str(invalid), str(base / "invalid-output")],
            cwd=ROOT, capture_output=True, text=True,
        )
        if rejected.returncode == 0:
            raise RuntimeError("Generatoren accepterede ugyldigt voice-antal")
        run([sys.executable, str(ROOT / "tests" / "test_cover.py")])
        run([sys.executable, str(ROOT / "tests" / "test_destination.py")])
        print(result.stdout.strip())
        print(camera_result.stdout.strip())
        print("Stopporttests: GX farveformat er 24 bit RGB")
        print("Stopporttests: Controllertildeling registreres før GX-initialisering")
        print("Covertests: deterministisk 160x224 RGB PNG OK")
        print("Stopporttests: deterministiske data og ugyldige inddata afvist")
        print("Destinationsscripttests: 9 til fælde OK")


if __name__ == "__main__":
    main()
