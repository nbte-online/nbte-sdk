#!/usr/bin/env bash
# Build the Image example: the HMI plugin (libImage.so -> Image), check its imports against the firmware when
# the firmware is on this machine, stage the plugin folder (default build/Image-package, or the folder given).
set -euo pipefail
cd "$(dirname "$0")"
SDK="$(cd ../.. && pwd)"
mkdir -p build
source "$SDK/nbte/c/qnx-build.sh"
qnx_plugin build/Image libImage.so src/image_app.cpp "$SDK/nbte/c/nbte_draw.c"
PYTHONPATH="$SDK" python3 -m nbte.check_symbols --no-probe "$PWD/build/Image" | tail -n 2
OUT=${1:-build/Image-package}
mkdir -p "$OUT"
cp build/Image res/Image.xml res/Image.manifest res/nbtapp.ini "$OUT/"
chmod 755 "$OUT/Image"
echo "staged in $OUT"
