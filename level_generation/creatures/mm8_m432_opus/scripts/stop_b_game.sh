#!/usr/bin/env bash
[[ -e /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus/work/PAUSE ]] && { echo "paused: work/PAUSE exists"; exit 0; }
# RESUME=1: sequences of this run that already have pictures are not run again.
# stop_b_game.sh <run>: every in-game sequence of the candidate -> review/ingame/<run>_*, sheets review/stopb/game_*.png (new above the installed model, whose shots are in review/ingame/before)
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus; n=$1
have() { [[ ${RESUME:-} ]] && compgen -G "$P/review/ingame/$1/*.png" > /dev/null; }
run() { have ${n}$1 && return 0; python3 -B $P/scripts/ingame.py $P ${n}$1 --world mm8 --ids 25,26,27 --cand "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h "load failed" $P/review/ingame/${n}$1/game.log || true; }
old() { have old$1 && return 0; python3 -B $P/scripts/ingame.py $P old$1 --world mm8 --ids 25,26,27 "${@:2}" 2>&1 | grep "exit" || echo "FAILED old$1"; }
run "" & run _look --look & run _eye_attack --eye Attack --slow .05 --dist 290 & wait
run _eye_cast --eye Cast --slow .07 --dist 290 & run _fight --fight & run _back --turn 180,150,-120 & wait
run _dungeon --spot dark & run _corpse --corpse & wait
for s in 1 2; do SEED=$s run _eye_cast$s --eye Cast --slow .12 --dist 290 & done; LOD=1 run _dungeon1 --spot dark & wait
LOD=2 run _dungeon2 --spot dark & LOD=3 run _dungeon3 --spot dark & python3 -B $P/scripts/lod_close.py $n 0123 & wait
run _face --face 125 & run _fidget --clip Fidget & old _corpse --corpse & wait
python3 -B $P/scripts/ingame.py $P m406 --world mm8 --ids 403,404,405 2>&1 | grep exit & python3 -B $P/scripts/ingame.py $P neigh --world mm8 --ids 25,19,403 --cand 2>&1 | grep exit & old "" & wait
for y in 20 200; do YAW=$y python3 -B $P/scripts/switch_film.py $P/review/ingame/${n}_switch$y mm8_m432 | grep exit; done
python3 - $P $n <<'E2'
import sys, os
from PIL import Image
P, n = sys.argv[1:]; R = f'{P}/review/ingame/'; g = lambda a, f: Image.open(R + a + '/' + f).convert('RGB'); ls = lambda a, k='': sorted(x for x in os.listdir(R + a) if x.endswith('png') and x.startswith(k))
def sheet(im, cols, name, size=None):
    im = [x.resize(size, 3) if size else x for x in im]; w, h = im[0].size; s = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [s.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; s.save(f'{P}/review/{name}.png')
os.makedirs(P + '/review/stopb', exist_ok=True)
for f, o in (('01-close.png', 'close'), ('02-near.png', 'near'), ('03-mid.png', 'mid')): sheet([g(n, f), g('old', f)], 1, 'stopb/game_' + o)
t = g(n, '01-close.png'); nt = Image.open(P + '/review/native_tiers.png').convert('RGB'); h = nt.height // 3; o = Image.new('RGB', (2100, 900), (96, 100, 108))
for i, x in enumerate((1270, 800, 330)): o.paste(t.crop((x - 175, 280, x + 175, 880)).resize((390, 669)), (i * 700, 200)); q = nt.crop((0, i * h, 390, i * h + h)); o.paste(q.resize((round(390 * .78), round(h * .78))), (i * 700 + 392, 170))
o.save(P + '/review/stopb/game_tiers_sprites.png')
sheet([g(n + '_look', x) for x in ls(n + '_look')[:4]], 2, 'stopb/game_look'); c = (150, 150, 1450, 881)
sheet([g(n + '_dungeon', '01-close.png'), g(n + '_dungeon', '02-near.png')], 1, 'stopb/game_dungeon'); sheet([g('neigh', '01-close.png')], 1, 'stopb/game_beside_m424_m406')
sheet([g(n + '_dungeon' + k, '01-close.png').crop((640, 690, 1600, 900)).resize((1440, 315), 0) for k in ('', '1', '2', '3')], 1, 'stopb/soles_dungeon_lod0123'); Image.open(R + n + '_lodclose.png').save(P + '/review/stopb/lods_close.png'); sheet([g(n + '_eye_cast' + k, x).crop((610, 330, 1000, 798)) for k in ('1', '2') for x in ls(n + '_eye_cast' + k)[2:26:3]], 8, 'stopb/game_eye_cast_more', (300, 360))
for k in ('eye_attack', 'eye_cast'): sheet([g(f'{n}_{k}', x).crop((300, 0, 1500, 900)) for x in ls(f'{n}_{k}')[-26:-1]], 5, 'stopb/game_' + k, (480, 360))
sheet([g(n + '_fidget', x).crop(c) for x in ls(n + '_fidget', 'clip')[:16]], 4, 'stopb/game_fidget', (640, 360))
sheet([g(n + '_fight', x).crop((300, 100, 1300, 662)) for x in ls(n + '_fight', 'approach')[:4] + ls(n + '_fight', 'fight')[:4] + ls(n + '_fight', 'death')[:4]], 4, 'stopb/game_fight', (640, 360))
sheet([g(n + '_back', '01-close.png').crop((0, 280, 1600, 900)), g('m406', '01-close.png').crop((0, 280, 1600, 900))], 1, 'stopb/game_back_m406')
sheet([g(a, x) for a in (n + '_corpse', 'old_corpse') for x in ('01-front.png', '02-behind.png')], 2, 'stopb/game_dead'); sheet([g(n + '_face', x).crop((400, 100, 1200, 750)) for x in ls(n + '_face')[:3]], 3, 'stopb/game_faces')
sheet([g(f'{n}_switch{y}', 'sheet.png') for y in (20, 200)], 1, 'stopb/lods_at_switch')
E2
