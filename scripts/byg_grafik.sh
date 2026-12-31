#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
BUILD_ROOT="$ROOT_DIR/.bygning"
BUILD_DIR="$BUILD_ROOT/stopport"
TOOLS_DIR="$BUILD_ROOT/vaerktoejer"
PACKAGE_CACHE=${GRAFIK_PACKAGE_CACHE:-$BUILD_ROOT/pakker}
ARTIFACT_DIR="$ROOT_DIR/artefakter"
USB_PATH=""
DIAGNOSTIC=${GRAFIK_DIAGNOSTIC:-0}

usage() {
	printf 'Brug: %s [--usb-sti MONTERINGSSTI]\n' "$0"
	printf '%s\n' 'Bygger og validerer stopportprogrammet som DOL, WBFS og cover.'
	printf '%s\n' '--usb-sti kopierer WBFS til wbfs med DiscID i filnavnet.'
}

while [[ $# -gt 0 ]]; do
	case "$1" in
		--usb-sti)
			[[ $# -ge 2 ]] || { usage; exit 2; }
			USB_PATH=$2
			shift 2
			;;
		-h|--help)
			usage
			exit 0
			;;
		*)
			printf 'Ukendt argument: %s\n' "$1" >&2
			usage >&2
			exit 2
			;;
	esac
done

if [[ $(uname -s) != Linux || $(uname -m) != x86_64 ]]; then
	printf '%s\n' 'De fastlåste værktøjer kræver Linux x86_64.' >&2
	exit 1
fi

for command_name in curl tar zstd python3 make sha256sum; do
	command -v "$command_name" >/dev/null || {
		printf 'Manglende kommando: %s\n' "$command_name" >&2
		exit 1
	}
done

case "${GRAFIK_PACKAGE_ARCHIVE:-0}" in
	0|1) ;;
	*)
		printf '%s\n' 'GRAFIK_PACKAGE_ARCHIVE skal være 0 eller 1.' >&2
		exit 2
		;;
esac
case "$DIAGNOSTIC" in
	0|1) ;;
	*)
		printf '%s\n' 'GRAFIK_DIAGNOSTIC skal være 0 eller 1.' >&2
		exit 2
		;;
esac
if [[ "${GRAFIK_PACKAGE_ARCHIVE:-0}" == 1 && ! -r "$ROOT_DIR/scripts/pakkearkiv.tsv" ]]; then
	printf 'Pakkearkivet kan ikke læses: %s\n' "$ROOT_DIR/scripts/pakkearkiv.tsv" >&2
	exit 1
fi

if [[ -n "$USB_PATH" ]]; then
	[[ -d "$USB_PATH" ]] || {
		printf 'USBstien er ikke en mappe: %s\n' "$USB_PATH" >&2
		exit 1
	}
	USB_PATH=$(CDPATH= cd -- "$USB_PATH" && pwd)
fi

