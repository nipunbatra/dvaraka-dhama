#!/bin/bash
# tools/ss.sh <set> <WxH> shots... : screenshots plus a contact sheet in build_logs/shots/<set>
cd "$(dirname "$0")/.."; o=build_logs/shots/$1; wh=$2; shift 2; mkdir -p $o; node tools/shot.mjs $o $wh "$@" 2>&1 | tail -30; f=(); for s in "$@"; do f+=("$o/${s%%:*}.jpg"); done; uv run -q --with pillow python tools/contact.py $o/_sheet.jpg ${CW:-1000} "${f[@]}"
