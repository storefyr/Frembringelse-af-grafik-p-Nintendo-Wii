import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import reaktorvagt_maaling_destination as destination
from stopport_destination import DestinationError, sha256_file
from test_reaktorvagt_export import make_data

ARTEFAKT = ROOT / "reaktorvagt" / "artefakter" / "diagnostik" / destination.FILNAVN


def write_export(usb, index=1, build_id=destination.FORVENTET_BUILD_ID):
    work = [(position * 17 + index) % 40000 + 1 for position in range(6000)]
    intervals = [20000 + (position % 3) * 10000 for position in range(5999)]
    path = usb / f"reaktorvagt-maaling-{index:04d}.bin"
    path.write_bytes(make_data(work, intervals, build_id=build_id))
    return path


def install_wbfs(usb):
    directory = usb / "wbfs"
    directory.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ARTEFAKT, directory / destination.FILNAVN)


class ReaktorvagtMaalingDestinationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="reaktorvagt-maaling-test-")
        self.base = Path(self.temporary.name)
        self.usb = self.base / "usb"
        self.usb.mkdir()

    def tearDown(self):
        self.temporary.cleanup()

    def test_forberedelse_og_gentagelse(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            destination.forbered(self.usb, ARTEFAKT)
            destination.forbered(self.usb, ARTEFAKT)
        installed = self.usb / "wbfs" / destination.FILNAVN
        self.assertEqual(sha256_file(installed), destination.FORVENTET_SHA256)
        self.assertIn("Allerede kontrolleret", output.getvalue())
        self.assertIn("Reaktorvagtmålingsdestination: KLAR", output.getvalue())

    def test_afvigende_destination_og_backup(self):
        installed = self.usb / "wbfs" / destination.FILNAVN
        installed.parent.mkdir()
        installed.write_bytes(b"forrige-wbfs")
        with self.assertRaises(DestinationError):
            destination.forbered(self.usb, ARTEFAKT)
        self.assertEqual(installed.read_bytes(), b"forrige-wbfs")
        with contextlib.redirect_stdout(io.StringIO()):
            destination.forbered(self.usb, ARTEFAKT, opdater=True)
        backups = list(self.usb.glob("kontrol-backup-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual((backups[0] / destination.FILNAVN).read_bytes(), b"forrige-wbfs")
        self.assertEqual(sha256_file(installed), destination.FORVENTET_SHA256)

    def test_indsamling_af_to_serier(self):
        install_wbfs(self.usb)
        first = write_export(self.usb, 1)
        second = write_export(self.usb, 2)
        output = self.base / "resultat"
        with contextlib.redirect_stdout(io.StringIO()) as stream:
            destination.indsaml(self.usb, output)
        self.assertTrue((output / first.name).is_file())
        self.assertTrue((output / second.name).is_file())
        self.assertTrue(first.is_file() and second.is_file())
        self.assertEqual(len((output / "SHA256SUMS").read_text().splitlines()), 2)
        report = (output / "RESULTAT.md").read_text()
        self.assertIn(f"{destination.FORVENTET_BUILD_ID:016X}", report)
        self.assertIn("6000", report)
        self.assertIn("5999", report)
        self.assertIn("Reaktorvagtmålingsindsamling: KLAR", stream.getvalue())

    def test_indsamling_bevarer_det_validerede_datagrundlag(self):
        install_wbfs(self.usb)
        source = write_export(self.usb)
        validated = source.read_bytes()
        original_parse = destination.parse_export

        def parse_and_change(data, build_id, disc_id, full):
            result = original_parse(data, build_id, disc_id, full=full)
            source.write_bytes(b"endrede-data")
            return result

        output = self.base / "resultat"
        with mock.patch.object(destination, "parse_export", side_effect=parse_and_change):
            with contextlib.redirect_stdout(io.StringIO()):
                destination.indsaml(self.usb, output)
        self.assertEqual((output / source.name).read_bytes(), validated)

    def test_forkert_build_id_afvises(self):
        install_wbfs(self.usb)
        write_export(self.usb, build_id=1)
        output = self.base / "resultat"
        with self.assertRaisesRegex(ValueError, "Build-ID"):
            destination.indsaml(self.usb, output)
        self.assertFalse(output.exists())

    def test_forkert_wbfs_afvises(self):
        install_wbfs(self.usb)
        (self.usb / "wbfs" / destination.FILNAVN).write_bytes(b"forkert")
        write_export(self.usb)
        output = self.base / "resultat"
        with self.assertRaisesRegex(DestinationError, "WBFS"):
            destination.indsaml(self.usb, output)
        self.assertFalse(output.exists())

    def test_midlertidig_fil_afvises(self):
        install_wbfs(self.usb)
        write_export(self.usb)
        (self.usb / "reaktorvagt-maaling-0002.tmp").write_bytes(b"ufaerdig")
        output = self.base / "resultat"
        with self.assertRaisesRegex(DestinationError, "Midlertidig"):
            destination.indsaml(self.usb, output)
        self.assertFalse(output.exists())

    def test_ingen_maalefiler_afvises(self):
        install_wbfs(self.usb)
        output = self.base / "resultat"
        with self.assertRaisesRegex(DestinationError, "Ingen RVM1"):
            destination.indsaml(self.usb, output)
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main(verbosity=1)
