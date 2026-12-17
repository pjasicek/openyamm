#!/usr/bin/env bash
# Lane B3 (T2R): shots of the R candidate (review viewer rebuilt by b3_viewer.py, tiers rob_<f>_<t>_candidate) at the
# same specs as b3_before_shots.sh, every tier, plus the sheets the T2R plan asks for:
#   review/t2r/after_<t>_<name>.png (copies), review/t2r/sheet_<t>.png,
#   review/t2r/before_after_<t>.png (before row above the after row, same cameras),
#   review/tiers_vs_maestro.png (tiers_vs_maestro.py; the T version's sheet kept once as
#   review/before_t2r/tiers_vs_maestro_t.png).
# Run only while no Blender job of the project runs (the capture takes the lease's write lock).
# Usage: b3_after_shots.sh <family> [...]
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
S=$C/rise_of_baa/scripts
declare -A TIERS=([dragon]=abcdef [drake]=abc [skeleton]=abc [earth_elemental]=abc [zombie]=ab)
declare -A STAND=([dragon]=Standing [drake]=Fly [skeleton]=Standing [earth_elemental]=Standing [zombie]=Standing)
declare -A WALK=([dragon]=Walking [drake]=Fly [skeleton]=Walking [earth_elemental]=Walking [zombie]=Walk2)
declare -A WALKT=([dragon]=0.5 [drake]=0.5 [skeleton]=0.5 [earth_elemental]=0.5 [zombie]=0.5)
declare -A ATT=([dragon]=0.6 [drake]=0.6 [skeleton]=0.6 [earth_elemental]=0.583 [zombie]=0.9)
names=(standing_front standing_quarter standing_right walk_quarter attack_quarter head_front head_quarter)
for f in "$@"; do
    p=$C/rob_${f}_claude
    tok=$(python3 -c "import json; print(json.load(open('$p/work/lease_t2r.txt'))['token'])")
    out=$p/review/t2r
    mkdir -p "$out"
    st=${STAND[$f]}
    letters=${TIERS[$f]}
    for (( i=0; i<${#letters}; i++ )); do
        t=${letters:$i:1}
        specs=("${f}_${t}_standing_front:$st:0:front:body" "${f}_${t}_standing_quarter:$st:0:quarter:body"
               "${f}_${t}_standing_right:$st:0:right:body" "${f}_${t}_walk_quarter:${WALK[$f]}:${WALKT[$f]}:quarter:body"
               "${f}_${t}_attack_quarter:Attack:${ATT[$f]}:quarter:body" "${f}_${t}_head_front:$st:0:front:head"
               "${f}_${t}_head_quarter:$st:0:quarter:head")
        python3 "$R/tools/run_creature_review.py" --project "$p" --token "$tok" --tier "rob_${f}_${t}_candidate" \
            shots "${specs[@]}" > "$out/shots_$t.log" 2>&1 || { echo "shots failed $f $t"; tail -5 "$out/shots_$t.log"; }
        after=(); before=()
        for n in "${names[@]}"; do
            cp "$p/review/shots/${f}_${t}_$n.png" "$out/after_${t}_$n.png"
            after+=("$out/after_${t}_$n.png")
            before+=("$p/review/before_t2r/shots/before_${t}_$n.png")
        done
        python3 "$S/shots_sheet.py" "$out/sheet_$t.png" 4 420 "${after[@]}" | tail -1
        python3 "$S/shots_sheet.py" "$out/before_after_$t.png" 7 300 "${before[@]}" "${after[@]}" | tail -1
    done
    if [[ -f $p/review/tiers_vs_maestro.png && ! -f $p/review/before_t2r/tiers_vs_maestro_t.png ]]; then
        cp "$p/review/tiers_vs_maestro.png" "$p/review/before_t2r/tiers_vs_maestro_t.png"
    fi
    python3 "$S/tiers_vs_maestro.py" "$f" 0=standing_front 1=standing_quarter 2=standing_right --tiers "$letters" | tail -1
done
