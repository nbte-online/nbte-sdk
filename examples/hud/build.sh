#!/usr/bin/env bash
# Build the Hud example: the HMI plugin (libHud.so -> Hud), check its imports against the firmware when
# the firmware is on this machine, stage the plugin folder (default build/Hud-package, or the folder given).
set -euo pipefail
cd "$(dirname "$0")"
SDK="$(cd ../.. && pwd)"
mkdir -p build
source "$SDK/nbte/c/qnx-build.sh"
SRC="$SDK/native/hudsend/src"
# The service broker needs libsocket loaded by the executable.
QNX_LINK_SOCKET=1 qnx_exe build/hudsend "$SRC/hudsend.c" "$SRC/main.c"
qnx_plugin build/Hud libHud.so src/hud_app.cpp
PYTHONPATH="$SDK" python3 -m nbte.check_symbols --no-probe "$PWD/build/Hud" | tail -n 2
OUT=${1:-build/Hud-package}
mkdir -p "$OUT"
cp build/Hud build/hudsend res/Hud.xml res/Hud.manifest res/nbtapp.ini "$OUT/"
chmod 755 "$OUT/Hud" "$OUT/hudsend"
echo "staged in $OUT"
