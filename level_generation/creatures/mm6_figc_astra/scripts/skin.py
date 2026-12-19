"""Smooth the exposed face, conserving the circular cornea and lip seam."""
from mesh import *
from fairing import angles,pairs
import subprocess, hashlib
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work'

def soften_face(ob):
    me=ob.data
    lock={v for k,v in marks.items() if k.startswith(('iris','pupil','line'))}
    v=np.array(V)
    def triangles():
        me.calc_loop_triangles()
        return np.array([tuple(t.vertices) for t in me.loop_triangles if parts[t.polygon_index] in ('Face','Lip')])
    t=triangles()
    n=t.max()+1
    free=sorted(set(t.ravel())-lock)
    label=np.full(len(t),'skin')
    code=Path(__file__).with_name('fairing.py')
    digest=hashlib.sha256(v[:n].tobytes()+t.tobytes()+code.read_bytes()).hexdigest()[:16]
    cache=w/f'face_{digest}.npy'
    if cache.exists():v[:n]=np.load(cache)
    for it in range(6):
        for j in free:
            me.vertices[int(j)].co=Vector(v[j])/1000
            V[j]=Vector(v[j])
        me.update()
        t=triangles()
        info=angles(v,t,pairs(v,t,label,creases))['skin']
        print('Face',info,flush=True)
        if not info['over_35']:break
        tmp=cache.with_suffix('.npz')
        np.savez(tmp,v=v[:n],tri=t,tags=label,free=free,sharp=sorted(creases))
        subprocess.run(['/usr/bin/env','python3','-B',str(code),str(tmp),str(cache)],check=True)
        v[:n]=np.load(cache)
        tmp.unlink()
    return info
