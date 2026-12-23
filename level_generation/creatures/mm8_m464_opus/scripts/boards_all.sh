P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m464_opus; export TMPDIR=$P/work/tmp T=5
bash $P/scripts/gateall.sh > $P/work/logs/gates.out 2>&1
bash $P/scripts/stopa.sh export
$P/py strip.py clips review/stopA/4_attack.png Attack n=12 frames=0-33 res=420 views=0:5,90:5,-35:12 size=2.1 wh=.85 cull=1
$P/py strip.py clips review/stopA/4b_blow_right_hand.png Attack n=7 frames=11-17 res=420 views=-35:10,-100:10,0:40 size=.62 follow=B_R_Hand wh=1 cull=1
$P/py strip.py clips review/stopA/4c_left_hand.png Attack n=9 frames=0-33 res=420 views=60:10,130:5 size=.62 follow=B_L_Hand wh=1 cull=1
$P/py strip.py clips review/stopA/6_hit_death.png Hit,Death n=9 res=400 views=0:5,90:5 size=2.1 wh=1 cull=1
$P/py strip.py clips review/stopA/7_walk_run_fidget.png Walking,Running,Fidget n=8 res=400 views=0:5,90:5 size=2.0 wh=.8 cull=1
$P/py strip.py clips review/stopA/8_hip_hand.png Standing n=1 res=700 views=0:0,60:10,120:0,160:10 size=.45 follow=B_L_Hand wh=1 cull=1
echo R2 DONE
