#!/bin/bash
# Captures of every mockup view, state and width into captures/, with headless Chrome at the view's own size
# (W x 900: 16:9 1600, 4:3 1200, 21:9 2100, 2:1 1800, 20:9 2000). Also writes captures/manifest.js, which viewer.html
# reads for its gallery. The captures are JPEG (quality 90) to keep the folder small.
#
#   bash level_generation/ui/summoner_hud_20261210/shoot.sh
set -u
HERE=/home/pjasicek/github/OpenYAMM/level_generation/ui/summoner_hud_20261210
OUT=$HERE/captures
mkdir -p "$OUT"
declare -A WIDTH=([16x9]=1600 [4x3]=1200 [21x9]=2100 [2x1]=1800 [20x9]=2000)
MANIFEST=$OUT/manifest.js
# Chrome writes PNG only: each shot goes through this one file and is stored as JPEG (quality 90)
SCRATCH=$OUT/shot_in_progress.png
echo "window.CAPTURES = [" > "$MANIFEST"

# shot <file stem> <query> <aspect> <caption>
shot()
{
    local name=$1 query=$2 aspect=$3 caption=$4
    local w=${WIDTH[$aspect]}
    : > "$SCRATCH"
    google-chrome --headless --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
        --virtual-time-budget=4000 --window-size="$w,900" \
        --screenshot="$SCRATCH" "file://$HERE/index.html?$query&export=1" >/dev/null 2>&1
    if [ -s "$SCRATCH" ] && convert "$SCRATCH" -quality 90 "$OUT/$name.jpg"; then
        echo "  {file: '$name.jpg', query: '$query', caption: '$caption'}," >> "$MANIFEST"
        echo "$name.jpg"
    else
        echo "FAILED $name" >&2
    fi
}

for prop in a b c; do
    for st in one gm2 three mm9; do
        shot "party_${prop}_${st}_16x9" "view=party_$prop&state=$st&aspect=16x9" 16x9 "Party ${prop^^}: $st, 16:9"
    done
    for aspect in 4x3 21x9; do
        shot "party_${prop}_three_$aspect" "view=party_$prop&state=three&aspect=$aspect" "$aspect" "Party ${prop^^}: three Summoners, $aspect"
    done
    shot "party_${prop}_three_16x9_zoom" "view=party_$prop&state=three&aspect=16x9&zoom=1" 16x9 "Party ${prop^^}: three Summoners, zoomed 2x"
done
for prop in s1 s2 s3; do
    for st in one two dead hold bond frenzy timed; do
        shot "solo_${prop}_$st" "view=solo_$prop&state=$st" 16x9 "Solo ${prop^^}: $st"
    done
done
for prop in t1 t2 t3; do
    for mode in party solo; do
        for aspect in 2x1 20x9; do
            for open in 0 1; do
                shot "touch_${prop}_${mode}_${aspect}_open$open" "view=touch_$prop&mode=$mode&aspect=$aspect&open=$open" \
                    "$aspect" "Touch ${prop^^}: $mode, $aspect, $([ $open = 1 ] && echo open || echo closed)"
            done
        done
    done
done
# the global pet bar (user decision 2026-12-10): three placements, S1 and T2 with the five global orders
for prop in g1 g2 g3; do
    for aspect in 16x9 4x3 21x9; do
        shot "global_${prop}_three_$aspect" "view=global_$prop&state=three&aspect=$aspect" "$aspect" "Global ${prop^^}: three Summoners, $aspect"
    done
    shot "global_${prop}_mm9_16x9" "view=global_$prop&state=mm9&aspect=16x9" 16x9 "Global ${prop^^}: MM9 hirelings, 16:9"
done
# G4: the orders built into the basebar (compass and grid), every state at 16:9, the three-Summoner state at every
# width, zoomed shots of the compartment, and its touch form
for layout in g4 g4g; do
    lname=$([ $layout = g4 ] && echo compass || echo grid)
    for st in one trio three follow nopet; do
        shot "global_${layout}_${st}_16x9" "view=global_$layout&state=$st&aspect=16x9" 16x9 "G4 $lname: $st, 16:9"
    done
    for aspect in 4x3 21x9; do
        shot "global_${layout}_three_$aspect" "view=global_$layout&state=three&aspect=$aspect" "$aspect" "G4 $lname: three Summoners, $aspect"
    done
    shot "global_${layout}_three_16x9_zoom" "view=global_$layout&state=three&aspect=16x9&zoom=1" 16x9 "G4 $lname: three Summoners, zoomed 2x"
    shot "global_${layout}_trio_16x9_zoom" "view=global_$layout&state=trio&aspect=16x9&zoom=1" 16x9 "G4 $lname: three members, Attack pressed, zoomed 2x"
done
shot "global_g4_one_4x3" "view=global_g4&state=one&aspect=4x3" 4x3 "G4: one member, 4:3"
for aspect in 2x1 20x9; do
    for open in 0 1; do
        shot "touch_tb_party_${aspect}_open$open" "view=touch_tb&mode=party&aspect=$aspect&open=$open" \
            "$aspect" "Touch G4: $aspect, $([ $open = 1 ] && echo ring open || echo closed)"
    done
done
for st in one two dead hold bond frenzy timed; do
    shot "solo_sg_$st" "view=solo_sg&state=$st" 16x9 "Solo S1 global bar: $st"
done
for mode in party solo; do
    for aspect in 2x1 20x9; do
        for open in 0 1; do
            shot "touch_tg_${mode}_${aspect}_open$open" "view=touch_tg&mode=$mode&aspect=$aspect&open=$open" \
                "$aspect" "Touch T2 global: $mode, $aspect, $([ $open = 1 ] && echo ring open || echo closed)"
        done
    done
done
shot gamepad "view=gamepad" 16x9 "Gamepad: the Back layer"
shot icons "view=icons" 16x9 "Icons: commands, stances, spells"
echo "];" >> "$MANIFEST"
rm -f /home/pjasicek/github/OpenYAMM/level_generation/ui/summoner_hud_20261210/captures/shot_in_progress.png
