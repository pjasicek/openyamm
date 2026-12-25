source $(dirname $0)/env.sh      # c_front.sh: STOP pictures of the motion: blow from the front and side, path of the axe, armpits, both hands on the haft
B strip.py $P/review/a_blow.png zoom=1.55,1.5,.72 Attack:front:.5,.567,.6,.633,.667,.7 Attack:left:.5,.567,.6,.633,.667,.7 | grep -i error
B traj.py $P/review/a_traj.png Attack | tail -12
B armview.py | tail -3
B handcam.py $P/review/a_hand_r.png Attack R 0,.13,.3,.43,.57,.63,.7,1.0 | tail -3; exit 0
