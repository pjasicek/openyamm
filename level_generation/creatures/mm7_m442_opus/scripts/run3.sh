export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp      # /tmp is at its quota
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; R=$P/review
LIMIT=900 $P/scripts/b.sh "seq.py sleeves.py L + shot.py $P/work/sleeve_L.blend $R/sleeve_L.png views=front,tq,left,back at=.33,0,1.0 size=.75"  "seq.py sleeves.py R + shot.py $P/work/sleeve_R.blend $R/sleeve_R.png views=front,tq,right,back at=-.33,0,1.0 size=.75"
