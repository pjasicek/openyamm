#!/usr/bin/env bash
# stop_b.sh: textured pictures from the final GLB -> review/B_*.png (tview.py: one row per tier)
P=$(dirname "$(dirname "$(realpath "$0")")"); G=$P/export/mm8_m472.glb; R=$P/review; V="bash $P/scripts/tv.sh"
$V 900 $G $R/B_turnaround.png abc Standing:20:0:3:0,-.03,.86:1.80 Standing:20:-45:3:0,-.03,.86:1.80 Standing:20:-90:3:0,-.03,.86:1.80 Standing:20:180:3:0,-.03,.86:1.80 Standing:20:90:3:0,-.03,.86:1.80 &
HERE=1 $V 900 $G $R/B_faces.png abc Standing:20:0:2:0,-.10,1.57:.40 Standing:20:-50:2:0,-.10,1.57:.40 Standing:20:60:2:0,-.10,1.57:.40 Standing:20:0:-25:0,-.10,1.55:.40 Standing:20:180:15:0,0,1.50:.60 &
wait
HR="-.52,-.24,1.18:.34"; HL=".40,-.28,1.06:.34"
$V 800 $G $R/B_hands.png a Standing:20:0:5:$HR Standing:20:-90:10:$HR Standing:20:20:60:$HR Standing:20:0:5:$HL Standing:20:90:5:$HL Standing:20:0:50:$HL &
HERE=1 $V 520 $G $R/B_attack.png a $(for f in 0 6 12 16 18 20 22 26 34 44; do echo Attack:$f:-25:5:0,-.18,.90:2.0; done) &
wait
$V 520 $G $R/B_cast.png b $(for f in 0 6 12 16 20 22 24 28 36 47; do echo Cast:$f:-25:5:0,-.18,.90:2.0; done) &
HERE=1 $V 520 $G $R/B_other.png c Walking:0:-60:5:0,-.05,.86:1.9 Walking:12:-60:5:0,-.05,.86:1.9 Running:3:-60:5:0,-.05,.86:1.9 Running:10:-60:5:0,-.05,.86:1.9 Hit:6:-25:5:0,-.05,.86:1.9 Fidget:30:-25:5:0,-.05,.86:1.9 Fidget:55:-25:5:0,-.05,.86:1.9 Death:20:-40:15:0,0,.70:2.3 Death:38:-40:15:0,0,.60:2.3 Dead:0:-40:35:0,0,.20:2.3 &
wait
python3 - $R <<'E2'
# strips in two rows
import sys
from PIL import Image
for n, k in (('attack', 5), ('cast', 5), ('other', 5), ('hands', 3)):
    a = Image.open(f'{sys.argv[1]}/B_{n}.png').convert('RGB'); h = a.height; o = Image.new('RGB', (k * h, 2 * h)); o.paste(a.crop((0, 0, k * h, h)), (0, 0)); o.paste(a.crop((k * h, 0, 2 * k * h, h)), (0, h)); o.save(f'{sys.argv[1]}/B_{n}.png')
E2
ls -la $R/B_*.png
