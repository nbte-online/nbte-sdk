#!/usr/bin/env bash
# Build the Bus example: the HMI plugin (libBus.so -> Bus), check its imports against the firmware when
# the firmware is on this machine, stage the plugin folder (default build/Bus-package, or the folder given).
set -euo pipefail
cd "$(dirname "$0")"
SDK="$(cd ../.. && pwd)"
mkdir -p build
source "$SDK/nbte/c/qnx-build.sh"
qnx_exe build/busd src/busd.c
qnx_plugin build/Bus libBus.so src/bus_app.cpp
PYTHONPATH="$SDK" python3 -m nbte.check_symbols --no-probe "$PWD/build/Bus" | tail -n 2
OUT=${1:-build/Bus-package}
mkdir -p "$OUT"
cp build/Bus build/busd res/Bus.xml res/Bus.manifest res/nbtapp.ini "$OUT/"
chmod 755 "$OUT/Bus" "$OUT/busd"
echo "staged in $OUT"
