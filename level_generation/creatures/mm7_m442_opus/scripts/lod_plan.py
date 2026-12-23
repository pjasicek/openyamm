"""Triangle budgets of the far models, part by part (LOD0 is read from work/rig.npz). Writes work/lod_budget.json and prints the table."""
import json; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); parts = [str(x) for x in g['parts']]; n = np.bincount(g['part'][g['f'][:, 0]], minlength=len(parts)); L0 = {}
for p, k in zip(parts, n): b = next((x for x in ('Boot', 'Ribbon', 'Toggle') if p.startswith(x)), p.split('.')[0]); b = 'Trim' if b == 'BlouseHem' else b; L0[b] = L0.get(b, 0) + int(k)
L0['Sickle'] = len(np.load(P / 'work/sickle_low.npz')['f'])
#           LOD1  LOD2 LOD3  how the far ones are made
B = {'Skin': (1150, 330, 150, 'collapse; eyes, nose, lips and jaw weighted, ears as three-sided cones'), 'Eye': (48, 12, 8, 'flat disc'), 'Hair': (480, 150, 80, 'from its own grid: the points of the hairline stay columns, the two side locks keep three'),
     'Tail': (210, 80, 44, 'from its own grid, closed'), 'Ribbon': (170, 60, 30, 'two flat leaves and the hanging end, closed'), 'Hand': (480, 150, 70, 'collapse; LOD2 thumb and one block of fingers, LOD3 a fist'), 'Sleeve': (860, 300, 150, 'from its own grid: fold crests and valleys, hem and lining kept'),
     'Blouse': (200, 70, 40, 'only what shows'), 'Vest': (260, 110, 60, 'collapse with free borders kept'), 'Trim': (210, 60, 0, 'LOD3: in the texture'), 'Collar': (90, 36, 20, 'closed ring'), 'Sash': (130, 56, 32, 'rings of LOD0, own UV group'), 'Toggle': (60, 0, 0, 'LOD2 on: in the texture'),
     'Trousers': (520, 210, 110, 'collapse, crotch and knees weighted'), 'Hem': (130, 44, 24, 'closed rings'), 'Boot': (400, 180, 100, 'leg collapsed, sole as a wall from the lower outline'), 'Sickle': (190, 80, 60, 'raised until 93 % of the flat side is drawn')}
assert set(B) == set(L0), set(B) ^ set(L0)
print(f'{"part":9} LOD0 LOD1 LOD2 LOD3'); [print(f'{k:9} {L0[k]:4} {b[0]:4} {b[1]:4} {b[2]:4}  {b[3]}') for k, b in B.items()]; print('sum      ', sum(L0.values()), *[sum(b[i] for b in B.values()) for i in range(3)])
(P / 'work/lod_budget.json').write_text(json.dumps({k: dict(lod0=L0[k], lod1=b[0], lod2=b[1], lod3=b[2], how=b[3]) for k, b in B.items()}, indent=1))
