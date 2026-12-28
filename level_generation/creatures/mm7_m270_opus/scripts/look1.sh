#!/bin/bash
# Stand, export, large grey stills of the shape: look1.sh [noclip]  -> work/film/shape, joined in work/tmp/shape1.png and shape2.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus; D=$P/work/film/shape; export OMP_NUM_THREADS=4
[ "$1" = noclip ] || python3 $P/scripts/clips.py Standing
$P/../claude_shared/gltf_venv/bin/python $P/scripts/export.py | grep -v frames
MODE=grey $P/../opus_wave/leadg_stills.sh $P/export/mm7_m270.glb $D Standing:0 "under=0:-25,quarter=35:5,left=90:0,back=180:0,head=0:0:B_Head:.40,head34=35:5:B_Head:.40,headside=90:0:B_Head:.40,chest=20:0:B_Spine1:.62,shoulder=70:5:B_L_UpperArm:.36,backarm=150:5:B_L_UpperArm:.40,hf=0:0:B_L_Hand:.26,hq=40:10:B_L_Hand:.26,hin=-60:10:B_L_Hand:.26,rhand=-40:0:B_R_Hand:.28,crown=0:0:B_Head:.30,armpit=130:-5:B_L_Wing:.42,front=0:0" $P/export/mm7_m270_staff_opus.glb=Staff
python3 $P/scripts/sheet.py $D $P/work/tmp/shape1.png 900 front quarter left back
python3 $P/scripts/sheet.py $D $P/work/tmp/shape2.png 640 head head34 headside / chest shoulder backarm
python3 $P/scripts/sheet.py $D $P/work/tmp/shape3.png 640 hf hq hin / rhand armpit under
