#!/usr/bin/env python3
import argparse
import hashlib
import os
import re
import struct
import sys
from pathlib import Path

LOADER_MAPPER = {"usbloadergx"}
LOADER_FILER = {"boot.dol", "gxglobal.cfg", "meta.xml", "arguments.txt"}
SPRING_OVER = {
    "systemvolumeinformation", "recyclebin", "wbfs", "git", "images", "cache",
    "theme", "themes", "language", "languages", "nands",
}
MAX_DOL_DATA = 16 * 1024 * 1024
MAX_TEKS_DATA = 1024 * 1024
FOELSOMME_DELE = ("password", "passcode", "unlock", "token", "secret", "private", "server", "address", "url", "key")
CONFIG_NOGLER = {
    "loaderios", "cios", "gameios", "gamesios", "autoios", "ios", "bootios", "entryios",
    "usbport", "mountusb", "mountusblaunch", "mountusbatlaunch", "mountusbatboot",
    "usblaunch", "sdmode", "multiplepartitions", "partition", "gamepartition",
    "installpartition", "quickboot", "blockiosreload", "returnto", "homemenu",
    "silenthomemenu", "bootdevice", "configpath", "devicemode",
}


class KontrolFejl(Exception):
    pass


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def normaliseret(value):
    return re.sub(r"[^a-z0-9]", "", value.lower())


def ren_tekst(value, limit=160):
    printable = "".join(character if character.isprintable() else " " for character in value)
    cleaned = " ".join(printable.split())
    return cleaned[:limit]


def er_almindelig_fil(root, path):
    current = root
    if current.is_symlink():
        return False
    for part in path.relative_to(root).parts:
        current = current / part
        if current.is_symlink():
            return False
    return path.is_file()


def spring_mappe_over(name):
    normalized = normaliseret(name)
    return normalized in SPRING_OVER or normalized.startswith("kontrolbackup")


def unike_filer(root, paths):
    unique = {}
    for path in paths:
        if er_almindelig_fil(root, path):
            unique[str(path.absolute())] = path
    return sorted(unique.values(), key=lambda path: str(path.relative_to(root)).casefold())


def find_struktur(root):
    directories = []
    detailed = []
    candidates = []
    for current, dirnames, filenames in os.walk(root, followlinks=False):
        current_path = Path(current)
        relative = current_path.relative_to(root)
        if len(relative.parts) >= 6:
            dirnames[:] = []
        else:
            dirnames[:] = [
                name for name in dirnames
                if not spring_mappe_over(name) and not (current_path / name).is_symlink()
            ]
        if current_path != root and normaliseret(current_path.name) in LOADER_MAPPER:
            directories.append(current_path)
        in_loader = any(
            current_path == directory or directory in current_path.parents
            for directory in directories
        )
        for name in filenames:
            path = current_path / name
            lowered = name.lower()
            normalized = normaliseret(name)
            if lowered == "gxglobal.cfg" or (in_loader and lowered in LOADER_FILER) or (current_path == root and lowered == "boot.dol"):
                detailed.append(path)
            elif lowered == "boot.dol" or (
                lowered.endswith((".dol", ".elf", ".wad"))
                and any(part in normalized for part in ("loader", "gx", "forwarder"))
            ):
                candidates.append(path)
    directories = sorted(set(directories), key=lambda path: str(path.relative_to(root)).casefold())
    return directories, unike_filer(root, detailed), unike_filer(root, candidates)


def read_limited(path, maximum):
    size = path.stat().st_size
    with path.open("rb") as source:
        return source.read(min(size, maximum)), size


def dol_markers(data):
    markers = []
    for match in re.finditer(rb"[\x20-\x7e]{4,}", data):
        text = match.group().decode("ascii")
        lowered = text.lower()
        if (("rev." in lowered or "usb loader" in lowered or "usbloader" in lowered or "e25c" in lowered)
                and not foelsom_nogle(normaliseret(text))):
            cleaned = ren_tekst(text, 200)
            if cleaned not in markers:
                markers.append(cleaned)
        if len(markers) >= 12:
            break
    return markers


