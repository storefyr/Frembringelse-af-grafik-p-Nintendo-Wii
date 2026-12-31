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
    timing = (ROOT / "program" / "source" / "controller_timing.c").read_text(encoding="utf-8")
    header = (ROOT / "program" / "source" / "controller_timing.h").read_text(encoding="utf-8")
    required = [
        "ControllerAssignment assignment = controller_assignment_evaluate(",
        "controller_mask);",
        "assignment_ms = now_ms;",
        "assignment_mask = controller_mask;",
        "TILDELING: %u MS  MASKE %u",
        "INGEN NUMERISK TIDSGRANSE FOR TILDELING",
        "TILDELING OG GEN UDEN GRANSE - SUBJEKTIV VURDERING",
        "if (assignment == CONTROLLER_ASSIGN_READY)",
        "if (!initialize_after_assignment())",
        "static int initialize_after_assignment(void)",
        "if (!initialize_gx() || !allocate_samples())",
        "(gx_ready || phase == PHASE_ASSIGN))",
        "summary_page = 4;",
        "wpad_status = WPAD_Init();",
        "VIDEO_Init();",
        "TRYK A NU PAA ALLE TRE CONTROLLERE",
    ]
    for text in required:
        if text not in source:
            raise RuntimeError(f"Controllertildelingen mangler korrekt kobling: {text}")
    if source.count("assignment_mask = controller_mask;") != 2:
        raise RuntimeError("Masken skal fryses ved klar tildeling og manuel afbrydelse")
    if "assignment_ms, controller_mask);" in source:
        raise RuntimeError("Resultatsiden må ikke bruge den levende maske")
    combined = source + timing + header
    forbidden = [
        "CONTROLLER_ASSIGN_TIMEOUT",
        "CONTROLLER_ASSIGNMENT_LIMIT_MS",
        "assignment_timed_out",
        "elapsed_ms",
        "reconnect_times[index] > 2000u",
        "2000 MS",
        "TILDELING TIMEOUT",
    ]
    for text in forbidden:
        if text in combined:
            raise RuntimeError(f"Den bortfaldne controllergrænse er stadig til stede: {text}")
    if "ControllerAssignment controller_assignment_evaluate(uint32_t mask)" not in timing:
        raise RuntimeError("Tildelingsevalueringen skal være uafhængig af forløben tid")
    boot = source.index("boot_start = gettime();")
    wpad = source.index("wpad_status = WPAD_Init();")
    video = source.index("VIDEO_Init();")
    error = source.index("if (wpad_status != 0)")
    if not boot < wpad < video < error:
        raise RuntimeError("WPAD skal starte efter målestart og før VIDEO med fejlfremvisning efter VIDEO")
    if source.index("assignment_ms = now_ms") > source.index("phase = PHASE_COLD"):
        raise RuntimeError("Controllertildelingen skal registreres før GX-initialiseringen")


def validate_controller_timing_wiring():
    source = (ROOT / "program" / "source" / "main.c").read_text(encoding="utf-8")
    required = [
        '#include "controller_timing.h"',
        "controller_timing_advance(&controller_timing, read_controller_probe(channel), now_ms)",
        "if (status == WPAD_ERR_NOT_READY)",
        "assignment_mask != CONTROLLER_ASSIGNMENT_MASK || assignment_ms == 0xffffffffu",
        "if (!controller_valid[index] || disconnect_times[index] > 500u)",
    ]
    for text in required:
        if text not in source:
            raise RuntimeError(f"Controllermålingen mangler korrekt kobling: {text}")
    if "SOM MARKERING" in source or "controller_mark" in source:
        raise RuntimeError("Den operatørafhængige A-markering skal være fjernet")
    if "reconnect_times[index] >" in source:
        raise RuntimeError("Genforbindelsestiden må ikke have en skjult numerisk grænse")


