#!/usr/bin/env bash
# armviews.sh <glb> <out.png>: raised arms on LOD2 (above) and LOD3 (below), tier B
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; G=$(realpath "$1"); W=$P/work/tmp
f() { echo "view.py $G $W/w$1.png b lod=$1 cols=4 res=640 Attack:13:-120/15:@B_R_UpperArm:.5 Attack:13:40/15:@B_L_UpperArm:.5 Attack:13:-90/0:@B_R_UpperArm:.5 Attack:24:150/15:@B_L_UpperArm:.5"; }
bash $P/scripts/bl.sh "$(f 2)" -- "$(f 3)" | grep "VIEW\|rror"
python3 -c "
import sys; from PIL import Image
o=Image.new('RGB',(2560,1280)); [o.paste(Image.open(f'$W/w{i}.png').convert('RGB'),(0,640*(i-2))) for i in (2,3)]; o.save(sys.argv[1])" "$2"
