#!/bin/bash
# Builds what you see and hear on The Ghost Train again: every piece of tunnel with its light, the wagon, what hangs in the way and the train (train), your hands around the bar (hands), and the sounds (sound).
# Give a name to build only that: tools/train/make.sh train | hands | sound
# Needs: Python with numpy, scipy, numba, pillow, scikit-image and embreex, ffmpeg, and Node with meshoptimizer. The tunnels also need the surfaces of the cellar and of the crypt: run tools/cellar/make.sh tex and tools/crypt/make.sh bones first, with the same WORK.
# The hands need a clone of github.com/makehumancommunity/makehuman (its bodies are CC0, free for any use): MAKEHUMAN=/path/to/clone tools/train/make.sh hands
set -e
cd "$(dirname "$0")"; PY=${PYTHON:-python3}; OUT=../../the-ghost-train; W=${WORK:-work}; mkdir -p $W $OUT/sound
for part in ${@:-train hands sound}; do case $part in
 train) [ -f $W/tex/wall.npy ] && [ -f $W/tex/brick.npy ] || $PY ../cellar/stone.py $W/tex wall brick; [ -f $W/tex/bones.npy ] || $PY ../crypt/ossuary.py $W/tex; $PY train.py $W/tex $W/train 192; node ../count/pack.mjs $W/train/parts $OUT/train.bin;;
 hands) $PY bar.py $W/bar; node ../count/pack.mjs $W/bar/parts $OUT/hands.bin;;
 sound) $PY sound.py $OUT/sound;;
esac; done
[ -n "$WORK" ] || rm -rf work; rm -rf __pycache__ ../ride/__pycache__ ../cellar/__pycache__ ../crypt/__pycache__ ../hand/__pycache__ ../count/__pycache__ ../cast/__pycache__
