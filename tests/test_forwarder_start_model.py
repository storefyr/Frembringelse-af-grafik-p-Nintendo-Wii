import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import forwarder_start_model as model


def scenario(configs, boots):
    return model.simulate_start(
        lambda path: configs.get(path),
        lambda path: path in boots,
    )


def snapshot(root):
    return {
        str(path.relative_to(root)): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file() and not path.is_symlink()
    }


class ForwarderStartModelTests(unittest.TestCase):
    def test_update_path_erstatter_buffer_og_forstek_nogle_vinder(self):
        path = "sd:/config/GXGlobal.cfg"
        text = (
            "# update_path = sd:/kommentar/\n"
            "LoaderIOS = 249\n"
            "update_path = sd:/første/\n"
            "update_path = sd:/anden/\n"
        )
        self.assertEqual(model.update_path_buffer(path, text), "sd:/første/")

    def test_manglende_update_path_beholder_configurationsstien(self):
        path = "sd:/config/GXGlobal.cfg"
        self.assertEqual(model.update_path_buffer(path, "LoaderIOS = 249\n"), path)
        result = scenario({path: "LoaderIOS = 249\n"}, {path + "boot.dol"})
        self.assertEqual(result["selected"], path + "boot.dol")

    def test_forstek_laesbare_konfiguration_har_prioritet(self):
        first = "sd:/config/GXGlobal.cfg"
        second = "sd:/apps/usbloader_gx/GXGlobal.cfg"
        result = scenario(
            {
                first: "update_path = sd:/første/\n",
                second: "update_path = sd:/anden/\n",
            },
            {"sd:/første/boot.dol", "sd:/anden/boot.dol"},
        )
        self.assertEqual(result["selected"], "sd:/første/boot.dol")
        self.assertEqual([item["path"] for item in result["configs"]], [first])

    def test_sd_fallback_og_usb1_prioritet(self):
        config = "sd:/apps/usbloader_gx/GXGlobal.cfg"
        sd_boot = "sd:/apps/usbloader_gx/boot.dol"
        usb_boot = "usb1:/apps/usbloader_gx/boot.dol"
        configs = {config: "update_path = usb1:/apps/usbloader_gx/\n"}
        fallback = scenario(configs, {sd_boot})
        self.assertEqual(fallback["selected"], sd_boot)
        self.assertEqual(
            [item["path"] for item in fallback["attempts"]],
            [usb_boot, sd_boot],
        )
        direct = scenario(configs, {sd_boot, usb_boot})
        self.assertEqual(direct["selected"], usb_boot)
        self.assertEqual(
            [item["path"] for item in direct["attempts"]],
            [usb_boot],
        )

    def test_app_fallback_genbruger_den_duplikerede_sti(self):
        result = scenario({}, {"sd:/apps/usbloadergx/boot.dol"})
        self.assertEqual(result["selected"], "sd:/apps/usbloadergx/boot.dol")
        self.assertEqual(
            [item["path"] for item in result["attempts"]],
            [
                "sd:/apps/usbloader_gx/boot.dol",
                "sd:/apps/usbloader_gx/boot.dol",
                "sd:/apps/usbloadergx/boot.dol",
            ],
        )

    def test_usb_beholder_tidligere_handle_uden_ny_konfiguration(self):
        first = "usb1:/apps/usbloader_gx/boot.dol"
        second = "usb2:/apps/usbloader_gx/boot.dol"
        result = scenario({}, {first, second})
        self.assertEqual(result["selected"], first)
        self.assertEqual(
            [item["path"] for item in result["attempts"] if item["device"] == "usb2"],
            [],
        )

    def test_senere_konfiguration_kan_overskrive_tidligere_handle(self):
        first = "usb1:/apps/usbloader_gx/boot.dol"
        config = "usb2:/config/GXGlobal.cfg"
        result = scenario(
            {config: "update_path = usb2:/ny/\n"},
            {first},
        )
        self.assertIsNone(result["selected"])
        self.assertIn(
            "usb2:/ny/boot.dol",
            [item["path"] for item in result["attempts"]],
        )

    def test_medieadgang_er_skrivebeskyttet(self):
        with tempfile.TemporaryDirectory(prefix="forwarder-start-test-") as temporary:
            root = Path(temporary)
            config = root / "config" / "GXGlobal.cfg"
            config.parent.mkdir()
            config.write_text("update_path = sd:/apps/usbloader_gx/\n", encoding="utf-8")
            boot = root / "apps" / "usbloader_gx" / "boot.dol"
            boot.parent.mkdir(parents=True)
            boot.write_bytes(b"dol")
            before = snapshot(root)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = model.main(["--medie", f"sd={root}"])
            self.assertEqual(result, 0)
            self.assertEqual(snapshot(root), before)
            self.assertIn("Valgt boot.dol i det aflæste scenarie: sd:/apps/usbloader_gx/boot.dol", output.getvalue())
            self.assertIn("ingen filer er oprettet, ændret eller slettet", output.getvalue())

    def test_ugyldig_medieangivelse_afvises(self):
        with tempfile.TemporaryDirectory(prefix="forwarder-start-test-") as temporary:
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                result = model.main(["--medie", f"ukendt={temporary}"])
            self.assertEqual(result, 1)
            self.assertIn("Forventet ENHED=MAPPE", errors.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=1)
