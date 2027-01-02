#!/usr/bin/env python3
import hashlib
import struct
import tempfile
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import loaderobservation as observation


def synthetic_original():
    data = bytearray(observation.ORIGINAL_SIZE)
    struct.pack_into(">7I", data, 0x00, 0x100, 0, 0, 0, 0, 0, 0)
    struct.pack_into(">11I", data, 0x1C, 0x2A5A80, *([0] * 10))
    struct.pack_into(">7I", data, 0x48, observation.TEXT_ADDRESS, *([0] * 6))
    struct.pack_into(">11I", data, 0x64, 0x80DA5960, *([0] * 10))
    struct.pack_into(">7I", data, 0x90, 0x2A5960, *([0] * 6))
    struct.pack_into(">11I", data, 0xAC, 0x203AA0, *([0] * 10))
    for address, expected, _ in observation.instruction_manifest():
        offset = observation.instruction_offset(data, address)
        data[offset:offset + 4] = bytes.fromhex(expected)
    for address, expected, _ in observation.string_manifest():
        field = expected + b"\0"
        offset = observation.string_offset(data, address, len(field))
        data[offset:offset + len(field)] = field
    return bytes(data)


class LoaderObservationTests(unittest.TestCase):
    def test_manifest_og_byteomraade(self):
        source = synthetic_original()
        diagnostic, allowed = observation.apply_manifest(source)
        self.assertEqual(len(diagnostic), len(source))
        changes = {i for i, (a, b) in enumerate(zip(source, diagnostic)) if a != b}
        self.assertTrue(changes)
        self.assertLessEqual(changes, allowed)
        for address, _, replacement in observation.instruction_manifest():
            self.assertEqual(observation.read_instruction(diagnostic, address), replacement)
        for address, expected, replacement in observation.string_manifest():
            field = expected + b"\0"
            actual = observation.read_string(diagnostic, address, len(field))
            wanted = replacement + b"\0" + b"\0" * (len(field) - len(replacement) - 1)
            self.assertEqual(actual, wanted)

    def test_genstart_er_deterministisk(self):
        source = synthetic_original()
        first, _ = observation.apply_manifest(source)
        second, _ = observation.apply_manifest(source)
        self.assertEqual(first, second)

    def test_afvigende_originalbyte_afvises(self):
        source = bytearray(synthetic_original())
        address = observation.instruction_manifest()[0][0]
        offset = observation.instruction_offset(source, address)
        source[offset] ^= 1
        with self.assertRaises(observation.PatchError):
            observation.apply_manifest(bytes(source))

    def test_afvigende_originalstreng_afvises(self):
        source = bytearray(synthetic_original())
        address, expected, _ = observation.string_manifest()[0]
        offset = observation.string_offset(source, address, len(expected) + 1)
        source[offset] ^= 1
        with self.assertRaises(observation.PatchError):
            observation.apply_manifest(bytes(source))

    def test_grenkodning_og_maal(self):
        for address, target, link in [
            (0x80B99E60, observation.DIAG2, False),
            (0x80B997A4, observation.DIAG1, False),
            (observation.COMMON, observation.IOS_VERSION, True),
            (observation.COMMON + 0x24, observation.COMMON + 0x24, False),
        ]:
            encoded = observation.branch(address, target, link)
            self.assertEqual(observation.branch_target(address, encoded), target)
            self.assertEqual(bool(encoded & 1), link)
        with self.assertRaises(observation.PatchError):
            observation.branch(0x80B00001, 0x80B00004)
        with self.assertRaises(observation.PatchError):
            observation.branch(0x80000000, 0x88000000)

    def test_original_maal_ikke_overskrives(self):
        with tempfile.TemporaryDirectory(prefix="loaderobservation-test-") as temporary:
            source = Path(temporary) / "boot.dol"
            source.write_bytes(b"original")
            with self.assertRaises(observation.PatchError):
                observation.generate(source, source)
            self.assertEqual(source.read_bytes(), b"original")

    def test_forkert_original_hash_afvises_uden_uddata(self):
        with tempfile.TemporaryDirectory(prefix="loaderobservation-test-") as temporary:
            base = Path(temporary)
            source = base / "boot.dol"
            output = base / "observation.dol"
            source.write_bytes(b"forkert")
            with self.assertRaises(observation.PatchError):
                observation.generate(source, output)
            self.assertFalse(output.exists())

    def test_versionsstyret_artefakt_og_statiske_stop(self):
        artifact = ROOT / "loaderobservation" / "artefakter" / "boot-observation.dol"
        data = artifact.read_bytes()
        self.assertEqual(len(data), observation.DIAGNOSTIC_SIZE)
        self.assertEqual(hashlib.sha256(data).hexdigest(), observation.DIAGNOSTIC_SHA256)
        self.assertEqual(
            observation.branch_target(0x80B99BDC, observation.read_instruction(data, 0x80B99BDC)),
            0x80B99064,
        )
        self.assertEqual(
            observation.branch_target(0x80B99E60, observation.read_instruction(data, 0x80B99E60)),
            observation.DIAG2,
        )
        self.assertEqual(
            observation.branch_target(0x80B997A4, observation.read_instruction(data, 0x80B997A4)),
            observation.DIAG1,
        )
        for address in [0x80B98C2C, 0x80B9A3B4, 0x80B91418]:
            instruction = observation.read_instruction(data, address)
            self.assertEqual(observation.branch_target(address, instruction), observation.CLEANUP)
            self.assertFalse(instruction & 1)
        self.assertEqual(
            observation.branch_target(observation.CLEANUP, observation.read_instruction(data, observation.CLEANUP)),
            observation.SYS_BACK_TO_LOADER,
        )
        instruction = observation.read_instruction(data, observation.CLEANUP + 4)
        self.assertEqual(observation.branch_target(observation.CLEANUP + 4, instruction), observation.CLEANUP + 4)
        self.assertFalse(instruction & 1)
        self.assertEqual(observation.read_instruction(data, observation.COMMON + 0x24), 0x3860003C)
        self.assertEqual(
            observation.branch_target(observation.COMMON + 0x28, observation.read_instruction(data, observation.COMMON + 0x28)),
            observation.SLEEP,
        )
        self.assertEqual(
            observation.branch_target(observation.COMMON + 0x2C, observation.read_instruction(data, observation.COMMON + 0x2C)),
            observation.CLEANUP,
        )
        for address in [0x80B90E10, 0x80B91114, 0x80B9154C]:
            self.assertEqual(observation.read_instruction(data, address), 0x60000000)
        self.assertEqual(observation.read_instruction(data, observation.SYS_BACK_TO_LOADER), 0x3D2080FB)
        self.assertEqual(
            observation.branch_target(observation.COMMON, observation.read_instruction(data, observation.COMMON)),
            observation.IOS_VERSION,
        )
        self.assertEqual(
            observation.branch_target(observation.COMMON + 8, observation.read_instruction(data, observation.COMMON + 8)),
            observation.IOS_REVISION,
        )
        self.assertEqual(
            observation.branch_target(observation.COMMON + 0x20, observation.read_instruction(data, observation.COMMON + 0x20)),
            observation.SETTEXTF,
        )

    def test_fastlaaste_identiteter(self):
        self.assertEqual(observation.ORIGINAL_SIZE, 4887840)
        self.assertEqual(observation.DIAGNOSTIC_SIZE, 4887840)
        self.assertEqual(len(observation.instruction_manifest()), 29)
        self.assertEqual(len(observation.string_manifest()), 2)
        sums = (ROOT / "loaderobservation" / "artefakter" / "SHA256SUMS").read_text(encoding="utf-8")
        self.assertIn(observation.DIAGNOSTIC_SHA256, sums)
        self.assertIn("boot-observation.dol", sums)


if __name__ == "__main__":
    unittest.main(verbosity=1)
