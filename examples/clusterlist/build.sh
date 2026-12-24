#!/usr/bin/env bash
# Build the ClusterList example: the HMI plugin (libClusterList.so -> ClusterList), check its imports
# against the firmware when it is on this machine, stage the plugin folder
# (default build/ClusterList-package, or the folder given).
set -euo pipefail
cd "$(dirname "$0")"
SDK="$(cd ../.. && pwd)"
mkdir -p build
source "$SDK/nbte/c/qnx-build.sh"
SRC="$SDK/native/hudsend/src"
# The service broker needs libsocket loaded by the executable.
QNX_LINK_SOCKET=1 qnx_exe build/hudsend "$SRC/hudsend.c" "$SRC/main.c"
qnx_plugin build/ClusterList libClusterList.so src/clusterlist_app.cpp
PYTHONPATH="$SDK" python3 -m nbte.check_symbols --no-probe "$PWD/build/ClusterList" | tail -n 2
OUT=${1:-build/ClusterList-package}
mkdir -p "$OUT"
cp build/ClusterList build/hudsend res/ClusterList.xml res/ClusterList.manifest res/nbtapp.ini "$OUT/"
chmod 755 "$OUT/ClusterList" "$OUT/hudsend"
echo "staged in $OUT"
