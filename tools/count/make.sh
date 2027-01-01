#!/bin/bash
# Builds the Count again: his body, clothes and hair (the-counts-chess/count.bin) and his skin (four pictures).
# Needs: Python with bpy (Blender), numpy, scipy, pillow and embreex; Node with meshoptimizer;
# and a clone of github.com/makehumancommunity/makehuman (its bodies are CC0, free for any use): MAKEHUMAN=/path/to/clone tools/count/make.sh
set -e
cd "$(dirname "$0")"; PY=${PYTHON:-python3}; OUT=../../the-counts-chess
$PY cloth.py 70   # the coat: the body sits down in it
$PY dress.py      # collar, jabot, cuffs, lace, rings
$PY cape.py 60    # the cape falls over it
$PY build.py      # everything together, with painted skin
node pack.mjs parts $OUT/count.bin
mv face.jpg face-n.jpg hand.jpg hand-n.jpg $OUT/; [ -n "$KEEP" ] || rm -rf parts ./*.npz __pycache__
