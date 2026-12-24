#!/bin/bash
# head with bandanna and hair from five sides, detailed above, game mesh below -> review/inputs/hh.png
cd "$(dirname "$0")/.."; I=review/inputs; ./py headlook.py $I/_h1.png mesh=${1:-head,headgear} views=front,tq,left,180:0,-90:0 res=512 crop=${2:-150,60,1130,1040} tint=1 >/dev/null; ./py headlook.py $I/_h2.png mesh=low views=front,tq,left,180:0,-90:0 res=512 crop=${2:-150,60,1130,1040} tint=1 >/dev/null
python3 -c "
from PIL import Image
I='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus/review/inputs/'
a=Image.open(I+'_h1.png');b=Image.open(I+'_h2.png');o=Image.new('RGB',(a.width,a.height+b.height));o.paste(a,(0,0));o.paste(b,(0,a.height));o.save(I+'hh.png')"
