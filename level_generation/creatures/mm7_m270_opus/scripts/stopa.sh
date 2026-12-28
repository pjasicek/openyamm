#!/bin/bash
# Everything for STOP A from the sources: meshes, clips, gates, films, stills, sheets. Logs in work/logs, pictures in review/stopA.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m270_opus; export OMP_NUM_THREADS=4; S=$P/export/mm7_m270_staff_opus.glb; A=$P/review/stopA; G=$P/export/mm7_m270.glb; mkdir -p $A
if [ "$1" != pictures ]; then
bash $P/scripts/build_mesh.sh > $P/work/logs/build.txt 2>&1; grep -q '^thumb' $P/work/logs/build.txt || { tail -n 5 $P/work/logs/build.txt; exit 1; }
bash $P/scripts/all_clips.sh Standing Attack Walking Jog Hit Fidget Death > $P/work/logs/clips.txt 2>&1
fi
W=1.23 J=1.55 bash $P/scripts/gates.sh > $P/work/logs/gates.txt 2>&1 &
(bash $P/scripts/look1.sh noclip > $P/work/logs/look1.txt 2>&1
MODE=grey $C/opus_wave/leadg_stills.sh $G $P/work/film/grip Standing:0 "g0=0:0:B_L_Hand:.24,g90=90:0:B_L_Hand:.24,g180=180:0:B_L_Hand:.24,g270=-90:0:B_L_Hand:.24,gtop=40:70:B_L_Hand:.24,r0=-60:5:B_R_Hand:.30,r1=30:5:B_R_Hand:.30,rb=-150:5:B_R_Hand:.30,feet=15:10:B_L_Foot:.60,feets=90:3:B_L_Foot:.60,arm=60:8:B_L_Wing:.46,armb=150:8:B_R_Wing:.46" $S=Staff > $P/work/logs/grip.txt 2>&1
$C/opus_wave/leadg_film.sh mm7_m270 $G $P/work/film/own Attack,Walking,Jog,Hit,Fidget $S Staff > $P/work/logs/film.txt 2>&1
STEP=4 $C/opus_wave/leadg_film.sh mm7_m270 $G $P/work/film/fall Death $S Staff > $P/work/logs/film2.txt 2>&1
STEP=1 $C/opus_wave/leadg_film.sh mm7_m270 $G $P/work/film/blow Attack $S Staff > $P/work/logs/film4.txt 2>&1) &
(python3 $P/scripts/head_sheet.py $A/02_head.png; python3 $P/scripts/body_sheet.py $A/01_body.png; python3 $P/scripts/runs.py > $P/work/logs/runs.txt; python3 $P/scripts/trace.py $A/05_attack_paths.png Attack .633; python3 $P/scripts/corner.py > $P/work/logs/corner.txt
CLIPS=$P/work/corner.npz python3 $P/scripts/strip.py $P/work/tmp/corner.png Look:.0333:0/0:B_Head:.7 Look:.0667:0/0:B_Head:.7 Look:.1:0/0:B_Head:.7 Look:.1333:0/0:B_Head:.7 Look:.2:0/0:B_Head:.7 Look:.2333:0/0:B_Head:.7 Look:.6667:0/0:B_Head:.7 Look:.7:0/0:B_Head:.7 cols=4 res=480) > $P/work/logs/sheets.txt 2>&1 &
wait
python3 $P/scripts/sheet.py $P/work/film/grip $A/03_hands_feet_shoulders.png 620 g0 g90 g180 g270 gtop / r0 r1 rb feet feets / arm armb
python3 $P/scripts/limbs.py > $P/work/logs/limbs.txt; python3 $P/scripts/collect.py
