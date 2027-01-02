#!/usr/bin/env python3

FORWARDER_MBR_DEVICES = ("usb1", "usb2", "usb3", "usb4")
MBR_ENTRY_OFFSET = 446
MBR_ENTRY_SIZE = 16
MBR_SECTOR_SIZE = 512


class ForwarderUsbFejl(ValueError):
    pass


def mbr_entry_candidates(sector):
    if len(sector) < MBR_SECTOR_SIZE:
        raise ForwarderUsbFejl("MBR-sektoren skal have mindst 512 byte")
    candidates = []
    for slot, device in enumerate(FORWARDER_MBR_DEVICES):
        offset = MBR_ENTRY_OFFSET + slot * MBR_ENTRY_SIZE
        entry = sector[offset:offset + MBR_ENTRY_SIZE]
        partition_type = entry[4]
        if partition_type == 0:
            continue
        candidates.append({
            "slot": slot + 1,
            "device": device,
            "type": partition_type,
            "lba": int.from_bytes(entry[8:12], "little"),
        })
    return candidates


def select_first_usable_storage(devices, try_mount):
    attempts = []
    for index, device in enumerate(devices):
        mounted = bool(try_mount(device))
        attempts.append({"index": index, "device": device, "mounted": mounted})
        if mounted:
            return {
                "selected": device,
                "selected_index": index,
                "attempts": attempts,
            }
    return {"selected": None, "selected_index": None, "attempts": attempts}
