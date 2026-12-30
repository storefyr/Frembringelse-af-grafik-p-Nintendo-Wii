#!/usr/bin/env python3
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "pak_stopport_cover.py"
SOURCE = ROOT / "program" / "data"
ARTEFAKT = ROOT / "artefakter" / "GRFP02.png"
SIGNATURE = b"\x89PNG\r\n\x1a\n"


def generate(destination):
    subprocess.run(
        [sys.executable, str(SCRIPT), str(SOURCE), str(destination)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return destination.read_bytes()


def validate_png(data):
    if not data.startswith(SIGNATURE):
        raise AssertionError("Manglende PNG-signatur")
    offset = len(SIGNATURE)
    compressed = []
    dimensions = None
    ended = False
    while offset < len(data):
        length = struct.unpack_from(">I", data, offset)[0]
        kind = data[offset + 4:offset + 8]
        payload = data[offset + 8:offset + 8 + length]
        expected_crc = struct.unpack_from(">I", data, offset + 8 + length)[0]
        if zlib.crc32(kind + payload) & 0xFFFFFFFF != expected_crc:
            raise AssertionError("Ugyldig PNG CRC")
        if kind == b"IHDR":
            dimensions = struct.unpack(">IIBBBBB", payload)
        elif kind == b"IDAT":
            compressed.append(payload)
        elif kind == b"IEND":
            ended = True
        offset += length + 12
    if dimensions != (160, 224, 8, 2, 0, 0, 0):
        raise AssertionError(f"Uventet PNG-format: {dimensions}")
    if not ended or offset != len(data):
        raise AssertionError("Manglende afsluttende IEND")
    raw = zlib.decompress(b"".join(compressed))
    stride = 160 * 3
    if len(raw) != (stride + 1) * 224:
        raise AssertionError("Forkert mængde rå billeddata")
    if any(raw[row * (stride + 1)] != 0 for row in range(224)):
        raise AssertionError("Uventet PNG-filter")


class CoverTests(unittest.TestCase):
    def test_deterministisk_og_gyldig_png(self):
        with tempfile.TemporaryDirectory(prefix="stopport-cover-test-") as temporary:
            first = generate(Path(temporary) / "first.png")
            second = generate(Path(temporary) / "second.png")
            self.assertEqual(first, second)
            validate_png(first)

    def test_versionsstyret_cover_er_aktuelt(self):
        with tempfile.TemporaryDirectory(prefix="stopport-cover-test-") as temporary:
            generated = generate(Path(temporary) / "cover.png")
            self.assertEqual(generated, ARTEFAKT.read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=1)
