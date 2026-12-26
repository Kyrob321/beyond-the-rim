#!/bin/sh
# sculpt heads and clothes at the same time, then put everybody together
cd "$(dirname "$0")/.."; BL=/Applications/Blender.app/Contents/MacOS/Blender
for k in heads clothes; do ONLY=$k $BL -b --factory-startup -P blender/people.py >/tmp/btr-$k.log 2>&1 & done; wait
grep -hE "Error|line [0-9]+" /tmp/btr-heads.log /tmp/btr-clothes.log
$BL -b --factory-startup -P blender/people.py 2>&1 | grep -E "Error|line [0-9]+|PEOPLE|\{"
