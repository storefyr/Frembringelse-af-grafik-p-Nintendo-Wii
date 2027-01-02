#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

DEVICES = ("sd", "usb1", "usb2", "usb3", "usb4")
USB_DEVICES = DEVICES[1:]
CONFIG_FORMATS = (
    "%s:/config/GXGlobal.cfg",
    "%s:/apps/usbloader_gx/GXGlobal.cfg",
    "%s:/apps/usbloadergx/GXGlobal.cfg",
)
APP_FORMATS = (
    "%s:/apps/usbloader_gx/boot.dol",
    "%s:/apps/usbloader_gx/boot.dol",
    "%s:/apps/usbloadergx/boot.dol",
)
REFERENCE_COMMIT = "2e5fbcee6bfbe44fd6a6d542da59ab72635aa556"
REFERENCE_SHA256 = "534c9b35ee93f08f482c2e7011417fba44f06c5b57a02b035dbf2d936b52bed6"
MAX_CONFIG_BYTES = 1024 * 1024


class ForwarderFejl(Exception):
    pass


def update_path_buffer(config_path, text):
    for line in text.splitlines():
        if line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.strip(" ") == "update_path":
            return value.strip(" ")
    return config_path


def find_config(device, read_config):
    for format_string in CONFIG_FORMATS:
        path = format_string % device
        text = read_config(path)
        if text is not None:
            return {
                "device": device,
                "path": path,
                "buffer": update_path_buffer(path, text),
            }
    return None


def simulate_start(read_config, open_boot):
    attempts = []
    configs = []

    def try_boot(device, path):
        opened = bool(open_boot(path))
        attempts.append({"device": device, "path": path, "opened": opened})
        return path if opened else None

    def try_app_paths(device):
        for format_string in APP_FORMATS:
            handle = try_boot(device, format_string % device)
            if handle is not None:
                return handle
        return None

    def read_device_config(device):
        found = find_config(device, read_config)
        if found is not None:
            configs.append(found)
        return found

    handle = None
    found = read_device_config("sd")
    if found is not None:
        handle = try_boot("sd", found["buffer"] + "boot.dol")
    if handle is None:
        handle = try_app_paths("sd")
    if handle is None:
        for device in USB_DEVICES:
            found = read_device_config(device)
            if found is not None:
                handle = try_boot(device, found["buffer"] + "boot.dol")
            if handle is None:
                handle = try_app_paths(device)
    return {"selected": handle, "attempts": attempts, "configs": configs}


class MedieAdgang:
    def __init__(self, roots):
        self.roots = roots
        self.unavailable = set()

    def local_path(self, wii_path):
        device, separator, relative = wii_path.partition(":/")
        if not separator or device not in DEVICES:
            raise ForwarderFejl(f"Ugyldig Wii-sti: {wii_path}")
        if device not in self.roots:
            self.unavailable.add(device)
            return None
        parts = relative.split("/")
        if not relative or any(part in ("", ".", "..") for part in parts):
            raise ForwarderFejl(f"Usikker sti i forwarderdata: {wii_path}")
        current = self.roots[device]
        for part in parts:
            current = current / part
            if current.is_symlink():
                return None
        return current

    def read_config(self, wii_path):
        path = self.local_path(wii_path)
        if path is None or not path.is_file():
            return None
        try:
            with path.open("rb") as source:
                data = source.read(MAX_CONFIG_BYTES + 1)
        except OSError:
            return None
        if len(data) > MAX_CONFIG_BYTES:
            raise ForwarderFejl(f"Konfigurationen er over 1 MiB: {wii_path}")
        return data.decode("utf-8", errors="replace")

    def open_boot(self, wii_path):
        path = self.local_path(wii_path)
        if path is None or not path.is_file():
            return False
        try:
            with path.open("rb"):
                return True
        except OSError:
            return False


def parse_media(arguments):
    roots = {}
    for argument in arguments:
        device, separator, root_text = argument.partition("=")
        if not separator or device not in DEVICES or not root_text:
            raise ForwarderFejl(f"Forventet ENHED=MAPPE med enhed fra {', '.join(DEVICES)}: {argument}")
        if device in roots:
            raise ForwarderFejl(f"Enheden er angivet flere gange: {device}")
        root = Path(root_text).expanduser().absolute()
        if root.is_symlink() or not root.is_dir():
            raise ForwarderFejl(f"Mediet er ikke en eksisterende mappe uden symlink: {root}")
        roots[device] = root
    if not roots:
        raise ForwarderFejl("Angiv mindst én --medie ENHED=MAPPE")
    return roots


def print_result(result, access):
    print("Forwarderstartmodel: SKRIVEBESKYTTET")
    print(f"Referencecommit: {REFERENCE_COMMIT}")
    print(f"Reference-DOL SHA256: {REFERENCE_SHA256}")
    for found in result["configs"]:
        print(f"Konfiguration {found['device']}: {found['path']}")
        print(f"  update_path-buffer: {found['buffer']}")
    for attempt in result["attempts"]:
        status = "ÅBNET" if attempt["opened"] else "IKKE ÅBNET"
        print(f"Bootforsøg {attempt['device']}: {attempt['path']} — {status}")
    selected = result["selected"]
    if selected is None:
        print("Valgt boot.dol i det aflæste scenarie: INGEN")
    else:
        print(f"Valgt boot.dol i det aflæste scenarie: {selected}")
        local = access.local_path(selected)
        if local is not None:
            print(f"Lokal kandidat: {local}")
    if access.unavailable:
        print("Ikke aflæste enheder: " + ", ".join(sorted(access.unavailable)))
        print("Resultatet er betinget, fordi mindst én enhed ikke var kortlagt")
    print("Modellen beviser ikke den installerede kanals identitet eller den aktive fysiske startkæde")
    print("Forwarderstartmodel: FÆRDIG; ingen filer er oprettet, ændret eller slettet")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Simuler referenceforwarderens boot.dol-søgning med skrivebeskyttet medieadgang."
    )
    parser.add_argument("--medie", action="append", default=[], metavar="ENHED=MAPPE")
    args = parser.parse_args(argv)
    try:
        roots = parse_media(args.medie)
        access = MedieAdgang(roots)
        result = simulate_start(access.read_config, access.open_boot)
        print_result(result, access)
    except (ForwarderFejl, OSError) as error:
        print(f"Fejl: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
