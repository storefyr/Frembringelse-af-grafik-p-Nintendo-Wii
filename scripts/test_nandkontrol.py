#!/usr/bin/env python3
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

from valider_nandkontrol import ROOT, validate_source


def main():
    validate_source(ROOT)
    with tempfile.TemporaryDirectory(prefix="nandkontrol-tests-") as temporary:
        executable = Path(temporary) / "test_nandkontrol_tmd"
        compiler = shlex.split(os.environ.get("CC", "cc"))
        subprocess.run(compiler + [
            "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic",
            "-I", str(ROOT / "nandkontrol" / "source"),
            str(ROOT / "tests" / "test_nandkontrol_tmd.c"),
            str(ROOT / "nandkontrol" / "source" / "tmd.c"),
            "-o", str(executable),
        ], cwd=ROOT, check=True)
        subprocess.run([str(executable)], cwd=ROOT, check=True)
        subprocess.run([
            sys.executable,
            str(ROOT / "tests" / "test_nandkontrol_destination.py"),
        ], cwd=ROOT, check=True)
    print("NANDkontroltests: skrivebeskyttet kilde, 10 TMD- og 8 destinationstilfælde OK")


if __name__ == "__main__":
    main()
