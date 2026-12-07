#!/bin/sh
# Rebuild the GitHub Pages site (docs/) from the lessons + recordings in sensei/out.
set -e
cd "$(dirname "$0")"
tmp=$(mktemp -d)
python3 rec/build.py "$tmp"
cp "$tmp/Neovim-Sensei.html" ../docs/index.html
rm -rf "$tmp"
# copy any freshly recorded clips
for f in out/*.mp4 out/*.png; do [ -f "$f" ] && cp "$f" ../docs/animations/; done
echo "site rebuilt → docs/index.html"
