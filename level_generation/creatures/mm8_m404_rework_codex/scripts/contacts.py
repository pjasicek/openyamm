"""Remove the dense fall and h16 floor undershoot without changing any wrist or sword channels."""
from common import *
from merge_head_material import compact
g=Glb(EXPORT);m=Model(g);names={n['name']:i for i,n in enumerate(g.json['nodes'])}
w=m.world(m.sample('Death',.875));palette=w[m.joints]@m.inverse_binds
center=np.array([.02769268,1.46185077,-.29916824]);report={}
for k,mesh in enumerate(g.json['meshes']):
    at=mesh['primitives'][0]['attributes'];v=g.accessor(at['POSITION']);js=g.accessor(at['JOINTS_0']).astype(int);ws=g.accessor(at['WEIGHTS_0']);ws/=ws.sum(1)[:,None]
    mix=np.einsum('nk,nkij->nij',ws,palette[js]);pos=np.einsum('nij,nj->ni',mix[:,:3,:3],v)+mix[:,:3,3]
    falloff=np.clip(1-np.linalg.norm(v-center,axis=1)/.055,0,1)
    amount=.00225*falloff**2*(3-2*falloff);shift=np.zeros_like(v);shift[:,1]=amount
    dd=np.linalg.solve(mix[:,:3,:3],shift[:,:,None])[:,:,0];at['POSITION']=g.append_accessor(v+dd,'VEC3');report[mesh['name']]=int((amount>0).sum())
for name in ['Jog','Sprint']:
    a=next(a for a in g.json['animations'] if a['name']==name)
    times=np.array(m.clip_times(name));poses=[m.sample(name,t) for t in times];worlds=np.stack([m.world(v) for v in poses])
    ti=g.append_accessor(times,'SCALAR')
    for s in 'LR':
        i=names['B_'+s+'_Thigh'];target=dict(node=i,path='translation')
        q=np.stack([p.get(i,m.rest[i])[0] for p in poses])
        local=np.linalg.solve(worlds[:,m.parent[i],:3,:3],np.tile([0,.00060,0],(len(times),1))[:,:,None])[:,:,0]
        ch=next((c for c in a['channels'] if c['target']==target),None)
        samp=dict(input=ti,output=g.append_accessor(q+local,'VEC3'),interpolation='LINEAR')
        if ch:a['samplers'][ch['sampler']]=samp
        else:a['channels'].append(dict(target=target,sampler=len(a['samplers'])));a['samplers'].append(samp)
g.json,g.bin=compact(g.json,g.bin);g.write(EXPORT);save(ROOT/'review/floor-fit.json',report)
