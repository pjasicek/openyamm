set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra
B=$P/review/stopB2
D=$P/work/probes
G=$P/ready/mm7_m430.glb
K=$P/ready/mm7_m430_dagger_astra.glb
export PYTHONDONTWRITEBYTECODE=1 WIGHT_FINAL=1
mkdir -p "$B"
python3 "$S/tools.py" ready
python3 "$S/confirm.py" > "$B/identity.txt"
python3 "$S/frozen5.py" > "$B/frozen.txt"
python3 "$S/colours.py" > "$B/colours.txt"
function visibility {
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$D/see_through.py" -- "$G" > "$B/rays.txt"
echo "Rays"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$D/look_check.py" -- "$G" "$B/look.png" --turns '0,0;-45,-25;-45,25;45,-25;45,25;0,25;0,-25;45,0;-45,0' --cols 3 --size 360 > "$P/work/look.log"
echo "Look"
}
function motion_gates {
python3 "$D/check_winding.py" "$G" "$K" > "$B/winding.txt"
python3 "$D/wax_probe.py" > "$B/wax.txt"
python3 "$D/arm_spin.py" "$G" > "$B/spin.txt"
python3 "$D/motion_energy.py" "$G" "$P/../../../assets_source/worlds/mm7/models/mm7_m430.glb" > "$B/motion.txt"
for probe in cloth_motion robe_wobble
do
    python3 "$D/$probe.py" "$G" Standing Walking Jog Sprint Running Fidget Attack Hit Death Dead > "$B/$probe.txt"
done
python3 "$S/measures.py" > "$B/measures.txt"

python3 "$D/check_glb.py" "$G" "$K" > "$B/check.txt"
python3 "$D/energy.py" mm7_m430_astra mm7_m430.glb mm7_m430_dagger_astra.glb R .60 Attack Dagger > "$B/energy.txt"
python3 "$D/arm_in_body.py" Attack .60 > "$B/arm.txt"
for clip in Standing Walking Jog Sprint Running Fidget Hit Death Dead
do
    python3 "$D/arm_in_body.py" "$clip" -1
done > "$B/arm_other.txt"
python3 "$D/scan.py" "$G" > "$B/scan.txt"
python3 "$D/gait_gate.py" "$G" > "$B/sway.txt" || cat "$B/sway.txt"
python3 "$D/stride.py" --world mm7 --model mm7_m430.glb --candidate "$G" > "$B/stride.txt" || tail -16 "$B/stride.txt"
python3 "$D/stride.py" --world mm7 --model mm7_m430.glb --candidate "$G" --set run=Running --set run_stride_length=2.399 > "$B/spare.txt" || tail -16 "$B/spare.txt"

}
function clearance {
    python3 "$S/contacts.py" > "$B/contacts.txt"
    python3 "$S/contacts.py" look > "$B/turns.txt"
    # The named sleeve rings and root tests use the welded order, verified by confirm.py.
    WIGHT_FINAL=0 python3 "$S/roots.py" s5 > "$B/roots.txt"
    for probe in anchors wrists sample2; do
        WIGHT_FINAL=0 python3 "$S/$probe.py" > "$B/$probe.txt"
    done
}
if test "${1:-}" = motion; then motion_gates; exit 0; fi
visibility &
rays=$!
motion_gates &
traces=$!
clearance &
contact=$!
python3 "$S/coverage.py" 0 1 2 3 > "$B/coverage.txt"
wait "$rays"
wait "$traces"
wait "$contact"
