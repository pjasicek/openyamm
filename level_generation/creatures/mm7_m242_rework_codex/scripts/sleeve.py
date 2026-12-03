import numpy as np
SLEEVE=[(.045,.045),(.050,.066),(.045,.065),(.045,.045)]
def ease(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def patch(v,cloth):
    x,y,z=v.T
    return (cloth*ease((abs(x)-.19)/.11)*ease((.56-abs(x))/.11)*ease((y-1.08)/.12)*
            ease((1.53-y)/.13)*ease((z+.14)/.14))

def apply(g,record=True):
    from common import Model,save
    from hands import components
    from far_geometry import write
    m=Model(g);jn=np.array([g.json['nodes'][i]['name'] for i in m.joints]);stats={}
    for mi,mesh in enumerate(g.json['meshes']):
        pr=mesh['primitives'][0];a=pr['attributes'];pos=g.accessor(a['POSITION']);tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        ids=g.accessor(a['JOINTS_0']).astype(int);wt=g.accessor(a['WEIGHTS_0']);who=jn[ids[np.arange(len(pos)),wt.argmax(1)]]
        group=components(pos,tri);is_cloth=np.zeros(len(group),dtype=bool)
        for label in np.unique(group):
            sel=group==label;keys,counts=np.unique(who[sel],return_counts=True)
            is_cloth[sel]=keys[counts.argmax()].startswith(('Robe','B_Spine','B_Neck','B_Pelvis','B_Head'))
        x,z=SLEEVE[mi%4]
        amount=patch(pos,is_cloth)
        pos[:,0]-=np.sign(pos[:,0])*x*amount;pos[:,2]-=z*amount
        a['POSITION']=write(g,a['POSITION'],pos)
        stats[mesh['name']]=dict(vertices=int((amount>1.e-5).sum()),maximum_mm=float(amount.max()*np.hypot(x,z)*1000))
    if record:save('sleeve-fit.json',stats)
if __name__=='__main__':
    from common import Glb,OUT
    from merge_head_material import compact
    g=Glb(OUT);apply(g);g.json,g.bin=compact(g.json,g.bin);g.json['buffers'][0]['byteLength']=len(g.bin);g.write(OUT)
