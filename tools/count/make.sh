#!/bin/bash
# Builds the three who sit at the chess board again: the Count, the butler and the maid. For each of them one file with body, clothes
# and hair (the-counts-chess/count.bin, butler.bin, maid.bin) and pictures of the skin.
# Needs: Python with bpy (Blender), numpy, scipy, numba, pillow and embreex; Node with meshoptimizer;
# and a clone of github.com/makehumancommunity/makehuman (its bodies are CC0, free for any use): MAKEHUMAN=/path/to/clone tools/count/make.sh
set -e
cd "$(dirname "$0")"; PY=${PYTHON:-python3}; OUT=../../the-counts-chess
$PY cloth.py 70   # the coat: the body sits down in it
$PY dress.py      # collar, jabot, cuffs, lace, rings
$PY cape.py 60    # the cape falls over it
$PY build.py      # everything together, with painted skin
node pack.mjs parts $OUT/count.bin
mv parts count-parts
for who in butler maid; do $PY guests.py $who; node pack.mjs parts $OUT/$who.bin; rm -rf parts; done   # the butler wears the same coat
mv count-parts parts; mv ./*.jpg $OUT/; [ -n "$KEEP" ] || rm -rf parts ./*.npz __pycache__
