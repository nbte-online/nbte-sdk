#!/usr/bin/env bash
# Build the List example: the HMI plugin (libList.so -> List), check its imports against the firmware when
# the firmware is on this machine, stage the plugin folder (default build/List-package, or the folder given).
set -euo pipefail
cd "$(dirname "$0")"
SDK="$(cd ../.. && pwd)"
mkdir -p build
source "$SDK/nbte/c/qnx-build.sh"
qnx_plugin build/List libList.so src/list_app.cpp
PYTHONPATH="$SDK" python3 -m nbte.check_symbols --no-probe "$PWD/build/List" | tail -n 2
OUT=${1:-build/List-package}
mkdir -p "$OUT"
cp build/List res/List.xml res/List.manifest res/nbtapp.ini "$OUT/"
chmod 755 "$OUT/List"
echo "staged in $OUT"
