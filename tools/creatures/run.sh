#!/bin/sh
# run.sh <script.py> args...   (python environment for the creature tools)
cd "$(dirname "$0")" && exec uv run -q --python 3.12 --with numpy,scipy,scikit-image,embreex python "$@"
