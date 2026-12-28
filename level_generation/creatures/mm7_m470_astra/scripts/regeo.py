"""After a small move of points (same faces): put the new positions and normals into the frozen UV files."""
import numpy as np
from pathlib import Path
W=Path(__file__).resolve().parents[1]/'work/claude'; z=np.load(W/'frozen.npz'); v=z['verts'][:,[0,2,1]]*[.001,-.001,.001]; n=np.load(W/'normals.npy')[:,[0,2,1]]*[1,-1,1]
for w in ('Body','Head'):
    q=dict(np.load(W/f'geo_{w}.npz')); new=q['v'].copy(); new[q['f']]=v[q['ri']]
    print('regeo',w,len(q['f']),'largest move mm',round(float(np.linalg.norm(new-q['v'],axis=1).max()*1000),2)); q['v']=new; q['n']=n[q['ri']]; np.savez(W/f'geo_{w}.npz',**q)
