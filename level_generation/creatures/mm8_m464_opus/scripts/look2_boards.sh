#!/bin/bash
# all pictures of the second look, three at a time (one call for the server: CAP=10 on_server.sh bash look2_boards.sh)
P=$(cd "$(dirname "$0")/.." && pwd); export TMPDIR=$P/work/tmp T=3 P; O=review/look2
cat <<X | xargs -P 3 -d '\n' -I{} bash -c '"$P/py" {} || echo "FAILED {}"'
boards.py
look.py review/look2/a_head_turned.png
boards2.py head
boards2.py turn
boards2.py boots
boards2.py hands
strip.py clips $O/5_attack.png Attack n=12 frames=0-33 res=420 views=0:5,90:5,-35:12 size=2.1 wh=.85 cull=1
strip.py clips $O/5b_claw.png Attack n=6 frames=9-19 res=480 views=-35:10,-100:10,0:40 size=.55 follow=B_R_Hand wh=1 cull=1
strip.py clips $O/5c_shoulder.png Attack n=5 frames=6-16 res=520 views=-20:0,-80:0,160:10 size=.62 follow=B_R_UpperArm wh=1 cull=1
strip.py clips $O/6_hip_hand.png Standing n=1 res=700 views=0:0,60:10,120:0,160:10 size=.45 follow=B_L_Hand wh=1 cull=1
strip.py clips $O/7_hit_death.png Hit,Death n=9 res=400 views=0:5,90:5 size=2.1 wh=1 cull=1
strip.py clips $O/8_walk_run_fidget.png Walking,Running,Fidget n=8 res=400 views=0:5,90:5 size=2.0 wh=.8 cull=1
strip.py clips $O/9_silhouette_200.png Standing,Attack,Walking n=8 res=230 views=0:5,-35:5 size=1.9 wh=.9
strip.py clips $O/9_silhouette_96.png Standing,Attack,Walking n=8 res=110 views=0:5,-35:5 size=1.9 wh=.9
X
