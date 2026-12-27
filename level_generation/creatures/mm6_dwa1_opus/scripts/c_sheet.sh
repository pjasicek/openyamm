source $(dirname $0)/env.sh      # c_sheet.sh: turnaround, head and hands on the game mesh in the standing pose, line-up
for v in front left back tq tqr; do B strip.py $P/work/tmp/turn_$v.png zoom=1.55,1.25,.70 Standing:$v:1 | grep -i error; done
TH=4 B strip.py $P/review/a_head.png on=B_Head zoom=.50,.46,.06 Standing:front:1 Standing:tq:1 Standing:left:1 Standing:back:1 | grep -i error
S $P/work/low.blend $P/review/a_face.png views=front,tq,left zoom=face size=.30 res=800
S $P/work/low.blend $P/review/a_hand_open.png zoom=hand views=front,left,right,low,back at=.50,-.03,.56 size=.24 res=560
S $P/work/low.blend $P/review/a_hand_grip.png zoom=hand views=front,left,right,low,back at=-.50,-.03,.56 size=.24 res=560
[ -f /home/pjasicek/github/OpenYAMM/assets_dev/worlds/mm7/models/mm7_m190.glb ] && B lineup.py | grep -E "LINE|rror"; exit 0
