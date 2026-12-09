#!/usr/bin/env bash
# Captures every state of ../cradle_ui.html at 1600 x 900 with headless Chrome into ../captures/<state>.jpg (and the
# two engine-option variants of the boxes they change). Run after build_cradle_ui.py.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
page="file://$here/../cradle_ui.html"
out="$here/../captures"
profile="$(mktemp -d)"
mkdir -p "$out"
shot() {
    # $1 output name, $2 hash
    google-chrome --headless=new --disable-gpu --no-sandbox --hide-scrollbars --force-device-scale-factor=1 \
        --user-data-dir="$profile" --window-size=1600,900 --virtual-time-budget=4000 \
        --screenshot="$out/$1.png" "$page#$2" >/dev/null 2>&1
    python3 - "$out/$1.png" <<'EOF'
import sys
from PIL import Image
path = sys.argv[1]
Image.open(path).convert('RGB').save(path[:-4] + '.jpg', 'JPEG', quality=88, optimize=True)
EOF
    rm -f "$out/$1.png"
}
number=1
for state in empty plant plant7 noseed planted growing ripe eat eat2 bare lantern map typebed; do
    shot "$(printf '%02d' "$number")_$state" "$state-bare"
    number=$((number + 1))
done
shot "02_plant_plain" "plant-bare-plain"
shot "08_eat_fallback" "eat-bare-fallback"
ls -1 "$out"
