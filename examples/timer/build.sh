#!/usr/bin/env bash
# Build the Timer example: the HMI plugin (libTimer.so -> Timer), check its imports against the firmware when
# the firmware is on this machine, stage the plugin folder (default build/Timer-package, or the folder given).
set -euo pipefail
cd "$(dirname "$0")"
SDK="$(cd ../.. && pwd)"
mkdir -p build
source "$SDK/nbte/c/qnx-build.sh"
qnx_plugin build/Timer libTimer.so src/timer_app.cpp
PYTHONPATH="$SDK" python3 -m nbte.check_symbols --no-probe "$PWD/build/Timer" | tail -n 2
OUT=${1:-build/Timer-package}
mkdir -p "$OUT"
cp build/Timer res/Timer.xml res/Timer.manifest res/nbtapp.ini "$OUT/"
chmod 755 "$OUT/Timer"
echo "staged in $OUT"
