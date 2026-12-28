#!/usr/bin/env bash
# stop_b.sh [name...]: textured pictures of the final GLB for STOP B -> review/stopB/*.png (tview.py: one row per tier).
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_ratman_opus; G=${GLB:-$P/export/mm8_ratman_opus.glb}; R=$P/review/stopB; V="bash $P/scripts/tex/tv.sh"; C="0,-.12,.80"; F="0,-.42,1.42"
one() { case $1 in
 turnaround) $V 900 $G $R/turnaround.png abc Standing:0:0:3:$C:1.85 Standing:0:-45:3:$C:1.85 Standing:0:-90:3:$C:1.85 Standing:0:180:3:$C:1.85 Standing:0:90:3:$C:1.85;;
 head) $V 900 $G $R/head.png a Standing:0:0:2:$F:.62 Standing:0:45:2:$F:.62 Standing:0:90:2:$F:.62 Standing:0:-45:-15:$F:.62 Standing:0:180:25:0,-.2,1.35:.75;;
 parts) $V 900 $G $R/parts.png a Standing:0:0:5:0,-.15,1.15:.75 Standing:0:180:10:0,-.05,1.1:.8 Standing:0:0:10:0,-.12,.18:.75 Standing:0:-60:10:0,-.12,.18:.75 Standing:0:-90:5:-.1,-.05,.85:.6 Standing:0:150:10:0,.15,.7:.9;;
 hands) $V 900 $G $R/hands.png a Standing:0:0:5:-.22,-.58,.95:.55 Standing:0:-90:10:-.22,-.58,.95:.55 Standing:0:0:5:.48,-.22,.95:.5 Standing:0:90:5:.48,-.22,.95:.5;;
 attack) $V 520 $G $R/attack.png a $(for f in 0 5 10 14 17 20 22 24 28 36; do echo Attack:$f:-25:5:0,-.25,.85:2.2; done);;
 other) $V 520 $G $R/other.png a Walking:0:-60:5:$C:2.0 Walking:11:-60:5:$C:2.0 Running:3:-60:5:$C:2.0 Sprint:3:-60:5:$C:2.0 Hit:6:-25:5:$C:2.0 Fidget:55:-25:5:$C:2.0 Death:12:-40:15:0,-.1,.6:2.2 Death:26:-40:15:0,-.1,.5:2.2 Dead:0:-40:35:0,-.1,.2:2.2 Dead:0:140:35:0,-.1,.2:2.2;;
esac; }
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(turnaround head parts hands attack other); mkdir -p $R
i=0; for n in "${a[@]}"; do one $n & i=$((i+1)); [[ $((i % 2)) == 0 ]] && wait; done; wait
python3 - $R "${a[@]}" <<'E2'
import sys
from PIL import Image
R, *a = sys.argv[1:]
for n, k in (('attack', 5), ('other', 5), ('parts', 3), ('hands', 2)):      # strips in two rows
    if n not in a: continue
    f = f'{R}/{n}.png'; m = Image.open(f).convert('RGB'); h = m.height; o = Image.new('RGB', (k * h, 2 * h)); o.paste(m.crop((0, 0, k * h, h)), (0, 0)); o.paste(m.crop((k * h, 0, 2 * k * h, h)), (0, h)); o.save(f)
E2
