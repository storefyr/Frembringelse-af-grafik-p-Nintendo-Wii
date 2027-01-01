#!/usr/bin/env python3
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


class DestinationError(Exception):
    pass


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while True:
            block = source.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def hent_kandidat(destination, local_source, url):
    if local_source is not None:
        source = Path(local_source).expanduser().resolve()
        if not source.is_file():
            raise DestinationError(f"Kildefilen findes ikke: {source}")
        shutil.copyfile(source, destination)
        return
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
            url,
            "-o",
            str(destination),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or f"curl afsluttede med kode {result.returncode}"
        raise DestinationError(f"Download fejlede: {detail}")

ARTEFAKT_COMMIT = "519e602ba8b6fbe585a65076ffc40fe60741be9f"
FORVENTET_DOL_SHA256 = "5884c3a22ba600a65709b8cb719de781a710d00991ba0d2b3ca1ec215716058f"
FORVENTET_META_SHA256 = "8630d6b09485e7864fd520c4c7cd2697fd2e7c99a6b75fc588cee01aea5315f5"
BASE_URL = (
    "https://raw.githubusercontent.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/"
    + ARTEFAKT_COMMIT
    + "/nandkontrol/artefakter/"
)
DOL_URL = BASE_URL + "nandkontrol.dol"
META_URL = BASE_URL + "meta.xml"


def verify_pair(directory):
    dol = directory / "boot.dol"
    meta = directory / "meta.xml"
    if not dol.is_file() or not meta.is_file():
        raise DestinationError(f"NANDkontrol-filerne mangler i {directory}")
    actual_dol = sha256_file(dol)
    actual_meta = sha256_file(meta)
    if actual_dol != FORVENTET_DOL_SHA256 or actual_meta != FORVENTET_META_SHA256:
        raise DestinationError(
            f"Afvigende NANDkontrol-hashes: DOL {actual_dol}, metadata {actual_meta}"
        )
    return actual_dol, actual_meta


def forbered(sd_sti, dol_kilde=None, meta_kilde=None, opdater=False):
    sd = Path(sd_sti).expanduser().resolve()
    if not sd.is_dir():
        raise DestinationError(f"SD-stien er ikke en eksisterende mappe: {sd}")
    apps = sd / "apps"
    destination = apps / "nandkontrol"
    if apps.is_symlink() or destination.is_symlink():
        raise DestinationError("Apps- eller destinationsmappen må ikke være et symlink")
    if destination.exists() and not destination.is_dir():
        raise DestinationError(f"Destinationen er ikke en mappe: {destination}")
    with tempfile.TemporaryDirectory(prefix="nandkontrol-destination-") as temporary:
        temporary_path = Path(temporary)
        dol_candidate = temporary_path / "nandkontrol.dol"
        meta_candidate = temporary_path / "meta.xml"
        hent_kandidat(dol_candidate, dol_kilde, DOL_URL)
        hent_kandidat(meta_candidate, meta_kilde, META_URL)
        actual_dol = sha256_file(dol_candidate)
        actual_meta = sha256_file(meta_candidate)
        if actual_dol != FORVENTET_DOL_SHA256:
            raise DestinationError(
                f"DOL-kildens SHA256 er {actual_dol}, men {FORVENTET_DOL_SHA256} blev forventet"
            )
        if actual_meta != FORVENTET_META_SHA256:
            raise DestinationError(
                f"Metadata-kildens SHA256 er {actual_meta}, men {FORVENTET_META_SHA256} blev forventet"
            )
        if destination.exists():
            try:
                verify_pair(destination)
            except DestinationError:
                if not opdater:
                    raise DestinationError(
                        "Destinationen afviger; overskrivning kræver udtrykkeligt --opdater"
                    )
            else:
                print(f"Allerede kontrolleret: {destination}")
                print(f"DOL-SHA256: {actual_dol}")
                print(f"Metadata-SHA256: {actual_meta}")
                return destination
        apps.mkdir(parents=True, exist_ok=True)
        staging = Path(tempfile.mkdtemp(prefix=".nandkontrol-", dir=apps))
        backup_target = None
        try:
            shutil.copyfile(dol_candidate, staging / "boot.dol")
            shutil.copyfile(meta_candidate, staging / "meta.xml")
            verify_pair(staging)
            if destination.exists():
                backup = Path(tempfile.mkdtemp(prefix="kontrol-backup-", dir=sd))
                backup_target = backup / "nandkontrol"
                os.replace(destination, backup_target)
                print(f"Forrige mappe bevaret: {backup_target}")
            try:
                os.replace(staging, destination)
            except OSError:
                if backup_target is not None and backup_target.exists() and not destination.exists():
                    os.replace(backup_target, destination)
                    print(f"Forrige mappe gendannet: {destination}")
                raise
            try:
                verify_pair(destination)
            except DestinationError:
                if backup_target is not None and backup_target.exists():
                    shutil.rmtree(destination)
                    os.replace(backup_target, destination)
                    print(f"Forrige mappe gendannet efter hashfejl: {destination}")
                elif destination.exists():
                    shutil.rmtree(destination)
                raise
        finally:
            if staging.exists():
                shutil.rmtree(staging)
    print("NANDkontrol-destination: KLAR")
    print(f"Artefaktcommit: {ARTEFAKT_COMMIT}")
    print(f"DOL-SHA256: {actual_dol}")
    print(f"Metadata-SHA256: {actual_meta}")
    print(f"Destinationsmappe: {destination}")
    print("Scriptet starter ikke Wii og ændrer ingen andre filer.")
    return destination


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Installér den fastlåste NANDkontrol-DOL og metadata med backup."
    )
    subparsers = parser.add_subparsers(dest="kommando", required=True)
    prepare = subparsers.add_parser("forbered", help="Kontrollér og installér NANDkontrol")
    prepare.add_argument("--sd-sti", required=True)
    prepare.add_argument("--dol-kilde")
    prepare.add_argument("--meta-kilde")
    prepare.add_argument("--opdater", action="store_true")
    args = parser.parse_args(argv)
    try:
        forbered(args.sd_sti, args.dol_kilde, args.meta_kilde, args.opdater)
        return 0
    except (DestinationError, OSError) as error:
        print(f"Fejl: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
