#!/usr/bin/env bash
# stopb.sh: the STOP B pictures from the final GLB -> review/stop_b/. The attack strip is one picture per 0.1 s of game time (the wind-up of 0.80 s fills the native 1.0 s, so 2.4 clip frames each).
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus; O=$D/review/stop_b; g=$D/export/mm7_m312.glb; export TMPDIR=$D/work/tmp; mkdir -p $O
v() { local o=$1 r=$2; shift 2; local a=(/snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python $D/scripts/view.py -- $g $O/$o.png "$@"); RES=$r $D/../opus_wave/heavy3.sh 6 "${a[@]}" > $D/work/logs/sb_$o.log 2>&1 || echo "FAILED $o"; }
A=(0,-.10,.90:2.1); s=(); q=(); for f in 0 2 5 7 10 12 14 17 19 22 24 26 29 31 34 36 38 41 43 46; do s+=(Attack:$f:-35:4:$A); q+=(Attack:$f:-100:4:$A); done
v turnaround 760 a1 Standing:0:0:3:0,0,.87:1.8 Standing:0:-40:3:0,0,.87:1.8 Standing:0:-90:3:0,0,.87:1.8 Standing:0:180:3:0,0,.87:1.8 Standing:0:90:3:0,0,.87:1.8 &
v head 900 a1 Standing:0:0:0:0,0,1.44:.62 Standing:0:-40:4:0,0,1.44:.62 Standing:0:-90:0:0,0,1.44:.62 Standing:0:180:4:0,0,1.44:.62 &
v tiers_a 620 a1,a2,a3 Standing:0:-20:3:0,0,.87:1.8 Standing:0:0:0:0,0,1.44:.62 & v tiers_b 620 b1,b2,b3 Standing:0:-20:3:0,0,.87:1.8 Standing:0:0:0:0,0,1.44:.62 & wait
v tiers_c 620 c1,c2,c3 Standing:0:-20:3:0,0,.87:1.8 Standing:0:0:0:0,0,1.44:.62 &
v strip_front 380 a1 "${s[@]}" & v strip_side 380 a1 "${q[@]}" & v weak_texels 760 w Standing:0:0:3:0,0,.87:1.8 Standing:0:-90:3:0,0,.87:1.8 Standing:0:180:3:0,0,.87:1.8 Standing:0:-40:35:0,0,1.2:1.0 & wait
v hand 700 a1 "$@" &
wait; python3 - $O <<'P'
import sys; from pathlib import Path; from PIL import Image
O = Path(sys.argv[1]); t = [Image.open(O / f'tiers_{k}.png').convert('RGB') for k in 'abc']; s = Image.new('RGB', (sum(x.width for x in t), t[0].height)); X = 0
for x in t: s.paste(x, (X, 0)); X += x.width
s.save(O / 'nine_palettes.png')
for n in ('strip_front', 'strip_side'):
    a = Image.open(O / f'{n}.png').convert('RGB'); w = a.height; k = a.width // w; s = Image.new('RGB', (w * 7, w * 3)); [s.paste(a.crop((i * w, 0, i * w + w, w)), (i % 7 * w, i // 7 * w)) for i in range(k)]; s.save(O / f'attack_{n}.png')
P
