#!/usr/bin/env bash
# Lane L6: what the head set changed in the shared gates: the gates on the pre-heads exports (work/before/
# rob_<f>_pre_heads.glb: grip-fixed, before the heads) of servant, devotee and crossbowman into
# review/gates/final/shared_preheads/ (prophet and recruit: their gates had run on the pre-heads export, copied to
# shared_preheads_copy/), then per family the head export's extra fails against the pre-heads run, and the pre-heads
# run's own extra fails against the base. One Blender run at a time through heavyslot.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
R=/home/pjasicek/github/OpenYAMM
S=$C/rise_of_baa/scripts
W=$C/rise_of_baa/work_l6_head
for spec in "servant 67189d5cb3c743fdbbd677aed32b466a" "devotee 2b5b383759b74adc9942cbf2a99ecf87" \
            "crossbowman bda5969569514413a3834b423d6eed3e"; do
    set -- $spec
    P=$C/rob_$1_claude
    G=$P/review/gates/final
    echo "== $1 pre-heads gates $(date +%T)"
    $S/heavyslot.sh 16 $R/tools/run_creature_blender.sh --token "$2" \
        level_generation/creatures/rob_$1_claude/scripts/gates_blender.py "$P/work/before/rob_$1_pre_heads.glb" \
        --config "$P/gates.json" --out "$G/shared_preheads" > "$G/shared_preheads.log" 2>&1
    echo "shared_preheads rc $?"
done
for f in servant devotee prophet recruit crossbowman; do
    G=$C/rob_${f}_claude/review/gates/final
    pre=$G/shared_preheads/gates.json
    [ -f "$pre" ] || pre=$G/shared_preheads_copy/gates.json
    python3 $S/l6_gate_vs_base.py "$G/shared/gates.json" "$pre" > "$G/vs_preheads.txt" 2>&1
    python3 $S/l6_gate_vs_base.py "$pre" "$G/shared_base/gates.json" > "$G/vs_base_preheads.txt" 2>&1
    echo "$f heads vs pre-heads: $(head -1 "$G/vs_preheads.txt")"
    echo "$f pre-heads vs base: $(head -1 "$G/vs_base_preheads.txt")"
    python3 $W/vs_base_groups.py "$G/vs_preheads.txt"
done
echo "== attrib done $(date +%T)"
