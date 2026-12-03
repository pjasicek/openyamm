from common import *
from hands import components
g=Glb(OUT);m=Model(g);pr=m.primitives[0];ps=pr['positions'];tri=pr['triangles'];groups=components(ps,tri)
names=[g.json['nodes'][i]['name'] for i in m.joints]
ids=pr['joints'];wt=pr['weights'];domin=ids[np.arange(len(ids)),wt.argmax(1)]
xyz=m.skinned_positions(m.world(m.sample('Dead',0)))[0][0]
for j,n in enumerate(names):
    sel=domin==j
    if sel.any() and (n.startswith('Robe') or 'Finger' not in n):print('dead',n,np.round([xyz[sel,1].min(),xyz[sel,1].max()],2))
for role,tm in [('Dead',0),('Attack',1.164)]:
    w=m.world(m.sample(role,tm));xyz=m.skinned_positions(w)[0][0]
    edge=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]);ds=np.linalg.norm(ps[edge[:,1]]-ps[edge[:,0]],axis=1)
    st=np.linalg.norm(xyz[edge[:,1]]-xyz[edge[:,0]],axis=1)/np.maximum(ds,1e-8)
    for k in sorted(np.unique(groups),key=lambda k:-st[groups[edge[:,0]]==k].max())[:8]:
        e=np.where(groups[edge[:,0]]==k)[0];ix=e[st[e].argmax()];v=np.where(groups==k)[0]
        print(role,k,len(v),st[ix].round(2),ps[v].min(0).round(2),ps[v].max(0).round(2),{names[j]:round(float(wt[v][ids[v]==j].sum()/len(v)),2) for j in np.unique(ids[v]) if wt[v][ids[v]==j].sum()>.01})
