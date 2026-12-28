#!/usr/bin/env bash
# Run inside the lead F wrapper. The frozen STOP B2 maps and model inputs must be present.
set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
export M440_REVIEW=stopB3
O="$P/review/$M440_REVIEW"
python3 "$S/paint.py" --hue head club body > "$O/luma.txt"
python3 "$S/export.py" --painted
python3 "$S/boards.py" shape scale
python3 "$S/hue_check.py" > "$O/colour_only.txt"
python3 "$S/candidate.py" > "$O/cook.txt"
cmp "$P/ready/actors_rows.patch" "$P/work/b2/actors_rows.patch"
for file in mm8_m440.glb mm8_m440_club_astra.glb; do
    cmp "$P/export/$file" "$P/ready/$file"
done
python3 "$P/../opus_wave/check_glb.py" "$P/ready/mm8_m440.glb" "$P/ready/mm8_m440_club_astra.glb" > "$O/geometry.txt"
python3 "$S/private.py" day dark
python3 "$S/played.py"
python3 "$S/evidence.py"
python3 "$S/colors.py"
