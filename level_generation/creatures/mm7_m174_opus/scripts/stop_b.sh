#!/usr/bin/env bash
# stop_b.sh [name...]: textured pictures of the final GLB for STOP B -> review/stopb/*.png (tview.py: one row per tier)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m174_opus; G=${GLB:-$P/export/mm7_m174.glb}; R=$P/review/stopb; mkdir -p $R; V="bash $P/scripts/tv.sh"; C="0,-.03,1.02:2.2"; F="0,-.10,1.68:.52"
L=($($P/../claude_shared/gltf_venv/bin/python -B - $P <<'E2'
import sys, numpy as np
c = np.load(sys.argv[1] + '/work/frozen/clips.npz'); g = np.load(sys.argv[1] + '/work/frozen/rig.npz'); N = [str(x) for x in g['names']]
for k, f, s in (('Standing', 0, 'L'), ('Standing', 0, 'R'), ('Attack', 18, 'R')): p = c[k + '|p'][f]; q = p[N.index(f'B_{s}_Hand')] * .4 + p[N.index(f'B_{s}_Finger31')] * .6; print(','.join(f'{x:.3f}' for x in q))
E2
))
one() { case $1 in
 turnaround) $V 900 $G $R/turnaround.png abc Standing:0:0:3:$C Standing:0:-45:3:$C Standing:0:-90:3:$C Standing:0:180:3:$C Standing:0:90:3:$C;;
 faces) $V 900 $G $R/faces.png abc Standing:0:0:2:$F Standing:0:-42:2:$F Standing:0:-90:2:$F Standing:0:0:-22:$F;;
 cloth) $V 1000 $G $R/cloth_metal.png a Standing:0:0:5:0,-.10,1.28:.7 Standing:0:180:5:0,.05,1.25:.8 Standing:0:0:0:0,-.10,.86:.62 Standing:0:-30:5:0,-.05,.25:.8;;
 hands) $V 700 $G $R/hands.png a Standing:0:0:5:${L[0]}:.34 Standing:0:90:5:${L[0]}:.34 Standing:0:180:0:${L[0]}:.34 Standing:0:0:5:${L[1]}:.34 Attack:18:0:5:${L[2]}:.4 Attack:18:-90:5:${L[2]}:.4;;
 attack) $V 520 $G $R/attack.png a $(for f in 0 5 9 12 15 17 18 22 28 34; do echo Attack:$f:-35:5:0,-.2,1.0:2.4; done);;
 other) $V 520 $G $R/other.png a Walking:0:-60:5:0,-.1,1.0:2.3 Walking:13:-60:5:0,-.1,1.0:2.3 Running:4:-60:5:0,-.1,1.0:2.3 Hit:6:-25:5:0,0,1.0:2.3 Fidget:58:0:5:0,-.1,1.05:2.3 Cast:26:0:5:0,-.1,1.05:2.3 Death:12:-60:10:0,.1,.9:2.5 Death:22:-60:10:0,.2,.6:2.5 Dead:0:-50:35:0,.1,.2:2.4 Dead:0:60:35:0,.1,.2:2.4;;
esac; }
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(turnaround faces cloth hands attack other)
i=0; for n in "${a[@]}"; do one $n & i=$((i+1)); [[ $((i % 2)) == 0 ]] && wait; done; wait
python3 -B - $R "${a[@]}" <<'E2'
import sys
from PIL import Image
R, *a = sys.argv[1:]
for n, k in (('attack', 5), ('other', 5), ('hands', 3), ('cloth', 2)):      # strips in two rows
    if n not in a: continue
    f = f'{R}/{"cloth_metal" if n == "cloth" else n}.png'; m = Image.open(f).convert('RGB'); h = m.height; o = Image.new('RGB', (k * h, 2 * h)); o.paste(m.crop((0, 0, k * h, h)), (0, 0)); o.paste(m.crop((k * h, 0, 2 * k * h, h)), (0, h)); o.save(f)
E2
