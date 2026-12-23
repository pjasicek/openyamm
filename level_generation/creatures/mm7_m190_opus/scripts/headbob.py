"""headbob.py [name=glb ...]: the lead's opus_wave/bob.py, unchanged, on named files (default old, installed, candidate) and the head's up and side curve at 16 points -> review/headbob/bob.txt"""
import contextlib, io, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; W = P.parent / 'opus_wave'; sys.path.insert(0, str(W)); sys.dont_write_bytecode = True
import sway
F = dict(x.split('=', 1) for x in sys.argv[1:]) or dict(old=P / 'work/before_install/assets_source/worlds/mm7/models/mm7_m190.glb', installed=P / 'work/installed/mm7_m190.glb', candidate=P / 'export/mm7_m190.glb')
s = (W / 'viewer/data.js').read_text(); D = json.loads(s[s.index('DATA = ') + 7:].rstrip().rstrip(';')); me = next(c for c in D if c['id'].startswith('mm7_m190')); src = (W / 'bob.py').read_text(); out = []
for k, f in F.items():
    e = json.loads(json.dumps(me)); e['new']['url'] = str(Path(f).resolve().relative_to(sway.R)); roles = e['new'].get('clips') or e['new'].get('roles'); e['old'] = e['new']
    if k == 'old': e['new']['url'] = e['old']['url']
    code = src.replace("s=(C/'opus_wave/viewer/data.js').read_text(); D=json.loads(s[s.index('DATA = ')+7:].rstrip().rstrip(';'))", 'D = DATA').replace("('old','new')", "('new',)"); assert 'D = DATA' in code
    b = io.StringIO()
    with contextlib.redirect_stdout(b): exec(compile(code, 'bob.py', 'exec'), {'DATA': [e], '__name__': 'bob'})
    out += [k] + ['  ' + l[21:] for l in b.getvalue().splitlines()]
for r in ('Walk2', 'Running', 'Sprint'):
    for k, f in F.items():
        q, T = sway.pose(f, r, 16); h = np.array([x['B_Head'] for x in q])[:-1]; H = h[:, 1].mean() / 100
        out += [f'{r:8}{k:10} up   ' + ' '.join(f'{v:5.1f}' for v in (h[:, 1] - h[:, 1].min()) / H), f'{"":18} side ' + ' '.join(f'{v:5.1f}' for v in (h[:, 0] - h[:, 0].mean()) / H)]
(P / 'review/headbob/bob.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
