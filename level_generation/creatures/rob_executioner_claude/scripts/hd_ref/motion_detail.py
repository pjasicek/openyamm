"""Side-by-side motion numbers per clip (ours | MM9): amp_p50/p90/max, body_share, region_amp head/arm/spine/leg, head bad %,
and the mesh H used. Args: <ours json> <mm9 json> [clip ...]"""
import json, sys
A, B = (json.load(open(p)) for p in sys.argv[1:3])
for k in ('mesh',):
    print('MESH ours', json.dumps(A[k])[:300]); print('MESH mm9', json.dumps(B[k])[:300])
for name in (sys.argv[3:] or A['clips']):
    a, b = A['clips'][name], B['clips'].get(name, {})
    f = lambda c: (c.get('amp_p50'), c.get('amp_p90'), c.get('amp_max'), c.get('body_share'), {r: c.get('region_amp', {}).get(r) for r in ('head', 'arm', 'spine', 'leg', 'tail')},
                   {r: c.get('deform', {}).get(r, {}).get('bad_pct') for r in ('head', 'spine', 'arm', 'leg')})
    print(name, 'OURS', f(a)); print(name, 'MM9 ', f(b))
