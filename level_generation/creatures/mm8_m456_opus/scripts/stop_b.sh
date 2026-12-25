#!/usr/bin/env bash
# stop_b.sh [name...]: textured pictures of the final GLB for STOP B -> review/stopb/*.png (tview.py: one row per tier). GLB=<file> SFX=<suffix> for a trial.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m456_opus; G=${GLB:-$P/export/mm8_m456_opus.glb}; R=$P/review/stopb; mkdir -p $R; V="bash $P/scripts/tv.sh"; X=${SFX:-}
H=".385,-.31,.88:.32"; L="-.30,-.29,.85:.32"; F="0,-.20,1.53:.56"
one() { case $1 in
 turnaround) $V 900 $G $R/turnaround$X.png abc Standing:0:0:3:0,-.08,.87:1.90 Standing:0:-45:3:0,-.08,.87:1.90 Standing:0:-90:3:0,-.08,.87:1.90 Standing:0:180:3:0,-.08,.87:1.90 Standing:0:90:3:0,-.08,.87:1.90;;
 faces) $V 900 $G $R/faces$X.png abc Standing:0:0:2:$F Standing:0:42:2:$F Standing:0:90:2:$F Standing:0:0:-22:$F;;
 cloth) $V 1000 $G $R/cloth_metal$X.png a Standing:0:0:5:0,-.12,1.18:.70 Standing:0:180:10:0,-.05,1.15:.70 Standing:0:0:0:0,-.10,.78:.66 Standing:0:-35:5:0,-.05,.38:.72;;
 hands) $V 800 $G $R/hands$X.png a Standing:0:0:5:$H Standing:0:-90:10:$H Standing:0:180:20:$H Standing:0:0:5:$L Standing:0:90:5:$L Standing:0:180:0:$L;;
 points) $V 900 $G $R/points$X.png a Standing:0:-90:0:0,-.25,1.52:.62 Standing:0:180:5:0,-.25,1.52:.62 Standing:0:0:2:0,-.25,1.34:.30 Standing:0:90:5:0,-.10,.95:.60 Standing:0:-50:8:-.20,-.25,.55:.40 Standing:0:35:8:.20,-.15,.50:.40;;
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
