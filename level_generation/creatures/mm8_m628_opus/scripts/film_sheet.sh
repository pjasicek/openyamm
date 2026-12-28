#!/usr/bin/env bash
# film_sheet.sh <out dir name> <step> <clips> <view/Clip_angle ...>: leadg_film.sh of work/body.glb, then the chosen sheets below each other -> work/tmp/<name>.png
P=$(dirname "$(dirname "$(realpath "$0")")"); n=$1; s=$2; c=$3; shift 3
STEP=$s bash $P/../opus_wave/leadg_film.sh mm8_m628 $P/work/body.glb $P/work/film/$n $c | grep -v SHEET
$P/../claude_shared/gltf_venv/bin/python -c "
import sys; from PIL import Image
a=[Image.open('$P/work/film/$n/'+x+'.png').convert('RGB') for x in sys.argv[1:]]; w=max(x.width for x in a); o=Image.new('RGB',(w,sum(x.height for x in a))); y=0
for x in a: o.paste(x,(0,y)); y+=x.height
o.save('$P/work/tmp/$n.png'); print(o.size)" "$@"
