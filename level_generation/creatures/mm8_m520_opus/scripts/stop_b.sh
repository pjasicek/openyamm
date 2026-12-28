#!/usr/bin/env bash
# stop_b.sh [name ...]: textured pictures of export/mm8_m520.glb -> review/stopB/*.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus; G=${GLB:-$P/export/mm8_m520.glb}; R=${OUT:-$P/review/stopB}; mkdir -p $R; V="bash $P/scripts/tv.sh"; C="0,.03,.87:1.82"; F="0,-.05,1.55:.46"; T="0,0,1.15:.85"
one() { case $1 in
 mouth) $V 520 $G $R/mouth.png a $(cat $P/work/tmp/mouth_views.txt);;
 turnaround) $V 900 $G $R/turnaround.png abc Standing:0:0:3:$C Standing:0:-45:3:$C Standing:0:-90:3:$C Standing:0:180:3:$C Standing:0:90:3:$C;;
 face) $V 1000 $G $R/face.png abc Standing:0:0:2:$F Standing:0:-42:2:$F Standing:0:-90:2:$F Standing:0:180:2:$F;;
 trunk) $V 900 $G $R/trunk.png a Standing:0:0:2:$T Standing:0:-45:2:$T Standing:0:180:2:$T Standing:0:90:2:$T;;
 legs) $V 900 $G $R/legs.png b Standing:0:0:2:0,0,.45:.95 Standing:0:-60:2:0,0,.45:.95 Standing:0:180:2:0,0,.45:.95 Standing:0:0:40:0,-.05,.08:.7;;
 edges) $V 1100 $G $R/edges.png abc Standing:0:0:2:0,-.1,1.28:.42 Standing:0:0:2:0,0,.92:.5 Standing:0:-60:2:-.38,-.02,.82:.42 Standing:0:-90:2:-.25,0,1.25:.4;;
 attack) $V 480 $G $R/attack.png b $(for a in 0:8 -60:4; do for f in 0 8 14 19 24 29 38; do echo Attack:$f:$a:0,-.2,1.05:2.7; done; done);;
 death) $V 480 $G $R/death.png b $(for f in 0 6 12 18 24 32 42 54; do echo Death:$f:-60:12:0,.2,.6:2.8; done) Dead:0:0:35:0,.4,.2:2.8 Dead:0:180:35:0,.4,.2:2.8;;
 hit) $V 480 $G $R/hit.png b $(for f in 0 5 10 15; do echo Hit:$f:-35:4:0,0,.95:2.2; done) $(for f in 20 40 60 75; do echo Fidget:$f:-35:4:0,0,.95:2.2; done);;
 walk) $V 480 $G $R/walk.png b $(for f in 0 5 10 15 20 25 30 35; do echo Walking:$f:-70:4:0,0,.95:2.2; done) $(for f in 0 3 6 9 12 15 18 21; do echo Running:$f:-70:4:0,0,.95:2.2; done);;
esac; }
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(turnaround face trunk legs edges attack death hit walk)
for n in "${a[@]}"; do one $n & done; wait
python3 -B - $R "${a[@]}" <<'E2'
import sys, os
from PIL import Image
R, *a = sys.argv[1:]
for n, k in (('attack', 7), ('death', 5), ('hit', 4), ('walk', 8)):
    if n not in a or not os.path.exists(f'{R}/{n}.png'): continue
    f = f'{R}/{n}.png'; m = Image.open(f).convert('RGB'); h = m.height; c = m.width // h; o = Image.new('RGB', (k * h, -(-c // k) * h)); [o.paste(m.crop((i * h, 0, i * h + h, h)), (i % k * h, i // k * h)) for i in range(c)]; o.save(f)
E2
