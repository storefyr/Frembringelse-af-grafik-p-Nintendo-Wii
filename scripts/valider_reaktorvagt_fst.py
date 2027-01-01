#!/usr/bin/env python3
import argparse
import struct
from pathlib import Path

from valider_stopport_fst import parse_fst

EXPECTED = {"reaktorvagt/level.bin", "reaktorvagt/graphics.bin", "reaktorvagt/audio.bin"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def u32(data, offset):
    return struct.unpack_from(">I", data, offset)[0]


def main():
    parser = argparse.ArgumentParser(description="Valider Reaktorvagtdata i en udpakkede Wii-FST")
    parser.add_argument("--fst", type=Path, required=True)
    parser.add_argument("--udpakning", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--id", default="GRFP03")
    args = parser.parse_args()
    try:
        fst_data = args.fst.read_bytes()
        files, directories = parse_fst(fst_data)
        boot = (args.udpakning / "sys" / "boot.bin").read_bytes()
        require(len(boot) >= 0x430, "Bootheaderen er for kort")
        require(boot[:6] == args.id.encode("ascii"), "Bootheaderen har forkert DiscID")
        main_offset = u32(boot, 0x420)
        fst_offset = u32(boot, 0x424)
        fst_size = u32(boot, 0x428)
        fst_max = u32(boot, 0x42C)
        main_size = (args.udpakning / "sys" / "main.dol").stat().st_size
        require(fst_offset > 0, "FST-offset er nul")
        require(fst_size * 4 == len(fst_data), "Bootheaderens FST-størrelse afviger")
        require(fst_size <= fst_max, "FST-størrelsen overstiger headerens maksimum")
        require(main_offset * 4 + main_size <= fst_offset * 4, "FST overlapper main.dol")
        require(set(files) == EXPECTED, f"Uventede FST-stier: {sorted(files)}")
        require(directories == {"reaktorvagt/"}, f"Uventede FST-kataloger: {sorted(directories)}")
        for relative in sorted(EXPECTED):
            offset_shifted, size = files[relative]
            expected = (args.data / Path(relative).name).read_bytes()
            extracted = (args.udpakning / "files" / relative).read_bytes()
            require(size == len(expected), f"FST-størrelse afviger for {relative}")
            require(extracted == expected, f"Udpakkede data afviger for {relative}")
            require(offset_shifted <= 0x3FFFFFFF, f"FST-offset er for stort for {relative}")
        print("FST og Reaktorvagtdata valideret: 3 filer er byteidentiske")
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(1, f"FST-validering fejlede: {error}\n")


if __name__ == "__main__":
    main()
