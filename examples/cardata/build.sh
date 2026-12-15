#!/usr/bin/env bash
# Build the CarData example: the HMI plugin (libCarData.so -> CarData), check its imports against the firmware when
# the firmware is on this machine, stage the plugin folder (default build/CarData-package, or the folder given).
set -euo pipefail
cd "$(dirname "$0")"
SDK="$(cd ../.. && pwd)"
mkdir -p build
source "$SDK/nbte/c/qnx-build.sh"
qnx_plugin build/CarData libCarData.so src/cardata_app.cpp
PYTHONPATH="$SDK" python3 -m nbte.check_symbols --no-probe "$PWD/build/CarData" | tail -n 2
OUT=${1:-build/CarData-package}
mkdir -p "$OUT"
cp build/CarData res/CarData.xml res/CarData.manifest res/nbtapp.ini "$OUT/"
chmod 755 "$OUT/CarData"
echo "staged in $OUT"
