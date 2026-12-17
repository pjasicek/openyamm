#!/usr/bin/env bash
# JPEG copies of the captures and previews for the published viewer (web/, same paths), small enough to publish; the
# PNGs stay the record.
set -euo pipefail
STUDY=/home/pjasicek/github/OpenYAMM/level_generation/ui/jarl_thunder_bolt_20261211
cd "$STUDY"
find captures previews -name '*.png' | while read -r png; do
    out="web/${png%.png}.jpg"
    mkdir -p "$(dirname "$out")"
    if [ ! -f "$out" ] || [ "$png" -nt "$out" ]; then
        convert "$png" -quality 72 "$out"
    fi
done
du -sh web
