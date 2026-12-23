import json; from pathlib import Path
R = Path(__file__).resolve().parents[2] / 'work/reduce'; b = json.loads((R / 'b/plan.json').read_text())
P = {'e': ({'all': .62, 'Skin': 290, 'Skin.head': 220, 'Sleeve': 95, 'Trousers': 195, 'Boot': 88}, {'all': .64, 'Skin': 122, 'Skin.head': 92, 'Sleeve': 42, 'Trousers': 98, 'Boot': 60}),
     'g': ({'all': .50, 'Skin': 260, 'Skin.head': 190, 'Sleeve': 84, 'Trousers': 175, 'Boot': 80, 'Spikes': 24}, {'all': .52, 'Skin': 112, 'Skin.head': 82, 'Sleeve': 36, 'Trousers': 88, 'Boot': 56})}
for n, (x, y) in P.items(): (R / n).mkdir(exist_ok=True); (R / n / 'plan.json').write_text(json.dumps({'2': {**b['2'], **x}, '3': {**b['3'], **y}}, indent=1))
