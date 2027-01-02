#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    for test in ["test_loaderobservation.py", "test_loaderobservation_destination.py"]:
        subprocess.run(
            [sys.executable, str(ROOT / "tests" / test)],
            cwd=ROOT,
            check=True,
        )
    print("Loaderobservationstests: 18 tilfælde OK")
    subprocess.run(
        [sys.executable, str(ROOT / "tests" / "test_loader_write_map.py")],
        cwd=ROOT,
        check=True,
    )
    print("LoaderSkrivevejtests: 17 tilfælde OK")
    subprocess.run(
        [sys.executable, str(ROOT / "tests" / "test_loaderdiagnostikkrav.py")],
        cwd=ROOT,
        check=True,
    )
    print("Loaderdiagnostikkravtests: 10 tilfælde OK")


if __name__ == "__main__":
    main()
