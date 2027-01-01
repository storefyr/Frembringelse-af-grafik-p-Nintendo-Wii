#!/usr/bin/env python3
import argparse
import hashlib
import re
import struct
import sys
import zipfile
from pathlib import Path

FORMAT = "tmdeksport-1"
CURRENT_FORMAT = "tmdeksport-2"
DIRECTORY_REGEX = re.compile(r"tmdeksport-(\d{4})")
SIGNATURE_SIZES = {0x10000: 576, 0x10001: 320, 0x10002: 128}
LEGACY_TITLES = {
    "uneo-00010001554e454f": (0x00010001554E454F, "UNEO"),
    "ios-00000058": (0x0000000100000038, "IOS56"),
    "ios-000000de": (0x00000001000000DE, "IOS222"),
    "ios-000000df": (0x00000001000000DF, "IOS223"),
    "ios-000000f9": (0x00000001000000F9, "IOS249"),
    "ios-000000fa": (0x00000001000000FA, "IOS250"),
}
TITLES = {
    "uneo-00010001554e454f": (0x00010001554E454F, "UNEO"),
    "ios-0000003a": (0x000000010000003A, "IOS58"),
    "ios-000000de": (0x00000001000000DE, "IOS222"),
    "ios-000000df": (0x00000001000000DF, "IOS223"),
    "ios-000000f9": (0x00000001000000F9, "IOS249"),
    "ios-000000fa": (0x00000001000000FA, "IOS250"),
}
TITLE_DEFINITIONS = {**LEGACY_TITLES, **TITLES}
FORMAT_DEFINITIONS = {FORMAT: LEGACY_TITLES, CURRENT_FORMAT: TITLES}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def u16(data, offset):
    return struct.unpack_from(">H", data, offset)[0]


def u32(data, offset):
    return struct.unpack_from(">I", data, offset)[0]


def u64(data, offset):
    return struct.unpack_from(">Q", data, offset)[0]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def parse_tmd(data, expected_title_id):
    require(len(data) >= 4, "TMD-filen er kortere end signaturfeltet")
    signature = u32(data, 0)
    require(signature in SIGNATURE_SIZES, f"Ukendt TMD-signatur: {signature:08X}")
    header = SIGNATURE_SIZES[signature]
    require(len(data) >= header + 0xA4, "TMD-headeren er trunkeret")
    count = u16(data, header + 0x9E)
    require(count <= 512, f"For mange TMD-indholdsposter: {count}")
    expected_size = header + 0xA4 + count * 36
    require(len(data) == expected_size,
        f"TMD-størrelsen er {len(data)}, men {expected_size} blev forventet")
    title_id = u64(data, header + 0x4C)
    require(title_id == expected_title_id,
        f"Title-ID {title_id:016X} afviger fra {expected_title_id:016X}")
    boot_index = u16(data, header + 0xA0)
    require(count > 0 and boot_index < count, "TMD'ets bootindex er ugyldigt")
    contents = []
    for index in range(count):
        offset = header + 0xA4 + index * 36
        contents.append({
            "id": u32(data, offset),
            "index": u16(data, offset + 4),
            "type": u16(data, offset + 6),
            "size": u64(data, offset + 8),
            "sha1": data[offset + 16:offset + 36].hex(),
        })
    return {
        "signature": signature,
        "header_size": header,
        "version": data[header + 0x40],
        "title_id": title_id,
        "title_version": u16(data, header + 0x9C),
        "content_count": count,
        "boot_index": boot_index,
        "contents": contents,
    }


def parse_manifest(data, export_directory):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("RESULTAT.tsv er ikke UTF-8") from error
    require(text.endswith("\n"), "RESULTAT.tsv mangler afsluttende linjeskift")
    lines = text.splitlines()
    require(lines and all(lines), "RESULTAT.tsv indeholder tomme linjer")
    header = {}
    titles = {}
    complete = None
    for line in lines:
        fields = line.split("\t")
        if fields[0] == "title":
            require(len(fields) == 7, f"Ugyldig titellinje: {line}")
            _, name, title_id, status, result, size, filename = fields
            require(name in TITLE_DEFINITIONS, f"Ukendt titel i manifestet: {name}")
            require(name not in titles, f"Dubleret titel i manifestet: {name}")
            expected_id, _ = TITLE_DEFINITIONS[name]
            require(title_id == f"{expected_id:016X}", f"Forkert title-ID for {name}")
            require(status in ("OK", "FEJL"), f"Ukendt status for {name}: {status}")
            result_value = int(result, 10)
            size_value = int(size, 10)
            if status == "OK":
                require(result_value == 0 and size_value > 0, f"Ugyldigt OK-resultat for {name}")
                require(filename == f"{name}.tmd", f"Forkert filnavn for {name}")
            else:
                require(result_value < 0 and size_value == 0 and filename == "-",
                    f"Ugyldigt fejlresultat for {name}")
            titles[name] = {
                "status": status,
                "result": result_value,
                "size": size_value,
                "filename": filename,
            }
        else:
            require(len(fields) == 2, f"Ugyldig manifestlinje: {line}")
            key, value = fields
            if key == "complete":
                require(complete is None, "Dubleret complete-felt")
                complete = value
            else:
                require(key in ("format", "directory", "active_ios", "active_revision"),
                    f"Ukendt manifestfelt: {key}")
                require(key not in header, f"Dubleret manifestfelt: {key}")
                header[key] = value
    format_name = header.get("format")
    require(format_name in FORMAT_DEFINITIONS, "Ukendt TMDeksport-format")
    definitions = FORMAT_DEFINITIONS[format_name]
    require(header.get("directory") == export_directory.name, "Mappenavnet afviger fra manifestet")
    require(all(key in header for key in ("active_ios", "active_revision")),
        "Aktiv IOS eller revision mangler i manifestet")
    active_ios = int(header["active_ios"], 10)
    active_revision = int(header["active_revision"], 10)
    require(0 < active_ios <= 255 and active_revision > 0, "Aktiv IOS eller revision er ugyldig")
    require(complete == f"{len(definitions)}/{len(definitions)}", "Eksporten er ikke komplet")
    require(set(titles) == set(definitions), "Manifestet mangler eller har ekstra titler")
    for name, title in titles.items():
        require(title["status"] == "OK", f"Eksporten af {name} fejlede: {title['result']}")
    return {
        "format": format_name,
        "definitions": definitions,
        "active_ios": active_ios,
        "active_revision": active_revision,
        "titles": titles,
    }