def vis_dol(root, path):
    data, size = read_limited(path, MAX_DOL_DATA)
    relative = path.relative_to(root)
    print(f"  DOL: {relative}")
    print(f"    Størrelse: {size} byte")
    print(f"    SHA256: {sha256_file(path)}")
    if len(data) >= 0xE4:
        entry = struct.unpack_from(">I", data, 0xE0)[0]
        print(f"    Indgangspunkt: 0x{entry:08x}")
    else:
        print("    Indgangspunkt: IKKE AFLÆSBAR (for kort DOL-header)")
    markers = dol_markers(data)
    if markers:
        for marker in markers:
            print(f"    Versionsspor: {marker}")
    else:
        print("    Versionsspor: INGEN LÆSBAR VERSIONSTEKST")


def foelsom_nogle(normalized):
    return any(part in normalized for part in FOELSOMME_DELE)


def relevante_configlinjer(data):
    text = data.decode("utf-8", errors="replace")
    selected = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", ";")) or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        normalized = normaliseret(key)
        relevant = normalized in CONFIG_NOGLER
        relevant = relevant or ("ios" in normalized and not foelsom_nogle(normalized))
        relevant = relevant or ("usb" in normalized and "mount" in normalized and not foelsom_nogle(normalized))
        if relevant and not foelsom_nogle(normalized):
            selected.append((key, ren_tekst(value.strip())))
        if len(selected) >= 80:
            break
    return selected


def vis_config(root, path):
    data, size = read_limited(path, MAX_TEKS_DATA)
    print(f"  Konfiguration: {path.relative_to(root)}")
    print(f"    Størrelse: {size} byte")
    print(f"    SHA256: {sha256_file(path)}")
    selected = relevante_configlinjer(data)
    if selected:
        for key, value in selected:
            print(f"    {key} = {value}")
    else:
        print("    Relevante IOS-/USB-felter: INGEN FUNDET")
    if size > MAX_TEKS_DATA:
        print("    Bemærk: Kun de første 1 MiB blev aflæst")


def vis_meta(root, path):
    data, size = read_limited(path, MAX_TEKS_DATA)
    print(f"  Metadata: {path.relative_to(root)}")
    print(f"    SHA256: {sha256_file(path)}")
    text = data.decode("utf-8", errors="replace")
    found = False
    for tag in ("name", "version", "release"):
        match = re.search(rf"<{tag}>(.*?)</{tag}>", text, flags=re.IGNORECASE | re.DOTALL)
        if match:
            print(f"    {tag}: {ren_tekst(match.group(1))}")
            found = True
    if not found:
        print("    Versionsfelter: INGEN FUNDET")
    if size > MAX_TEKS_DATA:
        print("    Bemærk: Kun de første 1 MiB blev aflæst")


def vis_arguments(root, path):
    data, _ = read_limited(path, MAX_TEKS_DATA)
    print(f"  Startargumenter: {path.relative_to(root)}")
    print(f"    SHA256: {sha256_file(path)}")
    selected = []
    for line in data.decode("utf-8", errors="replace").splitlines():
        normalized = normaliseret(line)
        if any(word in normalized for word in ("ios", "usb", "sdmode", "mount", "config")) and not foelsom_nogle(normalized):
            selected.append(ren_tekst(line))
    if selected:
        for line in selected[:20]:
            print(f"    {line}")
    else:
        print("    Relevante argumenter: INGEN FUNDET")


def vis_navne(label, names, limit=24):
    print(f"{label}{', '.join(names[:limit]) if names else 'INGEN'}")
    if len(names) > limit:
        print(f"    Yderligere {len(names) - limit} navne ikke vist")


def vis_mappe(root, directory):
    entries = sorted(directory.iterdir(), key=lambda path: path.name.casefold())
    directories = [
        ren_tekst(path.name) + "/" for path in entries
        if path.is_dir() and not path.is_symlink()
    ]
    files = [ren_tekst(path.name) for path in entries if er_almindelig_fil(root, path)]
    print(f"  Loadermappe: {directory.relative_to(root)}")
    vis_navne("    Mapper: ", directories)
    vis_navne("    Filer: ", files)


