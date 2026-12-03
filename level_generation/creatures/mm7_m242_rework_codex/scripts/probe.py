from common import *
from hands import components
from scipy.spatial.transform import Rotation as R
a,b=Model(Glb(OLD)),Model(Glb(OUT))
for role in ['Attack','Dead','Death','Hit','Fidget','Walking','Standing']:
 for m in [a,b]:
    clip=m.glb.json['animations'][m.clips[role]]
    n=m.glb.json['nodes']; r=m.world({}); j={x['name']:i for i,x in enumerate(n)}
    ts=np.linspace(0,m.clip_times(role)[-1],max(3,round(m.clip_times(role)[-1]*48)+1))
    w=np.stack([m.world(m.sample(role,t)) for t in ts]);r0=m.primitives[0]
    name=role+(' baseline' if m==a else ' candidate')
    print(name, 'root', w[:,j['B_Pelvis'],:3,3].min(0).round(2),w[:,j['B_Pelvis'],:3,3].max(0).round(2))
    changes={k:round(np.max(np.degrees(R.from_matrix(np.swapaxes(w[:-1,i,:3,:3],1,2)@w[1:,i,:3,:3]).magnitude())),1) for k,i in j.items() if k.endswith(('Head','Hand','Forearm','UpperArm','Spine2'))}
    print('step',changes)
    if m==b and role=='Attack':
        for name2 in changes:
            i=j[name2]; steps=np.degrees(R.from_matrix(np.swapaxes(w[:-1,i,:3,:3],1,2)@w[1:,i,:3,:3]).magnitude())
            print(name2,'jump',ts[np.argmax(steps)])
    if role=='Dead':
        print('TRS translation/scale differences',[(n[i]['name'],np.round(np.max(abs(v[0]-m.rest[i][0])),3),v[2].round(2)) for i,v in m.sample(role,0).items() if max(abs(v[0]-m.rest[i][0]))>.005 or max(abs(v[2]-1))>.005])
        for mesh in m.glb.json['meshes'][:4]:
            p=mesh['primitives'][0];attr=p['attributes']; g=m.glb
            v=g.accessor(attr['POSITION']);tri=g.accessor(p['indices']).astype(int).reshape(-1,3)
            ids=g.accessor(attr['JOINTS_0']).astype(int);wt=g.accessor(attr['WEIGHTS_0'])
            pal=w[0,m.joints]@m.inverse_binds
            xyz=np.einsum('vij,vj->vi',np.einsum('vk,vkij->vij',wt,pal[ids]),np.c_[v,np.ones(len(v))])[:,:3]
            edges=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]);ds=np.linalg.norm(v[edges[:,1]]-v[edges[:,0]],axis=1)
            stretch=np.linalg.norm(xyz[edges[:,1]]-xyz[edges[:,0]],axis=1)/np.maximum(ds,1e-8)
            ix=np.argmax(stretch);print(mesh['name'],'bounds',xyz[:,1].min(),xyz[:,1].max(),'edgeMax',stretch[ix],edges[ix],v[edges[ix]].round(3))
