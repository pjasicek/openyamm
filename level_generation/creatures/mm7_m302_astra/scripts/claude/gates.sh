#!/usr/bin/env bash
# gates.sh: builds every clip into export/mm7_m302_c.glb and runs all gates on it (stage A: no paint, no far levels); results in work/claude/gates/
set -u
S=$(readlink -f "$(dirname "$0")"); P=$(readlink -f "$S/../.."); O=$P/scripts; B=$P/export/mm7_m302_c.glb; R=$P/work/claude/gates; W=$P/../opus_wave; mkdir -p "$R"; export OPENBLAS_NUM_THREADS=1; BL="/snap/bin/blender -b --factory-startup -t 2 --python-exit-code 1 -P"
[ "${1:-}" = only ] || python3 -B "$S/clips.py" "$B" || exit 1
for c in Standing Walking Jog Attack Fidget Hit Death Dead; do python3 -B "$S/check.py" "$B" $c > "$R/check_$c.txt" 2>&1 & done; wait
python3 -B "$O/check_glb.py" "$B" > "$R/glb.txt" 2>&1 &
python3 -B "$O/gait_gate.py" "$B" > "$R/sway.txt" 2>&1 &
python3 -B "$O/scan.py" "$B" > "$R/scan.txt" 2>&1 &
python3 -B "$O/postprocess/gait_gate.py" --world mm7 --model mm7_m302.glb --candidate "$B" --set stride_length=${STRIDE:-1.22} --set run_stride_length=${RUN:-1.7295} > "$R/gait.txt" 2>&1 &
wait
$BL "$W/see_through.py" -- "$B" LOD0 > "$R/see.txt" 2>&1 &
$BL "$O/look_check.py" -- "$B" "$R/look.png" --turns '30,15;30,-15;-30,15;-30,-15' --size 370 > "$R/look.txt" 2>&1 &
wait
for f in glb sway scan gait see look; do echo "=== $f"; tail -45 "$R/$f.txt" | cut -c1-260; done; for c in Standing Walking Jog Attack Fidget Hit Death Dead; do cat "$R/check_$c.txt"; done
