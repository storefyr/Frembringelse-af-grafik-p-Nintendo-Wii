#!/usr/bin/env python3
import argparse
import struct
from pathlib import Path

MAGIC = b"RVM1"
VERSION = 1
HEADER_SIZE = 192
CAPACITY = 6000
SERIES_CAPACITY = 3
MEMORY_KEYS = ("mem1_arena", "mem2_arena", "mem1_free", "mem2_free", "heap_used", "heap_free")


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Reader:
    def __init__(self, data):
        self.data = data
        self.offset = 0

    def read(self, size):
        require(self.offset + size <= len(self.data), "Filen slutter midt i et felt")
        value = self.data[self.offset:self.offset + size]
        self.offset += size
        return value

    def u32(self):
        return struct.unpack(">I", self.read(4))[0]

    def i32(self):
        return struct.unpack(">i", self.read(4))[0]

    def u64(self):
        return struct.unpack(">Q", self.read(8))[0]


def fnv1a(samples):
    value = 2166136261
    for sample in samples:
        for shift in (24, 16, 8, 0):
            value ^= (sample >> shift) & 0xFF
            value = (value * 16777619) & 0xFFFFFFFF
    return value


def percentile(samples, percent):
    if not samples:
        return 0
    ordered = sorted(samples)
    rank = max(1, (len(ordered) * percent + 99) // 100)
    return ordered[rank - 1]


def read_memory(reader):
    memory = dict(zip(MEMORY_KEYS, (reader.u32() for _ in MEMORY_KEYS)))
    require(memory["mem1_free"] == memory["mem1_arena"] + memory["heap_free"],
        "MEM1-arena og heap stemmer ikke med den frie værdi")
    require(memory["mem2_free"] == memory["mem2_arena"],
        "MEM2-arena stemmer ikke med den frie værdi")
    return memory


def read_series(reader):
    values = [reader.u32() for _ in range(SERIES_CAPACITY)]
    count = reader.u32()
    maximum = reader.u32()
    require(count <= SERIES_CAPACITY, "En måleserie har for mange værdier")
    require(all(value == 0 for value in values[count:]), "En måleserie har værdier efter dens antal")
    expected_maximum = max(values[:count], default=0)
    require(maximum == expected_maximum, "En måleseries maksimum er forkert")
    return {"values": values, "count": count, "maximum": maximum}


def parse_export(data, expected_build_id=None, expected_disc_id="GRFP04", full=False):
    require(len(data) >= HEADER_SIZE, "Filen er kortere end RVM1-headeren")
    reader = Reader(data)
    require(reader.read(4) == MAGIC, "Forkert magisk værdi")
    require(reader.u32() == VERSION, "Ukendt RVM1-version")
    require(reader.u32() == HEADER_SIZE, "Forkert headerstørrelse")
    build_id = reader.u64()
    require(build_id != 0, "Build-ID er nul")
    if expected_build_id is not None:
        require(build_id == expected_build_id,
            f"Build-ID {build_id:016X} afviger fra {expected_build_id:016X}")
    disc_id_bytes = reader.read(6)
    try:
        disc_id = disc_id_bytes.decode("ascii")
    except UnicodeDecodeError as error:
        raise ValueError("DiscID er ikke ASCII") from error
    require(disc_id == expected_disc_id, f"DiscID er ikke {expected_disc_id}")
    require(reader.u32() == 1, "Målingen er ikke markeret som komplet")
    work_count = reader.u32()
    interval_count = reader.u32()
    require(work_count <= CAPACITY and interval_count <= CAPACITY, "For mange rå prøver")
    work_p95_us = reader.u32()
    work_p99_us = reader.u32()
    work_max_us = reader.u32()
    interval_long_count = reader.u32()
    interval_long_ppm = reader.u32()
    work_fnv1a = reader.u32()
    interval_fnv1a = reader.u32()
    frame_count = reader.u32()
    cold_load_ms = reader.u32()
    warm_reload_ms = reader.u32()
    release_ms = reader.u32()
    reload_count = reader.u32()
    controller_channel = reader.i32()
    memory_initial = read_memory(reader)
    memory_min = read_memory(reader)
    warm_reload_series = read_series(reader)
    release_series = read_series(reader)
    require(reader.offset == 178, "Headerfelterne har forkert samlet størrelse")
    require(reader.read(HEADER_SIZE - reader.offset) == bytes(HEADER_SIZE - 178),
        "Headerens reserverede bytes er ikke nul")
    require(frame_count >= work_count, "Billedtallet er mindre end arbetstidsprøverne")
    require(0 <= controller_channel < 4, "Controllerkanalen er ugyldig")
    work_samples = [reader.u32() for _ in range(work_count)]
    interval_samples = [reader.u32() for _ in range(interval_count)]
    require(reader.offset == len(data), "Filen har en forkert samlet størrelse")
    require(fnv1a(work_samples) == work_fnv1a, "Arbejdstidseriens FNV-1a afviger")
    require(fnv1a(interval_samples) == interval_fnv1a, "Intervalseriens FNV-1a afviger")
    require(percentile(work_samples, 95) == work_p95_us, "Arbejdstidens p95 afviger")
    require(percentile(work_samples, 99) == work_p99_us, "Arbejdstidens p99 afviger")
    require(max(work_samples, default=0) == work_max_us, "Arbejdstidens maksimum afviger")
    expected_long_count = sum(value >= 40000 for value in interval_samples)
    require(expected_long_count == interval_long_count, "Antallet af lange intervaller afviger")
    if interval_count:
        expected_ppm = (interval_long_count * 1000000 + interval_count // 2) // interval_count
    else:
        expected_ppm = 1000000
    require(expected_ppm == interval_long_ppm, "Intervalandelen afviger")
    if full:
        require(work_count == CAPACITY, "--fuld kræver 6.000 arbejdstidsprøver")
        require(interval_count == CAPACITY - 1, "--fuld kræver 5.999 intervalprøver")
    return {
        "build_id": build_id,
        "disc_id": disc_id,
        "frame_count": frame_count,
        "work_samples": work_samples,
        "interval_samples": interval_samples,
        "work_p95_us": work_p95_us,
        "work_p99_us": work_p99_us,
        "work_max_us": work_max_us,
        "interval_long_count": interval_long_count,
        "interval_long_ppm": interval_long_ppm,
        "work_fnv1a": work_fnv1a,
        "interval_fnv1a": interval_fnv1a,
        "cold_load_ms": cold_load_ms,
        "warm_reload_ms": warm_reload_ms,
        "release_ms": release_ms,
        "reload_count": reload_count,
        "controller_channel": controller_channel,
        "memory_initial": memory_initial,
        "memory_min": memory_min,
        "warm_reload_series": warm_reload_series,
        "release_series": release_series,
        "full": full,
    }


def print_summary(result):
    work_count = len(result["work_samples"])
    interval_count = len(result["interval_samples"])
    whole = result["interval_long_ppm"] // 10000
    fraction = result["interval_long_ppm"] % 10000
    print("Målefil: OK")
    print(f"DiscID: {result['disc_id']}")
    print(f"Build-ID: {result['build_id']:016X}")
    print(f"Billeder: {result['frame_count']}")
    print(f"Rå prøver: arbejde {work_count}, intervaller {interval_count}")
    print(f"Arbejdstid p95/p99/maks: {result['work_p95_us']}/{result['work_p99_us']}/{result['work_max_us']} US")
    print(f"Intervaller >=40 MS: {result['interval_long_count']}/{interval_count} {whole}.{fraction:04d}%")
    print(f"Kold/varm/frigivelse: {result['cold_load_ms']}/{result['warm_reload_ms']}/{result['release_ms']} MS  Genindlæsninger: {result['reload_count']}")
    print(f"Controllerkanal: {result['controller_channel'] + 1}")
    for name in ("memory_initial", "memory_min"):
        memory = result[name]
        print(f"{name}: MEM1 {memory['mem1_free']} B, MEM2 {memory['mem2_free']} B")
    for name in ("warm_reload_series", "release_series"):
        series = result[name]
        print(f"{name}: {series['values']} antal {series['count']} maksimum {series['maximum']} MS")
    print(f"FNV W/I: {result['work_fnv1a']:08X}/{result['interval_fnv1a']:08X}")
    if result["full"]:
        print("Fuld råserie: OK (6.000 arbejdstidsprøver og 5.999 intervaller)")


def build_id_argument(text):
    try:
        value = int(text, 16)
    except ValueError as error:
        raise argparse.ArgumentTypeError("Build-ID skal være hexadecimalt") from error
    if not 0 < value <= 0xFFFFFFFFFFFFFFFF:
        raise argparse.ArgumentTypeError("Build-ID skal være mellem 1 og 64 bit")
    return value


def main():
    parser = argparse.ArgumentParser(description="Valider en binær Reaktorvagt-RVM1-målefil")
    parser.add_argument("fil", type=Path)
    parser.add_argument("--build-id", type=build_id_argument)
    parser.add_argument("--disc-id", default="GRFP04")
    parser.add_argument("--fuld", action="store_true")
    args = parser.parse_args()
    try:
        result = parse_export(args.fil.read_bytes(), args.build_id, args.disc_id, args.fuld)
        print_summary(result)
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(1, f"Målefilvalidering fejlede: {error}\n")


if __name__ == "__main__":
    main()
