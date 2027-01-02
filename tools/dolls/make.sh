#!/bin/bash
# Builds everything that stands in The Doll's House again. Give a name to build only that: tools/dolls/make.sh dolls | things | room | sound
# Needs: Python with numpy, scipy, numba, scikit-image, pillow and embreex, ffmpeg, Node with meshoptimizer,
# and a clone of github.com/makehumancommunity/makehuman for the bodies of the dolls (CC0): MAKEHUMAN=/path/to/clone tools/dolls/make.sh
# The sounds come from real recordings: tools/sound/dolls.py, and the child from tools/sound/say.py child (see docs/sounds.md).
set -e
cd "$(dirname "$0")"; PY=${PYTHON:-python3}; OUT=../../the-dolls-house; W=${WORK:-work}; mkdir -p $W $OUT/cast $OUT/sound
for part in ${@:-dolls things room}; do case $part in
 dolls) $PY cast.py $W/dolls $DOLLS; node ../cast/pack.mjs $W/dolls/cast $OUT/cast; node ../count/pack.mjs $W/dolls/faces $OUT/cast/faces.bin; cp $W/dolls/faces/*.webp $OUT/cast/;;
 room) [ -f $W/tex/wall.npy ] && [ -f $W/tex/brick.npy ] || $PY ../cellar/stone.py $W/tex wall brick; [ -f $W/tex/bones.npy ] || $PY ../crypt/ossuary.py $W/tex; $PY nursery.py $W/tex $W/room ${RAYS:-192}; node ../count/pack.mjs $W/room/parts $OUT/room.bin;;
 things) $PY things.py $W/things; node ../cast/pack.mjs $W/things $OUT/cast;;
 sound) $PY ../sound/dolls.py;;
esac; done
[ -n "$WORK" ] || rm -rf work; rm -rf __pycache__ ../cast/__pycache__ ../count/__pycache__ ../cellar/__pycache__ ../family/__pycache__
