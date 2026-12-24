#!/usr/bin/env bash
# installed.sh: the installed model in the game (no candidate mount) beside the shots of the old one (review/ingame/old, old_corpse, old_fight, taken before the install) -> review/installed/
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m656_opus; mkdir -p $P/review/installed
run() { python3 -B $P/scripts/ingame.py $P inst$1 --world mm8 --ids 193,194,195 "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h "load failed" $P/review/ingame/inst$1/game.log || true; }
run "" & run _fight --fight & run _corpse --corpse & wait
python3 - $P <<'E2'
import os, sys
from PIL import Image
P = sys.argv[1]; R = P + '/review/ingame/'; g = lambda a, f: Image.open(R + a + '/' + f).convert('RGB'); ls = lambda a, k: sorted(x for x in os.listdir(R + a) if x.endswith('png') and x.startswith(k))
def sheet(im, cols, name, size=None):
    im = [x.resize(size, 3) if size else x for x in im]; w, h = im[0].size; s = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [s.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; s.save(f'{P}/review/installed/{name}.png')
for f, o in (('01-close.png', 'close'), ('02-near.png', 'near')): sheet([g('inst', f), g('old', f)], 1, o)
fight = lambda a: [g(a, x).crop((300, 100, 1300, 662)) for x in ls(a, 'approach')[:4] + ls(a, 'death')[:4]]; sheet(fight('inst_fight'), 4, 'fight', (640, 360))
sheet([g(a, x) for a in ('inst_corpse', 'old_corpse') for x in ('01-front.png', '02-behind.png')], 2, 'dead')
E2
