#!/usr/bin/env bash
# picture_a2.sh: the one picture before the UV freeze: head (master, detailed, game mesh) and the bow hand; writes review/a2_head_and_hand.png
D=$(dirname "$(realpath "$0")"); cd "$D/.." || exit 1
export TAIL=1; H="views=front,-35/0,left at=0,-.054,1.542 size=.393 res=1000"; Z="at=B_L_Hand zoom=.20,.20,0 px=2000"
bash "$D/bl.sh" "shot.py work/high_w.blend work/z2_h.png $H" "shot.py work/rigged.blend work/z2_l.png $H" -- "strip.py work/z2_a.png Standing:front:0,.03 Standing:-20/50:0,.03 Standing:60/0:0,.03 Running:front:0,.03 Running:-20/50:0,.03 Running:60/0:0,.03 $Z" "strip.py work/z2_b.png Attack:front:1,1.03 Attack:-110/0:1,1.03 Attack:80/0:1,1.03 $Z" > work/logs/a2.txt 2>&1
grep "rror" work/logs/a2.txt; python3 "$D/picture_a2.py"
