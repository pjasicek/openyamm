#!/bin/bash
# stop_a3.sh: every picture and film the lead asked for at STOP A3 -> review/claude/stop_a3
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_7m452_astra; K=$P/scripts/claude; PY=$C/claude_shared/gltf_venv/bin/python; O=$P/review/claude/stop_a3; T=$P/work/tmp; mkdir -p $O; export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
$PY $K/boards.py $O &
V=0:0:B_Head:.44; for a in 45 90 135 180 225 270 315; do V=$V,$a:0:B_Head:.44; done
$PY $K/posed.py $O/head_eight_sides.png Standing:0 620 4 $V nobill > /dev/null &
for q in Standing:0 Attack:12 Attack:23 Attack:24; do n=$(echo $q | tr -d :); for s in L R; do W=""; for a in 0 90 180 270; do W=$W,$a:12:B_${s}_Hand:.32; done; $PY $K/posed.py $T/hd_${n}_$s.png $q 520 4 ${W#,} > /dev/null & done; done
$PY $K/posed.py $O/fleece_hem.png Standing:0 720 4 0:5:.15:0:1.32:.42,60:10:.17:0:1.35:.42,150:10:.17:0:1.35:.42,270:5:-.15:0:1.35:.42,0:2:0:0:.86:.55,90:2:0:0:.86:.55,180:2:0:0:.86:.55,30:-35:0:0:.86:.55 nobill > /dev/null &
$PY $K/posed.py $O/soles_topknot_bracers.png Standing:0 720 4 20:5:.17:0:.10:.36,90:3:.17:0:.10:.36,180:5:.17:0:.10:.36,40:-40:.17:0:.06:.36,90:15:0:.02:1.72:.28,180:30:0:.02:1.72:.28,0:20:B_L_Hand:.28,160:-10:B_L_Hand:.36 > /dev/null &
A=0:3:.30:0:1.22:.62,45:3:.30:0:1.22:.62,90:3:.25:0:1.22:.62,180:3:.30:0:1.22:.62
$PY $K/posed.py $O/arms_game_mesh.png Standing:0 700 4 $A nobill > /dev/null &
$PY $K/posed.py $O/arms_sculpted.png Standing:0 700 4 $A nobill high > /dev/null &
$PY $K/posed.py $O/corpse.png Dead:0 640 4 90:4:0:.6:.2:2.2,270:25:0:.6:.2:2.2,0:70:0:.6:.2:2.2,150:20:0:.6:.2:2.2 colour > /dev/null &
wait
$PY - $T $O <<'Y'
import sys; from PIL import Image, ImageDraw, ImageFont
T, O = sys.argv[1:]; ft = ImageFont.load_default(26)
for s, nm in (('L', 'left'), ('R', 'right')):
    r = [(Image.open(f'{T}/hd_{n}_{s}.png').convert('RGB'), t) for n, t in (('Standing0', 'Standing'), ('Attack12', 'Attack 0.40 s'), ('Attack23', 'Attack 0.77 s'), ('Attack24', 'Attack 0.80 s, hit'))]
    w, h = r[0][0].size; o = Image.new('RGB', (w, 4 * h))
    for i, (im, t) in enumerate(r): o.paste(im, (0, i * h)); ImageDraw.Draw(o).text((10, i * h + 8), t, fill=(255, 235, 90), font=ft)
    o.save(f'{O}/hand_{nm}.png')
Y
bash $K/bigfilm.sh $O/attack_large.mp4 Attack .8
bash $K/bigfilm.sh $O/standing.mp4 Standing 0
bash $K/bigfilm.sh $O/fidget.mp4 Fidget 0
$PY $K/strip.py $O/attack_frames.png $P/work/claude/rig.npz $P/work/claude/bill.npz 0:4,90:4,270:4,0:75 3-39-4 480 3.1 $P/work/claude/clips.npz:Attack --path
for f in $O/*.mp4; do ffprobe -v error -show_entries stream=width,height,duration -of csv=p=0 $f; done; ls -la $O
