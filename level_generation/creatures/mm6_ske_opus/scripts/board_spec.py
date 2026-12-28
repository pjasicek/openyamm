"""board_spec.py <group> <out.json> <rows|all> <frames relative to the hit | even:N>"""
import json, struct, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g, out, rows, fr = sys.argv[1:5]; H = json.loads((P / f'work/film/hits_{g}.json').read_text()); b = (P / f'work/film/proxy_{g}.glb').read_bytes(); d = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); L = {a['name']: round(max(d['accessors'][s['input']]['max'][0] for s in a['samplers']) * 30) for a in d['animations']}; R = []
for n in (list(H) if rows == 'all' else rows.split(',')):
    e = L[n]
    if fr.startswith('even:'): k = int(fr[5:]); f = [round(i * e / (k - 1)) for i in range(k)]; c = [f'{x / 30:.2f} s' for x in f]
    else: f = [min(max(H[n] + int(x), 0), e) for x in fr.split(',')]; c = [f'{int(x) / 30:+.2f} s' if int(x) else f'HIT ({f[i] / 30:.2f} s)' for i, x in enumerate(fr.split(','))]
    R.append([n, n, f, c])
Path(out).write_text(json.dumps(dict(rows=R)))
