"""Are the LOD0/LOD1 shared-gate rows (colour0/1, shadow0/1, and rows without a mesh) of the head export the same as the
pre-heads export's (status and worst value within 1e-6)? Usage: near_rows_equal.py"""
import json
from pathlib import Path

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')


def rows(path):
    out = {}
    for r in json.load(open(path))['gates']:
        key = (r.get('asset'), r.get('clip'), r.get('lod'), r.get('gate'), r.get('region'))
        out[key] = (r.get('status'), r.get('worst'))
    return out


for f in ('servant', 'devotee', 'prophet', 'recruit', 'crossbowman'):
    G = C / f'rob_{f}_claude' / 'review' / 'gates' / 'final'
    pre = G / 'shared_preheads' / 'gates.json'
    if not pre.exists():
        pre = G / 'shared_preheads_copy' / 'gates.json'
    a, b = rows(G / 'shared' / 'gates.json'), rows(pre)
    near = [k for k in a if not any(s in str(k[2]) for s in ('colour2', 'colour3', 'shadow2', 'shadow3'))]
    diff = []
    for k in near:
        if k not in b:
            diff.append((k, 'missing'))
            continue
        (sa, wa), (sb, wb) = a[k], b[k]
        same_w = wa == wb or (isinstance(wa, (int, float)) and isinstance(wb, (int, float)) and abs(wa - wb) < 1e-6)
        if sa != sb or not same_w:
            diff.append((k, a[k], b[k]))
    print(f, 'near rows', len(near), 'differ', len(diff), 'pre-heads source', pre.parent.name)
    real = [d for d in diff if d[1] != "missing"]
    newrows = [a[d[0]] for d in diff if d[1] == "missing"]
    print("   changed", len(real), "new rows", len(newrows), "new rows not PASS", [r for r in newrows if r[0] != "PASS"][:3])
    for d in real[:5]:
        print('   ', d)
