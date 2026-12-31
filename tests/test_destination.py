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
COVER = ROOT / "artefakter" / "GRFP02.png"
FILNAVN = "stopport [GRFP02].wbfs"
FORVENTET_SHA256 = "93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd"
COMMIT = "230041794e5929ab8c8b67ff6a7c924292f29d07"
COVER_COMMIT = "93cfdf589ace4777c9564ac2eaf2fcf560985478"
FORVENTET_COVER_SHA256 = "d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b"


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
            self.assertIn("Destinationsfiler: KLAR", first.stdout)
            self.assertIn("Scriptet starter ikke Wii eller manuelle tests.", first.stdout)
            self.assertIn("aktuelle STOPPORT.md", first.stdout)
            self.assertNotIn("Afmonter USB", first.stdout)
            self.assertNotIn("Tilslut tre", first.stdout)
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

    def test_opdatering_bevarer_forrige_wbfs(self):
        with tempfile.TemporaryDirectory(prefix="stopport-update-test-") as temporary:
            usb = Path(temporary) / "usb"
            destination = usb / "wbfs" / FILNAVN
            destination.parent.mkdir(parents=True)
            destination.write_bytes(b"forrige-wbfs")
            result = run_script(
                "forbered", "--usb-sti", usb, "--kilde", ARTEFAKT, "--opdater",
            )
            self.assert_success(result)
            self.assertEqual(file_hash(destination), FORVENTET_SHA256)
            backups = list(usb.glob("kontrol-backup-*"))
            self.assertEqual(len(backups), 1)
            self.assertEqual((backups[0] / FILNAVN).read_bytes(), b"forrige-wbfs")
            self.assertIn("Forrige WBFS bevaret", result.stdout)
            second = run_script(
                "forbered", "--usb-sti", usb, "--kilde", ARTEFAKT, "--opdater",
            )
            self.assert_success(second)
            self.assertIn("Allerede kontrolleret", second.stdout)
            self.assertEqual(len(list(usb.glob("kontrol-backup-*"))), 1)

    def test_manglende_usb_sti_afvises(self):
        with tempfile.TemporaryDirectory(prefix="stopport-destination-test-") as temporary:
            missing = Path(temporary) / "mangler"
            result = run_script("forbered", "--usb-sti", missing, "--kilde", ARTEFAKT)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("eksisterende mappe", result.stderr)
            self.assertFalse(missing.exists())

    def test_cover_forberedelse_og_gentagelse(self):
        with tempfile.TemporaryDirectory(prefix="stopport-cover-destination-test-") as temporary:
            base = Path(temporary)
            usb = base / "usb"
            cover_directory = base / "images" / "2D"
            usb.mkdir()
            cover_directory.mkdir(parents=True)
            arguments = (
                "forbered", "--usb-sti", usb, "--kilde", ARTEFAKT,
                "--cover-mappe", cover_directory, "--cover-kilde", COVER,
            )
            first = run_script(*arguments)
            self.assert_success(first)
            destination = cover_directory / "GRFP02.png"
            self.assertEqual(file_hash(destination), FORVENTET_COVER_SHA256)
            self.assertIn(str(destination), first.stdout)
            second = run_script(*arguments)
            self.assert_success(second)
            self.assertIn("Allerede kontrolleret", second.stdout)
            self.assertEqual(file_hash(destination), FORVENTET_COVER_SHA256)

    def test_afvigende_cover_bevares_foer_wbfs_aendres(self):
        with tempfile.TemporaryDirectory(prefix="stopport-cover-destination-test-") as temporary:
            base = Path(temporary)
            usb = base / "usb"
            cover_directory = base / "2D"
            usb.mkdir()
            cover_directory.mkdir()
            destination = cover_directory / "GRFP02.png"
            destination.write_bytes(b"andet-cover")
            result = run_script(
                "forbered", "--usb-sti", usb, "--kilde", ARTEFAKT,
                "--cover-mappe", cover_directory, "--cover-kilde", COVER,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("overskrivning afvist", result.stderr)
            self.assertEqual(destination.read_bytes(), b"andet-cover")
            self.assertFalse((usb / "wbfs" / FILNAVN).exists())

    def test_manglende_cover_mappe_afvises(self):
        with tempfile.TemporaryDirectory(prefix="stopport-cover-destination-test-") as temporary:
            base = Path(temporary)
            usb = base / "usb"
            usb.mkdir()
            missing = base / "mangler"
            result = run_script(
                "forbered", "--usb-sti", usb, "--kilde", ARTEFAKT,
                "--cover-mappe", missing, "--cover-kilde", COVER,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Covermappen findes ikke", result.stderr)
            self.assertFalse((usb / "wbfs" / FILNAVN).exists())

    def test_download_er_fastlaast_til_commit(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn(COMMIT, source)
        self.assertIn("raw.githubusercontent.com", source)
        self.assertNotIn("/main/", source)
        self.assertIn(FORVENTET_SHA256, source)
        self.assertIn(COVER_COMMIT, source)
        self.assertIn(FORVENTET_COVER_SHA256, source)
        self.assertIn("GRFP02.png", source)


if __name__ == "__main__":
    unittest.main(verbosity=1)
