from common import *
from hands import components
for file in [OLD,OUT]:
    g=Glb(file);m=Model(g);jn=np.array([g.json['nodes'][i]['name'] for i in m.joints]);print(file)
    for mesh in g.json['meshes'][:4]:
        pr=mesh['primitives'][0];a=pr['attributes'];pos=g.accessor(a['POSITION']);tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        ids=g.accessor(a['JOINTS_0']).astype(int);wt=g.accessor(a['WEIGHTS_0']); nm=jn[ids[np.arange(len(pos)),wt.argmax(1)]]
        for s in 'LR':
            mask=np.array([n.startswith(f'B_{s}_Hand') or n.startswith(f'B_{s}_Finger') for n in nm])
            region=(pos[:,0]*(1 if s=='L' else -1)>.585)&(pos[:,1]>1.07)
            print(mesh['name'],s,'hand faces',mask[tri].all(1).sum(),'outer faces',region[tri].all(1).sum(),'outer bones',dict(zip(*[x.tolist() for x in np.unique(nm[region],return_counts=True)])))
