#!/usr/bin/env python3
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "stopport_destination.py"
ARTEFAKT = ROOT / "artefakter" / "stopport [GRFP02].wbfs"
FILNAVN = "stopport [GRFP02].wbfs"
FORVENTET_SHA256 = "34ed18b508de442465b59ea44629f85bd64563173fba8557b08275620c7ce35e"
COMMIT = "6418bee6941ebbc2ba6bf3ac46853fa7aabd94f5"


def run_script(*arguments):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, arguments)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class DestinationTests(unittest.TestCase):
    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_forberedelse_og_gentagelse(self):
        with tempfile.TemporaryDirectory(prefix="stopport-destination-test-") as temporary:
            usb = Path(temporary) / "usb"
            usb.mkdir()
            first = run_script("forbered", "--usb-sti", usb, "--kilde", ARTEFAKT)
            self.assert_success(first)
            destination = usb / "wbfs" / FILNAVN
            self.assertTrue(destination.is_file())
            self.assertEqual(file_hash(destination), FORVENTET_SHA256)
            self.assertIn("Stopportdestination: KLAR", first.stdout)
            second = run_script("forbered", "--usb-sti", usb, "--kilde", ARTEFAKT)
            self.assert_success(second)
            self.assertIn("Allerede kontrolleret", second.stdout)
            self.assertEqual(file_hash(destination), FORVENTET_SHA256)

    def test_forkert_kilde_afvises(self):
        with tempfile.TemporaryDirectory(prefix="stopport-destination-test-") as temporary:
            base = Path(temporary)
            usb = base / "usb"
            usb.mkdir()
            wrong = base / "forkert.wbfs"
            wrong.write_bytes(b"forkert kilde")
            result = run_script("forbered", "--usb-sti", usb, "--kilde", wrong)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("SHA256", result.stderr)
            self.assertFalse((usb / "wbfs" / FILNAVN).exists())

    def test_afvigende_destination_bevares(self):
        with tempfile.TemporaryDirectory(prefix="stopport-destination-test-") as temporary:
            usb = Path(temporary) / "usb"
            destination = usb / "wbfs" / FILNAVN
            destination.parent.mkdir(parents=True)
            destination.write_bytes(b"anden-fil")
            result = run_script("forbered", "--usb-sti", usb, "--kilde", ARTEFAKT)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("overskrivning afvist", result.stderr)
            self.assertEqual(destination.read_bytes(), b"anden-fil")

    def test_manglende_usb_sti_afvises(self):
        with tempfile.TemporaryDirectory(prefix="stopport-destination-test-") as temporary:
            missing = Path(temporary) / "mangler"
            result = run_script("forbered", "--usb-sti", missing, "--kilde", ARTEFAKT)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("eksisterende mappe", result.stderr)
            self.assertFalse(missing.exists())

    def test_download_er_fastlaast_til_commit(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn(COMMIT, source)
        self.assertIn("raw.githubusercontent.com", source)
        self.assertNotIn("/main/", source)
        self.assertIn(FORVENTET_SHA256, source)


if __name__ == "__main__":
    unittest.main(verbosity=1)
