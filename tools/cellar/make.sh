#!/bin/bash
# Builds what you see in The Cellar Below again: the surfaces (tex/), every room (wine.bin, coal.bin) and the lantern in your hand (lamp.bin).
# Give a name to build only that: tools/cellar/make.sh tex | wine | coal | lamp
# Needs: Python with numpy, scipy, numba, pillow and embreex; Node with meshoptimizer; for the hand also scikit-image and a clone of
# github.com/makehumancommunity/makehuman (its bodies are CC0, free for any use): MAKEHUMAN=/path/to/clone tools/cellar/make.sh
set -e
cd "$(dirname "$0")"; PY=${PYTHON:-python3}; OUT=../../the-cellar-below; W=${WORK:-work}
for part in ${@:-tex wine coal lamp}; do case $part in
 tex) $PY stone.py $W/tex wall brick floor trim oak iron moon coal; cp $W/tex/*.webp $OUT/tex/;;
 lamp) $PY lamp.py $W/lamp; node ../count/pack.mjs $W/lamp/parts $OUT/lamp.bin;;
 *) [ -f $W/tex/coal.npy ] || $PY stone.py $W/tex wall coal; $PY room.py $part $W/tex $W/$part; node ../count/pack.mjs $W/$part/parts $OUT/$part.bin;;
esac; done
[ -n "$WORK" ] || rm -rf work; rm -rf __pycache__
