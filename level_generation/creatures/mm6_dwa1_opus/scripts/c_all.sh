source $(dirname $0)/env.sh      # head to rig, then the skeleton of every clip and its strips
bash $P/scripts/c_low.sh all | cut -c1-400; B rig_mesh.py | cut -c1-300; bash $P/scripts/c_clips.sh fast; F=clip=work/fast.npz
B strip.py $P/review/s_attack.png $F Attack:tq:14 Attack:left:14 Attack:front:14; B strip.py $P/review/s_rest.png $F Hit:tq:12 Fidget:tq:14 Death:tq:14 Death:left:14; exit 0
