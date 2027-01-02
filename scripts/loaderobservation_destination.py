#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ORIGINAL_SHA256 = "9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783"
ORIGINAL_SIZE = 4887840
DIAGNOSTIC_SHA256 = "763c5d9dc7dd26f93eb4a8ef2c147144c54be83337bc6aca317aa070b065478e"
DIAGNOSTIC_SIZE = 4887840
ARTEFAKT_COMMIT = "5179fb0661f111dd8f1906a49779fad2cfd5222c"
ARTEFAKT_URL = (
    "https://raw.githubusercontent.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/"
    + ARTEFAKT_COMMIT
    + "/loaderobservation/artefakter/boot-observation.dol"
)
LOADER_DIRECTORY = Path("apps/usbloader_gx")
BOOT_FILE = LOADER_DIRECTORY / "boot.dol"
BACKUP_PREFIX = "loaderobservation-backup-"
STATE_FILENAME = "gendannelse.json"


class DestinationError(Exception):
    pass


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        while True:
            block = source.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def existing_directory(path, description):
    directory = Path(path).expanduser().resolve()
    if not directory.is_dir():
        raise DestinationError(f"{description} findes ikke: {directory}")
    return directory


def loader_directory(media):
    media = existing_directory(media, "Mediet")
    unresolved = media / LOADER_DIRECTORY
    if unresolved.is_symlink():
        raise DestinationError("Loadermappen må ikke være et symbolsk link")
    directory = unresolved.resolve()
    try:
        directory.relative_to(media)
    except ValueError as error:
        raise DestinationError("Loadermappen peger uden for mediet") from error
    if not directory.is_dir():
        raise DestinationError(f"Loadermappen findes ikke: {directory}")
    return directory


def regular_file(path, description):
    unresolved = Path(path).expanduser()
    if unresolved.is_symlink():
        raise DestinationError(f"{description} må ikke være et symbolsk link: {unresolved}")
    path = unresolved.resolve()
    if not path.is_file():
        raise DestinationError(f"{description} findes ikke: {path}")
    return path


def top_level_files(directory):
    files = {}
    for path in sorted(directory.iterdir(), key=lambda item: item.name):
        if path.is_symlink():
            raise DestinationError(f"Symbolske links accepteres ikke: {path}")
        if path.is_file():
            files[path.name] = path
    return files


def snapshot(directory):
    result = {}
    for name, path in top_level_files(directory).items():
        result[name] = {"size": path.stat().st_size, "sha256": sha256_file(path)}
    return result


def copy_atomic(source, destination, expected_hash):
    source = Path(source)
    destination = Path(destination)
    temporary_name = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix=".loaderobservation-", dir=destination.parent, delete=False
        ) as temporary:
            temporary_name = Path(temporary.name)
        shutil.copyfile(source, temporary_name)
        shutil.copymode(source, temporary_name)
        with temporary_name.open("rb+") as copied:
            os.fsync(copied.fileno())
        if sha256_file(temporary_name) != expected_hash:
            raise DestinationError(f"SHA256 ændrede sig under kopiering til {destination}")
        os.replace(temporary_name, destination)
        temporary_name = None
    finally:
        if temporary_name is not None:
            temporary_name.unlink(missing_ok=True)
    if sha256_file(destination) != expected_hash:
        raise DestinationError(f"Den afsluttende SHA256-kontrol fejlede for {destination}")


def write_json_atomic(path, value):
    path = Path(path)
    temporary_name = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            prefix=".loaderobservation-json-",
            dir=path.parent,
            delete=False,
        ) as temporary:
            temporary_name = Path(temporary.name)
            json.dump(value, temporary, ensure_ascii=False, indent=2, sort_keys=True)
            temporary.write("\n")
            temporary.flush()
            os.fsync(temporary.fileno())
        os.replace(temporary_name, path)
        temporary_name = None
    finally:
        if temporary_name is not None:
            temporary_name.unlink(missing_ok=True)


def backup_candidates(media):
    media = existing_directory(media, "Mediet")
    return sorted(
        (path for path in media.glob(BACKUP_PREFIX + "*") if path.is_dir()),
        key=lambda path: path.name,
    )


