#!/usr/bin/env bash
# stop_b.sh: textured pictures from the final GLB for STOP B -> review/B_*.png (tview.py: one row per tier)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m444_opus; G=$P/export/mm8_m444.glb; R=$P/review; V="bash $P/scripts/tv.sh"
$V 900 $G $R/B_turnaround.png abc Standing:20:0:3:0,-.03,.80:1.72 Standing:20:-45:3:0,-.03,.80:1.72 Standing:20:-90:3:0,-.03,.80:1.72 Standing:20:180:3:0,-.03,.80:1.72 Standing:20:90:3:0,-.03,.80:1.72 &
$V 900 $G $R/B_faces.png abc Standing:20:-10:2:0,-.17,1.40:.46 Standing:20:-55:2:0,-.17,1.40:.46 Standing:20:40:2:0,-.17,1.40:.46 Standing:20:0:-25:0,-.17,1.38:.46 Standing:20:180:8:0,-.10,1.40:.50 &
wait
H="-.14,-.42,.955:.30"; L=".47,-.34,.94:.30"
$V 800 $G $R/B_hands.png a Standing:20:0:5:$H Standing:20:-90:10:$H Standing:20:180:20:$H Standing:20:0:5:$L Standing:20:90:5:$L Standing:20:-90:0:$L &
$V 520 $G $R/B_attack.png a $(for f in 0 4 8 10 12 14 16 20 28 38; do echo Attack:$f:-25:5:0,-.25,.85:2.1; done) &
$V 520 $G $R/B_other.png a Walking:0:-60:5:0,-.1,.80:1.95 Walking:8:-60:5:0,-.1,.80:1.95 Running:3:-60:5:0,-.1,.80:1.95 Sprint:3:-60:5:0,-.1,.80:1.95 Hit:6:-25:5:0,-.1,.80:1.95 Fidget:30:-25:5:0,-.1,.80:1.95 Fidget:55:-25:5:0,-.1,.80:1.95 Death:20:-40:15:0,0,.60:2.3 Death:38:-40:15:0,0,.60:2.3 Dead:0:-40:35:0,0,.20:2.3 &
wait
python3 - $R <<'E2'
# strips of ten in two rows of five
import sys
from PIL import Image
for n in ('attack', 'other'):
    a = Image.open(f'{sys.argv[1]}/B_{n}.png').convert('RGB'); h = a.height; o = Image.new('RGB', (5 * h, 2 * h)); o.paste(a.crop((0, 0, 5 * h, h)), (0, 0)); o.paste(a.crop((5 * h, 0, 10 * h, h)), (0, h)); o.save(f'{sys.argv[1]}/B_{n}.png')
a = Image.open(f'{sys.argv[1]}/B_hands.png').convert('RGB'); h = a.height; o = Image.new('RGB', (3 * h, 2 * h)); o.paste(a.crop((0, 0, 3 * h, h)), (0, 0)); o.paste(a.crop((3 * h, 0, 6 * h, h)), (0, h)); o.save(f'{sys.argv[1]}/B_hands.png')
E2
ls -la $R/B_*.png