mkdir -p "$PACKAGE_CACHE"
ANY_BASE=https://pkg.devkitpro.org/packages
LINUX_BASE=https://pkg.devkitpro.org/packages/linux/x86_64
PACKAGES=(
"$LINUX_BASE/devkitppc-binutils-2.45.1-2-linux_x86_64.pkg.tar.zst|devkitppc-binutils-2.45.1-2-linux_x86_64.pkg.tar.zst|d88df32097d70e578cc1d8f9607fbf8f90e1e7c85b8caa25db1e1d19834f3eac"
"$LINUX_BASE/devkitppc-mn10200-binutils-2.24-3-linux_x86_64.pkg.tar.zst|devkitppc-mn10200-binutils-2.24-3-linux_x86_64.pkg.tar.zst|4c2242325db033b250479e0377dd3cc8309877853fa1e347e64cfdbe38f481d6"
"$LINUX_BASE/devkitppc-gcc-15.2.0-7-linux_x86_64.pkg.tar.zst|devkitppc-gcc-15.2.0-7-linux_x86_64.pkg.tar.zst|ff3407235013b0ecd9b9b345f4d24771237d32bad80d8d75b5ebe1226c526d45"
"$ANY_BASE/devkitppc-newlib-4.6.0.20260123-4-any.pkg.tar.zst|devkitppc-newlib-4.6.0.20260123-4-any.pkg.tar.zst|2c5277c6b07a5558c9fd8e631d958c6d7784860aa55f5c320cb51371bc07e21b"
"$ANY_BASE/devkitppc-rules-1.2.1-1-any.pkg.tar.zst|devkitppc-rules-1.2.1-1-any.pkg.tar.zst|0c3394da451c9dfb3b428d9d61b044eb1eafb947b2b5090ff88525f55c785278"
"$ANY_BASE/devkitppc-crtls-2.1.0-1-any.pkg.tar.zst|devkitppc-crtls-2.1.0-1-any.pkg.tar.zst|5a1144d515579eee73bb936ca36a8ea739b00d8cf32af3fa4dda21a039881bcd"
"$LINUX_BASE/general-tools-1.3.1-1-linux_x86_64.pkg.tar.zst|general-tools-1.3.1-1-linux_x86_64.pkg.tar.zst|7811c6621c43f7c13da3792828644ab3b93ff443f983f810e2afec91cac00d25"
"$LINUX_BASE/gamecube-tools-1.0.7-1-linux_x86_64.pkg.tar.zst|gamecube-tools-1.0.7-1-linux_x86_64.pkg.tar.zst|e7dea3d441f3951be336a5b52849bdabf191d7157b765b5b3a603ecf6ba233b4"
"$ANY_BASE/libogc-3.0.4-1-any.pkg.tar.zst|libogc-3.0.4-1-any.pkg.tar.zst|879f48e2686e42c54cb90ce3f9e535bd30fa304dc357bcd900fc129c06d5e584"
"https://wit.wiimm.de/download/wit-v3.05a-r8638-x86_64.tar.gz|wit-v3.05a-r8638-x86_64.tar.gz|df95a14f1b4b2bd95d3111b70c6304e91d4ed3e4c7f72b1ad5306c3616d8933f"
"https://wit.wiimm.de/download/composing-template.zip|composing-template.zip|625c83e694202048076a9f70c44bd12b95f827969ebd008b3e3c5c4763183745"
)

fetch() {
	local url=$1
	local filename=$2
	local expected=$3
	local destination="$PACKAGE_CACHE/$filename"
	local temporary

	if [[ ! -f "$destination" ]]; then
		temporary=$(mktemp "$PACKAGE_CACHE/.hent.XXXXXX")
		printf 'Henter %s\n' "$url"
		if ! curl -fsSL --retry 2 "$url" -o "$temporary"; then
			rm -f "$temporary"
			return 1
		fi
		if ! printf '%s  %s\n' "$expected" "$temporary" | sha256sum -c --status; then
			rm -f "$temporary"
			printf 'SHA256 afviger for %s\n' "$url" >&2
			return 1
		fi
		mv "$temporary" "$destination"
	fi

	if ! printf '%s  %s\n' "$expected" "$destination" | sha256sum -c --status; then
		printf 'Mellemlagret fil har forkert SHA256: %s\n' "$destination" >&2
		return 1
	fi
}

if [[ "${GRAFIK_PACKAGE_ARCHIVE:-0}" == 1 ]]; then
	printf 'Midlertidig tredjepartskilde: %s\n' "$ROOT_DIR/scripts/pakkearkiv.tsv"
