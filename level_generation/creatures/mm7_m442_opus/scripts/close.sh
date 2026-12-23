#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp
# close-ups of eyes, opening, armholes and ear: work/tmp/y.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; L=$P/work/low.blend; H=$P/work/high.blend
$P/scripts/b.sh "seq.py shot.py $H $P/work/tmp/y1.png views=front,tq,left at=.03,-.1,1.485 size=.07 res=900 + shot.py $L $P/work/tmp/y2.png views=front,tq,left at=.03,-.1,1.485 size=.07 res=900 + shot.py $L $P/work/tmp/y3.png views=back,150/10,-150/10 at=0,.04,1.17 size=.42 res=900 + shot.py $L $P/work/tmp/y4.png views=60/0,front,tqr at=.0,-.1,1.2 size=.36 res=900 + shot.py $H $P/work/tmp/y5.png views=back,150/10,-150/10 at=0,.04,1.17 size=.42 res=900 + shot.py $L $P/work/tmp/y6.png views=60/0,-60/0,left at=0,0,1.47 size=.24 res=900" | grep -E "rror|-> 1$"
python3 -c "
from PIL import Image
a=[Image.open('$P/work/tmp/y%d.png'%i).convert('RGB') for i in (1,2,3,4,5,6)]
w=Image.new('RGB',(2700,5400)); [w.paste(x,(0,900*i)) for i,x in enumerate(a)]; w.resize((1500,3000)).save('$P/work/tmp/y.png')"
