#!/usr/bin/env python3
import math
import struct
import sys
from pathlib import Path

PLAYER_COUNT = 3
ENEMY_COUNT = 12
VOICE_COUNT = 16
MAX_OBSTACLES = 16


def read_lines(path):
    rows = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            rows.append(line.split())
    return rows


def one_value(rows, key):
    matches = [row for row in rows if row[0] == key]
    if len(matches) != 1 or len(matches[0]) != 2:
        raise ValueError(f"{key} skal angives præcist én gang")
    return matches[0][1]


def build_level(source):
    rows = read_lines(source / "level.txt")
    if int(one_value(rows, "version")) != 1:
        raise ValueError("Ukendt levelversion")
    bounds = [float(value) for value in next(row[1:] for row in rows if row[0] == "bounds")]
    camera = [float(value) for value in next(row[1:] for row in rows if row[0] == "camera")]
    if len(bounds) != 4 or len(camera) != 4:
        raise ValueError("bounds og camera skal have fire værdier")
    obstacles = []
    players = []
    enemies = []
    for row in rows:
        if row[0] == "obstacle":
            if len(row) != 8:
                raise ValueError("obstacle kræver seks koordinater og kind")
            obstacles.append(([float(value) for value in row[1:7]], int(row[7])))
        elif row[0] == "player":
            if len(row) != 5:
                raise ValueError("player kræver fire værdier")
            players.append([float(value) for value in row[1:]])
        elif row[0] == "enemy":
            if len(row) != 5:
                raise ValueError("enemy kræver fire værdier")
            enemies.append([float(value) for value in row[1:]])
    if not 1 <= len(obstacles) <= MAX_OBSTACLES:
        raise ValueError("Forkert antal obstacle")
    if len(players) != PLAYER_COUNT or len(enemies) != ENEMY_COUNT:
        raise ValueError("Forkert antal player- eller enemy-poster")
    if (bounds[0] >= bounds[1] or bounds[2] >= bounds[3] or
            not all(math.isfinite(value) for value in bounds + camera) or
            camera[1] <= 0 or camera[2] <= 0 or camera[3] <= 0):
        raise ValueError("Ugyldige bounds- eller camera-værdier")
    output = bytearray(struct.pack(">4sIII8f", b"SPL1", 1, len(obstacles), 0, *(bounds + camera)))
    for coordinates, kind in obstacles:
        if kind not in (0, 1, 2) or coordinates[0] >= coordinates[3] or coordinates[1] >= coordinates[4] or coordinates[2] >= coordinates[5]:
            raise ValueError("Ugyldig obstacle")
        output.extend(struct.pack(">6fI", *coordinates, kind))
    for spawn in players + enemies:
        output.extend(struct.pack(">4f", *spawn))
    return bytes(output)


def build_graphics(source):
    rows = read_lines(source / "graphics.txt")
    if int(one_value(rows, "version")) != 1:
        raise ValueError("Ukendt graphicsversion")
    names = ["floor", "wall", "player0", "player1", "player2", "enemy", "projectile", "particle"]
    output = bytearray(struct.pack(">4sIII", b"SPG1", 1, 0, len(names)))
    for name in names:
        matches = [row for row in rows if row[0] == name]
        if len(matches) != 1 or len(matches[0]) != 6:
            raise ValueError(f"{name} skal have fire farvekanaler og size")
        row = matches[0]
        channels = [int(value) for value in row[1:5]]
        size = float(row[5])
        if any(not 0 <= value <= 255 for value in channels) or not 0 < size <= 100:
            raise ValueError(f"Ugyldig {name}")
        output.extend(struct.pack(">4Bf", *channels, size))
    return bytes(output)


def waveform(kind, phase, amplitude, state):
    if kind == "square":
        return (amplitude if phase < 128 else -amplitude), state
    if kind == "triangle":
        if phase < 128:
            value = -amplitude + (2 * amplitude * phase) // 128
        else:
            value = 3 * amplitude - (2 * amplitude * phase) // 128
        return value, state
    if kind == "saw":
        return -amplitude + (2 * amplitude * phase) // 255, state
    if kind == "noise":
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
        value = ((state >> 16) - 32768) * amplitude // 32768
        return value, state
    raise ValueError(f"Ukendt bølgeform: {kind}")


def build_audio(source):
    rows = read_lines(source / "audio.txt")
    if int(one_value(rows, "version")) != 1:
        raise ValueError("Ukendt audioversion")
    rate = int(one_value(rows, "sample_rate"))
    samples = int(one_value(rows, "samples"))
    voices = int(one_value(rows, "voices"))
    if rate != 48000 or voices != VOICE_COUNT or samples <= 0 or samples * 2 % 32:
        raise ValueError("Ugyldige audio-parametre")
    descriptions = {}
    for row in rows:
        if row[0] != "voice":
            continue
        if len(row) != 5:
            raise ValueError("voice kræver index, bølgeform, frekvens og amplitude")
        index = int(row[1])
        if index in descriptions or not 0 <= index < voices:
            raise ValueError("Ugyldigt eller gentaget voice-index")
        descriptions[index] = (row[2], int(row[3]), int(row[4]))
    if set(descriptions) != set(range(voices)):
        raise ValueError("Alle voice-index skal angives")
    output = bytearray(struct.pack(">4s7I", b"SPA1", 1, voices, rate, samples, 0, 0, 0))
    for index in range(voices):
        kind, frequency, amplitude = descriptions[index]
        if frequency < 0 or not 1 <= amplitude <= 12000:
            raise ValueError("Ugyldig voice-frekvens eller amplitude")
        if kind != "noise" and frequency == 0:
            raise ValueError("Tonal voice kræver positiv frekvens")
        state = 0x12345678 + index * 0x9E3779B9
        state &= 0xFFFFFFFF
        for sample in range(samples):
            phase = (frequency * 256 * sample // rate) & 255
            value, state = waveform(kind, phase, amplitude, state)
            output.extend(struct.pack(">h", value))
    if len(output) % 32:
        raise ValueError("Audiofilen er ikke 32-byte-justeret")
    return bytes(output)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Brug: pak_stopport_data.py <inputmappe> <outputmappe>")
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
    print(f"Stopportdata genereret: {sizes}")


if __name__ == "__main__":
    main()