def validate_state(state):
    if not isinstance(state, dict) or state.get("version") != 1:
        raise DestinationError("Backupmetadata har ukendt version")
    if state.get("loader_directory") != LOADER_DIRECTORY.as_posix():
        raise DestinationError("Backupmetadata peger på en anden loadermappe")
    files = state.get("files")
    if not isinstance(files, dict) or not files:
        raise DestinationError("Backupmetadata mangler filfortegnelse")
    for name, metadata in files.items():
        if not isinstance(name, str) or not name or Path(name).name != name or name in {".", ".."}:
            raise DestinationError("Backupmetadata indeholder en utilladelig filsti")
        if not isinstance(metadata, dict):
            raise DestinationError("Backupmetadata for en fil er ugyldig")
        if not isinstance(metadata.get("size"), int) or metadata["size"] < 0:
            raise DestinationError("Backupmetadata har ugyldig filstørrelse")
        if not re.fullmatch(r"[0-9a-f]{64}", str(metadata.get("sha256", ""))):
            raise DestinationError("Backupmetadata har ugyldig SHA256")
    return files


def read_backup(backup):
    if backup.is_symlink():
        raise DestinationError(f"Backupmappen må ikke være et symbolsk link: {backup}")
    state_path = backup / STATE_FILENAME
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise DestinationError(f"Backupmetadata kunne ikke læses: {state_path}") from error
    files = validate_state(state)
    for name, metadata in files.items():
        path = backup / name
        if not path.is_file() or path.is_symlink():
            raise DestinationError(f"Backupfilen mangler: {path}")
        if path.stat().st_size != metadata["size"] or sha256_file(path) != metadata["sha256"]:
            raise DestinationError(f"Backupfilen består ikke hashkontrollen: {path}")
    return state


def only_backup(media):
    candidates = backup_candidates(media)
    if len(candidates) != 1:
        raise DestinationError(
            f"Præcis én backupmappe kræves; der blev fundet {len(candidates)}"
        )
    backup = candidates[0]
    return backup, read_backup(backup)


def kontrol(media):
    media = existing_directory(media, "Mediet")
    directory = loader_directory(media)
    boot = directory / "boot.dol"
    if not boot.is_file():
        raise DestinationError(f"Loaderfilen findes ikke: {boot}")
    actual = sha256_file(boot)
    if actual == ORIGINAL_SHA256:
        status = "ORIGINAL"
    elif actual == DIAGNOSTIC_SHA256:
        status = "DIAGNOSTIK"
    else:
        status = "UKENDT"
    backups = backup_candidates(media)
    print("Loaderobservation: SKRIVEBESKYTTET KONTROL")
    print(f"Medie: {media}")
    print(f"Loaderfil: {boot}")
    print(f"SHA256: {actual}")
    print(f"Status: {status}")
    print(f"Backupmapper: {len(backups)}")
    for backup in backups:
        print(f"Backup: {backup}")
    print("Ingen filer er oprettet, ændret eller slettet.")
    return status


def installer(media, diagnostic_path, approved=False):
    if not approved:
        raise DestinationError("Installation kræver separat godkendelse med --godkend")
    media = existing_directory(media, "Mediet")
    directory = loader_directory(media)
    diagnostic = regular_file(diagnostic_path, "Diagnostikfilen")
    if diagnostic.stat().st_size != DIAGNOSTIC_SIZE or sha256_file(diagnostic) != DIAGNOSTIC_SHA256:
        raise DestinationError("Diagnostikfilens størrelse eller SHA256 er afvigende")
    boot = directory / "boot.dol"
    boot = regular_file(boot, "Den originale loaderfil")
    if boot.stat().st_size != ORIGINAL_SIZE or sha256_file(boot) != ORIGINAL_SHA256:
        raise DestinationError("Den eksisterende loader er ikke den fastlåste original; intet er ændret")
    if backup_candidates(media):
        raise DestinationError("En backupmappe findes allerede; ny installation er afvist")
    before = snapshot(directory)
    backup = Path(tempfile.mkdtemp(prefix=BACKUP_PREFIX, dir=media))
    try:
        for name, metadata in before.items():
            copy_atomic(directory / name, backup / name, metadata["sha256"])
        state = {
            "version": 1,
            "loader_directory": LOADER_DIRECTORY.as_posix(),
            "files": before,
        }
        write_json_atomic(backup / STATE_FILENAME, state)
        read_backup(backup)
        copy_atomic(diagnostic, boot, DIAGNOSTIC_SHA256)
    except Exception as error:
        raise DestinationError(f"Installationen blev afbrudt; backup bevaret i {backup}: {error}") from error
    print("Loaderobservation: MIDLERTIDIG ERSTATNING KLAR")
    print(f"Original-SHA256: {ORIGINAL_SHA256} (backup bekræftet)")
    print(f"Diagnostik-SHA256: {DIAGNOSTIC_SHA256} (installeret og bekræftet)")
    print(f"Backup: {backup}")
    print(f"Sikkerhedskopierede filer: {len(before)}")
    print("Fysisk start er ikke udført. Gendannelse kræves efter observationen.")
    return backup


