#!/usr/bin/env python3
import math
import struct
import sys
from pathlib import Path

from pak_stopport_data import build_audio, build_graphics, one_value, read_lines

HEADER_SIZE = 144
OBSTACLE_SIZE = 28
MAX_OBSTACLES = 16
MAX_ABS_COORDINATE = 1000.0
MAX_SPEED = 100.0
MAX_RADIUS = 100.0
MAX_RANGE = 1000.0
RULE_FLOATS = [
    "player_speed",
    "enemy_speed",
    "player_radius",
    "enemy_radius",
    "melee_range",
    "enemy_range",
    "aggro_range",
    "checkpoint_radius",
]
RULE_INTS = [
    "player_health",
    "enemy_health",
    "player_attack_cooldown",
    "enemy_attack_cooldown",
    "enemy_attack_windup",
]
RULE_LIMITS = [
    MAX_SPEED,
    MAX_SPEED,
    MAX_RADIUS,
    MAX_RADIUS,
    MAX_RANGE,
    MAX_RANGE,
    MAX_RANGE,
    MAX_RANGE,
]


def vector(rows, key):
    matches = [row for row in rows if row[0] == key]
    if len(matches) != 1 or len(matches[0]) != 4:
        raise ValueError(f"{key} kræver tre koordinater")
    values = [float(value) for value in matches[0][1:]]
    if not all(math.isfinite(value) for value in values):
        raise ValueError(f"Ugyldig {key}")
    return values


def validate_spawn(spawn, radius, bounds, obstacles):
    x, y, z = spawn
    if (not all(math.isfinite(value) and abs(value) <= MAX_ABS_COORDINATE for value in spawn) or
            not math.isfinite(radius) or not 0 < radius <= MAX_RADIUS or y < 0 or
            x - radius < bounds[0] or x + radius > bounds[1] or
            z - radius < bounds[2] or z + radius > bounds[3]):
        raise ValueError("Ugyldig startposition")
    for coordinates, kind in obstacles:
        if (kind != 2 and x + radius > coordinates[0] and
                x - radius < coordinates[3] and z + radius > coordinates[2] and
                z - radius < coordinates[5]):
            raise ValueError("Startposition er blokeret")


def build_level(source):
    rows = read_lines(source / "level.txt")
    if int(one_value(rows, "version")) != 1:
        raise ValueError("Ukendt levelversion")
    bounds_rows = [row for row in rows if row[0] == "bounds"]
    camera_rows = [row for row in rows if row[0] == "camera"]
    if len(bounds_rows) != 1 or len(bounds_rows[0]) != 5 or len(camera_rows) != 1 or len(camera_rows[0]) != 5:
        raise ValueError("bounds og camera skal have fire værdier")
    bounds = [float(value) for value in bounds_rows[0][1:]]
    camera = [float(value) for value in camera_rows[0][1:]]
    obstacles = []
    for row in rows:
        if row[0] != "obstacle":
            continue
        if len(row) != 8:
            raise ValueError("obstacle kræver seks koordinater og kind")
        coordinates = [float(value) for value in row[1:7]]
        kind = int(row[7])
        if (not all(math.isfinite(value) and abs(value) <= MAX_ABS_COORDINATE
                for value in coordinates) or kind not in (0, 1, 2) or
                coordinates[0] >= coordinates[3] or coordinates[1] >= coordinates[4] or
                coordinates[2] >= coordinates[5] or coordinates[0] < bounds[0] or
                coordinates[3] > bounds[1] or coordinates[2] < bounds[2] or
                coordinates[5] > bounds[3]):
            raise ValueError("Ugyldig obstacle")
        obstacles.append((coordinates, kind))
    if not 1 <= len(obstacles) <= MAX_OBSTACLES:
        raise ValueError("Forkert antal obstacle")
    if (bounds[0] >= bounds[1] or bounds[2] >= bounds[3] or
            not all(math.isfinite(value) and abs(value) <= MAX_ABS_COORDINATE
                for value in bounds + camera) or
            camera[1] <= 0 or camera[2] <= 0 or camera[3] <= 0):
        raise ValueError("Ugyldige bounds- eller camera-værdier")
    spawns = [vector(rows, key) for key in ("player", "enemy", "checkpoint")]
    rule_rows = read_lines(source / "rules.txt")
    float_rules = [float(one_value(rule_rows, key)) for key in RULE_FLOATS]
    int_rules = [int(one_value(rule_rows, key)) for key in RULE_INTS]
    if not all(math.isfinite(value) and 0 < value <= limit
            for value, limit in zip(float_rules, RULE_LIMITS)):
        raise ValueError("Ugyldige regelværdier")
    if (not 1 <= int_rules[0] <= 100 or not 1 <= int_rules[1] <= 100 or
            any(not 1 <= value <= 1000 for value in int_rules[2:])):
        raise ValueError("Ugyldige regler for helbred eller tider")
    validate_spawn(spawns[0], float_rules[2], bounds, obstacles)
    validate_spawn(spawns[1], float_rules[3], bounds, obstacles)
    validate_spawn(spawns[2], float_rules[2], bounds, obstacles)
    output = bytearray(struct.pack(">4sIII8f", b"RAK1", 1, len(obstacles), 0, *(bounds + camera)))
    for spawn in spawns:
        output.extend(struct.pack(">3f", *spawn))
    output.extend(struct.pack(">8f5I2I", *float_rules, *int_rules, 0, 0))
    if len(output) != HEADER_SIZE:
        raise ValueError("Forkert headerstørrelse")
    for coordinates, kind in obstacles:
        output.extend(struct.pack(">6fI", *coordinates, kind))
    return bytes(output)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Brug: pak_reaktorvagt_data.py <inputmappe> <outputmappe>")
    source = Path(sys.argv[1])
    destination = Path(sys.argv[2])
    destination.mkdir(parents=True, exist_ok=True)
    files = {
        "level.bin": build_level(source),
        "graphics.bin": build_graphics(source),
        "audio.bin": build_audio(source),
    }
    for name, data in files.items():
        (destination / name).write_bytes(data)
    sizes = ", ".join(f"{name}={len(data)}" for name, data in files.items())
    print(f"Reaktorvagtdata genereret: {sizes}")


if __name__ == "__main__":
    main()
