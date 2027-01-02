import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import loader_menu_model as model


class LoaderMenuModelTests(unittest.TestCase):
    def test_fastlaaste_enumvaerdier(self):
        self.assertEqual(model.MODE_WIIGAMES, 0x01)
        self.assertEqual(model.MODE_NANDCHANNELS, 0x02)
        self.assertEqual(model.MODE_EMUCHANNELS, 0x04)
        self.assertEqual(model.MODE_GCGAMES, 0x08)
        self.assertEqual(model.LIST_MODE, 0)
        self.assertEqual(model.BANNERGRID_MODE, 3)

    def test_visningsskift_aendrer_ikke_titelkilden(self):
        result = model.change_display(model.MODE_NANDCHANNELS, model.BANNERGRID_MODE, model.LIST_MODE)
        self.assertEqual(result["loader_mode"], model.MODE_NANDCHANNELS)
        self.assertEqual(result["display"], model.LIST_MODE)
        self.assertEqual(result["events"], ["ReloadBrowser"])
        self.assertEqual(model.title_source_names(result["loader_mode"]), ("Nand Channels",))

    def test_uendret_visning_genindlaeser_ikke(self):
        result = model.change_display(model.MODE_NANDCHANNELS, model.LIST_MODE, model.LIST_MODE)
        self.assertEqual(result["display"], model.LIST_MODE)
        self.assertEqual(result["events"], [])

    def test_bannergrid_kraever_systemmenuressourcer(self):
        result = model.change_display(
            model.MODE_WIIGAMES,
            model.LIST_MODE,
            model.BANNERGRID_MODE,
            system_resources_loaded=False,
        )
        self.assertEqual(result["loader_mode"], model.MODE_WIIGAMES)
        self.assertEqual(result["display"], model.LIST_MODE)
        self.assertEqual(result["events"], ["BANNERGRID_AHBPROT_FEJL"])

    def test_uendret_titelkilde_udloeser_ingen_kald(self):
        result = model.select_title_sources(model.MODE_NANDCHANNELS, model.MODE_NANDCHANNELS, 0, -1)
        self.assertEqual(result["loader_mode"], model.MODE_NANDCHANNELS)
        self.assertEqual(result["events"], [])
        cancelled = model.select_title_sources(model.MODE_NANDCHANNELS, None, 0, -1)
        self.assertEqual(cancelled, result)

    def test_wii_spil_med_tom_fuld_liste_og_wbfs_fejl_falder_til_nand(self):
        result = model.select_title_sources(model.MODE_NANDCHANNELS, model.MODE_WIIGAMES, 0, -1)
        self.assertEqual(result["loader_mode"], model.MODE_NANDCHANNELS)
        self.assertEqual(
            result["events"],
            [
                "SetLoaderMode",
                "WBFS_Init",
                "USB Device not initialized.",
                "Switching to channel list mode.",
                "ReadGameList",
                "LoadTitlesFromGameTDB",
                "FilterList",
                "ReloadBrowser",
            ],
        )

    def test_wbfs_fejl_beholder_oevrige_titelkilder(self):
        choice = model.MODE_WIIGAMES | model.MODE_GCGAMES | model.MODE_EMUCHANNELS
        result = model.select_title_sources(model.MODE_NANDCHANNELS, choice, 0, -1)
        self.assertEqual(
            result["loader_mode"],
            model.MODE_NANDCHANNELS | model.MODE_GCGAMES | model.MODE_EMUCHANNELS,
        )
        self.assertNotIn("WBFS_ReInit", result["events"])

    def test_wbfs_success_geninitialiserer_og_beholder_valget(self):
        result = model.select_title_sources(
            model.MODE_NANDCHANNELS,
            model.MODE_WIIGAMES,
            0,
            0,
            show_free_space=True,
        )
        self.assertEqual(result["loader_mode"], model.MODE_WIIGAMES)
        self.assertEqual(
            result["events"],
            [
                "SetLoaderMode",
                "WBFS_Init",
                "WBFS_ReInit",
                "ReadGameList",
                "HDDSizeCallback",
                "LoadTitlesFromGameTDB",
                "FilterList",
                "ReloadBrowser",
            ],
        )

    def test_eksisterende_fuld_spilliste_springer_wbfs_init_over(self):
        result = model.select_title_sources(model.MODE_NANDCHANNELS, model.MODE_WIIGAMES, 1, -1)
        self.assertEqual(result["loader_mode"], model.MODE_WIIGAMES)
        self.assertNotIn("WBFS_Init", result["events"])
        self.assertNotIn("ReadGameList", result["events"])
        self.assertEqual(result["events"][-1], "ReloadBrowser")

    def test_nand_valg_alene_initialiserer_ikke_wbfs(self):
        result = model.select_title_sources(model.MODE_WIIGAMES, model.MODE_NANDCHANNELS, 0, -1)
        self.assertEqual(result["loader_mode"], model.MODE_NANDCHANNELS)
        self.assertNotIn("WBFS_Init", result["events"])

    def test_ugyldige_tilstande_afvises(self):
        for call in (
            lambda: model.change_display(-1, model.LIST_MODE, model.GRID_MODE),
            lambda: model.change_display(model.MODE_NONE, model.LIST_MODE, 4),
            lambda: model.select_title_sources(model.MODE_NONE, model.MODE_WIIGAMES, -1, 0),
            lambda: model.select_title_sources(model.MODE_NONE, 0x100, 0, 0),
        ):
            with self.assertRaises(model.LoaderMenuFejl):
                call()

    def test_kildecommit_og_hashes_er_dokumenteret(self):
        document = (ROOT / "GXMENUER.md").read_text(encoding="utf-8")
        self.assertIn(model.SOURCE_COMMIT, document)
        for path, digest in model.SOURCE_SHA256.items():
            self.assertIn(path, document)
            self.assertIn(digest, document)


if __name__ == "__main__":
    unittest.main(verbosity=1)
