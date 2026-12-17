#!/usr/bin/env bash
# Renders viewer.html in headless Chrome at desktop and phone widths, and dumps its DOM to count the loaded images.
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/ui/command_talent_icons_20261211
OUT=/tmp/claude-1000/s/271400802456/scratchpad/viewer_check
mkdir -p "$OUT"
google-chrome --headless=new --disable-gpu --hide-scrollbars --window-size=1280,2200 \
    --screenshot="$OUT/viewer_1280.png" "file://$S/viewer.html" > "$OUT/chrome_1280.log" 2>&1
google-chrome --headless=new --disable-gpu --hide-scrollbars --window-size=390,2400 \
    --screenshot="$OUT/viewer_390.png" "file://$S/viewer.html" > "$OUT/chrome_390.log" 2>&1
google-chrome --headless=new --disable-gpu --virtual-time-budget=2000 \
    --run-all-compositor-stages-before-draw --dump-dom "file://$S/viewer.html" > "$OUT/dom.html" 2> "$OUT/chrome_dom.log"
echo "img tags: $(grep -o '<img ' "$OUT/dom.html" | wc -l)"
ls -la "$OUT"
