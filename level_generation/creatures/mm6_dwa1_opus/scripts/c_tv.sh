#!/usr/bin/env bash
# c_tv.sh [turnaround faces cloth hands attack other corpse]: textured pictures of the GLB (GLB=, default export/mm6_dwa1.glb) -> review/stopb/
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_dwa1_opus; G=${GLB:-$P/export/mm6_dwa1.glb}; R=$P/review/stopb; mkdir -p $R; V="bash $P/scripts/tv.sh"; C="0,-.03,.72:1.62"; F="0,-.08,1.13:.62"
L=($($P/../claude_shared/gltf_venv/bin/python -B - $P <<'E2'
import sys, numpy as np
c = np.load(sys.argv[1] + '/work/clips.npz'); g = np.load(sys.argv[1] + '/work/rig.npz'); N = [str(x) for x in g['names']]
for k, f, j in (('Standing', 0, 'B_L_Finger31'), ('Standing', 0, 'B_R_Hand'), ('Attack', 19, 'B_R_Hand'), ('Dead', 0, 'B_Pelvis')): print(','.join(f'{x:.3f}' for x in c[k + '|p'][f][N.index(j)]))
E2
))
one() { case $1 in
 turnaround) $V 900 $G $R/turnaround.png abc Standing:0:0:3:$C Standing:0:-45:3:$C Standing:0:-90:3:$C Standing:0:180:3:$C Standing:0:90:3:$C;;
 quick) $V 1000 $G $R/quick.png a Standing:0:0:3:$C Standing:0:-40:3:$C Standing:0:180:3:$C Standing:0:0:2:$F;;
 faces) $V 900 $G $R/faces.png abc Standing:0:0:2:$F Standing:0:-42:2:$F Standing:0:-90:2:$F Standing:0:180:2:$F;;
 cloth) $V 900 $G $R/cloth.png a Standing:0:0:5:0,-.10,.72:.62 Standing:0:180:5:0,.05,.80:.8 Standing:0:0:0:0,-.10,.50:.62 Standing:0:-30:5:0,-.05,.20:.62;;
 hands) $V 700 $G $R/hands.png a Standing:0:0:5:${L[0]}:.34 Standing:0:90:5:${L[0]}:.34 Standing:0:0:5:${L[1]}:.34 Standing:0:-90:5:${L[1]}:.34 Attack:19:0:5:${L[2]}:.4 Attack:19:-90:5:${L[2]}:.4;;
 attack) $V 520 $G $R/attack.png a $(for f in 0 5 9 12 15 17 19 22 28 36; do echo Attack:$f:-35:5:0,-.2,.85:2.2; done);;
 other) $V 520 $G $R/other.png a Walk2:0:-60:5:0,-.1,.75:1.8 Walk2:12:-60:5:0,-.1,.75:1.8 Run2:4:-60:5:0,-.1,.75:1.8 Sprint:3:-60:5:0,-.1,.75:1.8 Hit:7:-25:5:0,0,.75:1.8 Fidget:40:-20:5:0,0,.75:1.8 Death:14:-60:10:0,-.1,.6:2.0 Death:24:-60:10:0,-.2,.5:2.0 Dead:0:-50:35:${L[3]}:2.0 Dead:0:60:35:${L[3]}:2.0;;
 nape) $V 640 $G $R/nape.png a Attack:19:180:12:0,-.15,.95:1.0 Attack:21:-150:12:0,-.15,.95:1.0 Attack:24:180:12:0,-.15,.95:1.0 Attack:27:-150:12:0,-.15,.95:1.0 Attack:29:180:12:0,-.15,.95:1.0 Attack:33:180:12:0,-.15,.95:1.0;;
 corpse) $V 800 $G $R/corpse.png a Dead:0:-60:30:${L[3]}:1.9 Dead:0:0:30:${L[3]}:1.9 Dead:0:60:30:${L[3]}:1.9 Dead:0:120:30:${L[3]}:1.9 Dead:0:180:30:${L[3]}:1.9 Dead:0:-120:30:${L[3]}:1.9;;
esac; }
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(turnaround faces cloth hands attack other corpse)
i=0; for n in "${a[@]}"; do one $n & i=$((i+1)); [[ $((i % 2)) == 0 ]] && wait; done; wait
python3 -B - $R "${a[@]}" <<'E2'
import sys
from PIL import Image
R, *a = sys.argv[1:]
for n, k in (('attack', 5), ('other', 5), ('hands', 3), ('cloth', 2), ('corpse', 3), ('nape', 3)):      # strips in two rows
    if n not in a: continue
    f = f'{R}/{n}.png'; m = Image.open(f).convert('RGB'); h = m.height; o = Image.new('RGB', (k * h, 2 * h)); o.paste(m.crop((0, 0, k * h, h)), (0, 0)); o.paste(m.crop((k * h, 0, 2 * k * h, h)), (0, h)); o.save(f)
E2
