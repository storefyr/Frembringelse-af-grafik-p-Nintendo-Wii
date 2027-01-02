#!/usr/bin/env python3
import argparse
import hashlib
import os
import struct
import tempfile
from pathlib import Path

ORIGINAL_SHA256 = "9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783"
ORIGINAL_SIZE = 4887840
DIAGNOSTIC_SHA256 = "763c5d9dc7dd26f93eb4a8ef2c147144c54be83337bc6aca317aa070b065478e"
DIAGNOSTIC_SIZE = 4887840
TEXT_ADDRESS = 0x80B00000
DIAG2 = 0x80B99ECC
DIAG1 = 0x80B99ED8
COMMON = 0x80B99EE4
CLEANUP = 0x80B99F14
SETTEXTF = 0x80B9932C
IOS_VERSION = 0x80D607B0
IOS_REVISION = 0x80D60804
SLEEP = 0x80D7FC90
SYS_BACK_TO_LOADER = 0x80B914D8


class PatchError(Exception):
    pass


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def branch(address, target, link=False):
    delta = target - address
    if delta % 4 or not -(1 << 25) <= delta < (1 << 25):
        raise PatchError(f"Ugyldigt grenmål ved {address:#x}")
    return 0x48000000 | (delta & 0x03FFFFFC) | (1 if link else 0)


def branch_target(address, instruction):
    if instruction >> 26 != 18:
        raise PatchError(f"Instruktionen ved {address:#x} er ingen gren")
    delta = instruction & 0x03FFFFFC
    if delta & (1 << 25):
        delta -= 1 << 26
    return address + delta


def mr(destination, source):
    return 0x7C000000 | (source << 21) | (destination << 16) | (source << 11) | 0x378


def lis(destination, value):
    return 0x3C000000 | (destination << 21) | (value & 0xFFFF)


def addi(destination, source, value):
    return 0x38000000 | (destination << 21) | (source << 16) | (value & 0xFFFF)


def dol_sections(data):
    if len(data) < 0x100:
        raise PatchError("DOL-headeren er for kort")
    text_offsets = struct.unpack_from(">7I", data, 0x00)
    data_offsets = struct.unpack_from(">11I", data, 0x1C)
    text_addresses = struct.unpack_from(">7I", data, 0x48)
    data_addresses = struct.unpack_from(">11I", data, 0x64)
    text_sizes = struct.unpack_from(">7I", data, 0x90)
    data_sizes = struct.unpack_from(">11I", data, 0xAC)
    return text_offsets, data_offsets, text_addresses, data_addresses, text_sizes, data_sizes


def instruction_offset(data, address):
    text_offsets, _, text_addresses, _, text_sizes, _ = dol_sections(data)
    offset = text_offsets[0] + address - text_addresses[0]
    relative = address - text_addresses[0]
    if relative < 0 or relative + 4 > text_sizes[0] or offset < 0 or offset + 4 > len(data):
        raise PatchError(f"Instruktionsadressen {address:#x} ligger uden for text0")
    return offset


def string_offset(data, address, size):
    _, data_offsets, _, data_addresses, _, data_sizes = dol_sections(data)
    offset = data_offsets[0] + address - data_addresses[0]
    relative = address - data_addresses[0]
    if relative < 0 or relative + size > data_sizes[0] or offset < 0 or offset + size > len(data):
        raise PatchError(f"Strengadressen {address:#x} ligger uden for data0")
    return offset


def instruction_manifest():
    return [
        (0x80B98C2C, "2c030000", branch(0x80B98C2C, CLEANUP)),
        (0x80B997A4, "481c700d", branch(0x80B997A4, DIAG1)),
        (0x80B997A8, "4802eac5", 0x60000000),
        (0x80B99E60, "4bfff205", branch(0x80B99E60, DIAG2)),
        (DIAG2 + 0x00, "9421ffe0", lis(28, 0x80DC)),
        (DIAG2 + 0x04, "7c0802a6", addi(28, 28, 0x10B0)),
        (DIAG2 + 0x08, "93810010", branch(DIAG2 + 0x08, COMMON)),
        (DIAG1 + 0x00, "7c7c1b78", lis(28, 0x80DC)),
        (DIAG1 + 0x04, "38600000", addi(28, 28, 0x10CC)),
        (DIAG1 + 0x08, "93A10014", branch(DIAG1 + 0x08, COMMON)),
        (COMMON + 0x00, "93e1001c", branch(COMMON + 0x00, IOS_VERSION, True)),
        (COMMON + 0x04, "90010024", mr(29, 3)),
        (COMMON + 0x08, "48036395", branch(COMMON + 0x08, IOS_REVISION, True)),
        (COMMON + 0x0C, "3d2080fb", mr(6, 3)),
        (COMMON + 0x10, "3929e990", mr(5, 29)),
        (COMMON + 0x14, "83a9001c", mr(4, 28)),
        (COMMON + 0x18, "83e90020", mr(3, 30)),
        (COMMON + 0x1C, "7ffdf850", 0x4CC63182),
        (COMMON + 0x20, "2c1f0000", branch(COMMON + 0x20, SETTEXTF, True)),
        (COMMON + 0x24, "7fff1670", 0x3860003C),
        (COMMON + 0x28, "408100a0", branch(COMMON + 0x28, SLEEP, True)),
        (COMMON + 0x2C, "93c10018", branch(COMMON + 0x2C, CLEANUP)),
        (CLEANUP + 0x00, "3bbdfffc", branch(CLEANUP, SYS_BACK_TO_LOADER, True)),
        (CLEANUP + 0x04, "9361000c", branch(CLEANUP + 0x04, CLEANUP + 0x04)),
        (0x80B9A3B4, "4bfffb19", branch(0x80B9A3B4, CLEANUP)),
        (0x80B91418, "3d2080fb", branch(0x80B91418, CLEANUP)),
        (0x80B90E10, "4805acb9", 0x60000000),
        (0x80B91114, "4805e64d", 0x60000000),
        (0x80B9154C, "480fbd09", 0x60000000),
    ]


