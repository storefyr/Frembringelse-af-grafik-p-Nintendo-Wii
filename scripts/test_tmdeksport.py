#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

from valider_tmdeksport import ROOT, validate_source


def main():
    validate_source(ROOT)
    subprocess.run([
        sys.executable,
        str(ROOT / "tests" / "test_tmdeksport_indsamling.py"),
    ], cwd=ROOT, check=True)
    print("TMDeksporttests: kildeafgrænsning og 11 indsamlingstilfælde OK")


if __name__ == "__main__":
    main()
