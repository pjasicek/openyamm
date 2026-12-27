#!/usr/bin/env bash
# stop_b_game.sh <run>: every in-game sequence of the candidate (candidate.sh first) -> review/ingame/<run>_*, sheets review/B_ingame_*.png; "old" = the installed model from the same camera, only looked at. Installs nothing.
set -euo pipefail; P=$(dirname "$(dirname "$(realpath "$0")")"); n=$1; R=$P/review/ingame
run() { local o=$1; shift; [[ -n ${RESUME:-} && -s $R/$o/game.log ]] || python3 -B $P/scripts/ingame.py $P $o --world mm8 --ids 46,47,48 "$@" 2>&1 | grep "exit" || echo "FAILED $o"; grep -h "load failed" $R/$o/game.log || true; }
run ${n} --cand & run ${n}_look --cand --look & wait
run ${n}_cast --cand --clip Cast & run ${n}_strike --cand --clip Strike & wait
[[ -s $R/old_cast/game.log ]] || { run old & run old_cast --clip Cast & wait; }
run ${n}_fight --cand --fight & run ${n}_dead --cand --dead & wait
run ${n}_dark --cand --spot dark & run ${n}_back --cand --turn 180,150,-120 & wait
run ${n}_walk --cand --gait walk --from 650 & wait
run ${n}_lod1 --cand --lod 1 & run ${n}_lod2 --cand --lod 2 & wait
run ${n}_switch --cand --switch & run ${n}_maw --cand --fight --ruleset maw & wait
run ${n}_lod3 --cand --lod 3 & run ${n}_dead3 --cand --dead --spot dark --size .8 & wait
python3 -B - $P $n <<'E2'
import sys, os
from PIL import Image
P, n = sys.argv[1:]; R = f'{P}/review/ingame/'; g = lambda a, f: Image.open(R + a + '/' + f).convert('RGB'); ls = lambda a, k='': sorted(x for x in os.listdir(R + a) if x.endswith('png') and x.startswith(k))
def sheet(im, cols, name, size=None):
    im = [x.resize(size, 3) if size else x for x in im]
    if not im: print('EMPTY', name); return
    w, h = im[0].size; s = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [s.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; s.save(f'{P}/review/{name}.png'); print(f'{P}/review/{name}.png', len(im))
for f, o in (('01-close.png', 'close'), ('02-near.png', 'near'), ('03-mid.png', 'mid')): sheet([g(n, f), g('old', f)], 1, 'B_ingame_' + o)
c = (150, 150, 1450, 881); sheet([g(n + '_look', x) for x in ls(n + '_look')[:4]], 2, 'B_ingame_look')
sheet([g(n + '_cast', x).crop(c) for x in ls(n + '_cast')[:16]], 4, 'B_ingame_cast', (640, 360)); sheet([g('old_cast', x).crop(c) for x in ls('old_cast')[:16]], 4, 'B_ingame_cast_old', (640, 360)); sheet([g(n + '_strike', x).crop(c) for x in ls(n + '_strike')[:16]], 4, 'B_ingame_strike', (640, 360))
sheet([g(n + '_fight', x).crop((300, 100, 1300, 662)) for x in ls(n + '_fight')[:12]], 4, 'B_ingame_fight', (640, 360)); sheet([g(n + '_dead', x) for x in ls(n + '_dead')[:4]], 2, 'B_ingame_corpse'); sheet([g(n + '_walk', x).crop((400, 250, 1200, 700)) for x in ls(n + '_walk')[:24:2]], 4, 'B_ingame_walk', (640, 360)); sheet([g(n + '_dead3', x) for x in ls(n + '_dead3')[2:4]], 1, 'B_ingame_corpse_near')
sheet([g(n + '_maw', x).crop((300, 100, 1300, 662)) for x in ls(n + '_maw', 'approach')], 4, 'B_ingame_maw', (640, 360))
from PIL import ImageDraw
sw = [g(n + '_switch', f'0{k + 1}-switch_{k}.png') for k in range(4)]; o = Image.new('RGB', (1600, 1800))
for k, (x, z, y, l) in enumerate(zip(sw, (1, 1.6, 4, 9), (560, 520, 470, 455), ('LOD0, 300 units', 'LOD1, 520 units', 'LOD2, 1300 units', 'LOD3, 2650 units'))): o.paste(x.crop((int(800 - 400 / z), int(y - 450 / z), int(800 + 400 / z), int(y + 450 / z))).resize((800, 900), 3), (k % 2 * 800, k // 2 * 900)); ImageDraw.Draw(o).text((k % 2 * 800 + 20, k // 2 * 900 + 20), l + f', enlarged {z} times', fill='white', font_size=28)
o.save(f'{P}/review/B_ingame_switch.png')
sheet([g(n + '_dark', x) for x in ls(n + '_dark')[:3]], 1, 'B_ingame_dungeon'); sheet([g(a, '01-close.png').crop((0, 330, 1600, 900)) for a in (n, n + '_lod1', n + '_lod2', n + '_lod3')], 1, 'B_ingame_lods'); sheet([g(n + '_back', '01-close.png').crop((0, 330, 1600, 900))], 1, 'B_ingame_back')
E2
