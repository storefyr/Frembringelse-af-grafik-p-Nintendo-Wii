#!/usr/bin/env python3
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = (
    "ISFS_", "ES_SetUID", "ES_Identify", "ES_AddTicket", "ES_DeleteTicket",
    "ES_ReimportTitleInit", "ES_AddTitleStart", "ES_AddContentStart",
    "ES_ImportBoot", "ES_LaunchTitle", "IOS_ReloadIOS", "IOS_LoadIOS",
    "IOS_LaunchNewIOS", "O_TRUNC", "fopen(", "WPAD_BUTTON_A", "PAGE_COUNT",
    "0x0000000100000038ull", "ios-00000058", "format\\ttmdeksport-1",
)
REQUIRED = (
    "__io_wiisd.startup()",
    "fatMountSimple(\"sd\", &__io_wiisd)",
    "fatUnmount(\"sd\")",
    "__io_wiisd.shutdown()",
    "O_WRONLY | O_CREAT | O_EXCL",
    "ES_GetStoredTMDSize",
    "ES_GetStoredTMD",
    "__ES_Init()",
    "__ES_Close()",
    "IOS_GetVersion()",
    "IOS_GetRevision()",
    "mkdir(directory_path",
    "RESULTAT.tsv",
    "format\\ttmdeksport-2",
    "OK\\t0\\t%u\\t%s.tmd",
    "complete\\t%u/%u",
    "WPAD_BUTTON_HOME",
    "HOME: AFSLUT",
    "SD SKRIVES - NAND UENDRET",
    "uneo-00010001554e454f",
    "ios-0000003a",
    "ios-000000de",
    "ios-000000df",
    "ios-000000f9",
    "ios-000000fa",
)


def validate_source(root=ROOT):
    source = (root / "tmdeksport" / "source" / "main.c").read_text(encoding="utf-8")
    for text in FORBIDDEN:
        if text in source:
            raise RuntimeError(f"Forbudt funktion i TMDeksport: {text}")
    for text in REQUIRED:
        if text not in source:
            raise RuntimeError(f"Manglende TMDeksport-kobling: {text}")
    if source.count("open(path, O_WRONLY | O_CREAT | O_EXCL") != 1:
        raise RuntimeError("TMDeksport skal have præcist ét O_EXCL-filåbningskald")
    if "#define TITLE_COUNT 6u" not in source:
        raise RuntimeError("TMDeksport skal have præcist seks titler")
    entries = re.findall(
        r'\{ "(ios-[0-9a-f]+)", "IOS(\d+)", 0x([0-9a-fA-F]+)ull',
        source,
    )
    if len(entries) != 5:
        raise RuntimeError("TMDeksport skal have præcist fem IOS-title-ID'er")
    for filename, number_text, title_hex in entries:
        number = int(number_text, 10)
        expected_id = 0x0000000100000000 | number
        if int(title_hex, 16) != expected_id:
            raise RuntimeError(f"Forkert title-ID for IOS {number}: {title_hex}")
        if filename != f"ios-{number:08x}":
            raise RuntimeError(f"Forkert filnavn for IOS {number}: {filename}")


def validate_artifact(root=ROOT):
    validate_source(root)
    artifact = root / "tmdeksport" / "artefakter"
    dol = (artifact / "tmdeksport.dol").read_bytes()
    if len(dol) < 0x1000:
        raise RuntimeError("TMDeksport-DOL er for kort")
    entry = struct.unpack_from(">I", dol, 0xE0)[0]
    if entry != 0x80003F00:
        raise RuntimeError(f"Uventet DOL-indgangspunkt: 0x{entry:08x}")
    source_meta = (root / "tmdeksport" / "meta.xml").read_bytes()
    artifact_meta = (artifact / "meta.xml").read_bytes()
    if source_meta != artifact_meta:
        raise RuntimeError("TMDeksport-metadata er ikke byteidentisk")
    if b"<version>1.1</version>" not in artifact_meta:
        raise RuntimeError("TMDeksport-metadata mangler version 1.1")
    print("TMDeksport: kilde, DOL og metadata OK")
    print(f"DOL-størrelse: {len(dol)} byte")
    print(f"Indgangspunkt: 0x{entry:08x}")


if __name__ == "__main__":
    validate_artifact()
