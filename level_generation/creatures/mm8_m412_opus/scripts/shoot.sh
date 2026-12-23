#!/usr/bin/env bash
# Candidate shots in the game, three runs at once: shoot.sh <name>
n=$1; for m in "" fight look; do (python3 -B scripts/ingame.py . $n${m:+_$m} --world mm8 --ids 10,11,12 --cand ${m:+--$m} 2>&1 | grep -v Traceback | tail -3 | cut -c1-250; grep -h "load failed" review/ingame/$n${m:+_$m}/game.log) & done; wait
python3 - $n <<'PY'
from PIL import Image
import glob,sys
R='review/ingame/'; W=1000; o=Image.new('RGB',(3000,1446))
for r,l in enumerate((sorted(glob.glob(R+'before/*.png'))[:3],sorted(glob.glob(R+sys.argv[1]+'/*.png'))[:3])):
    for c,p in enumerate(l):
        im=Image.open(p).convert('RGB'); w,h=im.size; im=im.crop((int(w*.15),int(h*.05),int(w*.85),int(h*.95))) if c<2 else im.crop((int(w*.36),int(h*.36),int(w*.64),int(h*.72))); o.paste(im.resize((W,int(im.size[1]*W/im.size[0]))),(c*W,r*723))
o.save('review/ingame_'+sys.argv[1]+'.png')
PY
