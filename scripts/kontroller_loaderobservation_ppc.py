#!/usr/bin/env python3
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import loaderobservation as observation
import loader_write_map as write_map

ROOT = Path(__file__).resolve().parent.parent
ORIGINAL_COMMIT = "d35b016c5705aef7ffa105ae0a0b1022b7c8306d"
ORIGINAL_URL = (
    "https://raw.githubusercontent.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/"
    + ORIGINAL_COMMIT
    + "/analyse/usbloadergx/boot.dol"
)
DEFAULT_OBJDUMP = ROOT / ".bygning" / "vaerktoejer" / "devkitPPC" / "bin" / "powerpc-eabi-objdump"


class ControlError(Exception):
    pass


def fetch_original(destination):
    curl = shutil.which("curl")
    if curl is None:
        raise ControlError("curl kræves til den fastlåste hentning, men blev ikke fundet")
    result = subprocess.run(
        [
            curl,
            "-fsSL",
            "--connect-timeout",
            "20",
            "--max-time",
            "120",
            ORIGINAL_URL,
            "-o",
            str(destination),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise ControlError(result.stderr.strip() or "Hentning af originalen fejlede")
    data = destination.read_bytes()
    if len(data) != observation.ORIGINAL_SIZE:
        raise ControlError("Den hentede original har afvigende størrelse")
    if observation.sha256_bytes(data) != observation.ORIGINAL_SHA256:
        raise ControlError("Den hentede original har afvigende SHA256")


def direct_branches(data):
    text_offsets, _, text_addresses, _, text_sizes, _ = observation.dol_sections(data)
    offset = text_offsets[0]
    base = text_addresses[0]
    size = text_sizes[0]
    result = []
    for relative in range(0, size - 3, 4):
        instruction = struct.unpack_from(">I", data, offset + relative)[0]
        opcode = instruction >> 26
        address = base + relative
        if opcode == 18:
            delta = instruction & 0x03FFFFFC
            if delta & (1 << 25):
                delta -= 1 << 26
            result.append((address, address + delta, bool(instruction & 1)))
        elif opcode == 16:
            delta = instruction & 0xFFFC
            if delta & 0x8000:
                delta -= 0x10000
            result.append((address, address + delta, False))
    return result


def external_entries(data, start, end):
    return [
        (address, target, link)
        for address, target, link in direct_branches(data)
        if start <= target <= end and not start <= address <= end
    ]


def usb_calls(data):
    return [
        address
        for address, target, link in direct_branches(data)
        if link and target == 0x80B99064
    ]


def assert_disassembly(text, address, target, mnemonic):
    operand = rf"\s+0x{target:08x}" if target is not None else ""
    pattern = (
        rf"(?m)^{address:08x}:\s+(?:[0-9a-f]{{2}}\s+)+"
        rf"{re.escape(mnemonic)}{operand}\s*$"
    )
    if not re.search(pattern, text):
        raise ControlError(f"Objdump bekræftede ikke {mnemonic} ved {address:#x} mod {target}")


def disassemble(objdump, text_path):
    result = subprocess.run(
        [
            str(objdump),
            "-D",
            "-EB",
            "-b",
            "binary",
            "-m",
            "powerpc:common",
            f"--adjust-vma={observation.TEXT_ADDRESS:#x}",
            str(text_path),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise ControlError(result.stderr.strip() or "powerpc-eabi-objdump fejlede")
    return result.stdout


def main():
    objdump = Path(os.environ.get("LOADER_OBJDUMP", str(DEFAULT_OBJDUMP))).resolve()
    if not objdump.is_file():
        raise ControlError(f"PowerPC-objdump blev ikke fundet: {objdump}")
    with tempfile.TemporaryDirectory(prefix="loaderobservation-ppc-") as temporary:
        base = Path(temporary)
        original_path = base / "boot.dol"
        output_path = base / "boot-observation.dol"
        fetch_original(original_path)
        observation.generate(original_path, output_path)
        original = original_path.read_bytes()
        diagnostic = output_path.read_bytes()
        repository_artifact = ROOT / "loaderobservation" / "artefakter" / "boot-observation.dol"
        if diagnostic != repository_artifact.read_bytes():
            raise ControlError("Den gengenererede DOL afviger fra det versionsstyrede artefakt")
        write_map.verify_unchanged(original, diagnostic)
        if usb_calls(original) != [0x80B99BDC, 0x80B99E60]:
            raise ControlError("Originalens to USBSpinUp-kald blev ikke genkendt")
        if usb_calls(diagnostic) != [0x80B99BDC]:
            raise ControlError("Det andet USBSpinUp-kald er ikke fjernet entydigt")
        start = observation.DIAG2
        end = observation.CLEANUP + 0x04
        if external_entries(original, start, end) != [(0x80B9A3B4, observation.DIAG2, True)]:
            raise ControlError("Originalen har uventede eksterne grene til stopkodeområdet")
        expected_entries = [
            (0x80B91418, observation.CLEANUP, False),
            (0x80B98C2C, observation.CLEANUP, False),
            (0x80B997A4, observation.DIAG1, False),
            (0x80B99E60, observation.DIAG2, False),
            (0x80B9A3B4, observation.CLEANUP, False),
        ]
        if external_entries(diagnostic, start, end) != expected_entries:
            raise ControlError("Resultatet har uventede eksterne grene til stopkodeområdet")
        text_offsets, _, _, _, text_sizes, _ = observation.dol_sections(diagnostic)
        text_path = base / "boot-observation.text.bin"
        text_path.write_bytes(diagnostic[text_offsets[0]:text_offsets[0] + text_sizes[0]])
        text = disassemble(objdump, text_path)
        checks = [
            (0x80B99BDC, 0x80B99064, "bl"),
            (0x80B99E60, observation.DIAG2, "b"),
            (0x80B997A4, observation.DIAG1, "b"),
            (observation.COMMON, observation.IOS_VERSION, "bl"),
            (observation.COMMON + 8, observation.IOS_REVISION, "bl"),
            (observation.COMMON + 0x20, observation.SETTEXTF, "bl"),
            (observation.COMMON + 0x28, observation.SLEEP, "bl"),
            (observation.COMMON + 0x2C, observation.CLEANUP, "b"),
            (observation.CLEANUP, observation.SYS_BACK_TO_LOADER, "bl"),
            (observation.CLEANUP + 0x04, observation.CLEANUP + 0x04, "b"),
            (0x80B98C2C, observation.CLEANUP, "b"),
            (0x80B9A3B4, observation.CLEANUP, "b"),
            (0x80B91418, observation.CLEANUP, "b"),
            (0x80B90E10, None, "nop"),
            (0x80B91114, None, "nop"),
            (0x80B9154C, None, "nop"),
        ]
        for address, target, mnemonic in checks:
            assert_disassembly(text, address, target, mnemonic)
    print("Loaderobservation devkitPPC: KLAR")
    print(f"Original-SHA256: {observation.ORIGINAL_SHA256} (bekræftet)")
    print(f"Reproduktion-SHA256: {observation.DIAGNOSTIC_SHA256} (byteidentisk)")
    print("DIAG1, DIAG2, dynamisk IOS-visning og stopbarrierer: STATISK KONTROLLERET")
    print("60 sekunders visning, planlagt retur og tre statiske skriveblokker: STATISK KONTROLLERET")
    print("Skrivekald: 0x80beba10, 0x80beba74; CreateSubfolder: 0x80beba50 (uændrede)")
    print("Save-skrivekald: 0x80bea3ec, 0x80bea428 (uændrede)")
    print("Direkte kald: FindConfig()=3, Settings.Load()=2, Settings.Save()=9 original/8 diagnostik")
    print("Sys_BackToLoader()=7 original/8 diagnostik; Playlog_Delete()=8 original/7 diagnostik")
    print("GameStatistics.Save()=9/9; NewTitles.Save()=3/3; NewTitles()-konstruktør=7/7")
    print("MountGamePartition-kaldere: 3 original/2 diagnostik; QuickGameBoot-kalder: 1/0")
    print("Gemmesteder: PartitionChoice=1, MenuLanguageSelect=2, FlyingButtonsMenu=1, GlobalSettings=3, GameBrowseMenu=1")
    print("Menu-, spilstart-, NewTitles- og halékaldskanter: STATISK BEKRÆFTET")
    print("Yderligere Playlog-, NewTitles- og GameStatistics-skriveveje: IKKE BLOKERET")
    print("Fuld indirekte nåbarhed og bibliotheksinterne skrivninger: IKKE BEVIST")
    print("Settings.Load()->FindConfig() og funktionsområde: STATISK BEKRÆFTET; fysisk gren: IKKE KONTROLLERET")
    print("Erstatningsdiagnostikken: UEGNET TIL FYSISK EKSEKVERING")
    print("Fysisk eksekvering og filskrivebeskyttelse: IKKE KONTROLLERET")
    print("Licensgennemsyn og fysisk procedure: IKKE GODKENDT")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ControlError, observation.PatchError, OSError) as error:
        print(f"Fejl: {error}", file=sys.stderr)
        raise SystemExit(1)
