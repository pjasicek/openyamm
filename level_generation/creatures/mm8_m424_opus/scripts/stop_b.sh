#!/usr/bin/env bash
# stop_b.sh: textured pictures from the final GLB for STOP B -> review/B_*.png (tview.py: one row per tier)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus; G=$P/export/mm8_m424.glb; R=$P/review; V="bash $P/scripts/tv.sh"
$V 900 $G $R/B_turnaround.png abc Standing:0:0:3:0,0,.92:1.95 Standing:0:-45:3:0,0,.92:1.95 Standing:0:-90:3:0,0,.92:1.95 Standing:0:180:3:0,0,.92:1.95 Standing:0:90:3:0,0,.92:1.95 &
$V 900 $G $R/B_faces.png abc Standing:0:0:2:0,-.05,1.64:.34 Standing:0:-45:2:0,-.05,1.64:.34 Standing:0:45:2:0,-.05,1.64:.34 Standing:0:0:-25:0,-.05,1.63:.34 Standing:0:180:5:0,-.02,1.60:.42 &
wait
H="-.62,-.10,1.17:.30"; H2="-.62,-.10,1.17:.30"; L=".41,-.18,.93:.28"
$V 800 $G $R/B_hands.png a Standing:0:0:5:$H Standing:0:-90:10:$H Standing:0:180:20:$H Standing:0:0:5:$L Standing:0:90:5:$L Standing:0:-90:0:$L &
$V 520 $G $R/B_attack.png a $(for f in 0 6 12 16 18 20 22 26 32 40; do echo Attack:$f:-25:5:0,-.2,.95:2.05; done) &
$V 520 $G $R/B_toss.png a $(for f in 12 15 17 19 21 24 28 34 38 43; do echo Fidget:$f:-25:5:-.15,-.1,1.30:2.3; done) &
wait
python3 - $R <<'E2'
# strips of ten in two rows of five
import sys
from PIL import Image
for n in ('attack', 'toss'):
    a = Image.open(f'{sys.argv[1]}/B_{n}.png').convert('RGB'); h = a.height; o = Image.new('RGB', (5 * h, 2 * h)); o.paste(a.crop((0, 0, 5 * h, h)), (0, 0)); o.paste(a.crop((5 * h, 0, 10 * h, h)), (0, h)); o.save(f'{sys.argv[1]}/B_{n}.png')
a = Image.open(f'{sys.argv[1]}/B_hands.png').convert('RGB'); h = a.height; o = Image.new('RGB', (3 * h, 2 * h)); o.paste(a.crop((0, 0, 3 * h, h)), (0, 0)); o.paste(a.crop((3 * h, 0, 6 * h, h)), (0, h)); o.save(f'{sys.argv[1]}/B_hands.png')
E2
ls -la $R/B_*.png
