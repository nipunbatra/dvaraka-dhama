#!/bin/bash
cd "$(dirname "$0")/.."; [ $# -eq 0 ] && set -- $(ls assets_raw/*.glb | xargs -n1 basename | sed 's/.glb//')
printf '%s\n' "$@" | xargs -P 14 -n 2 node tools/compress.mjs > build_logs/compress.log 2>&1; grep -iE "error" build_logs/compress.log | head; du -sh public/assets
