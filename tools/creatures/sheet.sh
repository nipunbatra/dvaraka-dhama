#!/bin/sh
# sheet.sh out.png args... : contact sheet with Blender
cd "$(dirname "$0")/../.." && /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P tools/creatures/render_sheet.py -- "$@" 2>&1 | grep -E "SHEET|Error|error|Traceback|line " 
