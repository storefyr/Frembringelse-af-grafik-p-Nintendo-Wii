#!/usr/bin/env python3
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(command, **kwargs):
    return subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True, **kwargs)


def main():
    with tempfile.TemporaryDirectory(prefix="reaktorvagt-tests-") as temporary:
        base = Path(temporary)
        first = base / "first"
        second = base / "second"
        generator = [sys.executable, str(ROOT / "scripts" / "pak_reaktorvagt_data.py")]
        source = ROOT / "reaktorvagt" / "data"
        run(generator + [str(source), str(first)])
        run(generator + [str(source), str(second)])
        for name in ("level.bin", "graphics.bin", "audio.bin"):
            if (first / name).read_bytes() != (second / name).read_bytes():
                raise RuntimeError(f"Ikke-deterministisk output: {name}")
        expected = {"level.bin": 396, "graphics.bin": 80, "audio.bin": 153632}
        for name, size in expected.items():
            actual = (first / name).stat().st_size
            if actual != size:
                raise RuntimeError(f"{name}: forventede {size} byte, fik {actual}")
        compiler = shlex.split(os.environ.get("CC", "cc"))
        executable = base / "test_reaktorvagt"
        run(compiler + [
            "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic",
            "-I", str(ROOT / "motor"),
            "-I", str(ROOT / "reaktorvagt" / "source"),
            str(ROOT / "tests" / "test_reaktorvagt.c"),
            str(ROOT / "motor" / "motor.c"),
            str(ROOT / "reaktorvagt" / "source" / "game.c"),
            str(ROOT / "reaktorvagt" / "source" / "content.c"),
            "-lm", "-o", str(executable),
        ])
        result = run([str(executable), str(first / "level.bin")])
        invalid = base / "invalid"
        shutil.copytree(source, invalid)
        rules = invalid / "rules.txt"
        rules.write_text(rules.read_text(encoding="utf-8").replace("player_health 5", "player_health 0"), encoding="utf-8")
        rejected = subprocess.run(generator + [str(invalid), str(base / "invalid-output")],
            cwd=ROOT, capture_output=True, text=True)
        if rejected.returncode == 0:
            raise RuntimeError("Generatoren accepterede ugyldigt helbred")
        print(result.stdout.strip())
        print("Reaktorvagttests: deterministiske data og ugyldige regler afvist")


if __name__ == "__main__":
    main()
