"""bob_here.py: opus_wave/bob.py on the original model, the installed one and the candidate export/mm8_m620.glb; head curves at 16 points -> prints."""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; O = P.parent / 'opus_wave'; sys.path.insert(0, str(O)); s = (O / 'viewer/data.js').read_text(); D = json.loads(s[s.index('DATA = ') + 7:].rstrip().rstrip(';')); D = [x for x in D if x['id'] == 'mm8_m620']
rel = lambda q: str(q.relative_to(P.parents[2])); T3 = {'installed': P / 'work/before_install_2/source/mm8_m620.glb', 'candidate': P / 'export/mm8_m620.glb'}
b = (O / 'bob.py').read_text(); i = b.index("s=(C/"); j = b.index("def head(")
for t, q in T3.items():
    x = json.loads(json.dumps(D[0])); x['new']['url'] = rel(q); x['id'] = t; x['old']['url'] = x['old']['url'].replace('../', '')
    if t == 'candidate': x['old'] = x['new'] | {'clips': {}}
    exec(b[:i] + b[j:], {'D': [x]})
from sway import pose
for r, c in (('walk', 'Walking'), ('run', 'Running')):
    for t, q in T3.items():
        F, T = pose(q, c, 16); h = np.array([f['B_Head'] for f in F])[:16]; H = h[:, 1].mean() / 100
        for n, k in (('up', 1), ('side', 0)): print(f'{r:4} {t:9} {n:4}', ' '.join(f'{v:5.1f}' for v in (h[:, k] - h[:, k].mean()) / H))
