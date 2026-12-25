#!/bin/bash
# Rebuild worlds: ./bake.sh ossara quillon ...   (caldrith has its own file)
cd "$(dirname "$0")"; B=/Applications/Blender.app/Contents/MacOS/Blender
for w in "$@"; do if [ $w = caldrith ]; then nice $B -b --factory-startup -P blender/caldrith.py; else nice $B -b --factory-startup -P blender/worlds.py -- $w; fi 2>&1 | grep -E "BAKING|LIGHT|WROTE|Error|error|line " ; echo "$w done $(date +%T)"; done
