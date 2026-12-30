#!/usr/bin/env python3
import argparse
import struct
from pathlib import Path

EXPECTED = {"stopport/level.bin", "stopport/graphics.bin", "stopport/audio.bin"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def u32(data, offset):
    return struct.unpack_from(">I", data, offset)[0]


def parse_fst(data):
    require(len(data) >= 13, "FST er for kort")
    require(data[0] == 1, "FST-roden er ikke et katalog")
    count = u32(data, 8)
    require(count > 0 and count * 12 < len(data), "FST har ugyldigt postantal")
    strings = count * 12
    entries = []
    visited = set()
    files = {}
    directories = set()

    for index in range(count):
        offset = index * 12
        entry_type = data[offset]
        name_offset = (data[offset + 1] << 16) | (data[offset + 2] << 8) | data[offset + 3]
        name_start = strings + name_offset
        require(entry_type in (0, 1), f"Ugyldig FST-type i post {index}")
        require(name_start < len(data), f"FST-navn peger uden for filen i post {index}")
        name_end = data.find(b"\0", name_start)
        require(name_end >= 0, f"FST-navn er ikke termineret i post {index}")
        name = data[name_start:name_end].decode("ascii")
        require(index == 0 or bool(name), f"Ugyldigt FST-navn i post {index}")
        entries.append((entry_type, name, u32(data, offset + 4), u32(data, offset + 8)))

    def walk(index, parent, prefix):
        entry_type, name, value, next_index = entries[index]
        require(entry_type == 1 and value == parent, f"Ugyldigt FST-katalog i post {index}")
        require(index < next_index <= count, f"Ugyldig kataloggrænse i post {index}")
        visited.add(index)
        if prefix:
            directories.add(prefix)
        cursor = index + 1
        while cursor < next_index:
            child_type, child_name, child_value, child_size = entries[cursor]
            require(cursor not in visited, f"FST-kataloger overlapper i post {cursor}")
            path = prefix + child_name
            if child_type == 1:
                cursor = walk(cursor, index, path + "/")
            else:
                require(path not in files, f"Dobbelt FST-sti: {path}")
                files[path] = (child_value, child_size)
                visited.add(cursor)
                cursor += 1
        require(cursor == next_index, f"FST-kataloget i post {index} har ugyldig længde")
        return cursor

    walk(0, 0, "")
    require(visited == set(range(count)), "FST indeholder forældreløse poster")
    return files, directories


def main():
    parser = argparse.ArgumentParser(description="Valider stopportdata i en udpakkede Wii-FST")
    parser.add_argument("--fst", type=Path, required=True)
    parser.add_argument("--udpakning", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    args = parser.parse_args()
    try:
        fst_data = args.fst.read_bytes()
        files, directories = parse_fst(fst_data)
        boot = (args.udpakning / "sys" / "boot.bin").read_bytes()
        require(len(boot) >= 0x430, "Bootheaderen er for kort")
        require(boot[:6] == b"GRFP02", "Bootheaderen har forkert DiscID")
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
        require(directories == {"stopport/"}, f"Uventede FST-kataloger: {sorted(directories)}")
        for relative in sorted(EXPECTED):
            offset_shifted, size = files[relative]
            expected = (args.data / Path(relative).name).read_bytes()
            extracted = (args.udpakning / "files" / relative).read_bytes()
            require(size == len(expected), f"FST-størrelse afviger for {relative}")
            require(extracted == expected, f"Udpakkede data afviger for {relative}")
            require(offset_shifted <= 0x3FFFFFFF, f"FST-offset er for stort for {relative}")
        print("FST og stopportdata valideret: 3 filer er byteidentiske")
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(1, f"FST-validering fejlede: {error}\n")


if __name__ == "__main__":
    main()
