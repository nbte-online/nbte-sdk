#!/usr/bin/env bash
# Build the Attention plugin (libAttention.so -> Attention), check its imports against the firmware when
# the firmware is on this machine, stage the plugin folder (default build/Attention-package, or the folder given).
set -euo pipefail
cd "$(dirname "$0")"
SDK="$(cd ../.. && pwd)"
mkdir -p build
source "$SDK/nbte/c/qnx-build.sh"
qnx_plugin build/Attention libAttention.so src/attention_app.cpp
PYTHONPATH="$SDK" python3 -m nbte.check_symbols --no-probe "$PWD/build/Attention" | tail -n 2
OUT=${1:-build/Attention-package}
mkdir -p "$OUT"
cp build/Attention res/Attention.xml res/Attention.manifest res/nbtapp.ini "$OUT/"
chmod 755 "$OUT/Attention"
echo "staged in $OUT"
