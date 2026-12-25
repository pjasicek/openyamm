#!/usr/bin/env bash
# stop_b.sh [name...]: textured pictures of the final GLB for STOP B -> review/stopb/*.png (tview.py: one row per tier). GLB=<file> SFX=<suffix> for a trial.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus; G=${GLB:-$P/export/mm7_m410.glb}; R=$P/review/stopb; mkdir -p $R; V="bash $P/scripts/tv.sh"; X=${SFX:-}
HR="-.36,-.03,.86:.34"; HL=".36,-.03,.86:.34"; F="0,-.06,1.66:.46"
one() { case $1 in
 turnaround) $V 900 $G $R/turnaround$X.png ${T:-abc} Standing:0:0:3:0,0,.92:1.95 Standing:0:-45:3:0,0,.92:1.95 Standing:0:-90:3:0,0,.92:1.95 Standing:0:180:3:0,0,.92:1.95 Standing:0:90:3:0,0,.92:1.95;;
 faces) $V 900 $G $R/faces$X.png ${T:-abc} Standing:0:0:2:$F Standing:0:42:2:$F Standing:0:-90:2:$F Standing:0:180:5:$F;;
 cloth) $V 1000 $G $R/cloth$X.png a Standing:0:0:5:0,-.10,1.27:.64 Standing:0:-60:10:-.05,-.05,1.27:.64 Standing:0:0:0:0,-.10,.98:.52 Standing:0:-60:5:0,-.05,.25:.62;;
 hands) $V 800 $G $R/hands$X.png a Standing:0:0:5:$HR Standing:0:-90:10:$HR Standing:0:180:20:$HR Standing:0:0:5:$HL Standing:0:90:5:$HL Standing:0:180:0:$HL;;
 attack) $V 520 $G $R/attack$X.png a $(for f in 0 7 11 15 19 21 23 28 36 48; do echo Attack:$f:-35:5:0,-.3,.92:2.5; done);;
 other) $V 520 $G $R/other$X.png a Walking:0:-60:5:0,0,.92:2.1 Walking:8:-60:5:0,0,.92:2.1 Jog:3:-60:5:0,0,.92:2.1 Sprint:3:-60:5:0,0,.92:2.1 Hit:9:-25:5:0,0,.92:2.1 Fidget:20:-25:5:0,0,.92:2.1 Fidget:45:-25:5:0,0,.92:2.1 Death:10:90:8:0,.4,.7:2.5 Death:18:90:8:0,.5,.6:2.5 Dead:0:60:30:0,.6,.2:2.5;;
esac; }
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(turnaround faces cloth hands attack other)
i=0; for n in "${a[@]}"; do one $n & i=$((i+1)); [[ $((i % 3)) == 0 ]] && wait; done; wait
python3 - $R "$X" "${a[@]}" <<'E2'
import sys
from PIL import Image
R, X, *a = sys.argv[1:]
for n, k in (('attack', 5), ('other', 5), ('hands', 3), ('cloth', 2)):      # strips in two rows
    if n not in a: continue
    f = f'{R}/{n}{X}.png'; m = Image.open(f).convert('RGB'); h = m.height; o = Image.new('RGB', (k * h, 2 * h)); o.paste(m.crop((0, 0, k * h, h)), (0, 0)); o.paste(m.crop((k * h, 0, 2 * k * h, h)), (0, h)); o.save(f)
E2
