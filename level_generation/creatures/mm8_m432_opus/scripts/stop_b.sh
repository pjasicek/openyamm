#!/usr/bin/env bash
[[ -e /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus/work/PAUSE && -z ${ONSERVER:-} ]] && { echo "paused: work/PAUSE exists"; exit 0; }
# stop_b.sh [name...]: textured pictures of the final GLB for STOP B -> review/stopb/*.png (tview.py: one row per tier). GLB=<file> SFX=<suffix> for a trial.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus; G=${GLB:-$P/export/mm8_m432.glb}; R=$P/review/stopb; mkdir -p $R; V="bash $P/scripts/tv.sh"; X=${SFX:-}
H="-.27,-.33,1.00:.34"; L=".30,-.10,.74:.36"; F="0,-.12,1.42:.40"
one() { case $1 in
 turnaround) $V 900 $G $R/turnaround$X.png abc Standing:0:0:3:0,-.03,.80:1.75 Standing:0:-45:3:0,-.03,.80:1.75 Standing:0:-90:3:0,-.03,.80:1.75 Standing:0:180:3:0,-.03,.80:1.75 Standing:0:90:3:0,-.03,.80:1.75;;
 faces) $V 900 $G $R/faces$X.png abc Standing:0:0:2:$F Standing:0:42:2:$F Standing:0:90:2:$F Standing:0:0:-22:$F;;
 cloth) $V 1000 $G $R/gear$X.png a Standing:0:0:5:0,-.10,1.12:.62 Standing:0:-50:10:-.12,-.05,1.12:.62 Standing:0:180:5:0,-.05,1.12:.62 Standing:0:-20:0:0,-.10,.66:.55 Standing:0:-40:5:0,-.05,.25:.62 Standing:0:60:5:.10,-.05,1.12:.62;;
 hands) $V 800 $G $R/hands$X.png a Standing:0:0:5:$H Standing:0:-90:10:$H Standing:0:180:20:$H Standing:0:0:5:$L Standing:0:90:5:$L Standing:0:180:0:$L;;
 attack) $V 520 $G $R/attack$X.png a $(for f in 0 6 10 13 15 17 18 20 26 36; do echo Attack:$f:-25:5:0,-.30,.95:2.6; done);;
 other) $V 520 $G $R/other$X.png a Walking:0:-60:5:0,-.1,.85:2.1 Walking:8:-60:5:0,-.1,.85:2.1 Running:3:-60:5:0,-.1,.85:2.1 Sprint:3:-60:5:0,-.1,.85:2.1 Hit:6:-25:5:0,-.1,.85:2.1 Fidget:20:-25:5:0,-.1,.85:2.1 Cast:10:-25:5:0,-.1,.85:2.4 Cast:17:-25:5:0,-.1,.85:2.4 Death:20:-40:15:0,-.2,.65:2.6 Dead:0:-40:35:0,-.3,.20:2.6;;
esac; }
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(turnaround faces cloth hands attack other)
i=0; for n in "${a[@]}"; do one $n & i=$((i+1)); [[ $((i % 2)) == 0 ]] && wait; done; wait
python3 - $R "$X" "${a[@]}" <<'E2'
import sys
from PIL import Image
R, X, *a = sys.argv[1:]
for n, k in (('attack', 5), ('other', 5), ('hands', 3), ('cloth', 3)):      # strips in two rows
    if n not in a: continue
    f = f'{R}/{"gear" if n == "cloth" else n}{X}.png'; m = Image.open(f).convert('RGB'); h = m.height; o = Image.new('RGB', (k * h, 2 * h)); o.paste(m.crop((0, 0, k * h, h)), (0, 0)); o.paste(m.crop((k * h, 0, 2 * k * h, h)), (0, h)); o.save(f)
E2
