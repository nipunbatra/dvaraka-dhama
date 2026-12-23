#!/bin/bash
# usage: tools/build_assets.sh [-j N] name... ; builds each asset in its own Blender process, in parallel
BL="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"; J=10; [ "$1" = "-j" ] && { J=$2; shift 2; }
cd "$(dirname "$0")/.."; mkdir -p build_logs
[ $# -eq 0 ] && set -- $(grep -A1 '^@asset' blender/arch.py | sed -n 's/^def \([a-z_]*\)(b).*/\1/p')
printf '%s\n' "$@" | xargs -P "$J" -I{} bash -c '"$0" -b --factory-startup -P blender/arch.py -- {} > build_logs/{}.log 2>&1; grep -E "tris|exported|Error|line [0-9]+, in| s$" build_logs/{}.log | grep -v "arch.py\", line 7" | sed "s/^/[{}] /"' "$BL"
