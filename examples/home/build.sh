#!/usr/bin/env bash
# Build the Home example: the HMI plugin (libHome.so -> Home) and its renderer home-qnx, check the plugin's imports
# against the firmware when the firmware is on this machine, stage the plugin folder (default build/Home-package, or
# the folder given).
set -euo pipefail
cd "$(dirname "$0")"
SDK="$(cd ../.. && pwd)"
mkdir -p build
source "$SDK/nbte/c/qnx-build.sh"
qnx_plugin build/Home libHome.so src/home_app.cpp
qnx_exe build/home-qnx src/home.c "$SDK/nbte/c/nbte_screen.c" "$SDK/nbte/c/nbte_overlay.c" \
    "$SDK/nbte/c/nbte_draw.c" "$SDK/nbte/c/nbte_ttf.c"
PYTHONPATH="$SDK" python3 -m nbte.check_symbols --no-probe "$PWD/build/Home" | tail -n 2
OUT=${1:-build/Home-package}
mkdir -p "$OUT"
cp build/Home build/home-qnx res/Home.xml res/Home.manifest res/nbtapp.ini "$OUT/"
chmod 755 "$OUT/Home" "$OUT/home-qnx"
echo "staged in $OUT"
