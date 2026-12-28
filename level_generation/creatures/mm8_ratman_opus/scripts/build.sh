#!/usr/bin/env bash
# build.sh skin|cloth <vest sim> <pants sim>|rig : shapes to work/rig.npz, independent parts side by side
S="$(cd "$(dirname "$0")" && pwd)"; L="$S/../work/tmp"; set -u
case "$1" in
skin) python3 "$S/skin.py" .0024 > "$L/b_skin.log" 2>&1 & c=$!
  python3 "$S/parts.py" > "$L/b_parts.log" 2>&1 & d=$!
  python3 "$S/boots.py" > "$L/b_boots.log" 2>&1 & e=$!
  wait $c $d $e; date > "$L/b_skin_done";;
cloth) python3 "$S/garment.py" pants "$3" > "$L/b_pants.log" 2>&1 & a=$!
  python3 "$S/garment.py" vest "$2" > "$L/b_vest.log" 2>&1 & b=$!
  wait $a $b; python3 "$S/props.py" belt sword > "$L/b_props.log" 2>&1; date > "$L/b_cloth_done";;
rig) python3 "$S/skin_low.py" "${2:-4750}" > "$L/b_low.log" 2>&1; python3 "$S/rig.py" > "$L/b_rig.log" 2>&1; python3 "$S/grip.py" > "$L/b_grip.log" 2>&1; python3 "$S/rig.py" > "$L/b_rig.log" 2>&1; [ -f "$S/../work/clips.npz" ] && python3 "$S/untangle.py" 4 > "$L/b_untangle.log" 2>&1; tail -n 2 "$L"/b_low.log "$L"/b_rig.log "$L"/b_grip.log; date > "$L/b_rig_done";;
esac
grep -l Traceback "$L"/b_*.log
