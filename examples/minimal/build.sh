#!/usr/bin/env bash
# Build the Minimal example: the HMI plugin (libMinimal.so -> Minimal), check its imports against the firmware when
# the firmware is on this machine, stage the plugin folder (default build/Minimal-package, or the folder given).
set -euo pipefail
cd "$(dirname "$0")"
SDK="$(cd ../.. && pwd)"
mkdir -p build
source "$SDK/nbte/c/qnx-build.sh"
qnx_plugin build/Minimal libMinimal.so src/minimal_app.cpp
PYTHONPATH="$SDK" python3 -m nbte.check_symbols --no-probe "$PWD/build/Minimal" | tail -n 2
OUT=${1:-build/Minimal-package}
mkdir -p "$OUT"
cp build/Minimal res/Minimal.xml res/Minimal.manifest res/nbtapp.ini "$OUT/"
chmod 755 "$OUT/Minimal"
echo "staged in $OUT"
