#!/bin/bash
cd "$(dirname "$0")/.."; ./py grip_view.py review/inputs/g.png | tail -1; python3 -c "
from PIL import Image
I='review/inputs/g.png'; a=Image.open(I).crop((0,0,3220,460)); o=Image.new('RGB',(1840,920)); o.paste(a.crop((0,0,1840,460)),(0,0)); o.paste(a.crop((1840,0,3220,460)),(0,460)); o.save('review/inputs/g2.png')"
