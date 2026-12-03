"""Separate overlapping dangling strips locally in depth. The material coordinates and attached hems stay fixed."""
from common import *
from hands import components
from far_geometry import write

def apply(g):
    from hem import separate
    cache={};stats={}
    for mesh in g.json['meshes']:
        p=mesh['primitives'][0];a=p['attributes']
        pos=g.accessor(a['POSITION']);f=g.accessor(p['indices']).astype(int).reshape(-1,3)
        key=(pos.tobytes(),f.tobytes())
        if key not in cache:cache[key]=separate(pos,f,components(pos,f))
        change,residual=cache[key]
        assert residual<.0001 and abs(change).max()<.015,(mesh['name'],residual)
        pos[:,2]+=change
        a['POSITION']=write(g,a['POSITION'],pos)
        stats[mesh['name']]=dict(maximum_m=float(np.max(abs(change))),vertices=int((abs(change)>1e-6).sum()),residual_m=residual)
    save('robe-bind-fit.json',dict(meshes=stats))
def weights(g):
    m=Model(g);jn=[g.json['nodes'][i]['name'] for i in m.joints]
    robe=np.array([n.startswith('Robe_') for n in jn])
    for mesh in g.json['meshes']:
        p=mesh['primitives'][0];a=p['attributes']
        pos=g.accessor(a['POSITION']);ids=g.accessor(a['JOINTS_0']).astype(int);wt=g.accessor(a['WEIGHTS_0'])
        rows=np.where((pos[:,1]<1.16)&((wt*robe[ids]).sum(1)>.001))[0]
        for k in rows:
            y=pos[k,1];alpha=np.clip((1.16-y)/.14,0,1);alpha*=alpha*(3-2*alpha)
            source=ids[k,(wt[k]*robe[ids[k]]).argmax()];col=jn[source].split('_')[1]
            t=np.clip((1.0275-y)/.265,0,3);q=int(t)
            old=np.bincount(ids[k],weights=wt[k],minlength=len(jn))*(1-alpha)
            old[jn.index(f'Robe_{col}_{q+1}')]+=alpha*(1-(t-q))
            old[jn.index(f'Robe_{col}_{min(q+2,4)}')]+=alpha*(t-q)
            sort=np.argsort(old)[-4:][::-1];wt[k]=old[sort]/old[sort].sum();ids[k]=sort
        a['JOINTS_0']=write(g,a['JOINTS_0'],ids);a['WEIGHTS_0']=write(g,a['WEIGHTS_0'],wt)
if __name__=='__main__':apply(Glb(OLD))
