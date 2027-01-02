import contextlib
import hashlib
import io
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import loader_start_kontrol as kontrol


def snapshot(root):
    return {
        str(path.relative_to(root)): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file() and not path.is_symlink()
    }


def make_dol():
    data = bytearray(512)
    struct.pack_into(">I", data, 0xE0, 0x80003F00)
    data.extend(b"\0v3.0 Rev. 1272 mod (e25c4e5)\0")
    return bytes(data)


class LoaderStartKontrolTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="loader-start-kontrol-test-")
        self.base = Path(self.temporary.name)
        self.media = self.base / "media"
        self.usb = self.media / "WII"
        self.loader = self.usb / "apps" / "usbloader_gx"
        self.loader.mkdir(parents=True)

    def tearDown(self):
        self.temporary.cleanup()

    def run_main(self, *arguments):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            result = kontrol.main(list(arguments))
        return result, stdout.getvalue(), stderr.getvalue()

    def test_fuld_aflaesning_er_skrivebeskyttet_og_filtreret(self):
        dol = self.loader / "boot.dol"
        dol.write_bytes(make_dol())
        config = self.loader / "GXGlobal.cfg"
        config.write_text(
            "LoaderIOS = 249\n"
            "cios = 249\n"
            "GameIOS = 249\n"
            "USBPort = 0\n"
            "MountUSBAtLaunch = 1\u001b[31m\n"
            "password = hemmelig\n"
            "CustomAddress = wiimmfi.de\n",
            encoding="utf-8",
        )
        (self.loader / "meta.xml").write_text(
            "<app><name>USB Loader GX</name><version>1272 mod</version></app>",
            encoding="utf-8",
        )
        (self.loader / "arguments.txt").write_text(
            "-ios=249\n-usb=0\n-password=hemmelig\n", encoding="utf-8"
        )
        before = snapshot(self.media)
        result, output, errors = self.run_main("--media-rod", str(self.media))
        self.assertEqual(result, 0, errors)
        self.assertEqual(snapshot(self.media), before)
        self.assertIn("Loaderstartkontrol: SKRIVEBESKYTTET", output)
        self.assertIn("Indgangspunkt: 0x80003f00", output)
        self.assertIn(hashlib.sha256(dol.read_bytes()).hexdigest(), output)
        self.assertIn("v3.0 Rev. 1272 mod (e25c4e5)", output)
        self.assertIn("LoaderIOS = 249", output)
        self.assertIn("GameIOS = 249", output)
        self.assertIn("MountUSBAtLaunch = 1", output)
        self.assertIn("version: 1272 mod", output)
        self.assertIn("-ios=249", output)
        self.assertNotIn("hemmelig", output)
        self.assertNotIn("password", output)
        self.assertNotIn("CustomAddress", output)
        self.assertNotIn("\u001b", output)
        self.assertIn("ingen filer er oprettet, ændret eller slettet", output)

    def test_tomt_medie_giver_laesbart_resultat(self):
        before = snapshot(self.media)
        result, output, errors = self.run_main("--media-rod", str(self.media))
        self.assertEqual(result, 0, errors)
        self.assertIn("Loaderfiler: INGEN FUNDET", output)
        self.assertIn("Loaderstartkontrol: FÆRDIG", output)
        self.assertEqual(snapshot(self.media), before)

    def test_symlinks_folges_ikke(self):
        outside = self.base / "outside.cfg"
        outside.write_text("LoaderIOS = 249\npassword = hemmelig\n", encoding="utf-8")
        (self.loader / "GXGlobal.cfg").symlink_to(outside)
        outside_directory = self.base / "outside-directory"
        outside_directory.mkdir()
        (outside_directory / "GXGlobal.cfg").write_text("GameIOS = 249\n", encoding="utf-8")
        (self.usb / "config").symlink_to(outside_directory, target_is_directory=True)
        result, output, errors = self.run_main("--rod", str(self.usb))
        self.assertEqual(result, 0, errors)
        self.assertIn("Loaderfiler: INGEN FUNDET", output)
        self.assertNotIn("hemmelig", output)
        self.assertNotIn("LoaderIOS", output)
        self.assertNotIn("GameIOS", output)

    def test_mappestruktur_og_globale_kandidater_vises(self):
        cover = self.loader / "images" / "2D" / "GRFP02.png"
        cover.parent.mkdir(parents=True)
        cover.write_bytes(b"cover")
        elsewhere = self.usb / "elsewhere"
        elsewhere.mkdir()
        (elsewhere / "GXGlobal.cfg").write_text(
            "GameIOS = 258\npassword = hemmelig\n", encoding="utf-8"
        )
        forwarder = elsewhere / "forwarder.dol"
        forwarder.write_bytes(make_dol())
        backup = self.usb / "kontrol-backup-test" / "apps" / "usbloader_gx"
        backup.mkdir(parents=True)
        (backup / "boot.dol").write_bytes(make_dol())
        (backup / "GXGlobal.cfg").write_text("LoaderIOS = 250\n", encoding="utf-8")
        before = snapshot(self.media)
        result, output, errors = self.run_main("--rod", str(self.usb))
        self.assertEqual(result, 0, errors)
        self.assertIn("Loadermappe: apps/usbloader_gx", output)
        self.assertIn("Mapper: images/", output)
        self.assertIn("Konfiguration: elsewhere/GXGlobal.cfg", output)
        self.assertIn("GameIOS = 258", output)
        self.assertIn("Startkandidat: elsewhere/forwarder.dol", output)
        self.assertIn(hashlib.sha256(forwarder.read_bytes()).hexdigest(), output)
        self.assertIn("Loadermappe: kontrol-backup-test/apps/usbloader_gx", output)
        self.assertIn("DOL: kontrol-backup-test/apps/usbloader_gx/boot.dol", output)
        self.assertIn("LoaderIOS = 250", output)
        self.assertNotIn("hemmelig", output)
        self.assertEqual(snapshot(self.media), before)

    def test_ugyldig_medierod_giver_fejl(self):
        missing = self.base / "mangler"
        result, output, errors = self.run_main("--media-rod", str(missing))
        self.assertEqual(result, 1)
        self.assertIn("ikke en eksisterende mappe", errors)
        self.assertFalse(missing.exists())

    def test_configfilter_medtager_kun_relevante_felter(self):
        lines = kontrol.relevante_configlinjer(
            b"LoaderIOS = 249\nUSBPort = 0\nBlockIOSReload = 2\n"
            b"password = hemmelig\nunlockCode = 1234\nPrivateServer = ON\n"
            b"volume = 80\nMountUSBAtLaunch = 1\n"
            b"update_path = usb1:/apps/usbloader_gx/\n"
        )
        self.assertEqual(
            lines,
            [
                ("LoaderIOS", "249"),
                ("USBPort", "0"),
                ("BlockIOSReload", "2"),
                ("MountUSBAtLaunch", "1"),
                ("update_path", "usb1:/apps/usbloader_gx/"),
            ],
        )


if __name__ == "__main__":
    unittest.main(verbosity=1)
