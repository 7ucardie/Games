#!/bin/bash
# Builds what you see and hear in The Crypt again: everything that comes down (things), the wall of bones (bones), the wall around the shaft with its candlelight (wall), and the sounds (sound).
# Give a name to build only that: tools/crypt/make.sh things | bones | wall | sound
# Needs: Python with numpy, scipy, numba, pillow, scikit-image and embreex, the font Cardo, ffmpeg, and Node with meshoptimizer. The wall also needs the surfaces of the cellar: first run tools/cellar/make.sh tex with the same WORK.
set -e
cd "$(dirname "$0")"; PY=${PYTHON:-python3}; OUT=../../the-crypt; W=${WORK:-work}; mkdir -p $W/tex $OUT/tex $OUT/sound
for part in ${@:-things bones wall sound}; do case $part in
 things) $PY bake.py $W/things; node ../count/pack.mjs $W/things/parts $OUT/things.bin; cp $W/things/*.webp $OUT/tex/;;
 bones) $PY ossuary.py $W/tex; cp $W/tex/bones*.webp $OUT/tex/;;
 wall) [ -f $W/tex/wall.npy ] && [ -f $W/tex/brick.npy ] || $PY ../cellar/stone.py $W/tex wall brick; [ -f $W/tex/bones.npy ] || $PY ossuary.py $W/tex; $PY wall.py $W/tex $W/wall; node ../count/pack.mjs $W/wall/parts $OUT/wall.bin;;
 sound) $PY sound.py $OUT/sound;;
esac; done
[ -n "$WORK" ] || rm -rf work; rm -rf __pycache__ ../cellar/__pycache__
