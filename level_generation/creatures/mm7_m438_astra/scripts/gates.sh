set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
D="$P/review/${M438_REVIEW:-stopB2}"
G="$P/export/mm7_m438.glb"
B=(/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P)
python3 -B "$C/claude_shared/gait_gate.py" "$G" --allow up,side,nod > "$D/bob_allowed.txt"
for g in wax_probe energy arm_spin cloth_motion; do
    echo "$g"
    python3 -B "$P/work/$g.py" > "$D/$g.txt"
done
python3 -B "$P/work/trace.py" mm7 mm7_m438 Attack Sword mm7_m438_forearm_astra.glb > "$D/trace.txt"
for clip in Attack Standing Walk2 Jog Sprint Hit Death Dead Fidget Walking Running; do
    echo "$clip" >&2
    python3 -B "$P/work/arm_in_body.py" "$clip" 0.6
done > "$D/arm_in_body.txt"
"${B[@]}" "$C/claude_shared/look_check.py" -- "$G" "$D/look.png" --turns '45,25;-45,25;45,-25;-45,-25' --size 400 > "$P/work/look.log"
"${B[@]}" "$P/scripts/rig.py" > "$P/work/rig.log"
"${B[@]}" "$P/scripts/contact.py"
if [[ -z "${ALL_LEVELS:-}" ]]; then
    "${B[@]}" "$C/opus_wave/see_through.py" -- "$G" LOD0 > "$D/see_through.txt"
fi
