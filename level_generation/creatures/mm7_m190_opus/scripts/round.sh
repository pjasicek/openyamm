#!/bin/bash
# one whole round from this PC: c_all.sh on the second machine, then the boards. round.sh nobody|rig
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus
sleep 20
bash $P/scripts/run.sh c_all.sh "$1"; echo "chain exit $?"
python3 - <<PY
from PIL import Image
o = Image.new('RGB', (2800, 1400))
for k in range(8): o.paste(Image.open(f'$P/work/tmp/hole_{k}.png').convert('RGB'), (700 * (k % 4), 700 * (k // 4)))
o.save('$P/review/holes.png')
PY
bash $P/scripts/run.sh c_extra.sh; cd $P; python3 scripts/compose_a.py