def vis_rod(root):
    entries = sorted(root.iterdir(), key=lambda path: path.name.casefold())
    names = []
    for path in entries:
        if path.is_dir() and not path.is_symlink():
            names.append(ren_tekst(path.name) + "/")
        elif er_almindelig_fil(root, path):
            names.append(ren_tekst(path.name))
    vis_navne("  Rodindhold: ", names, limit=30)


def vis_kandidater(root, paths):
    if not paths:
        print("  Andre startkandidater: INGEN FUNDET")
        return
    for path in paths[:40]:
        size = path.stat().st_size
        print(f"  Startkandidat: {path.relative_to(root)}")
        print(f"    Størrelse: {size} byte")
        if size <= MAX_DOL_DATA:
            print(f"    SHA256: {sha256_file(path)}")
        else:
            print("    SHA256: IKKE BEREGNET (over 16 MiB)")
    if len(paths) > 40:
        print(f"    Yderligere {len(paths) - 40} kandidater ikke vist")


def inspicer_medie(root):
    root = root.absolute()
    if not root.is_dir():
        raise KontrolFejl(f"Mediet er ikke en eksisterende mappe: {root}")
    if root.is_symlink():
        raise KontrolFejl(f"Mediets sti må ikke være et symlink: {root}")
    print(f"Medie: {root}")
    directories, files, candidates = find_struktur(root)
    if directories:
        for directory in directories:
            vis_mappe(root, directory)
    else:
        print("  Loadermapper: INGEN FUNDET")
        vis_rod(root)
    if not files:
        print("  Loaderfiler: INGEN FUNDET på dette medie")
    for path in files:
        name = path.name.lower()
        if name == "boot.dol":
            vis_dol(root, path)
        elif name == "gxglobal.cfg":
            vis_config(root, path)
        elif name == "meta.xml":
            vis_meta(root, path)
        elif name == "arguments.txt":
            vis_arguments(root, path)
    vis_kandidater(root, [path for path in candidates if path not in files])


def medie_rodder(media_roots, roots):
    result = []
    for media in media_roots:
        path = Path(media).expanduser().absolute()
        if not path.is_dir():
            raise KontrolFejl(f"Medieroden er ikke en eksisterende mappe: {path}")
        children = sorted(
            (child for child in path.iterdir() if child.is_dir() and not child.is_symlink()),
            key=lambda child: child.name.casefold(),
        )
        result.extend(children or [path])
    result.extend(Path(root).expanduser().absolute() for root in roots)
    unique = {}
    for root in result:
        unique[str(root)] = root
    return list(unique.values())


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Aflæs USB Loader GX-filer skrivebeskyttet uden at ændre medierne."
    )
    parser.add_argument("--media-rod", action="append", default=[], help="Mappe hvis umiddelbare undermapper er monterede medier")
    parser.add_argument("--rod", action="append", default=[], help="Et bestemt monteret medie")
    args = parser.parse_args(argv)
    if not args.media_rod and not args.rod:
        parser.error("Angiv mindst én --media-rod eller --rod")
    try:
        roots = medie_rodder(args.media_rod, args.rod)
    except (KontrolFejl, OSError) as error:
        print(f"Fejl: {error}", file=sys.stderr)
        return 1
    print("Loaderstartkontrol: SKRIVEBESKYTTET")
    failures = 0
    for root in roots:
        try:
            inspicer_medie(root)
        except (KontrolFejl, OSError, ValueError, struct.error) as error:
            failures += 1
            print(f"  FEJL: {error}", file=sys.stderr)
    if failures:
        print(f"Loaderstartkontrol: AFSLUTTET MED {failures} FEJL; ingen filer er ændret")
        return 1
    print("Loaderstartkontrol: FÆRDIG; ingen filer er oprettet, ændret eller slettet")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
