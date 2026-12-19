"""Keep the index silhouette against the dark lining in Hit."""
from pathlib import Path
import numpy as np,json
w=Path(__file__).resolve().parents[1]/'work'
d=w/'good2'
f=np.load(d/'library2.npz')
reg,faces=f['regions'],f['faces']
changes=json.loads((d/'changes2.json').read_text())
use=np.load(d/'choice2.npz')['use']
changes.sort(key=lambda c:int(reg[c[0][0]]!='wand'))
cuts=dict(np.load(w/'cuts2.npz'))
for (before,after),yes in zip(changes,use):
    if yes and 3972 in set(faces[before].ravel())-set(faces[after].ravel()):
        old={tuple(t) for t in faces[after]}
        kept=[t for t in cuts['free'] if tuple(t) not in old]
        assert len(kept)==len(cuts['free'])-len(old)
        cuts['free']=np.vstack([kept,faces[before]])
        np.savez(w/'cuts2.npz',**cuts)
        break
else:raise ValueError('missing index fan')
