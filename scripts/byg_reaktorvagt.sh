#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
TOOLS_DIR="$ROOT_DIR/.bygning/vaerktoejer"
TEMPLATE="$ROOT_DIR/.bygning/stopport/skabelon/composing-template"
DIAGNOSTIC=${GRAFIK_DIAGNOSTIC:-0}

case "$DIAGNOSTIC" in
	0)
		BUILD_DIR="$ROOT_DIR/.bygning/reaktorvagt"
		ARTIFACT_DIR="$ROOT_DIR/reaktorvagt/artefakter"
		DISC_ID="GRFP03"
		IOS="53"
		TITLE="reaktorvagt"
		DOL_ARTIFACT="reaktorvagt.dol"
		WBFS_ARTIFACT="reaktorvagt [GRFP03].wbfs"
		;;
	1)
		BUILD_DIR="$ROOT_DIR/.bygning/reaktorvagt-maaling"
		ARTIFACT_DIR="$ROOT_DIR/reaktorvagt/artefakter/diagnostik"
		DISC_ID="GRFP04"
		IOS="58"
		TITLE="reaktorvagt-maaling"
		DOL_ARTIFACT="reaktorvagt-maaling.dol"
		WBFS_ARTIFACT="reaktorvagt-maaling [GRFP04].wbfs"
		;;
	*)
		printf 'GRAFIK_DIAGNOSTIC skal være 0 eller 1.\n' >&2
		exit 2
		;;
esac

if [[ $(uname -s) != Linux || $(uname -m) != x86_64 ]]; then
	printf '%s\n' 'De fastlåste værktøjer kræver Linux x86_64.' >&2
	exit 1
fi

if [[ ! -x "$TOOLS_DIR/devkitPPC/bin/powerpc-eabi-gcc" || ! -d "$TEMPLATE" ]]; then
	printf '%s\n' 'Bygger først den fastlåste fælles værktøjskæde og skabelon.'
	(cd "$ROOT_DIR" && GRAFIK_PACKAGE_ARCHIVE="${GRAFIK_PACKAGE_ARCHIVE:-1}" ./scripts/byg_grafik.sh)
fi

for command_name in python3 make sha256sum; do
	command -v "$command_name" >/dev/null || {
		printf 'Manglende kommando: %s\n' "$command_name" >&2
		exit 1
	}
done

export DEVKITPRO="$TOOLS_DIR"
export DEVKITPPC="$TOOLS_DIR/devkitPPC"
export PATH="$TOOLS_DIR/tools/bin:$DEVKITPPC/bin:$PATH"
WIT="$TOOLS_DIR/wit-v3.05a-r8638-x86_64/bin/wit"

if [[ ! -x "$WIT" ]]; then
	printf 'WIT findes ikke: %s\n' "$WIT" >&2
	exit 1
fi

rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR" "$ARTIFACT_DIR"
if [[ "$DIAGNOSTIC" == 1 ]]; then
	"$ROOT_DIR/scripts/byg_libfat.sh"
	make -C "$ROOT_DIR/reaktorvagt" clean
	python3 - "$ROOT_DIR" "$BUILD_DIR/include/maaling_build.h" <<'PY'
from pathlib import Path
import hashlib
import sys

root = Path(sys.argv[1])
output = Path(sys.argv[2])
paths = []
for directory in (root / "reaktorvagt" / "source", root / "motor"):
    paths.extend(sorted(path for path in directory.iterdir() if path.suffix in (".c", ".h")))
for relative in (
    "program/source/camera.c", "program/source/camera.h",
    "program/source/data.c", "program/source/data.h",
    "program/source/fst.c", "program/source/fst.h",
    "reaktorvagt/Makefile", "reaktorvagt/data/level.txt",
    "reaktorvagt/data/rules.txt", "reaktorvagt/data/graphics.txt",
    "reaktorvagt/data/audio.txt", "scripts/byg_reaktorvagt.sh",
    "scripts/byg_libfat.sh", "scripts/libfat_kilder.tsv",
    "scripts/valider_reaktorvagt_maaling.py",
):
    paths.append(root / relative)
