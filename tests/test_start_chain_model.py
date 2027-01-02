import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import start_chain_model as model

VALID_CONFIG = "# USB Loader GX R1272 - Main settings file\nLoaderIOS = 249\n"


class StartChainModelTests(unittest.TestCase):
    def test_forwarder_og_loader_kan_velge_forskellige_konfigurationer(self):
        forwarder_path = "sd:/config/GXGlobal.cfg"
        loader_path = "sd:/apps/usbloader_gx/GXGlobal.cfg"
        configs = {
            forwarder_path: VALID_CONFIG + "update_path = sd:/config/\n",
            loader_path: VALID_CONFIG + "update_path = sd:/apps/usbloader_gx/\n",
        }
        boots = {"sd:/config/boot.dol", "sd:/apps/usbloader_gx/boot.dol"}

        def unexpected_write(path):
            raise AssertionError(f"Uventet skriveforsøg: {path}")

        result = model.simulate_start_chain(
            lambda path: configs.get(path),
            lambda path: path in boots,
            lambda path: path in configs,
            unexpected_write,
            lambda path: None,
            lambda path: configs.get(path),
            devices=("sd",),
        )
        self.assertEqual(result["forwarder"]["selected"], "sd:/config/boot.dol")
        self.assertEqual(result["loader"]["read_path"], loader_path)
        self.assertTrue(result["loader"]["loaded"])
        self.assertFalse(result["loader_path_in_forwarder_reads"])

    def test_manglende_konfiguration_kan_skrive_foer_load_fejler(self):
        path = "sd:/apps/usbloader_gx/GXGlobal.cfg"
        result = model.simulate_loader_load(
            lambda candidate: False,
            lambda candidate: candidate == path,
            lambda directory: None,
            lambda candidate: "" if candidate == path else None,
            devices=("sd", "usb1"),
        )
        self.assertEqual(result["find"]["source"], "write")
        self.assertEqual(result["read_path"], path)
        self.assertTrue(result["read_opened"])
        self.assertFalse(result["valid"])
        self.assertFalse(result["loaded"])
        self.assertEqual(
            result["write_attempts"],
            [{"phase": "write", "path": path, "opened": True}],
        )
        self.assertEqual(result["directory_attempts"], [])

    def test_config_mappe_forsoges_oprettet_foer_skrivekald(self):
        apps_path = "sd:/apps/usbloader_gx/GXGlobal.cfg"
        config_path = "sd:/config/GXGlobal.cfg"
        result = model.simulate_loader_load(
            lambda candidate: False,
            lambda candidate: candidate == config_path,
            lambda directory: None,
            lambda candidate: "" if candidate == config_path else None,
            devices=("sd",),
        )
        self.assertEqual(
            [event["phase"] for event in result["find"]["events"]],
            ["stat", "stat", "write", "mkdir", "write"],
        )
        self.assertEqual(result["find"]["events"][2]["path"], apps_path)
        self.assertEqual(result["directory_attempts"], [{"phase": "mkdir", "path": "sd:/config/"}])
        self.assertEqual(result["find"]["events"][-1]["path"], config_path)
        self.assertFalse(result["loaded"])

    def test_eksisterende_konfiguration_udloeser_ingen_skriveansoegning(self):
        path = "sd:/apps/usbloader_gx/GXGlobal.cfg"

        def unexpected_write(candidate):
            raise AssertionError(f"Uventet skriveforsøg: {candidate}")

        result = model.simulate_loader_load(
            lambda candidate: candidate == path,
            unexpected_write,
            lambda directory: None,
            lambda candidate: VALID_CONFIG if candidate == path else None,
            devices=("sd",),
        )
        self.assertTrue(result["loaded"])
        self.assertEqual(result["find"]["source"], "existing")
        self.assertEqual(result["write_attempts"], [])

    def test_eksisterende_fil_med_for_gammel_revision_loader_ikke(self):
        path = "sd:/apps/usbloader_gx/GXGlobal.cfg"
        result = model.simulate_loader_load(
            lambda candidate: candidate == path,
            lambda candidate: False,
            lambda directory: None,
            lambda candidate: "# USB Loader GX R1030\n" if candidate == path else None,
            devices=("sd",),
        )
        self.assertTrue(result["read_opened"])
        self.assertFalse(result["valid"])
        self.assertFalse(result["loaded"])
        self.assertEqual(result["write_attempts"], [])

    def test_ingen_skriveadgang_beholder_sidste_sti_som_loadforsog(self):
        result = model.simulate_loader_load(
            lambda candidate: False,
            lambda candidate: False,
            lambda directory: None,
            lambda candidate: None,
            devices=("sd", "usb1"),
        )
        self.assertIsNone(result["find"]["source"])
        self.assertEqual(result["read_path"], "usb1:/config/GXGlobal.cfg")
        self.assertFalse(result["read_opened"])
        self.assertFalse(result["loaded"])
        self.assertEqual(len(result["write_attempts"]), 4)
        self.assertEqual(len(result["directory_attempts"]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=1)
