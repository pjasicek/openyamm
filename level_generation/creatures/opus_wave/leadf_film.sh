#!/usr/bin/env bash
# leadf_film.sh <model> [glb]: the lead's films of one candidate in parallel, about 20 s: all clips at 35 degrees, all at 270 degrees, raised arms close up. Sheets in <P>/work/film/lead/.
# Extra close-ups: leadf_film.py with FOCUS/FRAMES directly. Run it through leadf_heavy.sh with LOCAL=1.
D="$(cd "$(dirname "$0")" && pwd)"; M=$1; P="$D/../${M}_astra"; G=${2:-$P/export/$M.glb}; O=$P/work/film/lead; B=(/snap/bin/blender -b --factory-startup -t 4 --python-exit-code 1 -P "$D/leadf_film.py" -- "$G")
mkdir -p "$O" "$O/a" "$O/b" "$O/c" "$O/d"
"${B[@]}" "$O/a" all 2 35:12 > "$O/a.log" 2>&1 &
"${B[@]}" "$O/b" all 2 270:3 > "$O/b.log" 2>&1 &
FOCUS=${FOCUS_R:-B_R_UpperArm:1.2} "${B[@]}" "$O/c" Attack 2 0:10,150:20 > "$O/c.log" 2>&1 &
FOCUS=${FOCUS_L:-B_L_UpperArm:1.2} "${B[@]}" "$O/d" Attack,Hit 2 45:10,210:20 > "$O/d.log" 2>&1 &
wait; grep -hE '^(CLIP|SHEET|MESH|Trace|[A-Z][a-z]+Error)' "$O"/{a,b,c,d}.log | cut -c1-300