digest = hashlib.sha256()
for path in sorted(paths, key=lambda item: item.relative_to(root).as_posix()):
    relative = path.relative_to(root).as_posix().encode("utf-8")
    data = path.read_bytes()
    digest.update(len(relative).to_bytes(2, "big"))
    digest.update(relative)
    digest.update(len(data).to_bytes(8, "big"))
    digest.update(data)
build_id = digest.hexdigest()[:16]
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(
    "#ifndef REAKTORVAGT_MAALING_BUILD_H\n"
    "#define REAKTORVAGT_MAALING_BUILD_H\n\n"
    f"#define REAKTORVAGT_MAALING_BUILD_ID 0x{build_id}ULL\n\n"
    "#endif\n",
    encoding="ascii",
)
print(f"Reaktorvagt build-ID: {build_id}")
PY
	make -C "$ROOT_DIR/reaktorvagt" all \
		"EXTRA_CFLAGS=-DREAKTORVAGT_DIAGNOSTIC=1 -I$BUILD_DIR/include" \
		EXTRA_CFILES=measurement_export.c \
		EXTRA_LIBS=-lfat
else
	make -C "$ROOT_DIR/reaktorvagt" clean all
fi

DATA_DIR="$BUILD_DIR/data"
DATA_CHECK_DIR="$BUILD_DIR/data-kontrol"
python3 "$ROOT_DIR/scripts/pak_reaktorvagt_data.py" "$ROOT_DIR/reaktorvagt/data" "$DATA_DIR"
python3 "$ROOT_DIR/scripts/pak_reaktorvagt_data.py" "$ROOT_DIR/reaktorvagt/data" "$DATA_CHECK_DIR"
for data_name in level.bin graphics.bin audio.bin; do
	cmp "$DATA_DIR/$data_name" "$DATA_CHECK_DIR/$data_name"
done

CORE_ARCHIVE="$BUILD_DIR/libreaktorvagt_core.a"
CORE_OBJECTS="$BUILD_DIR/core-objects"
mkdir -p "$CORE_OBJECTS"
for object_name in motor.o navigation.o controller_selection.o measurement.o game.o content.o; do
	cp "$ROOT_DIR/reaktorvagt/build/$object_name" "$CORE_OBJECTS/$object_name"
	"$DEVKITPPC/bin/powerpc-eabi-strip" --strip-debug "$CORE_OBJECTS/$object_name"
done
"$DEVKITPPC/bin/powerpc-eabi-ar" rcsD "$CORE_ARCHIVE" \
	"$CORE_OBJECTS/motor.o" \
	"$CORE_OBJECTS/navigation.o" \
	"$CORE_OBJECTS/controller_selection.o" \
	"$CORE_OBJECTS/measurement.o" \
	"$CORE_OBJECTS/game.o" \
	"$CORE_OBJECTS/content.o"

cp -a "$TEMPLATE" "$BUILD_DIR/fst"
cp "$ROOT_DIR/reaktorvagt/reaktorvagt.dol" "$BUILD_DIR/fst/sys/main.dol"
mkdir -p "$BUILD_DIR/fst/files/reaktorvagt"
for data_name in level.bin graphics.bin audio.bin; do
	cp "$DATA_DIR/$data_name" "$BUILD_DIR/fst/files/reaktorvagt/$data_name"
done

BASIS="$BUILD_DIR/reaktorvagt-ios21.wbfs"
BASIS_EXTRACTION="$BUILD_DIR/ios21-udpakning"
IOS_IMAGE="$BUILD_DIR/reaktorvagt-ios$IOS.wbfs"
COMPOSE_IOS="$BUILD_DIR/compose-ios$IOS"
COMPOSE_KEY="$BUILD_DIR/compose-key"
OUTPUT="$BUILD_DIR/reaktorvagt.wbfs"
EXTRACTION="$BUILD_DIR/udpakning"

"$WIT" copy --overwrite --id "$DISC_ID" --name "$TITLE" --region EUROPE \
	"$BUILD_DIR/fst" "$BASIS"
