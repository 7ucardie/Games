#!/bin/bash
# Builds what you see of yourself in The Endless Stairs again: the hand with its sleeve (hand.bin, hand.jpg, hand-n.jpg) and a leg (leg.bin).
# Give a name to build only that: tools/hand/make.sh leg
# Needs: Python with numpy, scipy, scikit-image, Pillow and embreex, and a clone of github.com/makehumancommunity/makehuman
# (its bodies are CC0, free for any use): MAKEHUMAN=/path/to/clone tools/hand/make.sh
set -e
cd "$(dirname "$0")"
for part in ${@:-hand leg}; do ${PYTHON:-python3} "$part.py" ../../the-endless-stairs; done
rm -rf __pycache__
