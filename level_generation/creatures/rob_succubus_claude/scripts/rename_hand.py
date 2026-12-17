"""Rename the wand hand's joints between the Witch's names (MM9 raw Bip01 L = her right; MPFB fingers Thumb/Index/
Middle/Ring/Pinky 1-3) and the B_R_* names that rise_of_baa/scripts/fist_solve_rob.py and L7's grip_sheet.py expect
(B_R_Hand, thumb B_R_Finger0/.001/.002, fingers B_R_Finger{1..4}{,1,2}). Node names only; nothing else changes.
Usage: rename_hand.py <in.glb> <out.glb> --to-b | --to-bip"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb

MAP = {'Bip01 L Hand': 'B_R_Hand'}
for i, f in enumerate(('Thumb', 'Index', 'Middle', 'Ring', 'Pinky')):
    tail = ('', '.001', '.002') if i == 0 else ('', '1', '2')
    for k in range(3):
        MAP[f'Bip01 L {f}{k + 1}'] = f'B_R_Finger{i}{tail[k]}'
src, dst, mode = sys.argv[1], sys.argv[2], sys.argv[3]
m = MAP if mode == '--to-b' else {v: k for k, v in MAP.items()}
g = Glb(Path(src)); n = 0
for node in g.json['nodes']:
    if node.get('name') in m:
        node['name'] = m[node['name']]; n += 1
assert n == len(m), f'renamed {n} of {len(m)}'
g.write(Path(dst)); print('RENAMED', n, mode)
