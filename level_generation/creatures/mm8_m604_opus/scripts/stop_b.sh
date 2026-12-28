#!/usr/bin/env bash
# stop_b.sh [name ...]: textured pictures of export/mm8_m604.glb -> review/stopB/*.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; G=${GLB:-$P/export/mm8_m604.glb}; R=$P/review/stopB; mkdir -p $R; V="bash $P/scripts/tv.sh"; C="0,-.05,1.0:2.3"; F="0,-.27,1.74:.42"; T="0,-.05,1.4:.95"
one() { case $1 in
 turnaround) $V 900 $G $R/turnaround.png abc Standing:0:0:3:$C Standing:0:-45:3:$C Standing:0:-90:3:$C Standing:0:180:3:$C Standing:0:90:3:$C;;
 face) $V 900 $G $R/face.png a Standing:0:0:2:$F Standing:0:-42:2:$F Standing:0:-90:2:$F Standing:0:180:2:$F;;
 trunk) $V 900 $G $R/trunk.png a Standing:0:0:2:$T Standing:0:-45:2:$T Standing:0:180:2:$T Standing:0:135:2:$T;;
 legs) $V 900 $G $R/legs.png a Standing:0:0:2:0,0,.55:1.1 Standing:0:-60:2:0,0,.55:1.1 Standing:0:180:2:0,0,.55:1.1 Standing:0:90:2:0,0,.55:1.1;;
 hands) $V 900 $G $R/hands.png a Standing:0:-90:2:-.40,-.35,.95:.45 Standing:0:0:2:-.40,-.3,.95:.45 Standing:0:20:2:.42,-.2,.90:.45 Standing:0:0:35:0,-.1,.05:.7;;
 attack) $V 480 $G $R/attack.png b $(for a in 0:8 -50:4; do for f in 0 6 12 20 25 29 34 42; do echo Attack:$f:$a:0,-.25,1.1:2.9; done; done);;
 death) $V 480 $G $R/death.png b $(for f in 0 6 12 17 22 28 34 43; do echo Death:$f:-60:12:0,.35,.6:3.0; done) Dead:0:0:35:0,.6,.2:2.8 Dead:0:180:35:0,.6,.2:2.8;;
 gaits) $V 480 $G $R/gaits.png b $(for f in 0 7 14 21; do echo Walk2:$f:-60:4:0,-.1,1.0:2.4; done) $(for f in 0 5 11 16; do echo Jog:$f:-60:4:0,-.1,1.0:2.4; done) $(for f in 0 5 9 14; do echo Sprint:$f:-60:4:0,-.1,1.0:2.4; done) Hit:8:-35:4:0,-.1,1:2.4 Fidget:40:-35:4:0,-.1,1:2.4 ;;
esac; }
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(turnaround face trunk legs hands attack death gaits)
for n in "${a[@]}"; do one $n & done; wait
python3 -B - $R "${a[@]}" <<'E2'
import sys, os
from PIL import Image
R, *a = sys.argv[1:]
for n, k in (('attack', 8), ('death', 5), ('gaits', 7)):
    if n not in a or not os.path.exists(f'{R}/{n}.png'): continue
    f = f'{R}/{n}.png'; m = Image.open(f).convert('RGB'); h = m.height; c = m.width // h; o = Image.new('RGB', (k * h, -(-c // k) * h)); [o.paste(m.crop((i * h, 0, i * h + h, h)), (i % k * h, i // k * h)) for i in range(c)]; o.save(f)
E2
