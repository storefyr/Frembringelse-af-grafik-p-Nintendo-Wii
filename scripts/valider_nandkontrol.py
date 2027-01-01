#!/usr/bin/env python3
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = (
    "ISFS_", "ES_SetUID", "ES_Identify", "ES_AddTicket", "ES_DeleteTicket",
    "ES_ReimportTitleInit", "ES_AddTitleStart", "ES_AddContentStart",
    "ES_ImportBoot", "ES_LaunchTitle", "IOS_ReloadIOS", "IOS_LoadIOS",
    "IOS_LaunchNewIOS",
)
REQUIRED = (
    "__ES_Init()",
    "IOS_GetVersion()",
    "IOS_GetRevision()",
    "ES_GetStoredTMDSize(title_id, &size)",
    "ES_GetStoredTMD(title_id, (signed_blob *)tmd_data, size)",
    "0x00010001554e454full",
    "0x0000000100000000ull",
    "STAGE_SIZE",
    "STAGE_READ",
    "STAGE_PARSE",
    "WPAD_BUTTON_HOME",
    "NANDKONTROL - SAMLET OVERSIGT",
    "AKTIV IOS",
    "UNEO TITLE",
    "SIG%08X H%u",
    "print_channel_contents",
    "#define IOS_COUNT 11u",
    "hud_row(9, \"IOS V=VERSION N=INDHOLD B=BOOT S=FOERSTE STOERRELSE\")",
    "hud_format(10u + index",
    "HOME: AFSLUT",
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
    if "WPAD_BUTTON_A" in source or "PAGE_COUNT" in source:
        raise RuntimeError("NANDkontrol skal have én samlet side uden A-navigation")
    if "ES_GetTitleID" in source:
        raise RuntimeError("Aktiv IOS skal aflæses med IOS_GetVersion og IOS_GetRevision")
    tmd_source = (root / "nandkontrol" / "source" / "tmd.c").read_text(encoding="utf-8")
    if "signature_block_size = 4u + 60u + 64u;" not in tmd_source:
        raise RuntimeError("ECDSA-signaturblokken skal være 128 byte")
    tmd_header = (root / "nandkontrol" / "source" / "tmd.h").read_text(encoding="utf-8")
    if "#define NANDKONTROL_TMD_MAX_CONTENTS 512u" not in tmd_header:
        raise RuntimeError("TMD-parserens indholdsgrænse skal være 512")
    if "#define NANDKONTROL_TMD_STORED_CONTENTS 16u" not in tmd_header:
        raise RuntimeError("Kun 16 TMD-indholdsposter skal gemmes til visning")
    tests = (root / "tests" / "test_nandkontrol_tmd.c").read_text(encoding="utf-8")
    if "size_t base = 0x80u;" not in tests or "CHECK(test_signature_offsets() == 0);" not in tests:
        raise RuntimeError("TMD-tests skal fastlåse de uafhængige signaturoffsets")
    if "CHECK(test_seventeen_contents() == 0);" not in tests or "CHECK(test_512_contents() == 0);" not in tests:
        raise RuntimeError("TMD-tests skal dække 17 og 512 indholdsposter")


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
    if b"<version>1.4</version>" not in artifact_meta:
        raise RuntimeError("NANDkontrol-metadata mangler version 1.4")
    print("NANDkontrol: kilde, DOL og metadata OK")
    print(f"DOL-størrelse: {len(dol)} byte")
    print(f"Indgangspunkt: 0x{entry:08x}")


if __name__ == "__main__":
    validate_artifact()