fi
for specification in "${PACKAGES[@]}"; do
	IFS='|' read -r url filename expected <<< "$specification"
	if [[ "${GRAFIK_PACKAGE_ARCHIVE:-0}" == 1 && "$filename" == *.pkg.tar.zst ]]; then
		archive_urls=()
		while IFS=$'\t' read -r archive_file archive_url; do
			if [[ "$archive_file" == "$filename" ]]; then
				archive_urls+=("$archive_url")
			fi
		done < "$ROOT_DIR/scripts/pakkearkiv.tsv"
		if [[ ${#archive_urls[@]} -ne 1 ]]; then
			printf 'Pakkearkivet skal have præcist én adresse for %s\n' "$filename" >&2
			exit 1
		fi
		url=${archive_urls[0]}
	fi
	fetch "$url" "$filename" "$expected"
done

rm -rf "$TOOLS_DIR" "$BUILD_DIR"
mkdir -p "$TOOLS_DIR" "$BUILD_DIR" "$ARTIFACT_DIR"

for specification in "${PACKAGES[@]}"; do
	IFS='|' read -r url filename expected <<< "$specification"
	if [[ "$filename" == *.pkg.tar.zst ]]; then
		tar --warning=no-unknown-keyword --zstd -xf "$PACKAGE_CACHE/$filename" \
			-C "$TOOLS_DIR" --strip-components=2
	fi
done

tar -xzf "$PACKAGE_CACHE/wit-v3.05a-r8638-x86_64.tar.gz" -C "$TOOLS_DIR"
python3 - "$PACKAGE_CACHE/composing-template.zip" "$BUILD_DIR/skabelon" <<'PY'
import sys
import zipfile

with zipfile.ZipFile(sys.argv[1]) as archive:
    archive.extractall(sys.argv[2])
PY

export DEVKITPRO="$TOOLS_DIR"
export DEVKITPPC="$TOOLS_DIR/devkitPPC"
export PATH="$TOOLS_DIR/tools/bin:$DEVKITPPC/bin:$PATH"
printf 'Anvender DEVKITPRO=%s\n' "$DEVKITPRO"
powerpc-eabi-gcc --version
export PAGER=cat
WIT="$TOOLS_DIR/wit-v3.05a-r8638-x86_64/bin/wit"

make -C "$ROOT_DIR/program" clean
make -C "$ROOT_DIR/program" all DIAGNOSTIC="$DIAGNOSTIC"

DATA_DIR="$BUILD_DIR/data"
DATA_CHECK_DIR="$BUILD_DIR/data-kontrol"
python3 "$ROOT_DIR/scripts/pak_stopport_data.py" "$ROOT_DIR/program/data" "$DATA_DIR"
python3 "$ROOT_DIR/scripts/pak_stopport_data.py" "$ROOT_DIR/program/data" "$DATA_CHECK_DIR"
for data_name in level.bin graphics.bin audio.bin; do
	cmp "$DATA_DIR/$data_name" "$DATA_CHECK_DIR/$data_name"
done

COVER_ARTIFACT="$ARTIFACT_DIR/GRFP02.png"
COVER_CHECK="$BUILD_DIR/GRFP02-kontrol.png"
python3 "$ROOT_DIR/scripts/pak_stopport_cover.py" "$ROOT_DIR/program/data" "$COVER_ARTIFACT"
python3 "$ROOT_DIR/scripts/pak_stopport_cover.py" "$ROOT_DIR/program/data" "$COVER_CHECK"
cmp "$COVER_ARTIFACT" "$COVER_CHECK"

cp -a "$BUILD_DIR/skabelon/composing-template" "$BUILD_DIR/fst"
cp "$ROOT_DIR/program/stopport.dol" "$BUILD_DIR/fst/sys/main.dol"
mkdir -p "$BUILD_DIR/fst/files/stopport"
for data_name in level.bin graphics.bin audio.bin; do
	cp "$DATA_DIR/$data_name" "$BUILD_DIR/fst/files/stopport/$data_name"
done

build_stopport_wbfs() {
	local source=$1
	local output=$2
	local extraction=$3
	local basis="$BUILD_DIR/stopport-ios21.wbfs"
	local basis_extraction="$BUILD_DIR/ios21-udpakning"
	local ios53="$BUILD_DIR/stopport-ios53.wbfs"
	local compose_ios53="$BUILD_DIR/compose-ios53"
	local compose_key="$BUILD_DIR/compose-key"

	"$WIT" copy --overwrite --id GRFP02 --name stopport --region EUROPE \
		"$source" "$basis"
	"$WIT" verify "$basis"
	mkdir -p "$basis_extraction"
	"$WIT" extract --overwrite "$basis" "$basis_extraction"

	mkdir -p "$compose_ios53"
	cp -a "$basis_extraction/." "$compose_ios53/"
	rm -f -- "$compose_ios53/setup.bat" "$compose_ios53/setup.sh" "$compose_ios53/setup.txt"
	python3 - "$compose_ios53/tmd.bin" "$compose_ios53/ticket.bin" <<'PY'
from pathlib import Path
import struct
import sys

tmd_path = Path(sys.argv[1])
ticket_path = Path(sys.argv[2])
tmd = bytearray(tmd_path.read_bytes())
ticket = ticket_path.read_bytes()
if struct.unpack_from(">I", tmd, 0)[0] != 0x10001:
    raise ValueError("Uventet TMDsignaturtype")
if tmd[0x184:0x18C] != struct.pack(">II", 1, 21):
    raise ValueError("Basisfilen har ikke TMDsystemversion IOS 21")
if len(ticket) < 0x24E or ticket[0x1F1] != 151:
    raise ValueError("Basisfilen har ikke common_key_index 151")
struct.pack_into(">II", tmd, 0x184, 1, 53)
tmd_path.write_bytes(tmd)
PY
	"$WIT" copy --overwrite "$compose_ios53" "$ios53"
	"$WIT" verify "$ios53"
	mkdir -p "$compose_key"
	"$WIT" extract --overwrite "$ios53" "$compose_key"
	rm -f -- "$compose_key/setup.bat" "$compose_key/setup.sh" "$compose_key/setup.txt"
	"$WIT" copy --overwrite --common-key 0 "$compose_key" "$output"
	"$WIT" verify "$output"
	mkdir -p "$extraction"
	"$WIT" extract --overwrite "$output" "$extraction"
	python3 "$ROOT_DIR/scripts/valider_stopport_fst.py" \
		--fst "$extraction/sys/fst.bin" \
		--udpakning "$extraction" \
		--data "$DATA_DIR"
	python3 "$ROOT_DIR/scripts/valider_artefakter.py" \
		--dol "$source/sys/main.dol" \
		--wbfs "$output" \
		--udpakning "$extraction" \
		--skabelon "$source" \
		--basis-udpakning "$basis_extraction" \
		--id GRFP02 \
		--titel stopport \
		--region EUROPE \
		--ios 53 \
		--common-key 0
	"$WIT" dump -lll "$output" | grep -E 'DATA 0[[:space:]]+f800000[[:space:]]' >/dev/null
}

build_stopport_wbfs "$BUILD_DIR/fst" "$BUILD_DIR/stopport.wbfs" "$BUILD_DIR/udpakning"

STOPPORT_ARTIFACT="$ARTIFACT_DIR/stopport [GRFP02].wbfs"
cp "$ROOT_DIR/program/stopport.dol" "$ARTIFACT_DIR/stopport.dol"
cp --sparse=always "$BUILD_DIR/stopport.wbfs" "$STOPPORT_ARTIFACT"
(
	cd "$ARTIFACT_DIR"
	checksum_files=(stopport.dol 'stopport [GRFP02].wbfs' GRFP02.png)
	for legacy_name in grafik.dol 'grafik [GRFP01].wbfs'; do
		if [[ -f "$legacy_name" ]]; then
			checksum_files+=("$legacy_name")
		fi
	done
	sha256sum "${checksum_files[@]}" > SHA256SUMS
)

copy_usb() {
	local source=$1
	local destination=$2

	if [[ -e "$destination" ]] && ! cmp -s "$source" "$destination"; then
		printf 'Afviser overskrivning af en afvigende fil: %s\n' "$destination" >&2
		return 1
	fi
	cp --sparse=always "$source" "$destination"
	cmp "$source" "$destination"
	printf 'USBkopi: %s\n' "$destination"
}

if [[ -n "$USB_PATH" ]]; then
	mkdir -p "$USB_PATH/wbfs"
	copy_usb "$STOPPORT_ARTIFACT" "$USB_PATH/wbfs/stopport [GRFP02].wbfs"
fi

printf 'DOL: %s\n' "$ARTIFACT_DIR/stopport.dol"
printf 'WBFS: %s\n' "$STOPPORT_ARTIFACT"
printf 'Cover: %s\n' "$COVER_ARTIFACT"
cat "$ARTIFACT_DIR/SHA256SUMS"
