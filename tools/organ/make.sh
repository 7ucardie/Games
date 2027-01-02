#!/bin/bash
# Builds what you see and hear at The Organ again: the organ, its keys and the hall in the mirror with the light of every candle (organ), and the wind, the footsteps and the bellows (sound).
# Give a name to build only that: tools/organ/make.sh organ | sound
# Needs: Python with numpy, scipy, numba, scikit-image and embreex, ffmpeg, and Node with meshoptimizer. The organ also needs the surface of the cellar wall: run tools/cellar/make.sh tex first, with the same WORK.
# The butler who whispers and everybody who snores come from tools/voice.py organ.
set -e
cd "$(dirname "$0")"; PY=${PYTHON:-python3}; OUT=../../the-organ; W=${WORK:-work}; mkdir -p $W $OUT/sound
for part in ${@:-organ sound}; do case $part in
 organ) [ -f $W/tex/wall.npy ] && [ -f $W/tex/brick.npy ] || $PY ../cellar/stone.py $W/tex wall brick; [ -f $W/tex/bones.npy ] || $PY ../crypt/ossuary.py $W/tex; $PY organ.py $W/tex $W/organ 192; node ../count/pack.mjs $W/organ/parts $OUT/organ.bin;;
 sound) $PY sound.py $OUT/sound;;
esac; done
[ -n "$WORK" ] || rm -rf work; rm -rf __pycache__ ../train/__pycache__ ../ride/__pycache__ ../cellar/__pycache__ ../crypt/__pycache__
