#!/usr/bin/env python3
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = (
    "ISFS_", "ES_SetUID", "ES_Identify", "ES_AddTicket", "ES_DeleteTicket",
    "ES_ReimportTitleInit", "ES_AddTitleStart", "ES_AddContentStart",
    "ES_ImportBoot", "ES_LaunchTitle", "IOS_ReloadIOS", "IOS_LoadIOS",
)
REQUIRED = (
    "__ES_Init()",
    "ES_GetTitleID(&active_title_id)",
    "ES_GetStoredTMDSize(title_id, &size)",
    "ES_GetStoredTMD(title_id, (signed_blob *)tmd_data, size)",
    "0x00010001554e454full",
    "0x0000000100000000ull",
    "STAGE_SIZE",
    "STAGE_READ",
    "STAGE_PARSE",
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
    if source.count("ES_GetStoredTMD(") != 1:
        raise RuntimeError("Der skal være præcist ét ES_GetStoredTMD-kald med læsetilstand")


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
    if b"<version>1.1</version>" not in artifact_meta:
        raise RuntimeError("NANDkontrol-metadata mangler version 1.1")
    print("NANDkontrol: kilde, DOL og metadata OK")
    print(f"DOL-størrelse: {len(dol)} byte")
    print(f"Indgangspunkt: 0x{entry:08x}")


if __name__ == "__main__":
    validate_artifact()
