"""Seat each wing on the same frame's shoulder. Use the adjacent triangles, including the lining."""
import sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
W=P/'work/s2'
s=json.loads((P/'work/sections.json').read_text())
d=np.load(W/'rig.npz')
tri=d['tri']
jw=d['weights']
jj=d['joints']
T=np.c_[d['v'],np.ones(len(jj))]
names=d['names'].tolist()
def mesh(x,f):return BVHTree.FromPolygons(x.tolist(),f,all_triangles=True)
groups=[]
for i,side in enumerate('LR'):
    row=s['wings'][1-i]
    ids=np.arange(len(T))
    off=(s['armEnd']-s['arms'])//2
    sel=(ids<s['legStart'])|((ids>=s['arms']+i*off)&(ids<s['arms']+(i+1)*off))|np.isin(ids,s['collar'])
    sel[:s['head']]=False
    sub,faces=np.unique(tri[sel[tri].all(1)],return_inverse=True)
    wt=tri[np.isin(tri[:,0],row)]-row[0]
    groups.append((side,names.index(side+' Wing'),row,wt.tolist(),sub,faces.reshape(-1,3).tolist()))
for name in sys.argv[sys.argv.index('--')+1:]:
    G=np.load(W/(name+'_bake.npy'))
    gaps=[]
    for g in G:
        for side,b,row,wt,sub,f in groups:
            m=np.einsum('nk,nkij->nij',jw[sub],g[jj[sub],:3])
            x=np.einsum('nij,nj->ni',m,T[sub])
            shape=T[row]@g[b,:3].T
            tree=mesh(x,f)
            up=g[names.index('Bip01 Spine3'),:3,:3]
            sign=1 if side=='L' else -1
            near=lambda p:min(tree.find_nearest(y)[3] for y in p.tolist())
            best=None
            for vec in [[.26*sign,0,1],[.08*sign,.92,.6],[.04*sign,.56,1],[.61*sign,-.3,1],[sign,.0,.3],[.08*sign,-.85,.54]]:
                axis=up@vec
                axis/=np.linalg.norm(axis)
                delta=0.
                if tree.overlap(mesh(shape,wt)):
                    for j in range(1,36 if name=='Strike' else 28):
                        delta+=5
                        if not tree.overlap(mesh(shape+delta*axis,wt)):break
                    else:continue
                    high,low=delta,delta-5
                else:
                    if near(shape)<2.7:
                        best=(0.,shape,0*axis)
                        break
                    for j in range(18):
                        delta-=4
                        if tree.overlap(mesh(shape+delta*axis,wt)):break
                    else:continue
                    high,low=delta+4,delta
                for _ in range(4):
                    test=(low+high)*.5
                    if tree.overlap(mesh(shape+test*axis,wt)):low=test
                    else:high=test
                new=shape+(high+1.02)*axis
                if tree.overlap(mesh(new,wt)):continue
                key=abs(high)+max(0,near(new)-3.4)*20
                if best is None or key<best[0]:best=(key,new,(high+1.35)*axis)
                if key<9:break
            if best is not None:g[b,:3,3]+=best[-1]
            g[b,2,3]+=max(0.,.9-(T[row]@g[b,2]).min())
            placed=T[row]@g[b,:3].T
            if near(placed)>3.8:
                # A rim edge can touch before any of its vertices. Slide along that edge.
                q=sorted(((tree.find_nearest(y),y) for y in placed),key=lambda p:p[0][3])
                for hit,y in q[:20]:
                    shift=(np.array(hit[0])-y)*(1-2.65/hit[3])
                    if not tree.overlap(mesh(placed+shift,wt)) and min((placed+shift)[:,2])>0:
                        g[b,:3,3]+=shift
                        break
            gaps.append(near(T[row]@g[b,:3].T))
    np.save(W/(name+'_bake.npy'),G)
    print(name,'wing min/max mm',min(gaps),max(gaps),flush=True)
    (W/(name+'.seats.json')).write_text(json.dumps(gaps))
