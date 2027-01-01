#!/usr/bin/env python3
import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

from stopport_destination import DestinationError, hent_kandidat, sha256_file

ARTEFAKT_COMMIT = "05d10092e5a2a2596870fc1feb0b063e38cef86c"
FILNAVN = "reaktorvagt [GRFP03].wbfs"
FORVENTET_SHA256 = "c0e5fe33fb62f8c7300e2aa7ccae694fc9514fb81596fb98ae45320dc7e287db"
FORVENTET_DOL_SHA256 = "7d23e1db19af4c978eabfbf4fb5d89f63d5a3f7ae151e18a5530e2903864fd5c"
FORVENTET_KERNE_SHA256 = "2b15aa54cc19f9d129be52d499edba91b03673d92309ec91c9f987809be2316d"
ARTEFAKT_URL = (
    "https://raw.githubusercontent.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/"
    + ARTEFAKT_COMMIT
    + "/reaktorvagt/artefakter/reaktorvagt%20%5BGRFP03%5D.wbfs"
)


def forbered(usb_sti, local_source, opdater=False):
    usb = Path(usb_sti).expanduser().resolve()
    if not usb.is_dir():
        raise DestinationError(f"USB-stien er ikke en eksisterende mappe: {usb}")
    with tempfile.TemporaryDirectory(prefix="reaktorvagt-destination-") as temporary:
        candidate = Path(temporary) / FILNAVN
        hent_kandidat(candidate, local_source, ARTEFAKT_URL)
        actual = sha256_file(candidate)
        if actual != FORVENTET_SHA256:
            raise DestinationError(
                f"SHA256 for kilden er {actual}, men {FORVENTET_SHA256} blev forventet"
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
                    prefix=".reaktorvagt-", dir=wbfs_directory, delete=False
                ) as temporary_file:
                    temporary_name = Path(temporary_file.name)
                shutil.copyfile(candidate, temporary_name)
                if sha256_file(temporary_name) != FORVENTET_SHA256:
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
    print("Reaktorvagtdestination: KLAR")
    print(f"Commit: {ARTEFAKT_COMMIT}")
    print(f"SHA256: {FORVENTET_SHA256} (bekræftet)")
    print(f"USB-fil: {destination}")
    print(f"DOL-SHA256: {FORVENTET_DOL_SHA256} (registreret)")
    print(f"Kernearkiv-SHA256: {FORVENTET_KERNE_SHA256} (registreret)")
    print("Destinationsfil: KLAR")
    print("Scriptet starter ikke Wii eller manuelle tests.")
    print("Følg den aktuelle REAKTORVAGT.md ved et separat valideringsvalg.")
    return destination


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Forbered fastlåst Reaktorvagt-WBFS uden at bygge eller starte programmel."
    )
    subparsers = parser.add_subparsers(dest="kommando", required=True)
    prepare = subparsers.add_parser("forbered", help="Hent, kontrollér og kopier WBFS")
    prepare.add_argument("--usb-sti", required=True, help="Eksisterende monteringspunkt for USB-lageret")
    prepare.add_argument(
        "--kilde",
        help="Lokal WBFS-fil til offlinebrug og tests; standard henter den fastlåste commit",
    )
    prepare.add_argument(
        "--opdater",
        action="store_true",
        help="Bevar en afvigende eksisterende WBFS i en unik backupmappe før opdatering",
    )
    args = parser.parse_args(argv)
    try:
        if args.kommando == "forbered":
            forbered(args.usb_sti, args.kilde, args.opdater)
        return 0
    except (DestinationError, OSError) as error:
        print(f"Fejl: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
