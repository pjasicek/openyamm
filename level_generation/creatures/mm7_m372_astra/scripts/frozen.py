"""Check the S2b layout against the approved corner order before working with new positions."""
from pathlib import Path
import numpy as np,hashlib,json
P=Path(__file__).resolve().parents[1]
work=P/'work'
def layout(part):
    record=json.loads((P/'review/s3/freeze.json').read_text())
    path=work/f'{part}_uv.npz'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==record['work/'+path.name]
    src=np.load(path)
    mesh=np.load(work/'surface.npz')
    t=mesh['tri'][src['which']]
    assert np.array_equal(src['tags'],mesh['tag'][src['which']])
    sec=json.loads((work/'sections.json').read_text())
    mirror=dict(zip(sec['arm'],sec['mirror']))
    bell=sum(sec['bell'][1:9],[])
    changed=bell+[mirror[k] for k in bell]
    mask=~np.isin(t,changed)
    assert np.array_equal(src['positions'][mask],mesh['v'][t[mask]]/1000)
    assert np.array_equal(t,np.load(work/'s3/orig/surface.npz')['tri'][src['which']])
    ids=np.unique(t)
    fixed=~np.isin(ids,changed)
    assert np.array_equal(src['weights'][fixed],np.load(work/'motion.npz')['weights'][ids[fixed]])
    return src
