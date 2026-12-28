set -u
P="$(dirname "$(dirname "$(realpath "$0")")")"
C="$P/scripts/checks"
B="$P/${NATF_DIR:-export}/mm6_natf.glb"
D="$P/review/${NATF_REPORT:-stop_a}"
check(){
    n="$1"
    shift
    python3 "$@" > "$D/$n.txt" 2>&1
    echo "$n" "$?"
}
clips="Standing Walk2 Jog Sprint Walking Running Attack Hit Death Dead Cast Fidget"
check stride "$C/postprocess/gait_gate.py" --candidate "$B" --world mm6 --model mm6_natf.glb --set stride_length=1.48 --set run_stride_length=2.65 --set sprint_stride_length=3.41 &
primary=$!
check stride_alias "$C/postprocess/gait_gate.py" --candidate "$B" --world mm6 --model mm6_natf.glb --set walking=Walking --set run=Running --set stride_length=1.48 --set run_stride_length=2.65 --set sprint_stride_length=3.41
wait "$primary"
check sway "$C/gait_gate.py" "$B"
check check_glb "$C/check_glb.py" "$B" "$P/${NATF_DIR:-export}/mm6_natf_blade_astra.glb" "$P/${NATF_DIR:-export}/mm6_natf_shield_astra.glb"
for k in Attack Cast; do
    t=.543
    if [ "$k" = Cast ]; then t=.43; fi
    check "energy_$k" "$C/attack_review/energy.py" mm6_natf_astra mm6_natf.glb mm6_natf_blade_astra.glb R "$t" "$k" ForearmBlade
done
check scan "$C/motion_trace/scan.py" "$B"
check arm_spin "$C/motion_trace/arm_spin.py"
check energy "$C/motion_trace/energy.py"
if [ "$#" -gt 0 ]; then exit; fi
check cloth_motion "$C/motion_trace/cloth_motion.py" $clips
check robe_wobble "$C/motion_trace/robe_wobble.py" "$B" $clips
check wax "$C/wax_probe.py"
for k in $clips; do
    t=.543
    if [ "$k" = Cast ]; then t=.43; fi
    check "arm_R_$k" "$C/attack_review/arm_in_body.py" "$k" "$t" R &
    right=$!
    check "arm_L_$k" "$C/attack_review/arm_in_body.py" "$k" "$t" L
    wait "$right"
done
