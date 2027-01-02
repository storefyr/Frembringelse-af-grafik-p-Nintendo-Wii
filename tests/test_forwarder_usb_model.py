import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import forwarder_usb_model as model


def mbr_with_entries(entries):
    sector = bytearray(model.MBR_SECTOR_SIZE)
    for slot, partition_type, lba in entries:
        offset = model.MBR_ENTRY_OFFSET + slot * model.MBR_ENTRY_SIZE
        sector[offset + 4] = partition_type
        sector[offset + 8:offset + 12] = lba.to_bytes(4, "little")
    return bytes(sector)


class ForwarderUsbModelTests(unittest.TestCase):
    def test_mbr_postpositioner_beholder_usb_numre_ved_tomme_felter(self):
        sector = mbr_with_entries(((1, 0x0C, 0x1234), (3, 0x83, 0x200)))
        self.assertEqual(
            model.mbr_entry_candidates(sector),
            [
                {"slot": 2, "device": "usb2", "type": 0x0C, "lba": 0x1234},
                {"slot": 4, "device": "usb4", "type": 0x83, "lba": 0x200},
            ],
        )

    def test_tomme_mbr_poster_giver_ingen_kandidater(self):
        self.assertEqual(model.mbr_entry_candidates(bytes(model.MBR_SECTOR_SIZE)), [])

    def test_kort_mbr_sektor_afvises(self):
        with self.assertRaises(model.ForwarderUsbFejl):
            model.mbr_entry_candidates(bytes(model.MBR_SECTOR_SIZE - 1))

    def test_forste_brugbare_lagerenhed_stopper_soegningen(self):
        attempted = []

        def try_mount(device):
            attempted.append(device)
            return device == "anden"

        result = model.select_first_usable_storage(("første", "anden", "tredje"), try_mount)
        self.assertEqual(result["selected"], "anden")
        self.assertEqual(result["selected_index"], 1)
        self.assertEqual(attempted, ["første", "anden"])
        self.assertEqual(len(result["attempts"]), 2)

    def test_ingen_brugbar_lagerenhed_giver_intet_valg(self):
        result = model.select_first_usable_storage(("første", "anden"), lambda device: False)
        self.assertIsNone(result["selected"])
        self.assertIsNone(result["selected_index"])
        self.assertEqual(len(result["attempts"]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=1)
