#!/usr/bin/env python3
import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import loaderobservation_destination as destination


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tree_state(root):
    root = Path(root)
    return {
        str(path.relative_to(root)): file_hash(path)
        for path in root.rglob("*")
        if path.is_file()
    }


class LoaderObservationDestinationTests(unittest.TestCase):
    def fixture(self, base):
        media = base / "media"
        loader = media / "apps" / "usbloader_gx"
        loader.mkdir(parents=True)
        original = b"original loader\n"
        diagnostic = b"diagnostic loader\n"
        (loader / "boot.dol").write_bytes(original)
        (loader / "GXGlobal.cfg").write_bytes(b"LoaderIOS = 249\n")
        (loader / "meta.xml").write_bytes(b"<app/>\n")
        diagnostic_path = base / "boot-observation.dol"
        diagnostic_path.write_bytes(diagnostic)
        return media, loader, original, diagnostic, diagnostic_path

    def hashes(self, original, diagnostic):
        return mock.patch.multiple(
            destination,
            ORIGINAL_SHA256=hashlib.sha256(original).hexdigest(),
            ORIGINAL_SIZE=len(original),
            DIAGNOSTIC_SHA256=hashlib.sha256(diagnostic).hexdigest(),
            DIAGNOSTIC_SIZE=len(diagnostic),
        )

    def test_kontrol_er_skrivebeskyttet(self):
        with tempfile.TemporaryDirectory(prefix="loaderobservation-destination-") as temporary:
            media, _, original, diagnostic, _ = self.fixture(Path(temporary))
            with self.hashes(original, diagnostic):
                before = tree_state(media)
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    status = destination.kontrol(media)
                self.assertEqual(status, "ORIGINAL")
                self.assertEqual(tree_state(media), before)
                self.assertIn("SKRIVEBESKYTTET KONTROL", output.getvalue())
                self.assertIn("Ingen filer er oprettet, ændret eller slettet.", output.getvalue())

    def test_installation_kraever_godkendelse(self):
        with tempfile.TemporaryDirectory(prefix="loaderobservation-destination-") as temporary:
            media, loader, original, diagnostic, diagnostic_path = self.fixture(Path(temporary))
            with self.hashes(original, diagnostic):
                before = tree_state(media)
                with self.assertRaises(destination.DestinationError):
                    destination.installer(media, diagnostic_path, approved=False)
                self.assertEqual(tree_state(media), before)
                self.assertEqual((loader / "boot.dol").read_bytes(), original)

    def test_forkert_original_afvises_uden_backup(self):
        with tempfile.TemporaryDirectory(prefix="loaderobservation-destination-") as temporary:
            media, loader, original, diagnostic, diagnostic_path = self.fixture(Path(temporary))
            (loader / "boot.dol").write_bytes(b"anden loader")
            with self.hashes(original, diagnostic):
                before = tree_state(media)
                with self.assertRaises(destination.DestinationError):
                    destination.installer(media, diagnostic_path, approved=True)
                self.assertEqual(tree_state(media), before)
                self.assertEqual(destination.backup_candidates(media), [])

    def test_forkert_diagnostik_afvises_uden_backup(self):
        with tempfile.TemporaryDirectory(prefix="loaderobservation-destination-") as temporary:
            media, _, original, diagnostic, diagnostic_path = self.fixture(Path(temporary))
            diagnostic_path.write_bytes(b"forkert diagnostik")
            with self.hashes(original, diagnostic):
                before = tree_state(media)
                with self.assertRaises(destination.DestinationError):
                    destination.installer(media, diagnostic_path, approved=True)
                self.assertEqual(tree_state(media), before)
                self.assertEqual(destination.backup_candidates(media), [])

    def test_installation_og_fuld_gendannelse(self):
        with tempfile.TemporaryDirectory(prefix="loaderobservation-destination-") as temporary:
            media, loader, original, diagnostic, diagnostic_path = self.fixture(Path(temporary))
            with self.hashes(original, diagnostic):
                before = destination.snapshot(loader)
                with contextlib.redirect_stdout(io.StringIO()):
                    backup = destination.installer(media, diagnostic_path, approved=True)
                self.assertEqual((loader / "boot.dol").read_bytes(), diagnostic)
                self.assertEqual((backup / "boot.dol").read_bytes(), original)
                self.assertEqual(len(destination.backup_candidates(media)), 1)
                (loader / "GXGlobal.cfg").write_bytes("ændret under observation\n".encode("utf-8"))
                (loader / "GameList.txt").write_bytes(b"ny fil\n")
                with contextlib.redirect_stdout(io.StringIO()):
                    destination.gendan(media)
                self.assertEqual(destination.snapshot(loader), before)
                self.assertEqual((loader / "boot.dol").read_bytes(), original)
                self.assertFalse((loader / "GameList.txt").exists())
                self.assertEqual((backup / "nye-filer" / "GameList.txt").read_bytes(), b"ny fil\n")
                self.assertTrue((backup / "efter-gendannelse.json").is_file())
                with contextlib.redirect_stdout(io.StringIO()):
                    destination.gendan(media)
                self.assertEqual(destination.snapshot(loader), before)

    def test_ukendt_loader_ved_gendannelse_afvises(self):
        with tempfile.TemporaryDirectory(prefix="loaderobservation-destination-") as temporary:
            media, loader, original, diagnostic, diagnostic_path = self.fixture(Path(temporary))
            with self.hashes(original, diagnostic):
                with contextlib.redirect_stdout(io.StringIO()):
                    destination.installer(media, diagnostic_path, approved=True)
                (loader / "boot.dol").write_bytes("ukendt ændring".encode("utf-8"))
                before = tree_state(media)
                with self.assertRaises(destination.DestinationError):
                    destination.gendan(media)
                self.assertEqual(tree_state(media), before)

    def test_flere_backupper_afvises(self):
        with tempfile.TemporaryDirectory(prefix="loaderobservation-destination-") as temporary:
            media, _, original, diagnostic, _ = self.fixture(Path(temporary))
            (media / (destination.BACKUP_PREFIX + "a")).mkdir()
            (media / (destination.BACKUP_PREFIX + "b")).mkdir()
            with self.hashes(original, diagnostic):
                before = tree_state(media)
                with self.assertRaises(destination.DestinationError):
                    destination.gendan(media)
                self.assertEqual(tree_state(media), before)

    def test_backupsti_uden_for_mappen_afvises(self):
        with tempfile.TemporaryDirectory(prefix="loaderobservation-destination-") as temporary:
            media, _, original, diagnostic, _ = self.fixture(Path(temporary))
            backup = media / (destination.BACKUP_PREFIX + "a")
            backup.mkdir()
            state = {
                "version": 1,
                "loader_directory": destination.LOADER_DIRECTORY.as_posix(),
                "files": {
                    "../boot.dol": {
                        "size": 1,
                        "sha256": hashlib.sha256(b"x").hexdigest(),
                    }
                },
            }
            (backup / destination.STATE_FILENAME).write_text(json.dumps(state), encoding="utf-8")
            with self.hashes(original, diagnostic):
                before = tree_state(media)
                with self.assertRaises(destination.DestinationError):
                    destination.gendan(media)
                self.assertEqual(tree_state(media), before)

    def test_download_er_fastlaast_til_full_commit(self):
        source = (ROOT / "scripts" / "loaderobservation_destination.py").read_text(encoding="utf-8")
        self.assertRegex(destination.ARTEFAKT_COMMIT, r"^[0-9a-f]{40}$")
        self.assertIn(destination.ARTEFAKT_COMMIT, destination.ARTEFAKT_URL)
        self.assertIn("raw.githubusercontent.com", destination.ARTEFAKT_URL)
        self.assertNotIn("/main/", destination.ARTEFAKT_URL)
        self.assertIn(destination.DIAGNOSTIC_SHA256, source)
        self.assertIn(destination.ORIGINAL_SHA256, source)
        self.assertIn("loaderobservation/artefakter/boot-observation.dol", destination.ARTEFAKT_URL)
        document = (ROOT / "LOADEROBSERVATION.md").read_text(encoding="utf-8")
        self.assertIn(destination.ARTEFAKT_COMMIT, document)
        self.assertIn(file_hash(ROOT / "scripts" / "loaderobservation_destination.py"), document)
        self.assertIn("Tidligere fysisk procedure — afvist og må ikke udføres", document)
        self.assertIn("Den må ikke installeres eller køres", document)
        self.assertIn("Denne erstatning må ikke foretages", document)
        self.assertIn("kommandoen i trin 18", document)
        self.assertNotIn("kommandoen i trin 8", document)


if __name__ == "__main__":
    unittest.main(verbosity=1)
