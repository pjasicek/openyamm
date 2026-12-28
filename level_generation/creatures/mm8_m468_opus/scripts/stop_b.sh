#!/usr/bin/env bash
# stop_b.sh [name ...]: textured pictures of export/mm8_m468.glb -> review/stopB/*.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m468_opus; G=${GLB:-$P/export/mm8_m468.glb}; R=$P/review/stopB; mkdir -p $R; V="bash $P/scripts/tv.sh"; C="0,-.05,.95:2.15"; F="0,-.25,1.50:.40"; T="0,-.05,1.2:.80"
one() { case $1 in
 turnaround) $V 900 $G $R/turnaround.png abc Standing:0:0:3:$C Standing:0:-45:3:$C Standing:0:-90:3:$C Standing:0:180:3:$C Standing:0:90:3:$C;;
 face) $V 900 $G $R/face.png a Standing:0:0:2:$F Standing:0:-42:2:$F Standing:0:-90:2:$F Standing:0:180:2:$F;;
 trunk) $V 900 $G $R/trunk.png a Standing:0:0:2:$T Standing:0:-45:2:$T Standing:0:180:2:$T Standing:0:135:2:$T;;
 legs) $V 900 $G $R/legs.png a Standing:0:0:2:0,0,.55:1.1 Standing:0:-60:2:0,0,.55:1.1 Standing:0:180:2:0,0,.55:1.1 Standing:0:90:2:0,0,.55:1.1;;
 web) $V 900 $G $R/web.png a Attack:10:0:4:-.3,-.1,1.55:.95 Cast:13:-90:4:0,-.2,1.5:.95 Cast:13:180:4:.3,0,1.55:.95 Jog:7:-90:4:0,-.1,1.3:.95;;
 hands) $V 900 $G $R/hands.png a Standing:0:-90:2:-.25,-.50,.88:.40 Standing:0:0:2:-.33,-.4,.90:.40 Standing:0:20:2:.36,-.4,.88:.40 Standing:0:0:35:0,-.2,.05:.62;;
 attack) $V 480 $G $R/attack.png b $(for a in 0:8 -50:4; do for f in 0 5 9 11 13 16 22; do echo Attack:$f:$a:0,-.25,.95:2.4; done; done);;
 death) $V 480 $G $R/death.png b $(for f in 0 5 9 14 18 24 32 44; do echo Death:$f:-60:12:0,-.45,.6:2.8; done) Dead:0:0:35:0,-.6,.2:2.6 Dead:0:180:35:0,-.6,.2:2.6;;
 cast) $V 480 $G $R/cast.png b $(for f in 0 9 12 15 24; do echo Cast:$f:-35:4:0,-.1,.95:2.4; done) $(for f in 0 4 6 10; do echo Hit:$f:-35:4:0,-.1,.95:2.4; done);;
esac; }
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(turnaround face trunk legs web hands attack death cast)
for n in "${a[@]}"; do one $n & done; wait
python3 -B - $R "${a[@]}" <<'E2'
import sys, os
from PIL import Image
R, *a = sys.argv[1:]
for n, k in (('attack', 7), ('death', 5), ('cast', 5)):
    if n not in a or not os.path.exists(f'{R}/{n}.png'): continue
    f = f'{R}/{n}.png'; m = Image.open(f).convert('RGB'); h = m.height; c = m.width // h; o = Image.new('RGB', (k * h, -(-c // k) * h)); [o.paste(m.crop((i * h, 0, i * h + h, h)), (i % k * h, i // k * h)) for i in range(c)]; o.save(f)
E2
