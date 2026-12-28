set -eu
S=$(dirname "$0")
P=$(dirname "$S")
R=$P/review/${1:-stop_a}
B=$P/export/mm7_m302.glb
python3 -B "$S/measure.py" > "$R/measure.txt"
for test in round2 detail energy arm_spin cloth_motion; do
    python3 -B "$S/$test.py" > "$R/$test.txt"
done
for c in Attack Fidget Hit Death Dead Walking Jog Standing; do
    python3 -B "$S/attack/arm_in_body.py" "$c" .667 > "$R/arm_$c.txt"
done
blender_check() {
    /snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/$1.py" -- "${@:2}"
}
if [ "${1:-}" = stop_b ]; then
    pids=""
    for level in 0 1 2 3; do
        blender_check see_through "$B" "LOD$level" > "$R/see$level.txt" &
        pids="$pids $!"
    done
    for pid in $pids; do wait "$pid"; done
    cat "$R"/see[0-3].txt > "$R/see.txt"
else
    blender_check see_through "$B" > "$R/see.txt"
fi
blender_check look_check "$B" "$R/look.png" --turns '30,15;30,-15;-30,15;-30,-15;45,25;45,-25;-45,25;-45,-25' --size 370 > "$R/look.txt"
blender_check contact live > "$R/live.txt"
python3 -B "$S/rows.py" > "$R/rows.txt"
python3 -B "$S/postprocess/gait_gate.py" --world mm7 --model mm7_m302.glb --candidate "$B" --set stride_length=1.22 --set run_stride_length=1.7295 > "$R/gait.txt"