"$WIT" verify "$BASIS"
mkdir -p "$BASIS_EXTRACTION"
"$WIT" extract --overwrite "$BASIS" "$BASIS_EXTRACTION"
mkdir -p "$COMPOSE_IOS"
cp -a "$BASIS_EXTRACTION/." "$COMPOSE_IOS/"
rm -f -- "$COMPOSE_IOS/setup.bat" "$COMPOSE_IOS/setup.sh" "$COMPOSE_IOS/setup.txt"
python3 - "$COMPOSE_IOS/tmd.bin" "$COMPOSE_IOS/ticket.bin" "$IOS" <<'PY'
from pathlib import Path
import struct
import sys

tmd_path = Path(sys.argv[1])
ticket_path = Path(sys.argv[2])
ios = int(sys.argv[3])
tmd = bytearray(tmd_path.read_bytes())
ticket = ticket_path.read_bytes()
if struct.unpack_from(">I", tmd, 0)[0] != 0x10001:
    raise ValueError("Uventet TMDsignaturtype")
if tmd[0x184:0x18C] != struct.pack(">II", 1, 21):
    raise ValueError("Basisfilen har ikke TMDsystemversion IOS 21")
if len(ticket) < 0x24E or ticket[0x1F1] != 151:
    raise ValueError("Basisfilen har ikke common_key_index 151")
struct.pack_into(">II", tmd, 0x184, 1, ios)
tmd_path.write_bytes(tmd)
PY
"$WIT" copy --overwrite "$COMPOSE_IOS" "$IOS_IMAGE"
"$WIT" verify "$IOS_IMAGE"
mkdir -p "$COMPOSE_KEY"
"$WIT" extract --overwrite "$IOS_IMAGE" "$COMPOSE_KEY"
rm -f -- "$COMPOSE_KEY/setup.bat" "$COMPOSE_KEY/setup.sh" "$COMPOSE_KEY/setup.txt"
"$WIT" copy --overwrite --common-key 0 "$COMPOSE_KEY" "$OUTPUT"
"$WIT" verify "$OUTPUT"
mkdir -p "$EXTRACTION"
"$WIT" extract --overwrite "$OUTPUT" "$EXTRACTION"
python3 "$ROOT_DIR/scripts/valider_reaktorvagt_fst.py" \
	--fst "$EXTRACTION/sys/fst.bin" \
	--udpakning "$EXTRACTION" \
	--data "$DATA_DIR" \
	--id "$DISC_ID"
python3 "$ROOT_DIR/scripts/valider_artefakter.py" \
	--dol "$ROOT_DIR/reaktorvagt/reaktorvagt.dol" \
	--wbfs "$OUTPUT" \
	--udpakning "$EXTRACTION" \
	--skabelon "$BUILD_DIR/fst" \
	--basis-udpakning "$BASIS_EXTRACTION" \
	--id "$DISC_ID" \
	--titel "$TITLE" \
	--region EUROPE \
	--ios "$IOS" \
	--common-key 0
"$WIT" dump -lll "$OUTPUT" | grep -E 'DATA 0[[:space:]]+f800000[[:space:]]' >/dev/null

cp "$ROOT_DIR/reaktorvagt/reaktorvagt.dol" "$ARTIFACT_DIR/$DOL_ARTIFACT"
cp "$CORE_ARCHIVE" "$ARTIFACT_DIR/libreaktorvagt_core.a"
cp --sparse=always "$OUTPUT" "$ARTIFACT_DIR/$WBFS_ARTIFACT"
(
	cd "$ARTIFACT_DIR"
	sha256sum "$DOL_ARTIFACT" "$WBFS_ARTIFACT" libreaktorvagt_core.a > SHA256SUMS
)
make -C "$ROOT_DIR/reaktorvagt" clean
printf 'ReaktorvagtIOS: %s\n' "$IOS"
printf 'ReaktorvagtDOL: %s\n' "$ARTIFACT_DIR/$DOL_ARTIFACT"
printf 'ReaktorvagtWBFS: %s\n' "$ARTIFACT_DIR/$WBFS_ARTIFACT"
printf 'Kernearkiv: %s\n' "$ARTIFACT_DIR/libreaktorvagt_core.a"
cat "$ARTIFACT_DIR/SHA256SUMS"
