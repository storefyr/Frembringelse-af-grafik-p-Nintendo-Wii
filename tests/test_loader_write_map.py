import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import loaderobservation as observation
import loader_write_map as write_map


def synthetic_dol(diagnostic=False):
    data = bytearray(observation.ORIGINAL_SIZE)
    struct.pack_into(">7I", data, 0x00, 0x100, 0, 0, 0, 0, 0, 0)
    struct.pack_into(">11I", data, 0x1C, 0x2A5A80, *([0] * 10))
    struct.pack_into(">7I", data, 0x48, observation.TEXT_ADDRESS, *([0] * 6))
    struct.pack_into(">11I", data, 0x64, 0x80DA5960, *([0] * 10))
    struct.pack_into(">7I", data, 0x90, 0x2A5960, *([0] * 6))
    struct.pack_into(">11I", data, 0xAC, 0x203AA0, *([0] * 10))
    calls = {(address, target) for _, address, target in write_map.CALL_SPECS}
    for target, original_sites, diagnostic_sites in write_map.XREF_SPECS:
        sites = diagnostic_sites if diagnostic else original_sites
        calls.update((address, target) for address in sites)
    for address, target in calls:
        offset = observation.instruction_offset(data, address)
        data[offset:offset + 4] = observation.branch(address, target, True).to_bytes(4, "big")
    if diagnostic:
        offset = observation.instruction_offset(data, write_map.APP_CLEANUP_SAVE_CALL)
        data[offset:offset + 4] = (0x60000000).to_bytes(4, "big")
    for address, expected in write_map.INSTRUCTION_SPECS:
        offset = observation.instruction_offset(data, address)
        data[offset:offset + 4] = expected.to_bytes(4, "big")
    for address, expected in write_map.WORD_SPECS:
        offset = observation.string_offset(data, address, 4)
        data[offset:offset + 4] = expected.to_bytes(4, "big")
    for address, mode in write_map.MODE_SPECS:
        offset = observation.string_offset(data, address, len(mode))
        data[offset:offset + len(mode)] = mode
    return data


def synthetic_pair():
    return synthetic_dol(), synthetic_dol(diagnostic=True)


class LoaderWriteMapTests(unittest.TestCase):
    def test_kaldkaede_og_skrivekald_genkendes(self):
        original, diagnostic = synthetic_pair()
        result = write_map.verify_unchanged(bytes(original), bytes(diagnostic))
        self.assertEqual(len(result), len(write_map.CALL_SPECS))
        self.assertEqual(write_map.assert_write_map(bytes(original)), write_map.CALL_SPECS)
        self.assertEqual(
            write_map.direct_calls(original, write_map.FIND_CONFIG),
            write_map.FIND_CONFIG_CALLS,
        )
        self.assertEqual(len(write_map.SETTINGS_SAVE_CALLS), 9)
        self.assertEqual(len(write_map.DIAGNOSTIC_SETTINGS_SAVE_CALLS), 8)
        self.assertEqual(
            write_map.direct_calls(diagnostic, write_map.SETTINGS_SAVE),
            write_map.DIAGNOSTIC_SETTINGS_SAVE_CALLS,
        )

    def test_aendring_i_find_config_afvises(self):
        original, diagnostic = synthetic_pair()
        address = write_map.FIND_CONFIG + 8
        offset = observation.instruction_offset(diagnostic, address)
        diagnostic[offset] ^= 1
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))

    def test_aendret_skrivekald_afvises(self):
        original, diagnostic = synthetic_pair()
        address = 0x80BEBA10
        offset = observation.instruction_offset(diagnostic, address)
        diagnostic[offset:offset + 4] = (0x60000000).to_bytes(4, "big")
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))

    def test_forkert_skrivetilstand_afvises(self):
        original, diagnostic = synthetic_pair()
        offset = observation.string_offset(diagnostic, write_map.WRITE_MODE_ADDRESS, 2)
        diagnostic[offset:offset + 2] = b"r\0"
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))

    def test_forkert_gemmetilstand_afvises(self):
        original, diagnostic = synthetic_pair()
        offset = observation.string_offset(diagnostic, write_map.SAVE_WRITE_MODE_ADDRESS, 1)
        diagnostic[offset] = ord("r")
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))

    def test_ekstra_find_config_kald_afvises(self):
        original, diagnostic = synthetic_pair()
        address = 0x80B99000
        offset = observation.instruction_offset(diagnostic, address)
        diagnostic[offset:offset + 4] = observation.branch(
            address, write_map.FIND_CONFIG, True
        ).to_bytes(4, "big")
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))

    def test_ekstra_gemmekald_afvises(self):
        original, diagnostic = synthetic_pair()
        address = 0x80B99004
        offset = observation.instruction_offset(diagnostic, address)
        diagnostic[offset:offset + 4] = observation.branch(
            address, write_map.SETTINGS_SAVE, True
        ).to_bytes(4, "big")
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))

    def test_funktionskanter_og_vtable_genkendes(self):
        original, diagnostic = synthetic_pair()
        write_map.verify_unchanged(bytes(original), bytes(diagnostic))
        self.assertEqual(
            write_map.direct_calls(original, write_map.MOUNT_GAME_PARTITION),
            write_map.ORIGINAL_MOUNT_GAME_PARTITION_CALLS,
        )
        self.assertEqual(
            write_map.direct_calls(diagnostic, write_map.MOUNT_GAME_PARTITION),
            write_map.DIAGNOSTIC_MOUNT_GAME_PARTITION_CALLS,
        )
        self.assertEqual(
            write_map.direct_calls(original, write_map.QUICK_GAME_BOOT),
            (write_map.QUICK_GAME_BOOT_CALL,),
        )
        self.assertEqual(write_map.direct_calls(diagnostic, write_map.QUICK_GAME_BOOT), ())
        self.assertEqual(
            write_map.direct_calls(original, write_map.MENU_LANGUAGE_SELECT),
            (write_map.MENU_LANGUAGE_SELECT_CALL,),
        )
        for address, expected in write_map.WORD_SPECS:
            self.assertEqual(write_map.data_word(original, address), expected)
        self.assertEqual(
            tuple(address for address, _ in write_map.SAVE_SITE_IDENTITIES),
            write_map.SETTINGS_SAVE_CALLS[1:],
        )

    def test_aendret_spilstartskant_afvises(self):
        original, diagnostic = synthetic_pair()
        offset = observation.instruction_offset(
            diagnostic, write_map.GAME_BOOTER_LOAD_GAME_CIOS_CALL
        )
        diagnostic[offset:offset + 4] = (0x60000000).to_bytes(4, "big")
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))

    def test_aendret_vtable_afvises(self):
        original, diagnostic = synthetic_pair()
        address = write_map.GLOBAL_SETTINGS_VTABLE + 0x34
        offset = observation.string_offset(diagnostic, address, 4)
        diagnostic[offset:offset + 4] = write_map.GAME_BROWSE_MAIN_LOOP.to_bytes(4, "big")
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))

    def test_ekstra_mainmenu_kalder_afvises(self):
        original, diagnostic = synthetic_pair()
        address = 0x80B99008
        offset = observation.instruction_offset(diagnostic, address)
        diagnostic[offset:offset + 4] = observation.branch(
            address, write_map.MAIN_MENU, True
        ).to_bytes(4, "big")
        with self.assertRaises(write_map.WriteMapError):
            write_map.verify_unchanged(bytes(original), bytes(diagnostic))


if __name__ == "__main__":
    unittest.main(verbosity=1)
