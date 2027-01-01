#!/usr/bin/env bash
# build.sh WORK: get HerculeX and build it twice, as it is (WORK/old) and with the patch (WORK/new).
# Needs git, gcc, pkg-config and HerculeX's own build libraries (see README.md).
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
commit=c1fe85f73371fb6f9c4eab254bbe1e91dc6d7f5b
mkdir -p "$1"
cd "$1"
[ -d old ] || git clone -q https://github.com/adambetka2/HerculeX old
git -C old checkout -q "$commit"
if [ ! -d new ]; then
    git clone -q old new
    git -C new checkout -q "$commit"
    git -C new apply "$here/faster-herculex.patch"
fi
for side in old new; do
    (cd "$side" && bash unroll/build.sh)
done