def string_manifest():
    return [
        (0x80DC10B0, b"Reloaded into cIOS %i R%i\n", b"DIAG2 IOS %i R%i\n"),
        (0x80DC10CC, b"Reinitializing devices\n", b"DIAG1 IOS %i R%i\n"),
    ]


def apply_manifest(source):
    data = bytearray(source)
    instructions = instruction_manifest()
    strings = string_manifest()
    addresses = [address for address, _, _ in instructions]
    if len(addresses) != len(set(addresses)):
        raise PatchError("Instruktionsmanifestet har doppelte adresser")
    for address, expected, _ in instructions:
        offset = instruction_offset(data, address)
        actual = bytes(data[offset:offset + 4])
        if actual != bytes.fromhex(expected):
            raise PatchError(
                f"Uventede originalbytes ved {address:#x}: {actual.hex()} mod {expected}"
            )
    for address, expected, replacement in strings:
        old_field = expected + b"\0"
        new_field = replacement + b"\0"
        if len(new_field) > len(old_field):
            raise PatchError(f"Erstatningsstrengen ved {address:#x} er for lang")
        offset = string_offset(data, address, len(old_field))
        actual = bytes(data[offset:offset + len(old_field)])
        if actual != old_field:
            raise PatchError(f"Uventet originalstreng ved {address:#x}")
    allowed = set()
    for address, _, replacement in instructions:
        offset = instruction_offset(data, address)
        data[offset:offset + 4] = replacement.to_bytes(4, "big")
        allowed.update(range(offset, offset + 4))
    for address, expected, replacement in strings:
        old_field = expected + b"\0"
        new_field = replacement + b"\0"
        offset = string_offset(data, address, len(old_field))
        data[offset:offset + len(old_field)] = new_field + b"\0" * (len(old_field) - len(new_field))
        allowed.update(range(offset, offset + len(old_field)))
    changes = {index for index, (before, after) in enumerate(zip(source, data)) if before != after}
    if not changes <= allowed:
        raise PatchError("Der er ændret byte uden for det godkendte manifest")
    if len(data) != len(source):
        raise PatchError("DOL-størrelsen må ikke ændres")
    return bytes(data), allowed


def read_instruction(data, address):
    offset = instruction_offset(data, address)
    return struct.unpack_from(">I", data, offset)[0]


def read_string(data, address, size):
    offset = string_offset(data, address, size)
    return bytes(data[offset:offset + size])


def generate(source_path, output_path):
    source_path = Path(source_path).expanduser().resolve()
    output_path = Path(output_path).expanduser().resolve()
    if not source_path.is_file():
        raise PatchError(f"Originalfilen findes ikke: {source_path}")
    if source_path == output_path:
        raise PatchError("Originalen må ikke overskrives")
    source = source_path.read_bytes()
    if len(source) != ORIGINAL_SIZE or sha256_bytes(source) != ORIGINAL_SHA256:
        raise PatchError("Originalens størrelse eller SHA256 svarer ikke til den fastlåste loader")
    diagnostic, _ = apply_manifest(source)
    if len(diagnostic) != DIAGNOSTIC_SIZE or sha256_bytes(diagnostic) != DIAGNOSTIC_SHA256:
        raise PatchError("Den genererede diagnostik svarer ikke til den fastlåste SHA256")
    if not output_path.parent.is_dir():
        raise PatchError(f"Uddatamappen findes ikke: {output_path.parent}")
    if output_path.exists() and sha256_bytes(output_path.read_bytes()) != DIAGNOSTIC_SHA256:
        raise PatchError("En afvigende uddatafil overskrives ikke")
    temporary_name = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix=".loaderobservation-", dir=output_path.parent, delete=False
        ) as temporary:
            temporary_name = Path(temporary.name)
            temporary.write(diagnostic)
            temporary.flush()
            os.fsync(temporary.fileno())
        if sha256_bytes(temporary_name.read_bytes()) != DIAGNOSTIC_SHA256:
            raise PatchError("SHA256 ændrede sig under skrivningen")
        os.replace(temporary_name, output_path)
        temporary_name = None
    finally:
        if temporary_name is not None:
            temporary_name.unlink(missing_ok=True)
    if sha256_bytes(output_path.read_bytes()) != DIAGNOSTIC_SHA256:
        raise PatchError("Den afsluttende SHA256-kontrol fejlede")
    return output_path


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generer den fastlåste loaderobservation uden installation eller fysisk eksekvering."
    )
    parser.add_argument("--kilde", required=True, help="Den fastlåste originale boot.dol")
    parser.add_argument("--uddata", required=True, help="Ny diagnostisk DOL-fil")
    args = parser.parse_args(argv)
    try:
        output = generate(args.kilde, args.uddata)
    except (PatchError, OSError) as error:
        parser.exit(1, f"Fejl: {error}\n")
    print("Loaderobservation: GENERERET")
    print(f"Original-SHA256: {ORIGINAL_SHA256} (bekræftet)")
    print(f"Diagnostik-SHA256: {DIAGNOSTIC_SHA256} (bekræftet)")
    print(f"Fil: {output}")
    print("Ingen installation eller fysisk eksekvering er udført.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
