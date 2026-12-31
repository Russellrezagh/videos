#!/usr/bin/env bash
# Everything git does not hold: Python packages, MathJax, fonts and the paper scans. Needs python3.12+, node, ffmpeg, espeak-ng and libEGL/libGL.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install -q skia-python numpy numba scipy soundfile pillow pymupdf
(cd engine/tex && npm install --no-save --no-package-lock --silent mathjax-full@3)
mkdir -p assets/fonts
gf=https://raw.githubusercontent.com/google/fonts/main/ofl      # all three are under the SIL Open Font License
[ -f assets/fonts/Cutive-Regular.ttf ] || curl -fsSL "$gf/cutive/Cutive-Regular.ttf" -o assets/fonts/Cutive-Regular.ttf
[ -f assets/fonts/Baskervville-Italic_wght.ttf ] || curl -fsSL "$gf/baskervville/Baskervville-Italic%5Bwght%5D.ttf" -o assets/fonts/Baskervville-Italic_wght.ttf
[ -f assets/fonts/JosefinSans_wght.ttf ] || curl -fsSL "$gf/josefinsans/JosefinSans%5Bwght%5D.ttf" -o assets/fonts/JosefinSans_wght.ttf
.venv/bin/python assets/fetch_assets.py
echo "Pictures are ready: .venv/bin/python render.py sheet a5_wait"
echo "For the voice: pip install kokoro soundfile, download hexgrad/Kokoro-82M, and set KOKORO_DIR to it (see README.md)."
