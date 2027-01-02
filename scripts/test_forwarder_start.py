#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    subprocess.run(
        [sys.executable, str(ROOT / "tests" / "test_forwarder_start_model.py")],
        cwd=ROOT,
        check=True,
    )
    print("Forwarderstarttests: 9 tilfælde OK")


if __name__ == "__main__":
    main()