def find_export_directory(media):
    candidates = []
    for child in media.iterdir():
        match = DIRECTORY_REGEX.fullmatch(child.name)
        if match and child.is_dir() and not child.is_symlink():
            candidates.append((int(match.group(1)), child))
    require(candidates, "Ingen tmdeksport-mapper blev fundet")
    candidates.sort(key=lambda item: item[0])
    return candidates[-1][1]


def regular_file(directory, name):
    path = directory / name
    require(path.is_file() and not path.is_symlink(), f"Filen mangler eller er et symlink: {name}")
    require(path.resolve().parent == directory.resolve(), f"Filen peger uden for eksportmappen: {name}")
    return path


def report_markdown(export_directory, manifest, parsed):
    lines = [
        "# TMDeksport-resultat",
        "",
        f"Mappe: `{export_directory.name}`  ",
        f"Aktiv IOS: {manifest['active_ios']}  ",
        f"Aktiv revision: {manifest['active_revision']}",
        "",
        "Rå TMD-filer er valideret strukturelt og med SHA256. cIOS-base og USB-funktion kræver separat sammenligning og er ikke bevist af eksporten alene.",
        "",
    ]
    for name, (expected_id, label) in manifest["definitions"].items():
        result = parsed[name]
        lines.extend([
            f"## {label}",
            "",
            f"Title-ID: `{expected_id:016X}`  ",
            f"Signatur: `{result['signature']:08X}`  ",
            f"Headerstørrelse: {result['header_size']} byte  ",
            f"Version: `{result['title_version']:04X}` ({result['title_version']})  ",
            f"Indholdsposter: {result['content_count']}  ",
            f"Bootindex: {result['boot_index']}  ",
            f"Første størrelse: {result['contents'][0]['size']} byte  ",
            f"Fil-SHA256: `{result['sha256']}`",
            "",
            "| ID | Index | Type | Størrelse | SHA1 |",
            "|---:|---:|---:|---:|---|",
        ])
        for content in result["contents"]:
            lines.append(
                f"| {content['id']:08X} | {content['index']} | {content['type']:04X} | "
                f"{content['size']} | `{content['sha1']}` |"
            )
        lines.append("")
    return "\n".join(lines)


def create_package(media, output):
    media = media.expanduser().resolve()
    require(media.is_dir(), f"Mediet findes ikke: {media}")
    export_directory = find_export_directory(media)
    require(export_directory.resolve().parent == media, "Eksportmappen peger uden for mediet")
    manifest_path = regular_file(export_directory, "RESULTAT.tsv")
    manifest_data = manifest_path.read_bytes()
    manifest = parse_manifest(manifest_data, export_directory)
    parsed = {}
    checksum_lines = []
    for name, (expected_id, _) in manifest["definitions"].items():
        title = manifest["titles"][name]
        path = regular_file(export_directory, title["filename"])
        data = path.read_bytes()
        require(len(data) == title["size"], f"Filstørrelsen for {name} afviger fra manifestet")
        result = parse_tmd(data, expected_id)
        result["sha256"] = sha256(data)
        result["data"] = data
        parsed[name] = result
        checksum_lines.append(f"{result['sha256']}  {title['filename']}")
    report = report_markdown(export_directory, manifest, parsed).encode("utf-8")
    checksum_lines.append(f"{sha256(manifest_data)}  RESULTAT.tsv")
    checksum_lines.append(f"{sha256(report)}  RESULTAT.md")
    checksums = ("\n".join(checksum_lines) + "\n").encode("ascii")
    output = output.expanduser()
    require(not output.is_symlink(), f"Outputfilen må ikke være et symlink: {output}")
    output = output.resolve()
    require(output.parent.is_dir(), f"Outputmappen findes ikke: {output.parent}")
    require(not output.exists(), f"Outputfilen findes allerede: {output}")
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as package:
        for name in manifest["definitions"]:
            title = manifest["titles"][name]
            filename = title["filename"]
            package.writestr(f"{export_directory.name}/{filename}", parsed[name]["data"])
        package.writestr(f"{export_directory.name}/RESULTAT.tsv", manifest_data)
        package.writestr(f"{export_directory.name}/RESULTAT.md", report)
        package.writestr(f"{export_directory.name}/SHA256SUMS", checksums)
    return export_directory, manifest, parsed, output


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validér og pak en TMDeksport til upload")
    parser.add_argument("--medie", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        export_directory, manifest, parsed, output = create_package(args.medie, args.output)
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as error:
        print(f"Fejl: {error}", file=sys.stderr)
        return 1
    ios249 = parsed["ios-000000f9"]
    print("TMDeksport-pakke: OK")
    print(f"Mappe: {export_directory}")
    print(f"Aktiv IOS: {manifest['active_ios']} revision {manifest['active_revision']}")
    print(f"IOS249: version {ios249['title_version']:04X}, {ios249['content_count']} poster, boot {ios249['boot_index']}")
    print(f"Pakke: {output}")
    print(f"Pakke-SHA256: {sha256(output.read_bytes())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
