#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
TOOLS_DIR="$ROOT_DIR/.bygning/vaerktoejer"
MANIFEST="$ROOT_DIR/scripts/libfat_kilder.tsv"
COMMIT="154f7829d43421754085877d533d66743d42619a"

for command_name in curl make sha256sum; do
	command -v "$command_name" >/dev/null || {
		printf 'Manglende kommando: %s\n' "$command_name" >&2
		exit 1
	}
done

if [[ ! -x "$TOOLS_DIR/devkitPPC/bin/powerpc-eabi-gcc" ]]; then
	printf 'devkitPPC findes ikke under %s\n' "$TOOLS_DIR" >&2
	exit 1
fi

TEMP_DIR=$(mktemp -d "$ROOT_DIR/.bygning/libfat-kilde-XXXXXX")
trap 'rm -rf "$TEMP_DIR"' EXIT
count=0
while IFS=$'\t' read -r path expected; do
	[[ -n "$path" && "$path" != /* && "$path" != *..* ]] || {
		printf 'Ugyldig libfat-sti: %s\n' "$path" >&2
		exit 1
	}
	mkdir -p "$TEMP_DIR/$(dirname "$path")"
	curl -fsSL --connect-timeout 20 --max-time 120 \
		"https://raw.githubusercontent.com/devkitPro/libfat/$COMMIT/$path" \
		-o "$TEMP_DIR/$path"
	(
		cd "$TEMP_DIR"
		printf '%s  %s\n' "$expected" "$path" | sha256sum -c --status
	)
	count=$((count + 1))
done < "$MANIFEST"

if [[ $count -ne 25 ]]; then
	printf 'Libfatmanifestet skal have 25 filer, ikke %s\n' "$count" >&2
	exit 1
fi

export DEVKITPRO="$TOOLS_DIR"
export DEVKITPPC="$TOOLS_DIR/devkitPPC"
export PATH="$TOOLS_DIR/tools/bin:$DEVKITPPC/bin:$PATH"
make -C "$TEMP_DIR" wii-release
cp "$TEMP_DIR/include/fat.h" "$TOOLS_DIR/libogc/include/fat.h"
cp "$TEMP_DIR/include/libfatversion.h" "$TOOLS_DIR/libogc/include/libfatversion.h"
cp "$TEMP_DIR/libogc/lib/wii/libfat.a" "$TOOLS_DIR/libogc/lib/wii/libfat.a"
printf 'Libfat 1.1.5 fra commit %s: KLAR\n' "$COMMIT"
sha256sum "$TOOLS_DIR/libogc/lib/wii/libfat.a"
