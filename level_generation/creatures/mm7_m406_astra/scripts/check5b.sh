#!/bin/bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
c=$(dirname "$p")
r=$(realpath "$p/../../..")
g="$p/work/s5b/attack.glb"
out="$p/review/s5b"
i="$p/review/inputs"
export PYTHONPATH="$c/claude_shared/floor" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
run() { "$r/tools/heavy.sh" 6 python3 "$@"; }
run "$c/rise_of_baa/scripts/grip_audit_gate.py" "$g" --node Sword --prop "$p/work/before_install/mm7_m406_sword.glb" \
    --fps 60 --clips Attack --json "$out/grip.json" | tee "$out/grip.txt"
run "$c/mm6_gua_rebuild_claude/scripts/arm_hand_gate.py" "$g" "$out/arm.json" --side 'L= L ' --side 'R= R ' \
    --exact --fps 60 --clips Attack | tee "$out/arm.txt"
bash "$s/step.sh" wrist "$g" "$out/wrists.csv" > "$p/work/s5b/wrist.log"
grep '^GATE ' "$p/work/s5b/wrist.log" | tee "$out/wrists.txt"
for label in before after; do
    file="$g"
    if [[ $label == before ]]; then file="$p/work/s5/reviewed.glb"; fi
    python3 "$i/arm_trace.py" "$file" Attack > "$out/arm_$label.txt"
    python3 "$i/attack_trace.py" "$file" > "$out/attack_$label.txt"
    python3 "$c/mm6_nobl_astra/review/inputs/lead_jumps.py" "$file" Attack > "$out/jumps_$label.txt"
done
python3 "$i/arm_trace.py" "$r/assets_source/worlds/mm9/models/mm9_clansoldier.glb" AttackMelee > "$out/donor.txt"
python3 "$i/motion_strength.py" Attack "$g" > "$out/strength.txt"
run "$s/floor5b.py"
if grep -q 'FAIL' "$out/wrists.txt"; then exit 1; fi
