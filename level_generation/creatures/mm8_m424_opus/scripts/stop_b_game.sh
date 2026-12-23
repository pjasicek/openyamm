#!/usr/bin/env bash
# stop_b_game.sh <run>: every in-game sequence of the candidate -> review/ingame/<run>_*, sheets review/B_ingame_*.png (new above the installed model, whose shots are in review/ingame/old_close)
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus; n=$1
run() { python3 -B $P/scripts/ingame.py $P ${n}$1 --world mm8 --ids 19,20,21 --cand "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h "load failed" $P/review/ingame/${n}$1/game.log || true; }
run "" & run _look --look & run _attack --clip Attack & wait
run _toss --clip Fidget & run _fight --fight & run _back --turn 180,150,-120 & wait
run _lod1 --lod 1 & run _lod2 --lod 2 & run _lod3 --lod 3 & wait
python3 - $P $n <<'E2'
import sys, os
from PIL import Image
P, n = sys.argv[1:]; R = f'{P}/review/ingame/'; g = lambda a, f: Image.open(R + a + '/' + f).convert('RGB'); ls = lambda a, k='': sorted(x for x in os.listdir(R + a) if x.endswith('png') and x.startswith(k))
def sheet(im, cols, name, size=None):
    im = [x.resize(size, 3) if size else x for x in im]; w, h = im[0].size; s = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [s.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; s.save(f'{P}/review/{name}.png')
for f, o in (('01-close.png', 'close'), ('02-near.png', 'near'), ('03-mid.png', 'mid')): sheet([g(n, f), g('old_close', f)], 1, 'B_ingame_' + o)
sheet([g(n + '_look', x) for x in ls(n + '_look')[:4]], 2, 'B_ingame_look'); c = (150, 150, 1450, 881)
for k in ('attack', 'toss'): sheet([g(f'{n}_{k}', x).crop(c) for x in ls(f'{n}_{k}')[:16]], 4, 'B_ingame_' + k, (640, 360))
sheet([g(n + '_fight', x).crop((300, 100, 1300, 662)) for x in ls(n + '_fight', 'approach')[:4] + (ls(n + '_fight', 'fight') + ls(n + '_fight', 'death'))[:1] + ls(n + '_fight', 'death')[:3]], 4, 'B_ingame_fight', (640, 360))
sheet([g(a, '01-close.png').crop((0, 330, 1600, 900)) for a in (n, n + '_lod1', n + '_lod2', n + '_lod3')], 1, 'B_ingame_lods'); sheet([g(n + '_back', '01-close.png').crop((0, 330, 1600, 900)), g('m406', '01-close.png').crop((0, 330, 1600, 900))], 1, 'B_ingame_back_m406')
E2
