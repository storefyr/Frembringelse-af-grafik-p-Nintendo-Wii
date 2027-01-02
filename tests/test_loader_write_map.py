import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import loaderobservation as observation
import loader_write_map as write_map


def synthetic_dol():
    data = bytearray(observation.ORIGINAL_SIZE)
    struct.pack_into(">7I", data, 0x00, 0x100, 0, 0, 0, 0, 0, 0)
    struct.pack_into(">11I", data, 0x1C, 0x2A5A80, *([0] * 10))
    struct.pack_into(">7I", data, 0x48, observation.TEXT_ADDRESS, *([0] * 6))
    struct.pack_into(">11I", data, 0x64, 0x80DA5960, *([0] * 10))
    struct.pack_into(">7I", data, 0x90, 0x2A5960, *([0] * 6))
    struct.pack_into(">11I", data, 0xAC, 0x203AA0, *([0] * 10))
    for _, address, target in write_map.CALL_SPECS:
        offset = observation.instruction_offset(data, address)
        data[offset:offset + 4] = observation.branch(address, target, True).to_bytes(4, "big")
    offset = observation.string_offset(data, write_map.WRITE_MODE_ADDRESS, len(write_map.WRITE_MODE))
    data[offset:offset + len(write_map.WRITE_MODE)] = write_map.WRITE_MODE
    return data


class LoaderWriteMapTests(unittest.TestCase):
    def test_kaldkaede_og_skrivekald_genkendes(self):
        data = synthetic_dol()
        result = write_map.verify_unchanged(bytes(data), bytes(data))
        self.assertEqual(len(result), len(write_map.CALL_SPECS))
        self.assertEqual(write_map.assert_write_map(bytes(data)), write_map.CALL_SPECS)

    def test_ændring_i_find_config_afvises(self):
        original = synthetic_dol()
        diagnostic = bytearray(original)
        address = write_map.FIND_CONFIG + 8
        offset = observation.instruction_offset(diagnostic, address)
        diagnostic[offset] ^= 1
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))

    def test_ændret_skrivekald_afvises(self):
        original = synthetic_dol()
        diagnostic = bytearray(original)
        address = 0x80BEBA10
        offset = observation.instruction_offset(diagnostic, address)
        diagnostic[offset:offset + 4] = (0x60000000).to_bytes(4, "big")
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))

    def test_forkert_skrivetilstand_afvises(self):
        original = synthetic_dol()
        diagnostic = bytearray(original)
        offset = observation.string_offset(diagnostic, write_map.WRITE_MODE_ADDRESS, 2)
        diagnostic[offset:offset + 2] = b"r\0"
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))


if __name__ == "__main__":
    unittest.main(verbosity=1)
