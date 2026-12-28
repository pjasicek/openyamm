"""clay.py <out.glb>: the new mesh in its bind pose (clip Bind) and in the old stand (clip Standing), for looking at the mesh only."""
from write import *
o, t = old('Standing', np.array([0., 1.])); B = Clip(2); C = Clip(2)
for k in RIG.names:
    if RIG.par[k]: B.put(k, np.eye(3)); C.put(k, o.R[k] if k in o.R and not k.startswith('Lock') and 'Finger' not in k else C.R[RIG.par[k]] if not k.startswith('Lock') else C.R['B_Spine2'])
    else: B.put(k, np.eye(3), RIG.bind[k]); C.put(k, o.R[k], o.p[k])
    if k in o.p and not k.startswith(('Lock', 'Cap')) and 'Finger' not in k: C.p[k] = o.p[k]
write(sys.argv[1], dict(Bind=(np.array([0., 1.]), B), Standing=(np.array([0., 1.]), C)))
