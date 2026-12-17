#!/usr/bin/env bash
# Lane B3 (T2R): "before" shots of the installed T version of a family, from its review viewer (the installed GLBs),
# every tier, at the T2R plan's angles (standing front/quarter/right, walk, attack, head front and quarter). Shots go
# to review/before_t2r/shots/before_<t>_<name>.png, one sheet per tier review/before_t2r/sheet_<t>.png and one
# overview review/before_t2r/before_sheet.png (standing quarter + head quarter of every tier). The after shots use the
# same specs (b3_after_shots.sh, later), so before/after sheets compare like for like.
# Usage: b3_before_shots.sh <family> [...]
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
S=$C/rise_of_baa/scripts
declare -A TIERS=([dragon]=abcdef [drake]=abc [skeleton]=abc [earth_elemental]=abc [zombie]=ab)
declare -A STAND=([dragon]=Standing [drake]=Fly [skeleton]=Standing [earth_elemental]=Standing [zombie]=Standing)
declare -A WALK=([dragon]=Walking [drake]=Fly [skeleton]=Walking [earth_elemental]=Walking [zombie]=Walk2)
declare -A WALKT=([dragon]=0.5 [drake]=0.5 [skeleton]=0.5 [earth_elemental]=0.5 [zombie]=0.5)
declare -A ATT=([dragon]=0.6 [drake]=0.6 [skeleton]=0.6 [earth_elemental]=0.583 [zombie]=0.9)
for f in "$@"; do
    p=$C/rob_${f}_claude
    tok=$(python3 -c "import json; print(json.load(open('$p/work/lease_t2r.txt'))['token'])")
    out=$p/review/before_t2r
    mkdir -p "$out/shots"
    st=${STAND[$f]}
    letters=${TIERS[$f]}
    over=()
    for (( i=0; i<${#letters}; i++ )); do
        t=${letters:$i:1}
        names=(standing_front standing_quarter standing_right walk_quarter attack_quarter head_front head_quarter)
        specs=("before_${t}_standing_front:$st:0:front:body" "before_${t}_standing_quarter:$st:0:quarter:body"
               "before_${t}_standing_right:$st:0:right:body" "before_${t}_walk_quarter:${WALK[$f]}:${WALKT[$f]}:quarter:body"
               "before_${t}_attack_quarter:Attack:${ATT[$f]}:quarter:body" "before_${t}_head_front:$st:0:front:head"
               "before_${t}_head_quarter:$st:0:quarter:head")
        python3 "$R/tools/run_creature_review.py" --project "$p" --token "$tok" --tier "rob_${f}_${t}_installed" \
            shots "${specs[@]}" > "$out/shots_$t.log" 2>&1 || { echo "shots failed $f $t"; tail -5 "$out/shots_$t.log"; }
        files=()
        for n in "${names[@]}"; do
            src=$p/review/shots/before_${t}_$n.png
            [[ -f $src ]] && mv "$src" "$out/shots/before_${t}_$n.png"
            files+=("$out/shots/before_${t}_$n.png")
        done
        python3 "$S/shots_sheet.py" "$out/sheet_$t.png" 4 420 "${files[@]}" | tail -1
        over+=("$out/shots/before_${t}_standing_quarter.png" "$out/shots/before_${t}_head_quarter.png")
    done
    python3 "$S/shots_sheet.py" "$out/before_sheet.png" 4 400 "${over[@]}" | tail -1
done
