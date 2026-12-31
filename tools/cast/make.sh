#!/bin/bash
# Builds everybody in The Garden Nights again: six heroes, their enemies and the bosses (the-garden-nights/cast/*.bin).
# Give names to build only those: tools/cast/make.sh wolf vamp
# Needs: Python with numpy, scipy, scikit-image and embreex; Node with meshoptimizer;
# and a clone of github.com/makehumancommunity/makehuman (its bodies are CC0, free for any use): MAKEHUMAN=/path/to/clone tools/cast/make.sh
set -e
cd "$(dirname "$0")"
${PYTHON:-python3} cast.py "$@"   # bodies, clothes, fur and light in the folds
node pack.mjs parts ../../the-garden-nights/cast
rm -rf parts __pycache__
