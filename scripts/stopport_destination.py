#!/usr/bin/env python3
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ARTEFAKT_COMMIT = "6f9cb087ae22c46a9545f24ddb5bc407c5279911"
FILNAVN = "stopport [GRFP02].wbfs"
FORVENTET_SHA256 = "3f79f2b29b36fe0bd477b00f4b2a8ecb7ce43141c22bf8e5cffc57486df2629e"
ARTEFAKT_URL = (
    "https://raw.githubusercontent.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/"
    + ARTEFAKT_COMMIT
    + "/artefakter/stopport%20%5BGRFP02%5D.wbfs"
)
COVER_COMMIT = "93cfdf589ace4777c9564ac2eaf2fcf560985478"
COVER_FILNAVN = "GRFP02.png"
FORVENTET_COVER_SHA256 = "d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b"
COVER_URL = (
    "https://raw.githubusercontent.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/"
    + COVER_COMMIT
    + "/artefakter/GRFP02.png"
)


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


def forbered(usb_sti, local_source, cover_mappe=None, local_cover=None, opdater=False):
    usb = Path(usb_sti).expanduser().resolve()
    if not usb.is_dir():
        raise DestinationError(f"USB-stien er ikke en eksisterende mappe: {usb}")
    with tempfile.TemporaryDirectory(prefix="stopport-destination-") as temporary:
        candidate = Path(temporary) / FILNAVN
        hent_kandidat(candidate, local_source, ARTEFAKT_URL)
        actual = sha256_file(candidate)
        if actual != FORVENTET_SHA256:
            raise DestinationError(
                f"SHA256 for kilden er {actual}, men {FORVENTET_SHA256} blev forventet"
            )
        cover_candidate = None
        cover_destination = None
        if cover_mappe is not None:
            cover_directory = Path(cover_mappe).expanduser().resolve()
            if not cover_directory.is_dir():
                raise DestinationError(f"Covermappen findes ikke: {cover_directory}")
            cover_candidate = Path(temporary) / COVER_FILNAVN
            hent_kandidat(cover_candidate, local_cover, COVER_URL)
            cover_actual = sha256_file(cover_candidate)
            if cover_actual != FORVENTET_COVER_SHA256:
                raise DestinationError(
                    f"SHA256 for coveret er {cover_actual}, men {FORVENTET_COVER_SHA256} blev forventet"
                )
            cover_destination = cover_directory / COVER_FILNAVN
            if cover_destination.exists():
                if not cover_destination.is_file():
                    raise DestinationError(f"Coverdestinationen er ikke en fil: {cover_destination}")
                existing_cover = sha256_file(cover_destination)
                if existing_cover != FORVENTET_COVER_SHA256:
                    raise DestinationError(
                        f"Coverdestinationen har en afvigende SHA256 ({existing_cover}); overskrivning afvist"
                    )
        wbfs_directory = usb / "wbfs"
        destination = wbfs_directory / FILNAVN
        existing = None
        if destination.exists():
            if not destination.is_file():
                raise DestinationError(f"Destinationen er ikke en fil: {destination}")
            existing = sha256_file(destination)
            if existing == FORVENTET_SHA256:
                print(f"Allerede kontrolleret: {destination}")
            elif not opdater:
                raise DestinationError(
                    f"Destinationen har en afvigende SHA256 ({existing}); overskrivning afvist"
                )
        if existing != FORVENTET_SHA256:
            wbfs_directory.mkdir(parents=True, exist_ok=True)
            temporary_name = None
            backup_destination = None
            try:
                with tempfile.NamedTemporaryFile(
                    prefix=".stopport-", dir=wbfs_directory, delete=False
                ) as temporary_file:
                    temporary_name = Path(temporary_file.name)
                shutil.copyfile(candidate, temporary_name)
                copied = sha256_file(temporary_name)
                if copied != FORVENTET_SHA256:
                    raise DestinationError("SHA256 ændrede sig under USB-kopieringen")
                if existing is not None:
                    backup_directory = Path(tempfile.mkdtemp(prefix="kontrol-backup-", dir=usb))
                    backup_destination = backup_directory / FILNAVN
                    os.replace(destination, backup_destination)
                    print(f"Forrige WBFS bevaret: {backup_destination}")
                try:
                    os.replace(temporary_name, destination)
                except OSError:
                    if (backup_destination is not None and backup_destination.exists()
                            and not destination.exists()):
                        os.replace(backup_destination, destination)
                        print(f"Forrige WBFS gendannet: {destination}")
                    raise
                temporary_name = None
            finally:
                if temporary_name is not None:
                    temporary_name.unlink(missing_ok=True)
        if sha256_file(destination) != FORVENTET_SHA256:
            raise DestinationError("Den kopierede fil bestod ikke den afsluttende SHA256-kontrol")
        if cover_candidate is not None:
            if cover_destination.exists():
                print(f"Allerede kontrolleret: {cover_destination}")
            else:
                temporary_name = None
                try:
                    with tempfile.NamedTemporaryFile(
                        prefix=".grfp02-", dir=cover_destination.parent, delete=False
                    ) as temporary_file:
                        temporary_name = Path(temporary_file.name)
                    shutil.copyfile(cover_candidate, temporary_name)
                    if sha256_file(temporary_name) != FORVENTET_COVER_SHA256:
                        raise DestinationError("SHA256 ændrede sig under coverkopieringen")
                    os.replace(temporary_name, cover_destination)
                    temporary_name = None
                finally:
                    if temporary_name is not None:
                        temporary_name.unlink(missing_ok=True)
            if sha256_file(cover_destination) != FORVENTET_COVER_SHA256:
                raise DestinationError("Coveret bestod ikke den afsluttende SHA256-kontrol")
    print("Stopportdestination: KLAR")
    print(f"Commit: {ARTEFAKT_COMMIT}")
    print(f"SHA256: {FORVENTET_SHA256} (bekræftet)")
    print(f"USB-fil: {destination}")
    if cover_destination is not None:
        print(f"Cover: {cover_destination}")
        print(f"Covercommit: {COVER_COMMIT}")
        print(f"Cover-SHA256: {FORVENTET_COVER_SHA256} (bekræftet)")
        print("Genstart USB Loader GX, hvis coveret ikke vises med det samme.")
    print("Afmonter USB-lageret sikkert, og tilslut det til Wii.")
    print("Tilslut tre controllere, sænk lydstyrken og start filen gennem USB Loader GX.")
    return destination


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Forbered fastlåst stopport-WBFS og valgfrit cover uden at bygge programmel."
    )
    subparsers = parser.add_subparsers(dest="kommando", required=True)
    prepare = subparsers.add_parser("forbered", help="Hent, kontrollér og kopier WBFS og valgfrit cover")
    prepare.add_argument("--usb-sti", required=True, help="Eksisterende monteringspunkt for USB-lageret")
    prepare.add_argument(
        "--kilde",
        help="Lokal WBFS-fil til offlinebrug og tests; standard henter den fastlåste commit",
    )
    prepare.add_argument(
        "--cover-mappe",
        help="Eksisterende 2D-covermappe fra USB Loader GX",
    )
    prepare.add_argument(
        "--cover-kilde",
        help="Lokal GRFP02.png til offlinebrug; kræver --cover-mappe",
    )
    prepare.add_argument(
        "--opdater",
        action="store_true",
        help="Bevar en afvigende eksisterende WBFS i en unik backupmappe før opdatering",
    )
    args = parser.parse_args(argv)
    if args.cover_kilde is not None and args.cover_mappe is None:
        parser.error("--cover-kilde kræver --cover-mappe")
    try:
        if args.kommando == "forbered":
            forbered(args.usb_sti, args.kilde, args.cover_mappe, args.cover_kilde, args.opdater)
        return 0
    except (DestinationError, OSError) as error:
        print(f"Fejl: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
