#!/usr/bin/env python3
import math
import struct
import sys
import zlib
from pathlib import Path

from pak_stopport_data import read_lines

WIDTH = 160
HEIGHT = 224
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
FONT = {
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
}


def add_cube(objects, center, size, color, minimum=0.0):
    x, y, z = center
    size = max(size, minimum)
    objects.append((
        (x - size, y - size, z - size, x + size, y + size, z + size),
        color,
    ))


def build_objects(source):
    level_rows = read_lines(source / "level.txt")
    graphics_rows = read_lines(source / "graphics.txt")
    bounds = [float(value) for value in next(row[1:] for row in level_rows if row[0] == "bounds")]
    styles = {
        row[0]: (tuple(int(value) for value in row[1:4]), float(row[5]))
        for row in graphics_rows
        if row[0] in {"floor", "wall", "player0", "player1", "player2", "enemy", "projectile", "particle"}
    }
    objects = []
    player_index = 0
    for row in level_rows:
        if row[0] == "obstacle" and int(row[7]) != 0:
            objects.append((tuple(float(value) for value in row[1:7]), styles["wall"][0]))
        elif row[0] == "player":
            color, size = styles[f"player{player_index}"]
            add_cube(objects, tuple(float(value) for value in row[1:4]), size, color)
            player_index += 1
        elif row[0] == "enemy":
            color, size = styles["enemy"]
            add_cube(objects, tuple(float(value) for value in row[1:4]), size, color)
    color, size = styles["projectile"]
    for index in range(32):
        angle = index * 0.19634954
        center = (math.cos(angle) * 2.0, 1.0 + (index % 4) * 0.4, math.sin(angle) * 2.0)
        add_cube(objects, center, size, color, 0.10)
    state = [0x6D2B79F5]

    def next_random():
        state[0] = (state[0] * 1664525 + 1013904223) & 0xFFFFFFFF
        return state[0]

    def random_range(minimum, maximum):
        fraction = (next_random() >> 8) * (1.0 / 16777216.0)
        return minimum + (maximum - minimum) * fraction

    color, size = styles["particle"]
    for _ in range(256):
        x = random_range(bounds[0] + 0.5, bounds[1] - 0.5)
        y = random_range(0.2, 4.0)
        z = random_range(bounds[2] + 0.5, bounds[3] - 0.5)
        random_range(-0.025, 0.025)
        random_range(0.005, 0.035)
        random_range(-0.025, 0.025)
        next_random()
        add_cube(objects, (x, y, z), size, color, 0.10)
    objects.sort(key=lambda item: item[0][0] + item[0][3] + item[0][2] + item[0][5])
    return bounds, styles["floor"][0], objects


def project(point):
    x, y, z = point
    return ((x - z) * 0.8660254, (x + z) * 0.5 - y)


def cube_faces(bounds, color):
    x0, y0, z0, x1, y1, z1 = bounds
    faces = [
        ([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], 0.55),
        ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 0.75),
        ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], 1.0),
    ]
    return [
        ([project(point) for point in points], tuple(min(255, int(channel * shade)) for channel in color))
        for points, shade in faces
    ]


def set_pixel(image, x, y, color):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        offset = (y * WIDTH + x) * 3
        image[offset:offset + 3] = bytes(color)


def fill_polygon(image, points, color):
    minimum_y = max(0, math.floor(min(point[1] for point in points)))
    maximum_y = min(HEIGHT - 1, math.ceil(max(point[1] for point in points)))
    for y in range(minimum_y, maximum_y + 1):
        intersections = []
        for index, first in enumerate(points):
            second = points[(index + 1) % len(points)]
            x1, y1 = first
            x2, y2 = second
            if (y1 <= y < y2) or (y2 <= y < y1):
                intersections.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        intersections.sort()
        for index in range(0, len(intersections) - 1, 2):
            start = max(0, math.ceil(intersections[index]))
            end = min(WIDTH - 1, math.floor(intersections[index + 1]))
            for x in range(start, end + 1):
                set_pixel(image, x, y, color)


def draw_text(image, text, y, scale, color):
    width = len(text) * 6 * scale - scale
    start_x = (WIDTH - width) // 2
    for character_index, character in enumerate(text):
        glyph = FONT[character]
        for row_index, row in enumerate(glyph):
            for column_index, value in enumerate(row):
                if value == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            set_pixel(
                                image,
                                start_x + (character_index * 6 + column_index) * scale + dx,
                                y + row_index * scale + dy,
                                color,
                            )


