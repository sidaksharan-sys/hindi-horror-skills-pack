#!/bin/bash
# setup.sh [work dir]  : copies the kit, compiles the renderer and builds all 3D meshes. Run once per machine/session.
set -e
S=$(cd "$(dirname "$0")" && pwd);W=${1:-$PWD/horror-studio};mkdir -p "$W";W=$(cd "$W"&&pwd);cp -r "$S/kit" "$W/"
chmod +x "$W"/kit/*.sh
for t in g++ ffmpeg python3;do command -v $t >/dev/null||{ echo "MISSING: $t - install it first";exit 1; };done
python3 -c "import numpy,scipy,skimage,PIL" 2>/dev/null||pip install numpy scipy scikit-image Pillow --break-system-packages -q
cd "$W/kit/base";g++ -w -O3 -march=native -ffast-math -fopenmp -o r r.cpp;python3 build_all.py
echo "STUDIO READY: $W"
