import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import ios249kontrol_destination as destination
from ios249kontrol_destination import DestinationError, sha256_file

DOL = ROOT / "ios249kontrol" / "artefakter" / "ios249kontrol.dol"
META = ROOT / "ios249kontrol" / "artefakter" / "meta.xml"


class IOS249KontrolDestinationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="ios249kontrol-destination-test-")
        self.base = Path(self.temporary.name)
        self.sd = self.base / "sd"
        self.sd.mkdir()

    def tearDown(self):
        self.temporary.cleanup()

    def install(self, opdater=False, dol=DOL, meta=META):
        return destination.forbered(self.sd, dol, meta, opdater)

    def test_ny_installation_og_gentagelse(self):
        unrelated = self.sd / "apps" / "andet.txt"
        unrelated.parent.mkdir()
        unrelated.write_bytes(b"uaendret")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            installed = self.install()
            self.install()
        self.assertEqual(sha256_file(installed / "boot.dol"), destination.FORVENTET_DOL_SHA256)
        self.assertEqual(sha256_file(installed / "meta.xml"), destination.FORVENTET_META_SHA256)
        self.assertEqual(unrelated.read_bytes(), b"uaendret")
        self.assertIn("IOS249Kontrol-destination: KLAR", output.getvalue())
        self.assertIn("Allerede kontrolleret", output.getvalue())
        self.assertEqual(list(self.sd.glob("kontrol-backup-*")), [])

    def test_afvigende_destination_kraever_opdatering(self):
        installed = self.sd / "apps" / "ios249kontrol"
        installed.mkdir(parents=True)
        (installed / "boot.dol").write_bytes(b"gammel-dol")
        (installed / "meta.xml").write_bytes(b"gammel-meta")
        with self.assertRaises(DestinationError):
            self.install()
        self.assertEqual((installed / "boot.dol").read_bytes(), b"gammel-dol")
        self.assertEqual((installed / "meta.xml").read_bytes(), b"gammel-meta")
        self.assertEqual(list(self.sd.glob("kontrol-backup-*")), [])

    def test_opdatering_bevarer_hele_mappen(self):
        installed = self.sd / "apps" / "ios249kontrol"
        installed.mkdir(parents=True)
        (installed / "boot.dol").write_bytes(b"gammel-dol")
        (installed / "meta.xml").write_bytes(b"gammel-meta")
        (installed / "keep.txt").write_bytes(b"bevar-data")
        with contextlib.redirect_stdout(io.StringIO()):
            self.install(opdater=True)
        backups = list(self.sd.glob("kontrol-backup-*"))
        self.assertEqual(len(backups), 1)
        backup = backups[0] / "ios249kontrol"
        self.assertEqual((backup / "boot.dol").read_bytes(), b"gammel-dol")
        self.assertEqual((backup / "meta.xml").read_bytes(), b"gammel-meta")
        self.assertEqual((backup / "keep.txt").read_bytes(), b"bevar-data")
        self.assertEqual(sha256_file(installed / "boot.dol"), destination.FORVENTET_DOL_SHA256)
        self.assertEqual(sha256_file(installed / "meta.xml"), destination.FORVENTET_META_SHA256)

    def test_forkert_dol_kildesha256_afvises(self):
        wrong = self.base / "wrong.dol"
        wrong.write_bytes(b"forkert")
        with self.assertRaises(DestinationError):
            self.install(dol=wrong)
        self.assertFalse((self.sd / "apps" / "ios249kontrol").exists())

    def test_forkert_meta_kildesha256_afvises(self):
        wrong = self.base / "wrong.xml"
        wrong.write_bytes(b"forkert")
        with self.assertRaises(DestinationError):
            self.install(meta=wrong)
        self.assertFalse((self.sd / "apps" / "ios249kontrol").exists())

    def test_manglende_sti_eksisterer_ikke(self):
        missing = self.base / "mangler"
        with self.assertRaises(DestinationError):
            destination.forbered(missing, DOL, META)
        self.assertFalse(missing.exists())

    def test_enkeltfilkørsel_uden_depotscripts(self):
        isolated = self.base / "isoleret"
        isolated.mkdir()
        script = isolated / "ios249kontrol_destination.py"
        shutil.copyfile(ROOT / "scripts" / "ios249kontrol_destination.py", script)
        environment = os.environ.copy()
        environment["PYTHONPATH"] = ""
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        result = subprocess.run(
            [
                sys.executable,
                str(script),
                "forbered",
                "--sd-sti",
                str(self.sd),
                "--dol-kilde",
                str(DOL),
                "--meta-kilde",
                str(META),
            ],
            cwd=self.base,
            env=environment,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        installed = self.sd / "apps" / "ios249kontrol"
        self.assertEqual(sha256_file(installed / "boot.dol"), destination.FORVENTET_DOL_SHA256)
        self.assertEqual(sha256_file(installed / "meta.xml"), destination.FORVENTET_META_SHA256)
        self.assertIn("IOS249Kontrol-destination: KLAR", result.stdout)

    def test_download_er_fastlaast(self):
        source = (ROOT / "scripts" / "ios249kontrol_destination.py").read_text(encoding="utf-8")
        self.assertIn(destination.ARTEFAKT_COMMIT, source)
        self.assertIn(destination.FORVENTET_DOL_SHA256, source)
        self.assertIn(destination.FORVENTET_META_SHA256, source)
        self.assertIn("raw.githubusercontent.com", source)
        self.assertNotIn("/main/", source)

    def test_apps_symlink_afvises(self):
        external = self.base / "ekstern-apps"
        external.mkdir()
        (self.sd / "apps").symlink_to(external, target_is_directory=True)
        with self.assertRaises(DestinationError):
            self.install()
        self.assertEqual(list(external.iterdir()), [])

    def test_destinations_symlink_afvises(self):
        external = self.base / "ekstern-destination"
        external.mkdir()
        (external / "keep.txt").write_bytes(b"uaendret")
        apps = self.sd / "apps"
        apps.mkdir()
        (apps / "ios249kontrol").symlink_to(external, target_is_directory=True)
        with self.assertRaises(DestinationError):
            self.install(opdater=True)
        self.assertEqual((external / "keep.txt").read_bytes(), b"uaendret")
        self.assertEqual(list(self.sd.glob("kontrol-backup-*")), [])

    def test_filsymlink_afvises_uden_at_følge_det(self):
        installed = self.sd / "apps" / "ios249kontrol"
        installed.mkdir(parents=True)
        external = self.base / "ekstern.dol"
        shutil.copyfile(DOL, external)
        (installed / "boot.dol").symlink_to(external)
        shutil.copyfile(META, installed / "meta.xml")
        with self.assertRaises(DestinationError):
            self.install()
        self.assertTrue((installed / "boot.dol").is_symlink())
        self.assertEqual(sha256_file(external), destination.FORVENTET_DOL_SHA256)
        self.assertEqual(list(self.sd.glob("kontrol-backup-*")), [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
