#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

from valider_tmdeksport import ROOT, validate_source


def main():
    validate_source(ROOT)
    for test in ("test_tmdeksport_indsamling.py", "test_tmdeksport_destination.py"):
        subprocess.run([
            sys.executable,
            str(ROOT / "tests" / test),
        ], cwd=ROOT, check=True)
    print("TMDeksporttests: kildeafgrænsning, 13 indsamlings- og 11 destinationstilfælde OK")


if __name__ == "__main__":
    main()