def validate_clean_measurement_default():
    source = (ROOT / "program" / "source" / "main.c").read_text(encoding="utf-8")
    makefile = (ROOT / "program" / "Makefile").read_text(encoding="utf-8")
    build = (ROOT / "scripts" / "byg_grafik.sh").read_text(encoding="utf-8")
    required_source = [
        "#ifdef STOPPORT_DIAGNOSTIC\nstatic void present_load_status",
        "#else\n#define present_load_status(...) ((void)0)\n#endif",
        "#ifdef STOPPORT_DIAGNOSTIC\nstatic char load_status[96];\n#endif",
        "disc_io_pending = 1;\n#ifdef STOPPORT_DIAGNOSTIC\n    present_empty();",
        "WPAD_ScanPads();\n#ifdef STOPPORT_DIAGNOSTIC\n        present_empty();\n#else\n        VIDEO_WaitVSync();",
    ]
    for text in required_source:
        if text not in source:
            raise RuntimeError(f"Den rene målebygning mangler diagnostikafgrænsning: {text}")
    if "DIAGNOSTIC ?= 0" not in makefile or "CFLAGS += -DSTOPPORT_DIAGNOSTIC" not in makefile:
        raise RuntimeError("Diagnostik skal være et udtrykkeligt bygvalg")
    if 'make -C "$ROOT_DIR/program" all DIAGNOSTIC="$DIAGNOSTIC"' not in build:
        raise RuntimeError("Build-scriptet skal videresende diagnostikvalget")


def validate_measurement_start_documented():
    source = (ROOT / "program" / "source" / "main.c").read_text(encoding="utf-8")
    main_prefix = """int main(void)
{
    u32 index;
    s32 wpad_status;

    boot_start = gettime();"""
    if main_prefix not in source:
        raise RuntimeError("Målestart i main() må ikke flyttes uden separat dokumentation")
    if source.count("boot_start = gettime();") != 1:
        raise RuntimeError("Der må kun findes ét fastlagt målestartpunkt")
    dol = (ROOT / "artefakter" / "stopport.dol").read_bytes()
    if int.from_bytes(dol[0xe0:0xe4], "big") != 0x80003f00:
        raise RuntimeError("DOL-indgangspunktet skal forblive __app_start på 0x80003f00")


def main():
    validate_measurement_start_documented()
    validate_gx_color_format()
    validate_controller_assignment_order()
    validate_controller_timing_wiring()
    validate_clean_measurement_default()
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
        controller_executable = base / "test_controller_timing"
        run(compiler + [
            "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic",
            "-I", str(ROOT / "program" / "source"),
            str(ROOT / "tests" / "test_controller_timing.c"),
            str(ROOT / "program" / "source" / "controller_timing.c"),
            "-o", str(controller_executable),
        ])
        controller_result = run([str(controller_executable)])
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
        run([sys.executable, str(ROOT / "tests" / "test_loader_queue_model.py")])
        loader_rettelse = run([sys.executable, str(ROOT / "scripts" / "kontroller_loaderrettelse.py")])
        run([sys.executable, str(ROOT / "tests" / "test_controller_sampling_model.py")])
        run([sys.executable, str(ROOT / "tests" / "test_resultat_artefakt.py")])
        run([sys.executable, str(ROOT / "tests" / "test_destination.py")])
        print("Stopporttests: målestart er dokumenteret som main()")
        print(result.stdout.strip())
        print(camera_result.stdout.strip())
        print(controller_result.stdout.strip())
        print("Stopporttests: GX farveformat er 24 bit RGB")
        print("Stopporttests: Controllertildeling registreres før GX-initialisering")
        print("Stopporttests: tildeling og genforbindelse har ingen numerisk grænse")
        print("Stopporttests: Controllermåling bruger radiotilstande uden operatørmarkering")
        print("Stopporttests: standardbygning udelader diagnostiske frame-markører")
        print("Covertests: deterministisk 160x224 RGB PNG OK")
        print("Loaderkømodel: fejlforløb og semaforbaseret rettelsesmodel OK")
        print(loader_rettelse.stdout.strip())
        print("Controllerprøveudtagning: observeret og oversprunget håndtryk OK")
        print("Resultatformatkontrol: 6 tilfælde OK")
        print("Stopporttests: deterministiske data og ugyldige inddata afvist")
        print("Destinationsscripttests: 9 tilfælde OK")


if __name__ == "__main__":
    main()
