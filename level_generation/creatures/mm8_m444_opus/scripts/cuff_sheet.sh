#!/usr/bin/env bash
# cuff_sheet.sh: both cuffs of the final GLB in Standing, Attack, Hit and Death from front, back, above and below -> review/B_cuffs.png (rows: clip and side; columns: the views)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m444_opus; T=$P/work/tmp
python3 - $P > $T/cuff_specs.txt <<'E2'
import sys, numpy as np
P = sys.argv[1]; g = np.load(P + '/work/frozen/rig.npz'); c = np.load(P + '/work/frozen/clips.npz'); n = [str(x) for x in g['names']]
for s in 'RL':
    print(' '.join(f"{k}:{f}:{a}:{e}:{','.join(f'{v:.3f}' for v in (c[k + '|p'][f, n.index(f'B_{s}_Hand')] * .75 + c[k + '|p'][f, n.index(f'B_{s}_ForearmTwist')] * .25))}:.26" for k, f in (('Standing', 20), ('Attack', 14), ('Hit', 6), ('Death', 38)) for a, e in ((0, 5), (180, 10), (0, 65), (0, -55))))
E2
i=0; while read -r l; do i=$((i+1)); bash $P/scripts/tv.sh 300 $P/export/mm8_m444.glb $T/cuffs_$i.png a $l & done < $T/cuff_specs.txt; wait
python3 - $P <<'E2'
import sys
from PIL import Image
P = sys.argv[1]; S = 300; o = Image.new('RGB', (S * 8, S * 4))
for i in (1, 2):
    a = Image.open(f'{P}/work/tmp/cuffs_{i}.png').convert('RGB')
    for r in range(4): o.paste(a.crop((S * 4 * r, 0, S * 4 * (r + 1), S)), (S * 4 * (i - 1), S * r))
o.save(P + '/review/B_cuffs.png'); print('WROTE', P + '/review/B_cuffs.png', o.size)
E2
