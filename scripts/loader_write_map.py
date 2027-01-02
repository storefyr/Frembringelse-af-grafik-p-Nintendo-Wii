#!/usr/bin/env python3
import loaderobservation as observation

SETTINGS_LOAD_CALL = 0x80B99620
SETTINGS_LOAD_RELOAD_CALL = 0x80C62BB0
SETTINGS_LOAD = 0x80BEEF0C
FIND_CONFIG_CALL = 0x80BEEF24
FIND_CONFIG = 0x80BEB828
FIND_CONFIG_END = 0x80BEBAC8
SET_DEFAULT_CALL = 0x80BEEF2C
SET_DEFAULT = 0x80BEC254
RESET = 0x80BECA9C
RESET_SET_DEFAULT_CALL = 0x80BECAB0
RESET_FIND_CONFIG_CALL = 0x80BECAB8
SETTINGS_SAVE = 0x80BEBAC8
SAVE_FIND_CONFIG_CALL = 0x80BEBADC
SAVE_IMPLEMENTATION = 0x80BEA3AC
SAVE_CREATE_SUBFOLDER_CALL = 0x80BEA3EC
SAVE_FOPEN_CALL = 0x80BEA428
APP_CLEANUP_SAVE_CALL = 0x80B90E10
CHECK_FILE = 0x80C6BC08
FOPEN = 0x80D81DBC
CREATE_SUBFOLDER = 0x80C6BF3C
WRITE_MODE_ADDRESS = 0x80DC0D18
WRITE_MODE = b"wb"
SAVE_WRITE_MODE_ADDRESS = 0x80F379D4
SAVE_WRITE_MODE = b"w"

FIND_CONFIG_CALLS = (
    SAVE_FIND_CONFIG_CALL,
    RESET_FIND_CONFIG_CALL,
    FIND_CONFIG_CALL,
)
SETTINGS_LOAD_CALLS = (
    SETTINGS_LOAD_CALL,
    SETTINGS_LOAD_RELOAD_CALL,
)
SETTINGS_SAVE_CALLS = (
    APP_CLEANUP_SAVE_CALL,
    0x80BD0750,
    0x80BF9738,
    0x80BF9948,
    0x80C025E4,
    0x80C076B8,
    0x80C07E28,
    0x80C07F68,
    0x80C62B70,
)
DIAGNOSTIC_SETTINGS_SAVE_CALLS = tuple(
    address for address in SETTINGS_SAVE_CALLS if address != APP_CLEANUP_SAVE_CALL
)
XREF_SPECS = (
    (FIND_CONFIG, FIND_CONFIG_CALLS, FIND_CONFIG_CALLS),
    (SETTINGS_LOAD, SETTINGS_LOAD_CALLS, SETTINGS_LOAD_CALLS),
    (SETTINGS_SAVE, SETTINGS_SAVE_CALLS, DIAGNOSTIC_SETTINGS_SAVE_CALLS),
)
MODE_SPECS = (
    (WRITE_MODE_ADDRESS, WRITE_MODE),
    (SAVE_WRITE_MODE_ADDRESS, SAVE_WRITE_MODE),
)
CALL_SPECS = (
    ("Settings.Load() ved start", SETTINGS_LOAD_CALL, SETTINGS_LOAD),
    ("andet direkte kald til Settings.Load()", SETTINGS_LOAD_RELOAD_CALL, SETTINGS_LOAD),
    ("Settings.Load() -> FindConfig()", FIND_CONFIG_CALL, FIND_CONFIG),
    ("Settings.Load() -> SetDefault()", SET_DEFAULT_CALL, SET_DEFAULT),
    ("Reset() -> SetDefault()", RESET_SET_DEFAULT_CALL, SET_DEFAULT),
    ("Reset() -> FindConfig()", RESET_FIND_CONFIG_CALL, FIND_CONFIG),
    ("Settings.Save() -> FindConfig()", SAVE_FIND_CONFIG_CALL, FIND_CONFIG),
    ("CheckFile apps", 0x80BEB8F0, CHECK_FILE),
    ("CheckFile config", 0x80BEB980, CHECK_FILE),
    ("fopen wb apps", 0x80BEBA10, FOPEN),
    ("CreateSubfolder config", 0x80BEBA50, CREATE_SUBFOLDER),
    ("fopen wb config", 0x80BEBA74, FOPEN),
    ("Save-implementering -> CreateSubfolder()", SAVE_CREATE_SUBFOLDER_CALL, CREATE_SUBFOLDER),
    ("Save-implementering -> fopen w", SAVE_FOPEN_CALL, FOPEN),
)


class WriteMapError(Exception):
    pass


def assert_call(data, address, target, label):
    instruction = observation.read_instruction(data, address)
    if instruction >> 26 != 18 or instruction & 3 != 1:
        raise WriteMapError(f"{label} ved {address:#x} er ikke et direkte relativt kald")
    actual = observation.branch_target(address, instruction)
    if actual != target:
        raise WriteMapError(f"{label} ved {address:#x} peger på {actual:#x}, ikke {target:#x}")


def direct_calls(data, target):
    text_offsets, _, text_addresses, _, text_sizes, _ = observation.dol_sections(data)
    calls = []
    for offset, address, size in zip(text_offsets, text_addresses, text_sizes):
        if not size:
            continue
        if offset + size > len(data):
            raise WriteMapError("DOL-tekstsektionen ligger uden for filen")
        for relative in range(0, size - 3, 4):
            instruction = int.from_bytes(data[offset + relative:offset + relative + 4], "big")
            if instruction >> 26 != 18 or instruction & 3 != 1:
                continue
            site = address + relative
            if observation.branch_target(site, instruction) == target:
                calls.append(site)
    return tuple(sorted(calls))


def assert_call_sites(data, diagnostic=False):
    for target, original_expected, diagnostic_expected in XREF_SPECS:
        expected = diagnostic_expected if diagnostic else original_expected
        actual = direct_calls(data, target)
        if actual != expected:
            actual_text = ", ".join(f"{address:#x}" for address in actual)
            expected_text = ", ".join(f"{address:#x}" for address in expected)
            raise WriteMapError(
                f"Direkte kald til {target:#x} er {actual_text}; forventet {expected_text}"
            )


def assert_write_map(data, diagnostic=False):
    for label, address, target in CALL_SPECS:
        assert_call(data, address, target, label)
    for address, expected in MODE_SPECS:
        if observation.read_string(data, address, len(expected)) != expected:
            raise WriteMapError(f"Skrivetilstanden ved {address:#x} er uventet")
    assert_call_sites(data, diagnostic)
    return CALL_SPECS


def verify_unchanged(original, diagnostic):
    assert_write_map(original)
    assert_write_map(diagnostic, diagnostic=True)
    for label, address, _ in CALL_SPECS:
        if observation.read_instruction(original, address) != observation.read_instruction(diagnostic, address):
            raise WriteMapError(f"{label} er ændret ved {address:#x}")
    for address in range(FIND_CONFIG, FIND_CONFIG_END, 4):
        if observation.read_instruction(original, address) != observation.read_instruction(diagnostic, address):
            raise WriteMapError(f"FindConfig() er ændret ved {address:#x}")
    for address, expected in MODE_SPECS:
        if observation.read_string(original, address, len(expected)) != observation.read_string(
            diagnostic, address, len(expected)
        ):
            raise WriteMapError(f"Skrivetilstanden er ændret ved {address:#x}")
    return CALL_SPECS
