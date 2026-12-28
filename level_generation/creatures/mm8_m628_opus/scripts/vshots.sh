#!/usr/bin/env bash
# vshots.sh <name=expression> ...: own pictures of ready/ in lead G's viewer (headless Chrome, about 15 s) -> work/film/v/<name>.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; W=$P/../opus_wave; O=$P/work/film/v; mkdir -p $O; export SET=leadg
python3 - "$O/shots.json" "$@" <<'PY'
import json, sys
json.dump({'mm8_m628': [a.split('=', 1) for a in sys.argv[2:]]}, open(sys.argv[1], 'w'))
PY
for t in 1 2 3; do timeout 120 node $W/viewer/shots.mjs $O mm8_m628 1600x950 $O/shots.json && break; done
python3 - $O ${COLS:-3} <<'PY'
import json, sys
from PIL import Image
O, k = sys.argv[1], int(sys.argv[2]); n = [a[0] for a in json.load(open(O + '/shots.json'))['mm8_m628']]; im = Image.new('RGB', (k * 800, -(-len(n) // k) * 686))
for i, x in enumerate(n): im.paste(Image.open(f'{O}/mm8_m628_{x}.png').convert('RGB').crop((515, 96, 1315, 782)), (i % k * 800, i // k * 686))
im.save(O + '/sheet.png')
PY
