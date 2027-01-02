#!/bin/bash
# Builds what you see and hear on The Spook Ride again: the whole track with everything along it and its light (ride), your hand with the pistol (gun), and the sounds (sound).
# Give a name to build only that: tools/ride/make.sh ride | gun | sound
# Needs: Python with numpy, scipy, numba, pillow, scikit-image and embreex, ffmpeg, and Node with meshoptimizer. The track also needs the surfaces of the cellar and of the crypt: run tools/cellar/make.sh tex and tools/crypt/make.sh bones first, with the same WORK.
# The hand needs a clone of github.com/makehumancommunity/makehuman (its bodies are CC0, free for any use): MAKEHUMAN=/path/to/clone tools/ride/make.sh gun
set -e
cd "$(dirname "$0")"; PY=${PYTHON:-python3}; OUT=../../the-spook-ride; W=${WORK:-work}; mkdir -p $W $OUT/sound
for part in ${@:-ride gun sound}; do case $part in
 ride) [ -f $W/tex/wall.npy ] && [ -f $W/tex/brick.npy ] || $PY ../cellar/stone.py $W/tex wall brick; [ -f $W/tex/bones.npy ] || $PY ../crypt/ossuary.py $W/tex; $PY ride.py $W/tex $W/ride; node ../count/pack.mjs $W/ride/parts $OUT/ride.bin;;
 gun) $PY fist.py $W/gun; node ../count/pack.mjs $W/gun/parts $OUT/gun.bin;;
 sound) $PY sound.py $OUT/sound;;
esac; done
[ -n "$WORK" ] || rm -rf work; rm -rf __pycache__ ../cellar/__pycache__ ../crypt/__pycache__ ../hand/__pycache__ ../count/__pycache__ ../cast/__pycache__
