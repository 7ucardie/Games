#!/bin/bash
# Paints the five family portraits again: lobby/img/family/, and the places of their eyes in shared/family.js.
# Needs: Python with bpy (Blender), numpy, scipy, numba, scikit-image, opencv and pillow; a clone of
# github.com/makehumancommunity/makehuman (its bodies are CC0, free for any use): MAKEHUMAN=/path/to/clone;
# and the Count himself, because he sits for his own portrait: run KEEP=1 tools/count/make.sh first. About ten minutes per picture.
set -e
cd "$(dirname "$0")"; PY=${PYTHON:-python3}; export COUNT=${COUNT:-$PWD/../count/parts}
for n in ${*:-vesper fang mourne grimsby unwrapped}; do $PY render.py $n; done
$PY finish.py ../../lobby/img/family