def gendan(media):
    media = existing_directory(media, "Mediet")
    backup, state = only_backup(media)
    directory = loader_directory(media)
    expected_files = state["files"]
    current = snapshot(directory)
    boot_name = BOOT_FILE.name
    current_boot = current.get(boot_name)
    if current_boot is not None and current_boot["sha256"] not in {ORIGINAL_SHA256, DIAGNOSTIC_SHA256}:
        raise DestinationError("Loaderfilen har en ukendt SHA256; gendannelse er afvist uden ændringer")
    changed = sorted(name for name in expected_files if current.get(name) != expected_files[name])
    new_files = sorted(name for name in current if name not in expected_files)
    restored = []
    for name in changed:
        metadata = expected_files[name]
        copy_atomic(backup / name, directory / name, metadata["sha256"])
        restored.append(name)
    moved = []
    if new_files:
        new_directory = backup / "nye-filer"
        if new_directory.is_symlink():
            raise DestinationError(f"Mappen for nye filer må ikke være et symbolsk link: {new_directory}")
        new_directory.mkdir(exist_ok=True)
        for name in new_files:
            destination = new_directory / name
            if destination.exists():
                raise DestinationError(f"En ny fil kan ikke bevares entydigt: {destination}")
            os.replace(directory / name, destination)
            moved.append(name)
    after = snapshot(directory)
    if after != expected_files:
        raise DestinationError("Den afsluttende sammenligning viser stadig afvigelser i loadermappen")
    report = {
        "changed_before_restore": changed,
        "restored": restored,
        "new_files_moved": moved,
        "after": after,
    }
    write_json_atomic(backup / "efter-gendannelse.json", report)
    print("Loaderobservation: GENDANNELSE KLAR")
    print(f"Gendannede filer: {len(restored)}")
    for name in restored:
        print(f"Gendannet: {name}")
    print(f"Nye filer flyttet til backup: {len(moved)}")
    for name in moved:
        print(f"Bevaret som ny: {name}")
    print(f"SHA256 for gendannet boot.dol: {sha256_file(directory / 'boot.dol')} (bekræftet)")
    print(f"Backup bevaret: {backup}")
    return backup


def fetch_diagnostic(destination):
    if not re.fullmatch(r"[0-9a-f]{40}", ARTEFAKT_COMMIT):
        raise DestinationError("Diagnostikkens artefaktcommit er ikke fastlåst")
    curl = shutil.which("curl")
    if curl is None:
        raise DestinationError("curl kræves til download, men blev ikke fundet")
    result = subprocess.run(
        [
            curl,
            "-fsSL",
            "--connect-timeout",
            "20",
            "--max-time",
            "120",
            ARTEFAKT_URL,
            "-o",
            str(destination),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise DestinationError(result.stderr.strip() or "Download af diagnostikken fejlede")
    if destination.stat().st_size != DIAGNOSTIC_SIZE or sha256_file(destination) != DIAGNOSTIC_SHA256:
        raise DestinationError("Den hentede diagnostik består ikke hashkontrollen")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kontroller, installer midlertidigt eller gendan den fastlåste loaderobservation."
    )
    subparsers = parser.add_subparsers(dest="kommando", required=True)
    for name in ["kontrol", "installer", "gendan"]:
        command = subparsers.add_parser(name)
        command.add_argument("--medie", required=True, help="Monteringspunkt for mediet med apps/usbloader_gx")
        if name == "installer":
            command.add_argument("--diagnostik", help="Lokal diagnostisk DOL; standard henter fastlåst artefakt")
            command.add_argument("--godkend", action="store_true", help="Bekræft den separat godkendte midlertidige erstatning")
    args = parser.parse_args(argv)
    try:
        if args.kommando == "kontrol":
            kontrol(args.medie)
        elif args.kommando == "gendan":
            gendan(args.medie)
        elif args.diagnostik:
            installer(args.medie, args.diagnostik, args.godkend)
        else:
            with tempfile.TemporaryDirectory(prefix="loaderobservation-download-") as temporary:
                diagnostic = Path(temporary) / "boot-observation.dol"
                fetch_diagnostic(diagnostic)
                installer(args.medie, diagnostic, args.godkend)
        return 0
    except (DestinationError, OSError) as error:
        print(f"Fejl: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
