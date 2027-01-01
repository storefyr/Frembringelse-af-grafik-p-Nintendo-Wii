import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "reaktorvagt_destination.py"
ARTEFAKT = ROOT / "reaktorvagt" / "artefakter" / "reaktorvagt [GRFP03].wbfs"
FILNAVN = "reaktorvagt [GRFP03].wbfs"
FORVENTET_SHA256 = "c55c8832f5ed54080b3f409988ef8332189afb0b84b86b275db836a4db9495f0"
COMMIT = "f83b2628550e6eead4a7c0be6742c3ae69f9e1c7"


def run_script(*arguments):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, arguments)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ReaktorvagtDestinationTests(unittest.TestCase):
    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_forberedelse_og_gentagelse(self):
        with tempfile.TemporaryDirectory(prefix="reaktorvagt-destination-test-") as temporary:
            usb = Path(temporary) / "usb"
            usb.mkdir()
            first = run_script("forbered", "--usb-sti", usb, "--kilde", ARTEFAKT)
            self.assert_success(first)
            destination = usb / "wbfs" / FILNAVN
            self.assertTrue(destination.is_file())
            self.assertEqual(file_hash(destination), FORVENTET_SHA256)
            self.assertIn("Reaktorvagtdestination: KLAR", first.stdout)
            self.assertIn("Destinationsfil: KLAR", first.stdout)
            self.assertIn("Scriptet starter ikke Wii eller manuelle tests.", first.stdout)
            self.assertIn("aktuelle REAKTORVAGT.md", first.stdout)
            self.assertNotIn("Afmonter USB", first.stdout)
            second = run_script("forbered", "--usb-sti", usb, "--kilde", ARTEFAKT)
            self.assert_success(second)
            self.assertIn("Allerede kontrolleret", second.stdout)
            self.assertEqual(file_hash(destination), FORVENTET_SHA256)

    def test_forkert_kilde_afvises(self):
        with tempfile.TemporaryDirectory(prefix="reaktorvagt-destination-test-") as temporary:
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
        with tempfile.TemporaryDirectory(prefix="reaktorvagt-destination-test-") as temporary:
            usb = Path(temporary) / "usb"
            destination = usb / "wbfs" / FILNAVN
            destination.parent.mkdir(parents=True)
            destination.write_bytes(b"anden-fil")
            result = run_script("forbered", "--usb-sti", usb, "--kilde", ARTEFAKT)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("overskrivning afvist", result.stderr)
            self.assertEqual(destination.read_bytes(), b"anden-fil")

    def test_opdatering_bevarer_forrige_wbfs(self):
        with tempfile.TemporaryDirectory(prefix="reaktorvagt-update-test-") as temporary:
            usb = Path(temporary) / "usb"
            destination = usb / "wbfs" / FILNAVN
            destination.parent.mkdir(parents=True)
            destination.write_bytes(b"forrige-wbfs")
            result = run_script("forbered", "--usb-sti", usb, "--kilde", ARTEFAKT, "--opdater")
            self.assert_success(result)
            self.assertEqual(file_hash(destination), FORVENTET_SHA256)
            backups = list(usb.glob("kontrol-backup-*"))
            self.assertEqual(len(backups), 1)
            self.assertEqual((backups[0] / FILNAVN).read_bytes(), b"forrige-wbfs")
            self.assertIn("Forrige WBFS bevaret", result.stdout)
            second = run_script("forbered", "--usb-sti", usb, "--kilde", ARTEFAKT, "--opdater")
            self.assert_success(second)
            self.assertIn("Allerede kontrolleret", second.stdout)
            self.assertEqual(len(list(usb.glob("kontrol-backup-*"))), 1)

    def test_manglende_usb_sti_afvises(self):
        with tempfile.TemporaryDirectory(prefix="reaktorvagt-destination-test-") as temporary:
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
        self.assertIn("d1dfba32f8f5641b18a3d9f4a71276353b064bc20f8c42d52062ed71c97dbead", source)
        self.assertIn("52c8e96ec050c148306a9c6b53bd6011ba4790d5a25530557dd4537c1f122a01", source)


if __name__ == "__main__":
    unittest.main(verbosity=1)
