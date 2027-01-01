import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import tmdeksport_indsamling as export


def make_tmd(title_id, version, count, boot, signature=0x10001, first_size=64):
    header = export.SIGNATURE_SIZES[signature]
    data = bytearray(header + 0xA4 + count * 36)
    struct.pack_into(">I", data, 0, signature)
    data[header + 0x40] = 1
    struct.pack_into(">Q", data, header + 0x4C, title_id)
    struct.pack_into(">H", data, header + 0x9C, version)
    struct.pack_into(">H", data, header + 0x9E, count)
    struct.pack_into(">H", data, header + 0xA0, boot)
    for index in range(count):
        offset = header + 0xA4 + index * 36
        struct.pack_into(">I", data, offset, index)
        struct.pack_into(">H", data, offset + 4, index)
        struct.pack_into(">H", data, offset + 6, 1)
        struct.pack_into(">Q", data, offset + 8, first_size + index)
        data[offset + 16:offset + 36] = bytes([index % 256]) * 20
    return bytes(data)


def physical_tmd(name):
    title_id, _ = export.TITLES[name]
    if name == "uneo-00010001554e454f":
        return make_tmd(title_id, 0x0200, 3, 1, first_size=1980208)
    if name == "ios-00000058":
        return make_tmd(title_id, 0x1820, 19, 18)
    if name == "ios-000000f9":
        return make_tmd(title_id, 0xFFFF, 26, 18)
    return make_tmd(title_id, 0xFF00, 3, 2)


def manifest_text(directory, titles):
    lines = [
        "format\ttmdeksport-1",
        f"directory\t{directory}",
        "active_ios\t58",
        "active_revision\t6176",
    ]
    complete = 0
    for name, (title_id, _) in export.TITLES.items():
        data = titles[name]
        if data is None:
            lines.append(f"title\t{name}\t{title_id:016X}\tFEJL\t-106\t0\t-")
        else:
            complete += 1
            lines.append(f"title\t{name}\t{title_id:016X}\tOK\t0\t{len(data)}\t{name}.tmd")
    lines.append(f"complete\t{complete}/{len(export.TITLES)}")
    return "\n".join(lines) + "\n"


class TMDeksportTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="tmdeksport-test-")
        self.base = Path(self.temporary.name)
        self.media = self.base / "media"
        self.media.mkdir()
        self.output = self.base / "pakke.zip"

    def tearDown(self):
        self.temporary.cleanup()

    def write_export(self, directory="tmdeksport-0001", titles=None):
        titles = titles or {name: physical_tmd(name) for name in export.TITLES}
        target = self.media / directory
        target.mkdir()
        for name, data in titles.items():
            if data is not None:
                (target / f"{name}.tmd").write_bytes(data)
        (target / "RESULTAT.tsv").write_text(manifest_text(directory, titles), encoding="utf-8")
        return target

    def test_komplet_pakke(self):
        source = self.write_export()
        directory, manifest, parsed, output = export.create_package(self.media, self.output)
        self.assertEqual(directory, source)
        self.assertEqual(manifest["active_revision"], 6176)
        self.assertEqual(parsed["ios-00000058"]["content_count"], 19)
        self.assertEqual(parsed["ios-000000f9"]["content_count"], 26)
        self.assertEqual(parsed["ios-000000f9"]["title_version"], 0xFFFF)
        with zipfile.ZipFile(output) as package:
            names = package.namelist()
            self.assertEqual(len(names), 9)
            report = package.read(f"{source.name}/RESULTAT.md").decode("utf-8")
            checksums = package.read(f"{source.name}/SHA256SUMS").decode("ascii")
            self.assertIn("Version: `FFFF` (65535)", report)
            self.assertIn("Indholdsposter: 26", report)
            for line in checksums.splitlines():
                digest, filename = line.split("  ", 1)
                self.assertEqual(export.sha256(package.read(f"{source.name}/{filename}")), digest)

    def test_nyeste_mappe_vælges(self):
        self.write_export("tmdeksport-0001")
        latest = self.write_export("tmdeksport-0002")
        directory, _, _, _ = export.create_package(self.media, self.output)
        self.assertEqual(directory, latest)

    def test_manifeststørrelse_må_ikke_afvige(self):
        titles = {name: physical_tmd(name) for name in export.TITLES}
        source = self.write_export(titles=titles)
        manifest = source / "RESULTAT.tsv"
        text = manifest.read_text(encoding="utf-8")
        name = "ios-000000f9"
        text = text.replace(f"\tOK\t0\t{len(titles[name])}\t{name}.tmd",
            f"\tOK\t0\t{len(titles[name]) + 1}\t{name}.tmd")
        manifest.write_text(text, encoding="utf-8")
        with self.assertRaises(ValueError):
            export.create_package(self.media, self.output)
        self.assertFalse(self.output.exists())

    def test_forkert_title_id_afvises(self):
        titles = {name: physical_tmd(name) for name in export.TITLES}
        name = "ios-000000f9"
        titles[name] = make_tmd(export.TITLES["ios-000000fa"][0], 0xFFFF, 26, 18)
        self.write_export(titles=titles)
        with self.assertRaises(ValueError):
            export.create_package(self.media, self.output)
        self.assertFalse(self.output.exists())

    def test_trunkeret_tmd_afvises(self):
        titles = {name: physical_tmd(name) for name in export.TITLES}
        name = "ios-000000f9"
        titles[name] = titles[name][:-1]
        self.write_export(titles=titles)
        with self.assertRaises(ValueError):
            export.create_package(self.media, self.output)
        self.assertFalse(self.output.exists())

    def test_for_mange_poster_afvises(self):
        titles = {name: physical_tmd(name) for name in export.TITLES}
        name = "ios-000000f9"
        titles[name] = make_tmd(export.TITLES[name][0], 0xFFFF, 513, 18)
        self.write_export(titles=titles)
        with self.assertRaises(ValueError):
            export.create_package(self.media, self.output)
        self.assertFalse(self.output.exists())

    def test_ufuldstændig_eksport_afvises(self):
        titles = {name: physical_tmd(name) for name in export.TITLES}
        titles["ios-000000f9"] = None
        self.write_export(titles=titles)
        with self.assertRaises(ValueError):
            export.create_package(self.media, self.output)
        self.assertFalse(self.output.exists())

    def test_eksisterende_output_afvises(self):
        self.write_export()
        self.output.write_bytes(b"bevar-data")
        with self.assertRaises(ValueError):
            export.create_package(self.media, self.output)
        self.assertEqual(self.output.read_bytes(), b"bevar-data")

    def test_output_symlink_afvises(self):
        self.write_export()
        target = self.base / "maallfil.zip"
        self.output.symlink_to(target)
        with self.assertRaises(ValueError):
            export.create_package(self.media, self.output)
        self.assertFalse(target.exists())

    def test_tmd_symlink_afvises(self):
        source = self.write_export()
        name = "ios-000000f9"
        external = self.base / "ekstern.tmd"
        external.write_bytes(physical_tmd(name))
        (source / f"{name}.tmd").unlink()
        (source / f"{name}.tmd").symlink_to(external)
        with self.assertRaises(ValueError):
            export.create_package(self.media, self.output)
        self.assertFalse(self.output.exists())
        self.assertEqual(external.read_bytes(), physical_tmd(name))

    def test_signaturstørrelser(self):
        for signature, header in export.SIGNATURE_SIZES.items():
            with self.subTest(signature=signature):
                title_id = export.TITLES["ios-00000058"][0]
                data = make_tmd(title_id, 0x1820, 1, 0, signature=signature)
                result = export.parse_tmd(data, title_id)
                self.assertEqual(result["header_size"], header)
                self.assertEqual(result["content_count"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)
