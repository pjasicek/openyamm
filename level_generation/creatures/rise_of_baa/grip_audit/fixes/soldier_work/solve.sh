#!/usr/bin/env bash
# Grip fixes: the soldier's left (support) hand closes round the spear/glaive shaft where it meets it in the attacks.
# Built here, not in rob_soldier_claude/ (L6 holds that project's lease). Steps: the left fist round a virtual shaft
# (fist_solve_rob.py --virtual), then support_hand_rob.py on the installed body, one pass per clip with the props that
# clip is played with (bindings_draft.yml: AttackThrust = tier A, spear; Attack = tiers B/C, glaive; Attack2 = script
# clip of every tier, both), then the off-hand gate rows of both props and the main hand's gates.
# Grip ranges count from the main hand along the shaft: past it by 0.10 m, short of the spear head (1.40 m) or the
# glaive head (0.78 m; its shaft ends at 0.84 m). The AttackThrust pass clears both props (the glaive is never played
# with it in the game, but the review viewer shows it).
# Usage: [FIST_R=0.0175] [A2_ARGS=..] [AT_ARGS=..] [A_ARGS=..] solve.sh <version> [support_hand_rob.py args, every pass]
# The install candidate (v31): FIST_R=0.016 A2_ARGS="--follow --max-slide 0.3 --min-hold 0.12"
#   AT_ARGS="--follow --max-slide 0.45 --nudge 0.13,0.66,0.06,-0.04,0.034 --vector-spread" solve.sh v31 --fps 240
#   --out-clear-palm 0.12 (run_v31.sh)
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
D=$repo/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
v=$1; shift
body=$repo/assets_source/engine/models/rob_soldier.glb
spear=$repo/assets_source/engine/models/rob_soldier_spear.glb
glaive=$repo/assets_source/engine/models/rob_soldier_glaive.glb
fr=${FIST_R:-0.0175}  # the fist's shaft radius (env FIST_R); fist_L.glb for 0.0175, fist_L_<r>.glb otherwise
fist=$D/fist_L.glb; [ "$fr" = 0.0175 ] || fist=$D/fist_L_$fr.glb
if [ ! -f "$fist.fist.json" ]; then
    "$G" "$S/fist_solve_rob.py" "$body" "$spear" "$fist" --side L --socket Xbase --virtual --place --centre \
        --radius "$fr" --grip -0.045,0.045 --wrap --pack --thumb-min-flex 15 > "$fist.log" 2>&1
    echo "fist exit $?"
    grep -E "^RIG|^PLACE|^finger|^thumb|skin clearance" "$fist.log" | cut -c1-220
fi
run() {  # <in> <out> <clip> <props> <range> [args]
    local in=$1 out=$2 clip=$3 props=$4 range=$5; shift 5
    "$G" "$S/support_hand_rob.py" "$in" "$out" --props "$props" --socket Xbase --side L --fist "$fist.fist.json" \
        --clips "$clip" --s-range="$range" "$@" > "$out.log" 2>&1
    echo "$clip exit $?"; grep -E "^SHAFT|^$clip" "$out.log" | cut -c1-330
}
# per pass extra args (env): the thrust lets the shaft slide through the front hand (--follow); the chops hold one place
read -r -a a2 <<< "${A2_ARGS:-}"
read -r -a at <<< "${AT_ARGS:---follow --max-slide 0.45}"
read -r -a a1 <<< "${A_ARGS:-}"
run "$body" "$D/support_${v}_p1.glb" Attack2 "$spear,$glaive" 0.10,0.78 "$@" "${a2[@]}"
run "$D/support_${v}_p1.glb" "$D/support_${v}_p2.glb" AttackThrust "$spear,$glaive" 0.10,1.40 "$@" "${at[@]}"
run "$D/support_${v}_p2.glb" "$D/support_$v.glb" Attack "$glaive" 0.10,0.78 "$@" "${a1[@]}"
python3 "$D/merge_support.py" "$D/support_$v.glb.support.json" "$D/support_${v}_p1.glb.support.json" \
    "$D/support_${v}_p2.glb.support.json" "$D/support_$v.glb.support.json"
for p in spear glaive; do
    "$G" "$S/grip_audit_gate.py" "$D/support_$v.glb" --side L --prop "$repo/assets_source/engine/models/rob_soldier_$p.glb" \
        --node Xbase --json "$D/gate_${p}_L_$v.json" > "$D/gate_${p}_L_$v.txt" 2>&1 &
    "$G" "$S/grip_audit_gate.py" "$D/support_$v.glb" --side R --prop "$repo/assets_source/engine/models/rob_soldier_$p.glb" \
        --node Xbase --json "$D/gate_${p}_R_$v.json" > "$D/gate_${p}_R_$v.txt" 2>&1 &
done
wait
echo "== spear L, clips played with it: AttackThrust, Attack2"
python3 "$D/offhand_verdict.py" "$D/gate_spear_L_$v.json" --support "$D/support_$v.glb.support.json" \
    --clips AttackThrust,Attack2 | cut -c1-330
echo "== glaive L, clips played with it: Attack, Attack2"
python3 "$D/offhand_verdict.py" "$D/gate_glaive_L_$v.json" --support "$D/support_$v.glb.support.json" \
    --clips Attack,Attack2 | cut -c1-330
for p in spear glaive; do echo "== $p R (main hand, must still pass)"; tail -1 "$D/gate_${p}_R_$v.txt"; done
