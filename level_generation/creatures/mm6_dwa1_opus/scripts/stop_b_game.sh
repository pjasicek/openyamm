#!/usr/bin/env bash
# stop_b_game.sh <run>: every in-game sequence of the candidate, from the private game copy -> review/ingame/<run>_*, sheets review/stopb/game_*.png (new above the model of today)
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_dwa1_opus; n=$1
run() { python3 -B $P/scripts/ingame.py $P ${n}$1 --world mm6 --ids 520,521,522 --cand "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h "load failed" $P/review/ingame/${n}$1/game.log || true; }
old() { python3 -B $P/scripts/ingame.py $P old$1 --world mm6 --ids 520,521,522 "${@:2}" 2>&1 | grep "exit" || echo "FAILED old$1"; }
if [[ ${2:-} != sheets ]]; then
run "" & run _look --look & run _attack --clip Attack & wait
run _fidget --clip Fidget & run _fight --fight & run _back --turn 180,150,-120 & wait
run _lod1 --lod 1 & run _lod2 --lod 2 & run _lod3 --lod 3 & wait
run _corpse --corpse & old _corpse --corpse & old "" & wait
run _face --face 105 --face-pitch .33 & old _fight --fight & wait
run _lod2b --lod 2 --turn 180,150,-120 & python3 -B $P/scripts/ingame.py $P m406 --world mm7 --ids ${M406:-403,404,405} 2>&1 | grep exit & wait
fi
python3 -B - $P $n <<'E2'
import sys, os
from PIL import Image
P, n = sys.argv[1:]; R = f'{P}/review/ingame/'; g = lambda a, f: Image.open(R + a + '/' + f).convert('RGB'); ls = lambda a, k='': sorted(x for x in os.listdir(R + a) if x.endswith('png') and x.startswith(k))
def sheet(im, cols, name, size=None):
    im = [x.resize(size, 3) if size else x for x in im]; w, h = im[0].size; s = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [s.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; s.save(f'{P}/review/{name}.png')
os.makedirs(P + '/review/stopb', exist_ok=True)
for f, o in (('01-close.png', 'close'), ('02-near.png', 'near'), ('03-mid.png', 'mid')): sheet([g(n, f), g('old', f)], 1, 'stopb/game_' + o)
sheet([g(n + '_look', x) for x in ls(n + '_look')[:4]], 2, 'stopb/game_look'); c = (160, 180, 1440, 900)
for k in ('attack', 'fidget'): sheet([g(f'{n}_{k}', x).crop(c) for x in ls(f'{n}_{k}', 'clip')[:16]], 4, 'stopb/game_' + k, (640, 360))
sheet([g(n + '_fight', x) for x in ls(n + '_fight', 'approach')[:12] + ls(n + '_fight', 'death')[:4]], 4, 'stopb/game_fight', (800, 450))
sheet([g(a, '01-close.png').crop((0, 230, 1600, 900)) for a in (n, n + '_lod1', n + '_lod2', n + '_lod3')], 1, 'stopb/game_lods'); sheet([g(n + '_back', '01-close.png').crop((0, 230, 1600, 900)), g(n + '_lod2b', '01-close.png').crop((0, 230, 1600, 900)), g('m406', '01-close.png').crop((0, 230, 1600, 900))], 1, 'stopb/game_back_m406')
sheet([g(a, x) for a in (n + '_corpse', 'old_corpse') for x in ('01-front.png', '02-behind.png')], 2, 'stopb/game_dead'); sheet([g(n + '_face', x).crop((400, 150, 1200, 900)) for x in ls(n + '_face')[:3]], 3, 'stopb/game_faces')
sheet([g(a, '02-near.png').crop((400, 300, 1200, 640)) for a in (n, n + '_lod1', n + '_lod2', n + '_lod3')], 2, 'stopb/game_lods_near')
E2
