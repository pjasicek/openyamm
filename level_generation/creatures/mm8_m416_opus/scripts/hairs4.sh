#!/bin/bash
# hair from both sides, behind and three-quarter behind, detailed mesh above, game mesh below: hairs4.sh out.png
cd "$(dirname "$0")/.."; T_=work/tmp; V=${2:-180:5,140:5,90:0,-90:0}
./py headlook.py $T_/h_1.png mesh=garments,head,headgear views=$V crop=40,240,1240,1440 res=640 tint=1 > /dev/null & ./py headlook.py $T_/h_2.png mesh=low views=$V crop=40,240,1240,1440 res=640 tint=1 > /dev/null & wait
python3 -c "
from PIL import Image, ImageDraw
import sys
a,b=(Image.open('work/tmp/h_%d.png'%k).convert('RGB') for k in (1,2)); r=Image.new('RGB',(a.width,a.height*2)); r.paste(a,(0,0)); r.paste(b,(0,a.height)); d=ImageDraw.Draw(r); d.text((8,6),'detailed mesh',fill=(255,235,140)); d.text((8,646),'game mesh LOD0, no normal map',fill=(255,235,140)); r.save(sys.argv[1])" "$1"
