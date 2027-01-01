#!/usr/bin/env python3
import argparse
import hashlib
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from stopport_destination import DestinationError, hent_kandidat, sha256_file
from valider_reaktorvagt_maaling import parse_export

ARTEFAKT_COMMIT = "05043d8475cd63627841280960311eeda843ddfb"
FILNAVN = "reaktorvagt-maaling [GRFP04].wbfs"
FORVENTET_SHA256 = "f4a742d5479692f2a6a18133a86030d4b93467c17083a3d66c48708476aaed1c"
FORVENTET_DOL_SHA256 = "a4da41f15b66858dcc7401fb3a296d85eb55dd590b9441411d63b4bab164ac82"
FORVENTET_KERNE_SHA256 = "bc88c45d0a4cebecd8e089f3b9372a378a20afebb2eb6e22507bc0b0774c3e1f"
FORVENTET_BUILD_ID = 0xFF2B96CFC90D21AF
ARTEFAKT_URL = (
    "https://raw.githubusercontent.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/"
    + ARTEFAKT_COMMIT
    + "/reaktorvagt/artefakter/diagnostik/reaktorvagt-maaling%20%5BGRFP04%5D.wbfs"
)
EXPORT_REGEX = re.compile(r"reaktorvagt-maaling-\d{4}\.bin")


def forbered(usb_sti, local_source, opdater=False):
    usb = Path(usb_sti).expanduser().resolve()
    if not usb.is_dir():
        raise DestinationError(f"USB-stien er ikke en eksisterende mappe: {usb}")
    with tempfile.TemporaryDirectory(prefix="reaktorvagt-maaling-destination-") as temporary:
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
                    prefix=".reaktorvagt-maaling-", dir=wbfs_directory, delete=False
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
                        print(f"Forrige WBFS gendannet: {backup_destination}")
                    raise
                temporary_name = None
            finally:
                if temporary_name is not None:
                    temporary_name.unlink(missing_ok=True)
        if sha256_file(destination) != FORVENTET_SHA256:
            raise DestinationError("Den kopierede fil bestod ikke den afsluttende SHA256-kontrol")
    print("Reaktorvagtmålingsdestination: KLAR")
    print(f"Commit: {ARTEFAKT_COMMIT}")
    print(f"SHA256: {FORVENTET_SHA256} (bekræftet)")
    print(f"Build-ID: {FORVENTET_BUILD_ID:016X}")
    print(f"USB-fil: {destination}")
    print(f"DOL-SHA256: {FORVENTET_DOL_SHA256} (registreret)")
    print(f"Kernearkiv-SHA256: {FORVENTET_KERNE_SHA256} (registreret)")
    print("Destinationsfil: KLAR")
    print("Scriptet starter ikke Wii eller manuelle tests.")
    return destination


def indsaml(usb_sti, output_mappe):
    usb = Path(usb_sti).expanduser().resolve()
    output = Path(output_mappe).expanduser().resolve()
    if not usb.is_dir():
        raise DestinationError(f"USB-stien er ikke en eksisterende mappe: {usb}")
    wbfs = usb / "wbfs" / FILNAVN
    if not wbfs.is_file():
        raise DestinationError(f"Den diagnostiske WBFS mangler: {wbfs}")
    actual_wbfs = sha256_file(wbfs)
    if actual_wbfs != FORVENTET_SHA256:
        raise DestinationError(
            f"Den diagnostiske WBFS har SHA256 {actual_wbfs}, men {FORVENTET_SHA256} blev forventet"
        )
    temporary_files = sorted(usb.glob("reaktorvagt-maaling-*.tmp"))
    if temporary_files:
        raise DestinationError(f"Midlertidig målefil findes: {temporary_files[0]}")
    sources = sorted(
        path for path in usb.glob("reaktorvagt-maaling-*.bin")
        if EXPORT_REGEX.fullmatch(path.name)
    )
    if not sources:
        raise DestinationError("Ingen RVM1-målefiler blev fundet på USB-lageret")
    validated = []
    for source in sources:
        data = source.read_bytes()
        result = parse_export(data, FORVENTET_BUILD_ID, "GRFP04", full=True)
        validated.append((source, data, result))
    output.mkdir(parents=True, exist_ok=False)
    checksums = []
    report = [
        "# Reaktorvagtmålinger",
        "",
        f"Artefaktcommit: `{ARTEFAKT_COMMIT}`",
        f"WBFS SHA256: `{FORVENTET_SHA256}`",
        f"Build-ID: `{FORVENTET_BUILD_ID:016X}`",
        "",
        "Validatorne kontrollerer filformat og interne rå serier. De er ikke alene en fysisk prototypebeståelse.",
        "",
    ]
    for source, data, result in validated:
        destination = output / source.name
        expected_digest = hashlib.sha256(data).hexdigest()
        destination.write_bytes(data)
        digest = sha256_file(destination)
        if digest != expected_digest:
            raise DestinationError(f"SHA256 ændrede sig under indsamling af {source.name}")
        checksums.append(f"{digest}  {source.name}")
        work_count = len(result["work_samples"])
        interval_count = len(result["interval_samples"])
        report.extend([
            f"## {source.name}",
            "",
            f"SHA256: `{digest}`",
            f"Billeder: {result['frame_count']}",
            f"Rå prøver: arbejde {work_count}, intervaller {interval_count}",
            f"Arbejdstid p95/p99/maks: {result['work_p95_us']}/{result['work_p99_us']}/{result['work_max_us']} US",
            f"Intervaller ≥40 MS: {result['interval_long_count']}/{interval_count}",
            f"Kold/varm/frigivelse: {result['cold_load_ms']}/{result['warm_reload_ms']}/{result['release_ms']} MS",
            f"MEM1 min: {result['memory_min']['mem1_free']} B",
            f"MEM2 min: {result['memory_min']['mem2_free']} B",
            f"FNV W/I: {result['work_fnv1a']:08X}/{result['interval_fnv1a']:08X}",
            "",
        ])
        print(f"{source.name}: OK ({work_count} arbejdstidsprøver, {interval_count} intervaller)")
    (output / "SHA256SUMS").write_text("\n".join(checksums) + "\n", encoding="ascii")
    (output / "RESULTAT.md").write_text("\n".join(report), encoding="utf-8")
    print("Reaktorvagtmålingsindsamling: KLAR")
    print(f"Antal filer: {len(validated)}")
    print(f"Resultatmappe: {output}")
    print("USB-målefilerne er ikke slettet.")
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Forbered diagnostisk Reaktorvagt-WBFS og indsaml validerede RVM1-filer."
    )
    subparsers = parser.add_subparsers(dest="kommando", required=True)
    prepare = subparsers.add_parser("forbered", help="Hent, kontrollér og kopier diagnostisk WBFS")
    prepare.add_argument("--usb-sti", required=True)
    prepare.add_argument("--kilde")
    prepare.add_argument("--opdater", action="store_true")
    collect = subparsers.add_parser("indsaml", help="Validér og kopiér RVM1-målefiler")
    collect.add_argument("--usb-sti", required=True)
    collect.add_argument("--output-mappe", required=True)
    args = parser.parse_args(argv)
    try:
        if args.kommando == "forbered":
            forbered(args.usb_sti, args.kilde, args.opdater)
        else:
            indsaml(args.usb_sti, args.output_mappe)
        return 0
    except (DestinationError, OSError, ValueError) as error:
        print(f"Fejl: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
