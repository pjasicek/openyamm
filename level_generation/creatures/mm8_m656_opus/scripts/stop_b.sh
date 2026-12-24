#!/usr/bin/env bash
# stop_b.sh [name...]: textured pictures of the final GLB for STOP B -> review/stopb/*.png (tview.py: one row per tier). GLB=<file> SFX=<suffix> for a trial.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m656_opus; G=${GLB:-$P/export/mm8_m656.glb}; R=$P/review/stopb; mkdir -p $R; V="bash $P/scripts/tv.sh"; X=${SFX:-}
H="-.27,-.33,1.08:.34"; L=".32,-.10,.79:.34"; F="0,-.13,1.50:.42"
one() { case $1 in
 turnaround) $V 900 $G $R/turnaround$X.png abc Standing:0:0:3:0,-.03,.84:1.80 Standing:0:-45:3:0,-.03,.84:1.80 Standing:0:-90:3:0,-.03,.84:1.80 Standing:0:180:3:0,-.03,.84:1.80 Standing:0:90:3:0,-.03,.84:1.80;;
 faces) $V 900 $G $R/faces$X.png abc Standing:0:0:2:$F Standing:0:42:2:$F Standing:0:90:2:$F Standing:0:0:-22:$F;;
 cloth) $V 1000 $G $R/cloth_metal$X.png a Standing:0:0:5:0,-.10,1.22:.62 Standing:0:-60:10:-.15,-.05,1.22:.62 Standing:0:0:0:0,-.10,.86:.52 Standing:0:-30:5:0,-.05,.25:.62;;
 hands) $V 800 $G $R/hands$X.png a Standing:0:0:5:$H Standing:0:-90:10:$H Standing:0:180:20:$H Standing:0:0:5:$L Standing:0:90:5:$L Standing:0:180:0:$L;;
 points) $V 900 $G $R/points$X.png a Standing:0:90:5:.17,-.05,.70:.24 Standing:0:-90:5:-.17,-.05,.70:.24 Standing:0:0:2:0,-.10,1.41:.24 Standing:0:0:-22:0,-.10,1.41:.24 Standing:0:-90:5:-.27,-.33,1.36:.34 Standing:0:-90:5:-.27,-.36,1.66:.34;;
 attack) $V 520 $G $R/attack$X.png a $(for f in 0 6 10 14 17 19 22 27 34 46; do echo Attack:$f:-25:5:0,-.25,.95:2.3; done);;
 other) $V 520 $G $R/other$X.png a Walking:0:-60:5:0,-.1,.85:2.0 Walking:8:-60:5:0,-.1,.85:2.0 Running:3:-60:5:0,-.1,.85:2.0 Sprint:3:-60:5:0,-.1,.85:2.0 Hit:6:-25:5:0,-.1,.85:2.0 Fidget:20:-25:5:0,-.1,.85:2.0 Fidget:36:-25:5:0,-.1,.85:2.0 Death:20:-40:15:0,-.2,.65:2.4 Death:40:-40:15:0,-.3,.55:2.4 Dead:0:-40:35:0,-.3,.20:2.4;;
esac; }
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(turnaround faces cloth hands attack other)
i=0; for n in "${a[@]}"; do one $n & i=$((i+1)); [[ $((i % 2)) == 0 ]] && wait; done; wait
python3 - $R "$X" "${a[@]}" <<'E2'
import sys
from PIL import Image
R, X, *a = sys.argv[1:]
for n, k in (('attack', 5), ('other', 5), ('hands', 3), ('points', 3), ('cloth', 2)):      # strips in two rows
    if n not in a: continue
    f = f'{R}/{"cloth_metal" if n == "cloth" else n}{X}.png'; m = Image.open(f).convert('RGB'); h = m.height; o = Image.new('RGB', (k * h, 2 * h)); o.paste(m.crop((0, 0, k * h, h)), (0, 0)); o.paste(m.crop((k * h, 0, 2 * k * h, h)), (0, h)); o.save(f)
E2
