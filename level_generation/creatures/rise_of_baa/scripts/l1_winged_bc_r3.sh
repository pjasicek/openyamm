#!/bin/bash
# Lane L1, 2026-12-10: winged priests tiers B (Harbinger) and C (Ritualist), review round 2 fix (1) and (3):
# 00/01/02 are band-warped onto the base Cleric (l1_band_warp.py: chin, waist, cape hem and sole rows, read by
# Claude from 20-25 px grids, rise_of_baa/work_l1/wl_*.png, wgt_*.png), then conformed as V views with the back
# part (crescent, rods, banners, sun rings) masked: it is its own model (prop_banner_crescent). Tier C 02's
# see-through arc between the crescent and the gold collar is part of the crescent mask, so it takes the base's
# cape alpha and is filled with cape cloth. Sources: the round-2 selections, kept in raw/round2/.
#     l1_winged_bc_r3.sh [b|c] [view ...]
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
W=$C/rob_winged_priest_claude/references_hd
WB=$C/mm6_cle_claude/references_hd
# landmark rows: chin (02: collar top), waist (02: fist bottom), cape hem, sole
BASE_00="245,610,1268,1407"; BASE_01="268,625,1222,1360"; BASE_02="290,785,1235,1379"
B_00="260,665,1360,1510"; B_01="270,683,1300,1503"; B_02="300,822,1325,1469"
C_00="255,615,1345,1489"; C_01="265,620,1335,1471"; C_02="290,798,1295,1463"
# part polygons in the drawing's coordinates (B: silver parts by colour inside the polygon; C: the polygon)
B00=("100,0;924,0;924,330;700,330;650,380;600,330;580,300;580,120;395,120;395,300;360,330;320,330;100,330:lowsatfill"
     "100,330;320,330;345,360;330,420;330,480;320,700;300,930;100,930:lowsatfill"
     "924,330;700,330;690,400;700,450;730,500;735,700;740,930;924,930:lowsatfill")
B01=("100,0;924,0;924,330;780,330;720,360;600,330;590,320;590,130;425,130;425,320;410,330;300,360;240,330;100,330:lowsatfill"
     "100,330;240,330;300,360;300,430;262,450;258,700;250,930;100,930:lowsatfill"
     "924,330;780,330;720,360;720,430;758,450;762,700;770,930;924,930:lowsatfill")
B02=("100,0;924,0;924,640;100,640:lowsatfill")
C00=("100,0;215,0;440,300;425,320;410,340;360,350;330,380;300,440;265,500;255,600;250,700;240,760;240,930;100,930"
     "924,0;800,0;570,320;560,335;600,340;650,372;665,395;700,440;735,500;740,600;745,700;745,760;760,820;770,930;924,930")
C01=("100,0;200,0;455,315;455,332;345,335;305,360;300,450;275,550;258,650;244,750;235,800;235,930;100,930"
     "924,0;820,0;565,315;565,332;675,335;715,360;720,450;745,550;762,650;780,750;790,800;790,930;924,930")
C02=("100,0;175,0;330,190;300,200;290,250;250,250;250,420;290,520;305,600;310,930;100,930"
     "290,185;320,185;335,280;370,330;420,355;510,365;600,355;650,330;690,280;705,185;732,185;725,310;690,385;640,428;580,452;510,460;440,452;380,420;325,370;295,300"
     "175,0;200,0;462,328;442,345"
     "845,0;820,0;568,322;590,338"
     "924,0;845,0;690,190;720,200;730,250;770,250;770,420;730,520;715,600;710,930;924,930"
     "198,738;270,738;270,820;198,820:not"
     "748,738;820,738;820,820;748,820:not")
run() {  # tier view src_y base_y polys...
    local tier=$1 view=$2 sy=$3 by=$4
    shift 4
    local M=$W/tier_$tier
    mkdir -p $M/raw/round2 $M/raw/preconform $M/raw/band_warp
    [ -f $M/raw/round2/$view ] || cp $M/$view $M/raw/round2/$view
    local args=()
    for p in "$@"; do args+=(--part-poly "$p"); done
    local out
    out=$(python3 $S/l1_band_warp.py --src $M/raw/round2/$view --base $WB/$view --out $M/raw/preconform/$view \
        --src-y "$sy" --base-y "$by" "${args[@]}" --record $M/raw/band_warp/${view%.png}.json)
    echo "$tier $view: $(echo "$out" | head -1)"
    local polys=()
    while IFS= read -r line; do polys+=(--part-poly "${line#POLY }"); done < <(echo "$out" | grep "^POLY ")
    local edit=()
    [ -f $M/raw/region_edit/$view ] && edit=(--from-edit "$view=$M/raw/region_edit/$view")
    python3 $S/conform_to_base.py --masters $M --base $WB --views $view --v "${polys[@]}" "${edit[@]}" \
        --note $view="band-warped onto the base (raw/band_warp/), back part masked (its own model)" \
        | sed -E 's/; largest dropped.*flags/ flags/' | cut -c1-260
    if [ $tier = c ]; then  # fix (2): the cloth to the back view's indigo (02: the repainted sleeves)
        python3 $S/l1_grade_indigo.py $M/raw/round2/02_back.png 520 $M/$view --fresh | tail -1
    fi
}
want() { [ -z "${SEL_T:-}" ] || [ "$SEL_T" = "$1" ]; }
SEL_T=${1:-}
shift || true
VIEWS="${*:-00 01 02}"
for t in b c; do
    want $t || continue
    for v in $VIEWS; do
        case $v in 00) view=00_three_quarter.png ;; 01) view=01_front.png ;; 02) view=02_back.png ;; esac
        T=${t^^}
        sy_var=${T}_$v; by_var=BASE_$v; pv=$T$v[@]
        run $t $view "${!sy_var}" "${!by_var}" "${!pv}"
    done
done
