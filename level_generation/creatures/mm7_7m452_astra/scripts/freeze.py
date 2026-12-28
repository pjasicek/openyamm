"""Freeze one reviewed layout. On later runs, verify the same bind and UV hashes."""
from pathlib import Path
import hashlib,json,numpy as np
P=Path(__file__).resolve().parents[1]
W=P/'work'
D=P/'review/stop_b/checks'
reports=json.loads((D/'layout.json').read_text())
hashes={}
for q in reports:
    name=q['material']
    pack=json.loads((D/f'{name}_pack.json').read_text())
    assert pack['packer_used']=='sparrow' and pack['charts_used']=='partuv' and not pack['fallbacks']
    assert q['spread']<=1.30 and q['atlas_pct']>=65 and q['fragment_surface_pct']<=3 and q['stretch_p90']<=1.50
    d=np.load(W/f'{name}_uv.npz')
    uv=d['uv']
    t=uv[:,1:]-uv[:,:1]
    assert np.min(np.abs(np.linalg.det(t)))>0
    g=np.load(W/('bill.npz' if name=='bill' else 'rig.npz'))
    assert np.array_equal(d['pos'],g['v'][g['f'][d['which']]])
    hashes[name]=hashlib.sha256(b''.join(a.tobytes() for a in [uv,d['which'],g['v'],g['f'],g['w']])).hexdigest()
dest=W/'frozen.blend'
if not dest.exists():
    (W/'layout.blend').rename(dest)
    (D/'frozen.json').write_text(json.dumps(hashes,indent=2))
assert json.loads((D/'frozen.json').read_text())==hashes
print(hashes)
