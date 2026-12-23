#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp
# round.sh "parts to rebuild": rebuild, game mesh, rig, clay pictures and close-ups (work/tmp/z.png)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; L=$P/work/low.blend; H=$P/work/high.blend
for f in $P/scripts/*.py; do python3 -m py_compile $f || exit 1; done
if [[ $1 ]]; then export FROM=parts PARTS="$1"; else export FROM=low; fi
bash $P/scripts/run6.sh > $P/work/logs/_run6.txt 2>&1; grep -E "rror|LOW|RIG|beneath|unfold|-> 1|TRIM|File|BANDS|tip" $P/work/logs/_run6.txt | cut -c1-1300; grep -qE "^== .*-> 1$" $P/work/logs/_run6.txt && exit 1
bash $P/scripts/looks6.sh | grep -E "rror|^== .*-> 1$"
$P/scripts/b.sh "seq.py shot.py $L $P/work/tmp/z1.png views=front,tqr,low at=0,-.1,1.15 size=.26 res=900 + shot.py $L $P/work/tmp/z2.png views=front,tq,left at=0.0,-.1,1.47 size=.15 res=900 + shot.py $L $P/work/tmp/z3.png views=tq,15/30,-35/30 at=0,-.02,1.35 size=.26 res=900 + shot.py $L $P/work/tmp/z4.png views=front,tq,left at=0,-.1,1.47 size=.15 res=900 wire=1 objs=Skin,Eye.L,Eye.R" | grep -E "rror|^== .*-> 1$"
python3 -c "
from PIL import Image
a=[Image.open('$P/work/tmp/z%d.png'%i).convert('RGB') for i in (1,2,3,4)]
w=Image.new('RGB',(2700,3600)); [w.paste(x,(0,900*i)) for i,x in enumerate(a)]; w.save('$P/work/tmp/z.png')"
