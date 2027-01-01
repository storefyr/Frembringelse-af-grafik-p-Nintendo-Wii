#!/usr/bin/env python3
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = (
    "ISFS_Write", "ISFS_CreateFile", "ISFS_CreateDir", "ISFS_Delete",
    "ISFS_Rename", "ISFS_SetAttr", "ISFS_Format", "IOS_ReloadIOS", "IOS_LoadIOS",
)
REQUIRED = (
    "ISFS_Open(path, ISFS_OPEN_READ)",
    "/title/00010001/554e454f/content/title.tmd",
    "/title/00000001/%08x/content/title.tmd",
    "WPAD_BUTTON_HOME",
    "WPAD_BUTTON_A",
    "PAGE_COUNT 4u",
)


def validate_source(root=ROOT):
    source = (root / "nandkontrol" / "source" / "main.c").read_text(encoding="utf-8")
    for text in FORBIDDEN:
        if text in source:
            raise RuntimeError(f"Forbudt NAND- eller IOS-funktion: {text}")
    for text in REQUIRED:
        if text not in source:
            raise RuntimeError(f"Manglende NANDkontrol-kobling: {text}")
    if source.count("ISFS_Open(") != 1:
        raise RuntimeError("Der skal være præcist ét ISFS_Open-kald med læsetilstand")


def validate_artifact(root=ROOT):
    validate_source(root)
    artifact = root / "nandkontrol" / "artefakter"
    dol = (artifact / "nandkontrol.dol").read_bytes()
    if len(dol) < 0x1000:
        raise RuntimeError("NANDkontrol-DOL er for kort")
    entry = struct.unpack_from(">I", dol, 0xE0)[0]
    if entry != 0x80003F00:
        raise RuntimeError(f"Uventet DOL-indgangspunkt: 0x{entry:08x}")
    source_meta = (root / "nandkontrol" / "meta.xml").read_bytes()
    artifact_meta = (artifact / "meta.xml").read_bytes()
    if source_meta != artifact_meta:
        raise RuntimeError("NANDkontrol-metadata er ikke byteidentisk")
    if b"<version>1.0</version>" not in artifact_meta:
        raise RuntimeError("NANDkontrol-metadata mangler version 1.0")
    print("NANDkontrol: kilde, DOL og metadata OK")
    print(f"DOL-størrelse: {len(dol)} byte")
    print(f"Indgangspunkt: 0x{entry:08x}")


if __name__ == "__main__":
    validate_artifact()
