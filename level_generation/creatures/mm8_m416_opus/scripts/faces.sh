#!/bin/bash
# head beside its master: front and eyes close, detailed and game mesh -> review/inputs/h.png
cd "$(dirname "$0")/.."; I=review/inputs; for m in ${@:-head low}; do ./py headlook.py $I/_$m.png mesh=$m views=front,tq,left res=640 tint=1 > /dev/null; ./py headlook.py $I/_e$m.png mesh=$m views=front crop=440,330,840,730 res=640 tint=1 >/dev/null; done
./py headlook.py $I/_m.png mesh=head views=master,mleft res=640 > /dev/null; ./py headlook.py $I/_em.png mesh=head views=master crop=440,330,840,730 res=640 >/dev/null
python3 - ${@:-head low} <<'P'
import sys
from PIL import Image
I='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus/review/inputs/_'
R=[[I+m+'.png',I+'e'+m+'.png'] for m in sys.argv[1:]]+[[I+'m.png',I+'em.png']]
o=Image.new('RGB',(2560,640*len(R)))
for y,r in enumerate(R):
    x=0
    for q in r: i=Image.open(q); o.paste(i,(x,y*640)); x=1920
o.save(I[:-1]+'h.png')
P
