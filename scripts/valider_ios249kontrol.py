#!/usr/bin/env python3
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = (
    "WPAD_", "CONF_", "ISFS_", "ES_", "USBStorage_", "USB_GetDeviceList",
    "fatMount", "fatUnmount", "fopen(", "open(path", "O_WRONLY", "O_CREAT",
    "O_TRUNC", "mkdir(", "unlink(", "remove(", "rename(", "SYS_MainLoop",
    "IOS_Open(", "IOS_Ioctlv(", "IOS_Close(", "IOS_Ioctl(", "IOS_IoctlAsync(",
    "IOS_Write", "IPC_OPEN_WRITE", "IPC_OPEN_RW",
)
REQUIRED = (
    "#define USB_DIAG_DEVICES 8u",
    "#define USBV0_GETDEVLIST 12",
    "#define START_DELAY_SECONDS 10u",
    "#define RESULT_SECONDS 60u",
    "#define RESTORE_SECONDS 10u",
    "#define USB_IO_TIMEOUT_MS 5000u",
    "\"/dev/usb/oh0\"",
    "\"/dev/usb/oh1\"",
    "\"/dev/usb/ven\"",
    "\"/dev/usb/msc\"",
    "IOS_OpenAsync(path, mode, io_callback, NULL)",
    "IOS_IoctlvAsync(fd, USBV0_GETDEVLIST, 2, 2,",
    "IOS_CloseAsync(fd, io_callback, NULL)",
    "open_usb_async(path, IPC_OPEN_READ, label)",
    "IOS_ReloadIOS(version)",
    "IOS_GetVersion()",
    "IOS_GetRevision()",
    "ios249kontrol_reload_result",
    "ios249kontrol_restore_needed",
    "ios249kontrol_deadline_exceeded",
    "VIDEO_SetBlack(TRUE);",
    "reinitialize_video();",
    "if (reload_result == 0 && !run_usb_diagnostic())",
    "KRITISK IOS-KALD TIMEOUT",
    "KALDET KAN IKKE AFBRYDES SIKKERT",
    "KRITISK GENOPRETTELSESFEJL",
    "GENSTART WII MANUELT",
    "RETURNER IKKE UNDER FORKERT IOS",
    "RESULTAT VISES 60 S",
    "IKKE BEVIS FOR LOADER ELLER MONTERING",
    "restored_revision != original_revision",
    "INGEN LUN-MONTERING ELLER FILSKRIVNING",
)


def validate_source(root=ROOT):
    directory = root / "ios249kontrol" / "source"
    for name in ("main.c", "reload.c", "reload.h"):
        source = (directory / name).read_text(encoding="utf-8")
        if not source.isascii():
            raise RuntimeError(f"IOS249Kontrol-kilde skal være ASCII: {name}")
    source = (directory / "main.c").read_text(encoding="utf-8")
    for text in FORBIDDEN:
        if text in source:
            raise RuntimeError(f"Forbudt funktion i IOS249Kontrol: {text}")
    for text in REQUIRED:
        if text not in source:
            raise RuntimeError(f"Manglende IOS249Kontrol-kobling: {text}")
    if source.count("direct_usb_list(usb_") != 4:
        raise RuntimeError("OH0/OH1 skal aflæses med klasserne ALL og MSC")
    if source.count("probe_usb_path(usb_") != 2:
        raise RuntimeError("VEN og MSC skal have separate åbningsprober")
    if source.count("IOS_ReloadIOS(") != 1:
        raise RuntimeError("IOS-genindlæsning skal samles i én kontrolleret funktion")
    if "while (SYS_MainLoop())" in source:
        raise RuntimeError("Genoprettelsesfejl må ikke kunne returnere under forkert IOS")
    main_source = source[source.index("int main(void)"):]
    fatal = main_source.index("draw_fatal();")
    if "for (;;)" not in main_source[fatal:]:
        raise RuntimeError("Genoprettelsesfejl skal have en vedvarende løkke")
    io_fatal = main_source.index("draw_io_fatal();")
    io_block = main_source[io_fatal:main_source.index("draw_result();")]
    if "for (;;)" not in io_block:
        raise RuntimeError("IOS-kaldtimeout skal have en vedvarende løkke")
    if source.count("run_usb_diagnostic()") != 1:
        raise RuntimeError("USB-diagnosen skal have præcist ét kontrolleret kald")
    if source.count("reload_to(249)") != 1 or source.count("reload_to(original_version)") != 1:
        raise RuntimeError("IOS-skift og genoprettelse skal have hver ét eksplicit kald")


def validate_artifact(root=ROOT):
    validate_source(root)
    artifact = root / "ios249kontrol" / "artefakter"
    dol = (artifact / "ios249kontrol.dol").read_bytes()
    if len(dol) < 0x1000:
        raise RuntimeError("IOS249Kontrol-DOL er for kort")
    entry = struct.unpack_from(">I", dol, 0xE0)[0]
    if entry != 0x80003F00:
        raise RuntimeError(f"Uventet DOL-indgangspunkt: 0x{entry:08x}")
    for text in (b"WPAD_", b"CONF_", b"USBStorage_", b"fatMount", b"ISFS_"):
        if text in dol:
            raise RuntimeError(f"Forbudt symbol i IOS249Kontrol-DOL: {text!r}")
    for text in (b"IOS249KONTROL - RESULTAT", b"KRITISK GENOPRETTELSESFEJL"):
        if text not in dol:
            raise RuntimeError(f"Manglende HUD-tekst i DOL: {text!r}")
    source_meta = (root / "ios249kontrol" / "meta.xml").read_bytes()
    artifact_meta = (artifact / "meta.xml").read_bytes()
    if source_meta != artifact_meta:
        raise RuntimeError("IOS249Kontrol-metadata er ikke byteidentisk")
    if b"<version>1.0</version>" not in artifact_meta:
        raise RuntimeError("IOS249Kontrol-metadata mangler version 1.0")
    print("IOS249Kontrol: kilde, DOL og metadata OK")
    print(f"DOL-størrelse: {len(dol)} byte")
    print(f"Indgangspunkt: 0x{entry:08x}")


if __name__ == "__main__":
    validate_artifact()
