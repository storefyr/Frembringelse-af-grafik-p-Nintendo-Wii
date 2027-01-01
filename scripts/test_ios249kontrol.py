#!/usr/bin/env python3
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

from valider_ios249kontrol import ROOT, validate_source


def main():
    validate_source(ROOT)
    with tempfile.TemporaryDirectory(prefix="ios249kontrol-tests-") as temporary:
        executable = Path(temporary) / "test_ios249kontrol_reload"
        compiler = shlex.split(os.environ.get("CC", "cc"))
        subprocess.run(compiler + [
            "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic",
            "-I", str(ROOT / "ios249kontrol" / "source"),
            str(ROOT / "tests" / "test_ios249kontrol_reload.c"),
            str(ROOT / "ios249kontrol" / "source" / "reload.c"),
            "-o", str(executable),
        ], cwd=ROOT, check=True)
        subprocess.run([str(executable)], cwd=ROOT, check=True)
        subprocess.run([
            sys.executable,
            str(ROOT / "tests" / "test_ios249kontrol_destination.py"),
        ], cwd=ROOT, check=True)
    print("IOS249Kontroltests: skrivebeskyttet kilde, 11 reload- og 11 destinationstilfælde OK")


if __name__ == "__main__":
    main()
