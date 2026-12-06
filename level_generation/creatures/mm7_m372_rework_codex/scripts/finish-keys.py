"""Store or reapply the approved fitted wrist and hem animation keys on the exact source-motion build."""
from common import *
import hashlib
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
mode=sys.argv[1];base=Path(sys.argv[2]);other=Path(sys.argv[3]);keys=P/'export/fitted-keys.npz';g=Glb(base)
if mode=='record':
    finished=Glb(other);assert g.j['animations']==finished.j['animations'] and g.j['nodes']==finished.j['nodes']
    changed={}
    for a in g.j['animations']:
        for s in a['samplers']:
            i=s['output'];x=finished.acc(i)
            if not np.array_equal(g.acc(i),x):changed[str(i)]=x
    assert changed
    np.savez_compressed(keys,source=sha(base),final=sha(other),**changed)
elif mode=='apply':
    with np.load(keys) as receipt:
        assert sha(base)==str(receipt['source']), 'Underlying rig or motions differ from the fitted source'
        for key in receipt.files:
            if key.isdigit():g.put(int(key),receipt[key])
        g.save(other);assert sha(other)==str(receipt['final'])
else:raise ValueError(mode)
