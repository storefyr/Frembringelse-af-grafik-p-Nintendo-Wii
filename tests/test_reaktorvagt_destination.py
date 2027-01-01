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
FORVENTET_SHA256 = "c0e5fe33fb62f8c7300e2aa7ccae694fc9514fb81596fb98ae45320dc7e287db"
COMMIT = "05d10092e5a2a2596870fc1feb0b063e38cef86c"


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
        self.assertIn("7d23e1db19af4c978eabfbf4fb5d89f63d5a3f7ae151e18a5530e2903864fd5c", source)
        self.assertIn("2b15aa54cc19f9d129be52d499edba91b03673d92309ec91c9f987809be2316d", source)


if __name__ == "__main__":
    unittest.main(verbosity=1)
