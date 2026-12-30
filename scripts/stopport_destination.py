#!/usr/bin/env python3
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ARTEFAKT_COMMIT = "bf012cec78d2c34178eb4ba402a61a03c5b4e7b9"
FILNAVN = "stopport [GRFP02].wbfs"
FORVENTET_SHA256 = "72d42d059b6dcbb093ffcb138b431c848eda80eb42466625a544c28011944437"
ARTEFAKT_URL = (
    "https://raw.githubusercontent.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/"
    + ARTEFAKT_COMMIT
    + "/artefakter/stopport%20%5BGRFP02%5D.wbfs"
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


def hent_kandidat(destination, local_source):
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
            ARTEFAKT_URL,
            "-o",
            str(destination),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or f"curl afsluttede med kode {result.returncode}"
        raise DestinationError(f"Download fejlede: {detail}")


def forbered(usb_sti, local_source):
    usb = Path(usb_sti).expanduser().resolve()
    if not usb.is_dir():
        raise DestinationError(f"USB-stien er ikke en eksisterende mappe: {usb}")
    with tempfile.TemporaryDirectory(prefix="stopport-destination-") as temporary:
        candidate = Path(temporary) / FILNAVN
        hent_kandidat(candidate, local_source)
        actual = sha256_file(candidate)
        if actual != FORVENTET_SHA256:
            raise DestinationError(
                f"SHA256 for kilden er {actual}, men {FORVENTET_SHA256} blev forventet"
            )
        wbfs_directory = usb / "wbfs"
        destination = wbfs_directory / FILNAVN
        if destination.exists():
            if not destination.is_file():
                raise DestinationError(f"Destinationen er ikke en fil: {destination}")
            existing = sha256_file(destination)
            if existing != FORVENTET_SHA256:
                raise DestinationError(
                    f"Destinationen har en afvigende SHA256 ({existing}); overskrivning afvist"
                )
            print(f"Allerede kontrolleret: {destination}")
        else:
            wbfs_directory.mkdir(parents=True, exist_ok=True)
            temporary_name = None
            try:
                with tempfile.NamedTemporaryFile(
                    prefix=".stopport-", dir=wbfs_directory, delete=False
                ) as temporary_file:
                    temporary_name = Path(temporary_file.name)
                shutil.copyfile(candidate, temporary_name)
                copied = sha256_file(temporary_name)
                if copied != FORVENTET_SHA256:
                    raise DestinationError("SHA256 ændrede sig under USB-kopieringen")
                os.replace(temporary_name, destination)
                temporary_name = None
            finally:
                if temporary_name is not None:
                    temporary_name.unlink(missing_ok=True)
        if sha256_file(destination) != FORVENTET_SHA256:
            raise DestinationError("Den kopierede fil bestod ikke den afsluttende SHA256-kontrol")
    print("Stopportdestination: KLAR")
    print(f"Commit: {ARTEFAKT_COMMIT}")
    print(f"SHA256: {FORVENTET_SHA256} (bekræftet)")
    print(f"USB-fil: {destination}")
    print("Afmonter USB-lageret sikkert, og tilslut det til Wii.")
    print("Tilslut tre controllere, sænk lydstyrken og start filen gennem USBLoader GX.")
    return destination


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Forbered den fastlåste stopport-WBFS på et USB-lager uden at bygge programmel."
    )
    subparsers = parser.add_subparsers(dest="kommando", required=True)
    prepare = subparsers.add_parser("forbered", help="Hent, kontrollér og kopier WBFS-filen")
    prepare.add_argument("--usb-sti", required=True, help="Eksisterende monteringspunkt for USB-lageret")
    prepare.add_argument(
        "--kilde",
        help="Lokal WBFS-fil til offlinebrug og tests; standard henter den fastlåste commit",
    )
    args = parser.parse_args(argv)
    try:
        if args.kommando == "forbered":
            forbered(args.usb_sti, args.kilde)
        return 0
    except (DestinationError, OSError) as error:
        print(f"Fejl: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
