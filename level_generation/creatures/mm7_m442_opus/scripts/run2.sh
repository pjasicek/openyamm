export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp      # /tmp is at its quota
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; R=$P/review
LIMIT=900 $P/scripts/b.sh "seq.py body.py + head.py + shot.py $P/work/head.blend $R/head.png views=front,tq,left,back zoom=head"
LIMIT=900 $P/scripts/b.sh "seq.py sleeves.py L" "seq.py sleeves.py R"
