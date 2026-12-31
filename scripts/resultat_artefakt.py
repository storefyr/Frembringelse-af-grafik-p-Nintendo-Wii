#!/usr/bin/env python3
import argparse
import re
import sys
from pathlib import Path

NO_LIMIT_FORMAT = "uden_controllergraenser"
LIMITED_FORMAT = "historisk_tosekundersformat"
UNKNOWN = "ukendt"
CONFLICTING = "modstridende"

NO_LIMIT_ASSIGNMENT = re.compile(
    r"^TILDELING:[ \t]*\d+[ \t]*MS[ \t]+MASKE[ \t]+\d+[ \t]*$",
    re.MULTILINE,
)
LIMITED_ASSIGNMENT = re.compile(
    r"^TILDELING:[ \t]*\d+[ \t]*MS[ \t]*/[ \t]*2000(?:[ \t]+MASKE[ \t]+\d+)?[ \t]*$",
    re.MULTILINE,
)
NO_LIMIT_FOOTER = "TILDELING OG GEN UDEN GRANSE - SUBJEKTIV VURDERING"


def identify_format(text):
    limited = bool(LIMITED_ASSIGNMENT.search(text))
    no_limit_assignment = bool(NO_LIMIT_ASSIGNMENT.search(text))
    no_limit_footer = NO_LIMIT_FOOTER in text
    if limited and (no_limit_assignment or no_limit_footer):
        return CONFLICTING
    if limited:
        return LIMITED_FORMAT
    if no_limit_assignment and no_limit_footer:
        return NO_LIMIT_FORMAT
    return UNKNOWN


def main():
    parser = argparse.ArgumentParser(description="Identificer stopportens resultatformat")
    parser.add_argument("--fil", type=Path, help="Tekstfil med den aflæste resultatside")
    args = parser.parse_args()
    try:
        text = args.fil.read_text(encoding="utf-8") if args.fil else sys.stdin.read()
    except OSError as error:
        parser.exit(1, f"Kunne ikke læse resultatteksten: {error}\n")
    names = {
        NO_LIMIT_FORMAT: "Format uden numeriske controllergrænser",
        LIMITED_FORMAT: "Historisk format med tosekundersgrænse",
        UNKNOWN: "Ukendt eller ufuldstændigt resultatformat",
        CONFLICTING: "Modstridende resultatformater",
    }
    result = identify_format(text)
    print(names[result])
    print("Formatmatch er ikke i sig selv et SHA256bevis for artefakten.")
    return 0 if result in (NO_LIMIT_FORMAT, LIMITED_FORMAT) else 1


if __name__ == "__main__":
    raise SystemExit(main())
