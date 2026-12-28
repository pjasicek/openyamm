#!/bin/bash
set -eu
V=$1
P=$2
S=$P/scripts
O=$P/work/claude/gates
D=$O
mkdir -p "$D"
G="$P/export/mm7_7m452.glb"
B="$P/export/mm7_7m452_billhook_astra.glb"
run_gate() {
    label=$1
    shift
    if "$V" -B "$@" > "$D/$label.txt" 2>&1; then echo "$label ok"; else echo "$label FAILED"; tail "$D/$label.txt"; fi
}
if [[ -n "${FINAL:-}" ]]; then
    O=$P/review/stop_b
    D=$O/checks
    G="$P/ready/mm7_7m452.glb"
    B="$P/ready/mm7_7m452_billhook_astra.glb"
    run_gate wax "$S/wax_probe.py"
    run_gate quality "$S/quality.py" final
fi
run_gate holds "$S/claude/holds.py" "$P/work/claude/clips.npz"
run_gate structure "$S/check_glb.py" "$G" "$B"
run_gate sway "$S/sway.py" "$G"
run_gate gait "$S/gait_gate.py" --model mm7_7m452.glb --world mm7 --candidate "$G" --set stride_length=1.49 --set run_stride_length=2.1
run_gate scan "$S/scan.py" "$G"
run_gate strength "$S/strength.py" "$G"
run_gate spin "$S/arm_spin.py" "$G"
clips=(Standing Walking Jog Fidget Attack Hit Death Dead)
for side in L R; do
    run_gate "energy$side" "$S/energy.py" mm7_7m452_astra "${G##*/}" "${B##*/}" "$side" .8 Attack Sword
done
cat "$D/structure.txt" "$D/sway.txt" "$D/scan.txt"
for side in L R; do
    for clip in "${clips[@]}"; do
        run_gate "arm$side$clip" "$S/arm_in_body.py" "$clip" .8 "$side"
    done
done
run_gate cloth "$S/cloth_motion.py" "$G" "${clips[@]}"
run_gate wobble "$S/robe_wobble.py" "$G" "${clips[@]}"
