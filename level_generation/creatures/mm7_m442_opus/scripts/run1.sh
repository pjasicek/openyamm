export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp      # /tmp is at its quota
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; R=$P/review
LIMIT=900 $P/scripts/b.sh "seq.py torso.py + shot.py $P/work/torso.blend $R/torso.png views=front,tq,left,back at=0,0,1.14 size=.60 + trousers.py + shot.py $P/work/trousers.blend $R/trousers.png views=front,left,back,tq at=0,0,.72 size=.62"
