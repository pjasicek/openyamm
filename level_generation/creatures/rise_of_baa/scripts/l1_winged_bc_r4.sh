#!/bin/bash
# Lane L1, 2026-12-10: winged priests tiers B and C, review round 3 (last fix pass): 03/04 conformed to the base
# Cleric like 00-02 (l1_winged_bc_r3.sh): band warp on chin, belt, tunic front hem and sole rows (read by Claude from
# 20 px grids, rise_of_baa/work_l1/wr3/k03.png, k04.png, g03.png, g04.png), then conform_to_base.py with the back
# part (crescent, rods, banners) masked where it overlaps the body; the prop is its own model. Sources: the round-2
# selections (tier C already graded to indigo), kept in raw/round2/.
#     l1_winged_bc_r4.sh [b|c] [03|04 ...]
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
W=$C/rob_winged_priest_claude/references_hd
WB=$C/mm6_cle_claude/references_hd
# landmark rows: chin, belt centre, tunic front hem, sole
BASE_03="282,602,1151,1430"; BASE_04="282,598,1114,1390"
B_03="284,628,1160,1431"; B_04="280,632,1116,1396"
C_03="280,610,1192,1431"; C_04="282,598,1144,1393"
# back part polygons in the drawing's coordinates (everything behind the cape's back line)
B03=("575,0;1024,0;1024,1000;690,1000;675,800;662,600;645,460;625,400;610,330;600,290;575,270" "580,260;660,260;660,612;580,612:lowsatfill")
C03W="580,0;1024,0;1024,1000;680,1000;668,800;655,600;635,460;615,420;600,400;592,330;585,260"
C03=("580,0;1024,0;1024,1000;680,1000;660,960;625,900;610,800;602,600;598,460;594,420;590,330;585,260")
B04=("400,0;0,0;0,1000;335,1000;345,800;352,600;362,450;380,400;395,330;400,280" "370,280;440,280;440,612;370,612:lowsatfill")
C04=("425,0;0,0;0,1000;350,1000;357,800;362,600;370,460;385,420;400,400;410,330;420,260")
run() {  # tier view src_y base_y polys...
    local tier=$1 view=$2 sy=$3 by=$4 HB=180,270,lo
    [ "$view" = 04_right.png ] && HB=180,270,hi
    shift 4
    local M=$W/tier_$tier
    mkdir -p $M/raw/round2 $M/raw/preconform $M/raw/band_warp
    [ -f $M/raw/round2/$view ] || cp $M/$view $M/raw/round2/$view
    local args=()
    for p in "$@"; do args+=(--part-poly "$p"); done
    [ "$tier$view" = c03_left.png ] && args+=(--width-poly "$C03W")
    local out
    out=$(python3 $S/l1_band_warp.py --src $M/raw/round2/$view --base $WB/$view --out $M/raw/preconform/$view \
        --src-y "$sy" --base-y "$by" --head-band "$HB" "${args[@]}" --record $M/raw/band_warp/${view%.png}.json)
    echo "$tier $view: $(echo "$out" | head -1)"
    local polys=()
    while IFS= read -r line; do polys+=(--part-poly "${line#POLY }"); done < <(echo "$out" | grep "^POLY ")
    python3 $S/conform_to_base.py --masters $M --base $WB --views $view --v "${polys[@]}" \
        --note $view="band-warped onto the base (raw/band_warp/), back part masked (its own model)" \
        | sed -E 's/; largest dropped.*flags/ flags/' | cut -c1-260
}
want() { [ -z "${SEL_T:-}" ] || [ "$SEL_T" = "$1" ]; }
SEL_T=${1:-}
shift || true
VIEWS="${*:-03 04}"
for t in b c; do
    want $t || continue
    for v in $VIEWS; do
        case $v in 03) view=03_left.png ;; 04) view=04_right.png ;; esac
        T=${t^^}
        sy_var=${T}_$v; by_var=BASE_$v; pv=$T$v[@]
        run $t $view "${!sy_var}" "${!by_var}" "${!pv}"
    done
done
