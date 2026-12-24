#!/usr/bin/env bash
# look.sh <run>: compose -> LODs -> cook -> close, face and near pictures of the candidate in the game, beside the sprites -> work/tmp/look.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m656_opus; export TMPDIR=$P/work/tmp; set -e
[[ ${2:-} == game ]] || { bash $P/scripts/paint.sh ${2:-compose} > $P/work/logs/paint.log 2>&1; bash $P/../opus_wave/heavy3.sh 8 $P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/lods.py > $P/work/logs/lods.log 2>&1; bash $P/scripts/candidate.sh > $P/work/logs/candidate.log 2>&1; }
python3 -B $P/scripts/ingame.py $P $1 --world mm8 --ids 193,194,195 --cand 2>&1 | tail -1 & python3 -B $P/scripts/ingame.py $P $1_face --world mm8 --ids 193,194,195 --cand --face 95 2>&1 | tail -1 & wait
python3 - $P $1 <<'E2'
import sys, os
from PIL import Image
P, r = sys.argv[1:]; I = f'{P}/review/ingame/'; o = Image.new('RGB', (2400, 1500)); d = f'{I}{r}_face/'
for i, x in enumerate(sorted(f for f in os.listdir(d) if f.endswith('png'))[:3]): o.paste(Image.open(d + x).convert('RGB').crop((490, 300, 1110, 900)).resize((800, 774)), (i * 800, 0))
c = Image.open(f'{I}{r}/01-close.png').convert('RGB'); n = Image.open(P + '/review/native_tiers.png').convert('RGB'); h = n.height // 3
for i, x in enumerate((1270, 800, 330)): o.paste(c.crop((x - 160, 320, x + 160, 900)).resize((400, 725)), (i * 800, 774)); q = n.crop((0, i * h, 350, i * h + h)); o.paste(q.resize((round(q.width * 725 / h), 725)), (i * 800 + 405, 774))
o.save(P + '/work/tmp/look.png')
E2
