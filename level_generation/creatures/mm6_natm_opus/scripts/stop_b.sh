#!/usr/bin/env bash
# stop_b.sh [name ...]: textured pictures of work/lod_src.glb (LOD0 without the turned copies, drawn two-sided) -> review/stopB/*.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; G=$P/work/lod_src.glb; R=$P/review/stopB; mkdir -p $R; V="bash $P/scripts/tv.sh"; C="0,0,.88:2.1"; F="0,-.06,1.52:.40"
one() { case $1 in
 turnaround) $V 800 $G $R/turnaround.png abc Standing:0:0:3:$C Standing:0:-45:3:$C Standing:0:-90:3:$C Standing:0:180:3:$C Standing:0:90:3:$C;;
 face) $V 800 $G $R/face.png b Standing:0:0:2:$F Standing:0:-42:2:$F Standing:0:-90:2:$F Standing:0:180:2:$F;;
 attack) $V 480 $G $R/attack.png b $(for a in 0:8 -50:4; do for f in 0 5 9 11 13 16 22; do echo Attack:$f:$a:0,-.25,.85:2.3; done; done);;
 gaits) $V 480 $G $R/gaits.png b $(for f in 0 6 12 18; do echo Walk2:$f:-60:4:0,0,.85:2.2; done; for f in 0 5 10 15; do echo Jog:$f:-60:4:0,0,.85:2.2; done; for f in 0 4 8 12; do echo Sprint:$f:-60:4:0,0,.85:2.2; done);;
 death) $V 480 $G $R/death.png b $(for f in 0 5 9 14 18 24 32 44; do echo Death:$f:-60:12:0,.35,.6:2.8; done) Dead:0:0:35:0,.6,.2:2.6 Dead:0:180:35:0,.6,.2:2.6;;
 cast) $V 480 $G $R/cast.png b $(for f in 0 9 12 15 24; do echo Cast:$f:-35:4:0,-.1,.9:2.3; done) $(for f in 0 4 6 10; do echo Hit:$f:-35:4:0,-.1,.9:2.3; done);;
esac; }
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(turnaround face attack gaits death cast)
for n in "${a[@]}"; do one $n; done
python3 -B - $R "${a[@]}" <<'E2'
import sys
from PIL import Image
R, *a = sys.argv[1:]
for n, k in (('attack', 7), ('gaits', 4), ('death', 5), ('cast', 5)):      # one long strip into rows
    if n not in a: continue
    f = f'{R}/{n}.png'; m = Image.open(f).convert('RGB'); h = m.height; c = m.width // h; o = Image.new('RGB', (k * h, -(-c // k) * h)); [o.paste(m.crop((i * h, 0, i * h + h, h)), (i % k * h, i // k * h)) for i in range(c)]; o.save(f)
E2
