#!/usr/bin/env python3
import re

import forwarder_start_model as forwarder

LOADER_DEVICES = ("sd", "usb1", "usb2", "usb3", "usb4", "usb5", "usb6", "usb7", "usb8")
LOADER_CONFIG_FORMATS = (
    "%s:/apps/usbloader_gx/GXGlobal.cfg",
    "%s:/config/GXGlobal.cfg",
)
LOADER_COMMIT = "e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb"
CSETTINGS_SHA256 = "f4fb59d330ed1eccbf4165fd754fe237cd72582b563306edde12d8d0988dac3f"
FILEOPS_SHA256 = "a85f667c0a844aa02768b3b2ffbc59518dcd1e30f98fa6542956d22e98a7593c"
VALID_CONFIG_REV = 1031


def loader_config_paths(device):
    if device not in LOADER_DEVICES:
        raise ValueError(f"Ukendt loaderenhed: {device}")
    return tuple(format_string % device for format_string in LOADER_CONFIG_FORMATS)


def find_loader_config(exists, open_write, create_subfolder, devices=LOADER_DEVICES):
    if not devices:
        raise ValueError("Mindst én loaderenhed skal angives")
    events = []
    last_path = None
    for device in devices:
        for path in loader_config_paths(device):
            last_path = path
            found = bool(exists(path))
            events.append({"phase": "stat", "path": path, "found": found})
            if found:
                return {"path": path, "source": "existing", "events": events, "last_path": path}
    for device in devices:
        paths = loader_config_paths(device)
        for path in paths:
            last_path = path
            if path == paths[1]:
                directory = path.rsplit("/", 1)[0] + "/"
                create_subfolder(directory)
                events.append({"phase": "mkdir", "path": directory})
            opened = bool(open_write(path))
            events.append({"phase": "write", "path": path, "opened": opened})
            if opened:
                return {"path": path, "source": "write", "events": events, "last_path": path}
    return {"path": None, "source": None, "events": events, "last_path": last_path}


def valid_config(text):
    if text is None:
        return False
    match = re.search(r"USB Loader GX R\s*([+-]?\d+)", text, re.IGNORECASE)
    return match is not None and int(match.group(1)) >= VALID_CONFIG_REV


def simulate_loader_load(exists, open_write, create_subfolder, read_text, devices=LOADER_DEVICES):
    found = find_loader_config(exists, open_write, create_subfolder, devices)
    read_path = found["path"] or found["last_path"]
    text = read_text(read_path) if read_path is not None else None
    valid = valid_config(text)
    events = found["events"]
    return {
        "find": found,
        "read_path": read_path,
        "read_opened": text is not None,
        "valid": valid,
        "loaded": text is not None and valid,
        "write_attempts": [event for event in events if event["phase"] == "write"],
        "directory_attempts": [event for event in events if event["phase"] == "mkdir"],
    }


def simulate_start_chain(
    read_config,
    open_boot,
    exists,
    open_write,
    create_subfolder,
    read_text,
    devices=LOADER_DEVICES,
):
    forwarder_result = forwarder.simulate_start(read_config, open_boot)
    loader_result = simulate_loader_load(exists, open_write, create_subfolder, read_text, devices)
    forwarder_paths = {item["path"] for item in forwarder_result["configs"]}
    return {
        "forwarder": forwarder_result,
        "loader": loader_result,
        "loader_path_in_forwarder_reads": loader_result["read_path"] in forwarder_paths,
    }
