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
    subprocess.run(
        [sys.executable, str(ROOT / "tests" / "test_forwarder_usb_model.py")],
        cwd=ROOT,
        check=True,
    )
    print("Forwarderstarttests: 14 tilfælde OK")
    subprocess.run(
        [sys.executable, str(ROOT / "tests" / "test_start_chain_model.py")],
        cwd=ROOT,
        check=True,
    )
    print("Startkædetests: 6 tilfælde OK")
    subprocess.run(
        [sys.executable, str(ROOT / "tests" / "test_loader_menu_model.py")],
        cwd=ROOT,
        check=True,
    )
    print("Loadermenutests: 12 tilfælde OK")


if __name__ == "__main__":
    main()
