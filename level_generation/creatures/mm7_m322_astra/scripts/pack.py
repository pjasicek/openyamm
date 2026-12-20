"""Repack the revised charts at the shared four-pixel spacing. Never run on a paid layout."""
from pathlib import Path
import numpy as np,sys,json,subprocess
P=Path(__file__).resolve().parents[1]
shared=P.parent/'claude_shared'
w=P/'work'
assert not (w/'uv.blend').exists()
part=sys.argv[1]
size=1024 if part=='head' else 2048
sys.path.insert(0,str(shared))
from texture_quality import islands
if part=='body':
    src=w/'body_default.npz'
    if not src.exists(): (w/'body_uv.npz').rename(src)
    a=dict(np.load(src))
    v=a['positions']
    x,y,z=np.median(v,axis=1).T
    # The auto seam pass joins both legs to the torso and both arms to each other.
    # Split on rings in the garment and beneath the armholes. Keep all original cuts.
    large=np.bincount(a['islands'])[a['islands']]>1000
    limb=np.isin(a['tags'],['Arm','Wrap','Guard','Hand','Nail'])|((abs(x)>.23)&(z>.85))
    label=np.select([limb,z<.88,z<1.10],[1+(x>0),3+(x>0),5],default=6)
    label=np.where(large,label,0)
    uv=a['uv'].copy()
    uv[:,:,0]+=label[:,None]*2
    a['islands']=np.unique(islands(uv,v),return_inverse=True)[1]
    np.savez(w/'body_charts.npz',**a)
else:
    a=dict(np.load(w/'head_charts.npz'))
print('island counts',np.bincount(a['islands']),flush=True)
np.savez(w/'packing.npz',uv=a['uv'],island=a['islands'])
subprocess.run([shared/'sparrow_venv/py/bin/python','-I',shared/'sparrow_pack.py',w/'packing.npz',
                w/'fit.npz','--size',str(size),'--seconds',sys.argv[2]],check=True)
d=np.load(w/'fit.npz')
a['uv']=d['uv'].astype('f').astype(float)
print('atlas',abs(np.linalg.det(a['uv'][:,1:]-a['uv'][:,:1])).sum()*50)
(P/f'review/s3/{part}_repack.json').write_text(str(d['log']))
np.savez(w/f'{part}_uv.npz',**a)
