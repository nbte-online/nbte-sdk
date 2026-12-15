#!/usr/bin/env bash
# Build the Tile example: the HMI plugin (libTile.so -> Tile), check its imports against the firmware when
# the firmware is on this machine, stage the plugin folder (default build/Tile-package, or the folder given) with
# the TextDB / ImageDB archives res/make_db.py writes.
set -euo pipefail
cd "$(dirname "$0")"
SDK="$(cd ../.. && pwd)"
mkdir -p build
source "$SDK/nbte/c/qnx-build.sh"
qnx_plugin build/Tile libTile.so src/tile_app.cpp
PYTHONPATH="$SDK" python3 -m nbte.check_symbols --no-probe "$PWD/build/Tile" | tail -n 2
OUT=${1:-build/Tile-package}
mkdir -p "$OUT"
cp build/Tile res/Tile.xml res/Tile.manifest res/nbtapp.ini "$OUT/"
python3 res/make_db.py "$OUT"
chmod 755 "$OUT/Tile"
echo "staged in $OUT"
