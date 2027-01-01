import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import valider_reaktorvagt_maaling as export

BUILD_ID = 0x0102030405060708


def put32(data, offset, value):
    struct.pack_into(">I", data, offset, value)


def put_series(data, offset, values, count):
    for index, value in enumerate(values):
        put32(data, offset + index * 4, value)
    put32(data, offset + 12, count)
    put32(data, offset + 16, max(values[:count], default=0))


def make_data(work, intervals, build_id=BUILD_ID, disc_id=b"GRFP04"):
    header = bytearray(export.HEADER_SIZE)
    header[:4] = export.MAGIC
    put32(header, 4, export.VERSION)
    put32(header, 8, export.HEADER_SIZE)
    struct.pack_into(">Q", header, 12, build_id)
    header[20:26] = disc_id
    put32(header, 26, 1)
    put32(header, 30, len(work))
    put32(header, 34, len(intervals))
    put32(header, 38, export.percentile(work, 95))
    put32(header, 42, export.percentile(work, 99))
    put32(header, 46, max(work, default=0))
    long_count = sum(value >= 40000 for value in intervals)
    put32(header, 50, long_count)
    ppm = ((long_count * 1000000 + len(intervals) // 2) // len(intervals)
        if intervals else 1000000)
    put32(header, 54, ppm)
    put32(header, 58, export.fnv1a(work))
    put32(header, 62, export.fnv1a(intervals))
    put32(header, 66, len(work))
    put32(header, 70, 1000)
    put32(header, 74, 2000)
    put32(header, 78, 3)
    put32(header, 82, 4)
    put32(header, 86, 2)
    memory = (1000, 2048, 1024, 2048, 76, 24)
    for index, value in enumerate(memory):
        put32(header, 90 + index * 4, value)
        put32(header, 114 + index * 4, value)
    put_series(header, 138, (100, 200, 0), 2)
    put_series(header, 158, (50, 0, 0), 1)
    samples = struct.pack(f">{len(work)}I", *work)
    samples += struct.pack(f">{len(intervals)}I", *intervals)
    return bytes(header) + samples


class ReaktorvagtExportTests(unittest.TestCase):
    def test_valid_export(self):
        result = export.parse_export(make_data([100, 200, 300], [40000, 10000]), BUILD_ID)
        self.assertEqual(result["build_id"], BUILD_ID)
        self.assertEqual(result["disc_id"], "GRFP04")
        self.assertEqual(result["work_samples"], [100, 200, 300])
        self.assertEqual(result["interval_samples"], [40000, 10000])
        self.assertEqual(result["work_p95_us"], 300)
        self.assertEqual(result["interval_long_ppm"], 500000)

    def test_full_series(self):
        work = [(index * 7919) % 6000 + 1 for index in range(6000)]
        intervals = [10000 if index % 2 else 50000 for index in range(5999)]
        result = export.parse_export(make_data(work, intervals), BUILD_ID, full=True)
        self.assertTrue(result["full"])
        self.assertEqual(len(result["work_samples"]), 6000)
        self.assertEqual(len(result["interval_samples"]), 5999)

    def test_incomplete_series_rejected(self):
        with self.assertRaisesRegex(ValueError, "6.000"):
            export.parse_export(make_data([100], [10000]), BUILD_ID, full=True)

    def test_wrong_build_id_rejected(self):
        with self.assertRaisesRegex(ValueError, "Build-ID"):
            export.parse_export(make_data([100], [10000]), BUILD_ID + 1)

    def test_wrong_disc_id_rejected(self):
        with self.assertRaisesRegex(ValueError, "DiscID"):
            export.parse_export(make_data([100], [10000], disc_id=b"GRFP03"))

    def test_changed_sample_rejected(self):
        data = bytearray(make_data([100, 200, 300], [40000, 10000]))
        put32(data, 192, 101)
        with self.assertRaisesRegex(ValueError, "FNV-1a"):
            export.parse_export(bytes(data), BUILD_ID)

    def test_changed_fnv_rejected(self):
        data = bytearray(make_data([100, 200, 300], [40000, 10000]))
        put32(data, 58, 0)
        with self.assertRaisesRegex(ValueError, "FNV-1a"):
            export.parse_export(bytes(data), BUILD_ID)

    def test_truncation_and_extra_data_rejected(self):
        data = make_data([100, 200, 300], [40000, 10000])
        with self.assertRaisesRegex(ValueError, "slutter|størrelse"):
            export.parse_export(data[:-1], BUILD_ID)
        with self.assertRaisesRegex(ValueError, "størrelse"):
            export.parse_export(data + b"X", BUILD_ID)

    def test_reserved_and_memory_fields_rejected(self):
        reserved = bytearray(make_data([100], [10000]))
        reserved[178] = 1
        with self.assertRaisesRegex(ValueError, "reserverede"):
            export.parse_export(bytes(reserved), BUILD_ID)
        memory = bytearray(make_data([100], [10000]))
        put32(memory, 98, 0)
        with self.assertRaisesRegex(ValueError, "MEM1"):
            export.parse_export(bytes(memory), BUILD_ID)

    def test_series_maximum_rejected(self):
        data = bytearray(make_data([100], [10000]))
        put32(data, 154, 999)
        with self.assertRaisesRegex(ValueError, "maksimum"):
            export.parse_export(bytes(data), BUILD_ID)


if __name__ == "__main__":
    unittest.main(verbosity=1)
