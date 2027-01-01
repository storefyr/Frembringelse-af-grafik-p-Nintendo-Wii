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

import nandkontrol_destination as destination
from nandkontrol_destination import DestinationError, sha256_file

DOL = ROOT / "nandkontrol" / "artefakter" / "nandkontrol.dol"
META = ROOT / "nandkontrol" / "artefakter" / "meta.xml"


class NANDkontrolDestinationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="nandkontrol-destination-test-")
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
        self.assertIn("NANDkontrol-destination: KLAR", output.getvalue())
        self.assertIn("Allerede kontrolleret", output.getvalue())
        self.assertEqual(list(self.sd.glob("kontrol-backup-*")), [])

    def test_afvigendedestinationkraeveropdater(self):
        installed = self.sd / "apps" / "nandkontrol"
        installed.mkdir(parents=True)
        (installed / "boot.dol").write_bytes(b"gammel-dol")
        (installed / "meta.xml").write_bytes(b"gammel-meta")
        with self.assertRaises(DestinationError):
            self.install()
        self.assertEqual((installed / "boot.dol").read_bytes(), b"gammel-dol")
        self.assertEqual((installed / "meta.xml").read_bytes(), b"gammel-meta")
        self.assertEqual(list(self.sd.glob("kontrol-backup-*")), [])

    def test_opdateringbevarerhelmappe(self):
        installed = self.sd / "apps" / "nandkontrol"
        installed.mkdir(parents=True)
        (installed / "boot.dol").write_bytes(b"gammel-dol")
        (installed / "meta.xml").write_bytes(b"gammel-meta")
        (installed / "keep.txt").write_bytes(b"bevar-mig")
        with contextlib.redirect_stdout(io.StringIO()):
            self.install(opdater=True)
        backups = list(self.sd.glob("kontrol-backup-*"))
        self.assertEqual(len(backups), 1)
        backup = backups[0] / "nandkontrol"
        self.assertEqual((backup / "boot.dol").read_bytes(), b"gammel-dol")
        self.assertEqual((backup / "meta.xml").read_bytes(), b"gammel-meta")
        self.assertEqual((backup / "keep.txt").read_bytes(), b"bevar-mig")
        self.assertEqual(sha256_file(installed / "boot.dol"), destination.FORVENTET_DOL_SHA256)
        self.assertEqual(sha256_file(installed / "meta.xml"), destination.FORVENTET_META_SHA256)

    def test_forkertdolkildesha256afvises(self):
        wrong = self.base / "wrong.dol"
        wrong.write_bytes(b"forkert")
        with self.assertRaises(DestinationError):
            self.install(dol=wrong)
        self.assertFalse((self.sd / "apps" / "nandkontrol").exists())

    def test_forkertmetakildesha256afvises(self):
        wrong = self.base / "wrong.xml"
        wrong.write_bytes(b"forkert")
        with self.assertRaises(DestinationError):
            self.install(meta=wrong)
        self.assertFalse((self.sd / "apps" / "nandkontrol").exists())

    def test_manglendestiexistererikke(self):
        missing = self.base / "mangler"
        with self.assertRaises(DestinationError):
            destination.forbered(missing, DOL, META)
        self.assertFalse(missing.exists())

    def test_enkeltfilkoersel_uden_depotscripts(self):
        isolated = self.base / "isoleret"
        isolated.mkdir()
        script = isolated / "nandkontrol_destination.py"
        shutil.copyfile(ROOT / "scripts" / "nandkontrol_destination.py", script)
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
        installed = self.sd / "apps" / "nandkontrol"
        self.assertEqual(sha256_file(installed / "boot.dol"), destination.FORVENTET_DOL_SHA256)
        self.assertEqual(sha256_file(installed / "meta.xml"), destination.FORVENTET_META_SHA256)
        self.assertIn("NANDkontrol-destination: KLAR", result.stdout)

    def test_download_erfastlaast(self):
        source = (ROOT / "scripts" / "nandkontrol_destination.py").read_text(encoding="utf-8")
        self.assertIn(destination.ARTEFAKT_COMMIT, source)
        self.assertIn(destination.FORVENTET_DOL_SHA256, source)
        self.assertIn(destination.FORVENTET_META_SHA256, source)
        self.assertIn("raw.githubusercontent.com", source)
        self.assertNotIn("/main/", source)


if __name__ == "__main__":
    unittest.main(verbosity=1)
