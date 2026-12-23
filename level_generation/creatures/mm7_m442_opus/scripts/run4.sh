export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp      # /tmp is at its quota
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; R=$P/review
LIMIT=900 $P/scripts/b.sh "seq.py head.py + torso.py + trousers.py + sickle.py + high.py + low.py + shot.py $P/work/low.blend $R/low_head.png views=front,tq,left,back zoom=head + shot.py $P/work/low.blend $R/low_torso.png views=front,tq,left,back at=0,0,1.12 size=.8 + rig_mesh.py" || exit 1
bash $P/scripts/motion.sh
