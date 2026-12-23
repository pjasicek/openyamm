#!/usr/bin/env bash
# The standard textured review: views.sh <glb> <out.png> [tier]
G=$(realpath "$1"); D=$PWD/work/v; T=${3:-0}; mkdir -p "$D"
TAIL=2 scripts/par.sh "view.py $G $D/1.png $T Standing:0:0:0:0,0,.9:2 Standing:0:35:0:0,0,.9:2 Standing:0:90:0:0,0,.9:2 Standing:0:180:0:0,0,.9:2" "view.py $G $D/2.png $T Standing:0:0:0:0,-.05,1.6:.5 Standing:0:40:0:0,-.05,1.6:.5 Standing:0:-60:0:0,-.05,1.6:.5 Standing:0:170:15:0,-.05,1.6:.5" "view.py $G $D/3.png $T Attack:.6:15:0:0,-.2,.95:2.3 Attack:.85:40:5:0,-.2,.95:2.3 Hit:.2:20:0:0,0,.9:2.2 Running:.3:70:0:0,0,.9:2.3" | grep -v "^==.*-> 0" | cut -c1-300
python3 -c "
from PIL import Image
import sys
o=Image.new('RGB',(2560,1920)); [o.paste(Image.open(sys.argv[1]+f'/{i+1}.png').convert('RGB'),(0,i*640)) for i in range(3)]; o.save(sys.argv[2])" "$D" "$2"
