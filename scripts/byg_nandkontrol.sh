#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
TOOLS_DIR="$ROOT_DIR/.bygning/vaerktoejer"
ARTIFACT_DIR="$ROOT_DIR/nandkontrol/artefakter"

if [[ ! -x "$TOOLS_DIR/devkitPPC/bin/powerpc-eabi-gcc" ]]; then
	printf 'Byg først værktøjskæden med GRAFIK_PACKAGE_ARCHIVE=1 ./scripts/byg_grafik.sh\n' >&2
	exit 1
fi

export DEVKITPRO="$TOOLS_DIR"
export DEVKITPPC="$TOOLS_DIR/devkitPPC"
export PATH="$TOOLS_DIR/tools/bin:$DEVKITPPC/bin:$PATH"

make -C "$ROOT_DIR/nandkontrol" clean
make -C "$ROOT_DIR/nandkontrol" all
mkdir -p "$ARTIFACT_DIR"
cp "$ROOT_DIR/nandkontrol/nandkontrol.dol" "$ARTIFACT_DIR/nandkontrol.dol"
cp "$ROOT_DIR/nandkontrol/meta.xml" "$ARTIFACT_DIR/meta.xml"
python3 "$ROOT_DIR/scripts/valider_nandkontrol.py"
(
	cd "$ARTIFACT_DIR"
	sha256sum nandkontrol.dol meta.xml > SHA256SUMS
	sha256sum -c SHA256SUMS
)