def png_chunk(kind, payload):
    return (
        struct.pack(">I", len(payload))
        + kind
        + payload
        + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    )


def encode_png(image):
    stride = WIDTH * 3
    raw = b"".join(b"\x00" + bytes(image[y * stride:(y + 1) * stride]) for y in range(HEIGHT))
    header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (
        PNG_SIGNATURE
        + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", zlib.compress(raw, 9))
        + png_chunk(b"IEND", b"")
    )


def build_cover(source):
    bounds, floor_color, objects = build_objects(source)
    floor = [project(point) for point in [
        (bounds[0], 0.0, bounds[2]),
        (bounds[1], 0.0, bounds[2]),
        (bounds[1], 0.0, bounds[3]),
        (bounds[0], 0.0, bounds[3]),
    ]]
    faces = [cube_faces(bounds_value, color) for bounds_value, color in objects]
    points = floor + [point for group in faces for face in group for point in face[0]]
    minimum_x = min(point[0] for point in points)
    maximum_x = max(point[0] for point in points)
    minimum_y = min(point[1] for point in points)
    maximum_y = max(point[1] for point in points)
    scale = min(152.0 / (maximum_x - minimum_x), 168.0 / (maximum_y - minimum_y))
    center_x = (minimum_x + maximum_x) * 0.5
    center_y = (minimum_y + maximum_y) * 0.5

    def transform(point):
        return (
            round(80.0 + (point[0] - center_x) * scale),
            round(132.0 + (point[1] - center_y) * scale),
        )

    image = bytearray(bytes((12, 16, 24)) * (WIDTH * HEIGHT))
    fill_polygon(image, [transform(point) for point in floor], tuple(int(channel * 0.8) for channel in floor_color))
    for group in faces:
        for face, color in group:
            fill_polygon(image, [transform(point) for point in face], color)
    draw_text(image, "STOPPORT", 8, 2, (255, 240, 120))
    draw_text(image, "GRFP02", 27, 1, (120, 235, 255))
    draw_text(image, "WII", 212, 1, (235, 75, 160))
    return encode_png(image)


def validate_cover(data):
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("Coveret har ikke PNG-signatur")
    offset = len(PNG_SIGNATURE)
    compressed = []
    dimensions = None
    ended = False
    while offset < len(data):
        if offset + 12 > len(data):
            raise ValueError("Afkortet PNG-blok")
        length = struct.unpack_from(">I", data, offset)[0]
        kind = data[offset + 4:offset + 8]
        end = offset + 12 + length
        if end > len(data):
            raise ValueError("Afkortet PNG-nyttedata")
        payload = data[offset + 8:offset + 8 + length]
        expected_crc = struct.unpack_from(">I", data, offset + 8 + length)[0]
        if zlib.crc32(kind + payload) & 0xFFFFFFFF != expected_crc:
            raise ValueError("PNG-blokkens CRC er ugyldig")
        if kind == b"IHDR":
            dimensions = struct.unpack(">IIBBBBB", payload)
        elif kind == b"IDAT":
            compressed.append(payload)
        elif kind == b"IEND":
            ended = True
        offset = end
    if dimensions != (WIDTH, HEIGHT, 8, 2, 0, 0, 0) or not ended or offset != len(data):
        raise ValueError("Coveret skal være 160x224 RGB PNG med afsluttende IEND")
    raw = zlib.decompress(b"".join(compressed))
    stride = WIDTH * 3
    if len(raw) != (stride + 1) * HEIGHT:
        raise ValueError("PNG'ens rå billeddata har forkert størrelse")
    if any(raw[row * (stride + 1)] != 0 for row in range(HEIGHT)):
        raise ValueError("Coveret bruger uventede PNG-filtre")


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Brug: pak_stopport_cover.py <inputmappe> <outputfil>")
    data = build_cover(Path(sys.argv[1]))
    validate_cover(data)
    destination = Path(sys.argv[2])
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    print(f"Stopportcover: 160x224 RGB PNG, {len(data)} byte")


if __name__ == "__main__":
    main()
