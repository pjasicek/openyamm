#!/usr/bin/env bash
# stop_b.sh [name ...]: textured pictures of export/mm8_m612.glb -> review/stopB/*.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus; G=${GLB:-$P/export/mm8_m612.glb}; R=$P/review/stopB; mkdir -p $R; V="bash $P/scripts/tv.sh"; C="0,.12,.98:2.25"; F="0,-.12,1.60:.92"; T="0,-.02,1.2:.80"
one() { case $1 in
 turnaround) $V 900 $G $R/turnaround.png abc Standing:0:0:3:$C Standing:0:-45:3:$C Standing:0:-90:3:$C Standing:0:180:3:$C Standing:0:90:3:$C;;
 face) $V 900 $G $R/face.png a Standing:0:0:2:$F Standing:0:-42:2:$F Standing:0:-90:2:$F Standing:0:180:2:$F;;
 trunk) $V 900 $G $R/trunk.png a Standing:0:0:2:$T Standing:0:-45:2:$T Standing:0:180:2:$T Standing:0:135:2:$T;;
 legs) $V 900 $G $R/legs.png a Standing:0:0:2:0,0,.55:1.1 Standing:0:-60:2:0,0,.55:1.1 Standing:0:180:2:0,0,.55:1.1 Standing:0:90:2:0,0,.55:1.1;;
 hands) $V 900 $G $R/hands.png a Standing:0:-90:2:.35,-.15,.85:.45 Standing:0:0:2:-.38,-.15,.85:.45 Cast:24:0:2:0,-.3,1.35:1.1 Standing:0:0:40:0,-.1,.05:.75;;
 attack) $V 480 $G $R/attack.png b $(for a in 0:8 -60:4; do for f in 0 8 14 19 22 26 36; do echo Attack:$f:$a:0,-.2,1.:2.6; done; done);;
 death) $V 480 $G $R/death.png b $(for f in 0 6 12 18 22 27 32 39; do echo Death:$f:-60:12:0,.35,.6:3.1; done) Dead:0:0:35:0,.6,.2:3 Dead:0:180:35:0,.6,.2:3;;
 cast) $V 480 $G $R/cast.png b $(for f in 0 10 18 24 34; do echo Cast:$f:-35:4:0,-.1,1.:2.5; done) $(for f in 0 5 9 15; do echo Hit:$f:-35:4:0,-.1,1.:2.5; done) Fidget:20:-35:4:0,-.1,1.:2.5;;
 walk) $V 480 $G $R/walk.png b $(for f in 0 3 6 9 12 15 18 21; do echo Walking:$f:-70:4:0,.1,1.:2.4; done) $(for f in 0 3 6 9 12 15 18 21; do echo Running:$f:-70:4:0,.1,1.:2.4; done);;
esac; }
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(turnaround face trunk legs hands attack death cast walk)
for n in "${a[@]}"; do one $n & done; wait
python3 -B - $R "${a[@]}" <<'E2'
import sys, os
from PIL import Image
R, *a = sys.argv[1:]
for n, k in (('attack', 7), ('death', 5), ('cast', 5), ('walk', 8)):
    if n not in a or not os.path.exists(f'{R}/{n}.png'): continue
    f = f'{R}/{n}.png'; m = Image.open(f).convert('RGB'); h = m.height; c = m.width // h; o = Image.new('RGB', (k * h, -(-c // k) * h)); [o.paste(m.crop((i * h, 0, i * h + h, h)), (i % k * h, i // k * h)) for i in range(c)]; o.save(f)
E2
