#!/usr/bin/env python3
import loaderobservation as observation

SETTINGS_LOAD_CALL = 0x80B99620
SETTINGS_LOAD = 0x80BEEF0C
FIND_CONFIG_CALL = 0x80BEEF24
FIND_CONFIG = 0x80BEB828
FIND_CONFIG_END = 0x80BEBAC8
SET_DEFAULT_CALL = 0x80BEEF2C
SET_DEFAULT = 0x80BEC254
SAVE_FIND_CONFIG_CALL = 0x80BEBADC
CHECK_FILE = 0x80C6BC08
FOPEN = 0x80D81DBC
CREATE_SUBFOLDER = 0x80C6BF3C
WRITE_MODE_ADDRESS = 0x80DC0D18
WRITE_MODE = b"wb"

CALL_SPECS = (
    ("Settings.Load()", SETTINGS_LOAD_CALL, SETTINGS_LOAD),
    ("Settings.Load() -> FindConfig()", FIND_CONFIG_CALL, FIND_CONFIG),
    ("Settings.Load() -> SetDefault()", SET_DEFAULT_CALL, SET_DEFAULT),
    ("Settings.Save() -> FindConfig()", SAVE_FIND_CONFIG_CALL, FIND_CONFIG),
    ("CheckFile apps", 0x80BEB8F0, CHECK_FILE),
    ("CheckFile config", 0x80BEB980, CHECK_FILE),
    ("fopen wb apps", 0x80BEBA10, FOPEN),
    ("CreateSubfolder config", 0x80BEBA50, CREATE_SUBFOLDER),
    ("fopen wb config", 0x80BEBA74, FOPEN),
)


class WriteMapError(Exception):
    pass


def assert_call(data, address, target, label):
    instruction = observation.read_instruction(data, address)
    if instruction >> 26 != 18 or not instruction & 1:
        raise WriteMapError(f"{label} ved {address:#x} er ikke et direkte kald")
    actual = observation.branch_target(address, instruction)
    if actual != target:
        raise WriteMapError(f"{label} ved {address:#x} peger på {actual:#x}, ikke {target:#x}")


def assert_write_map(data):
    for label, address, target in CALL_SPECS:
        assert_call(data, address, target, label)
    if observation.read_string(data, WRITE_MODE_ADDRESS, len(WRITE_MODE)) != WRITE_MODE:
        raise WriteMapError(f"Skrivetilstanden ved {WRITE_MODE_ADDRESS:#x} er ikke wb")
    return tuple((label, address, target) for label, address, target in CALL_SPECS)


def verify_unchanged(original, diagnostic):
    assert_write_map(original)
    assert_write_map(diagnostic)
    for address in range(FIND_CONFIG, FIND_CONFIG_END, 4):
        if observation.read_instruction(original, address) != observation.read_instruction(diagnostic, address):
            raise WriteMapError(f"FindConfig() er ændret ved {address:#x}")
    if observation.read_string(original, WRITE_MODE_ADDRESS, len(WRITE_MODE)) != observation.read_string(
        diagnostic, WRITE_MODE_ADDRESS, len(WRITE_MODE)
    ):
        raise WriteMapError("Skrivetilstanden er ændret i diagnostikken")
    return CALL_SPECS
