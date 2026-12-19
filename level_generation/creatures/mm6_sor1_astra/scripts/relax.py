"""Local contact projection on skinned sleeve sections, thumb pads and knees."""
from mathutils.bvhtree import BVHTree
import numpy as np,sys,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
W=P/'work/s2'
s=json.loads((P/'work/sections.json').read_text())
d=np.load(W/'rig.npz')
tri=d['tri']
jw=d['weights']
jj=d['joints']
T=np.c_[d['v'],np.ones(len(jj))]
names=d['names'].tolist()
B=d['bind']
def mesh(x,f):return BVHTree.FromPolygons((x*.001).tolist(),f,all_triangles=True)
def patch(ids):
    verts,faces=np.unique(tri[np.isin(tri,ids).all(1)],return_inverse=True)
    faces=faces.reshape(-1,3).tolist()
    t=list(map(set,faces))
    def body(g):
        m=np.einsum('nk,nkij->nij',jw[verts],g[jj[verts],:3])
        return np.einsum('nij,nj->ni',m,T[verts])
    def contact(g,prop=None):
        v=body(g)
        tree=mesh(v,faces)
        return bool((prop and tree.overlap(prop)) or any(i<j and t[i].isdisjoint(t[j]) for i,j in tree.overlap(tree)))
    return contact
off=(s['armEnd']-s['arms'])//2
bags=[]
knees=patch(np.arange(s['legStart'],s['arms'])),[names.index('Bip01 '+x+' XhalfCalf') for x in 'LR']
for i,side in enumerate('LR'):
    rows=np.array(s['sleeve'][:10])+i*off
    bones=jj[rows[:9,0],0]
    ids=np.r_[s['armholes'][i],np.arange(rows[0,0],s['sleeve'][-1][-1]+1+i*off)]
    bags.append((patch(ids),bones,T[rows[:9]].mean(1)))

hand=patch(np.arange(s['sleeve'][-1][0],s['arms']+off))
thumb=[names.index('Bip01 L Thumb'+str(j)) for j in range(1,4)]
def project(g):
    for test,bones,x in bags:
        if not test(g):continue
        orig=g[bones].copy()
        done=False
        for line in [[0,0,.2,.6,.96,1,.95,.8,.42],[.12,.18,.36,.66,1,.92,.72,.44,.25],
                     [0,0,.1,.33,.6,.82,1,1,.45]]:
            for amt in [.05,.11,.17,.23,.29,.35,.41,.47]:
                h=orig.copy()
                h[:,:3,:3]*=1-amt*np.array(line)[:,None,None]
                h[:,:3,3]+=np.einsum('ijk,ik->ij',orig[:,:3,:3]-h[:,:3,:3],x[:,:3])
                g[bones]=h
                if not test(g):
                    done=True
                    break
            if done:break
        if not done:g[bones]=orig
def grip(g):
    i=names.index('B_Staff')
    pole=g[i]@B[i]
    prop=mesh(d['wood']@pole[:3,:3].T+pole[:3,3],d['staff'].tolist())
    if not hand(g,prop):return
    orig=g[thumb].copy()
    f=g[names.index('Bip01 L Hand'),:3,:3]
    pattern=np.array([[a,b,c] for a in range(-4,5) for b in range(-4,5) for c in range(-4,5)])
    pattern=pattern[np.argsort((pattern**2).sum(1))]
    for m in [4,8,12]:
        for delta in pattern:
            g[thumb,:3,3]=orig[:,:3,3]+(f@delta)*m
            if not hand(g,prop):return
    g[thumb]=orig
def knee(g):
    test,b=knees
    if not test(g):return
    m=g[b].copy()
    for r in [.86,.72,.58,.43,1.18,1.33,1.48]:
        g[b,:3,:3]=m[:,:3,:3]*r
        g[b,:3,3]=m[:,:3,3]+np.einsum('ijk,ik->ij',m[:,:3,:3]-g[b,:3,:3],B[b,:3,3])
        if not test(g):return
    g[b]=m
    for amt in [8,16,24,32,42,55,68]:
        for y,z in [(-1,0),(-.8,-.6),(-.8,.6),(0,1),(1,0)]:
            g[b,:3,3]=m[:,:3,3]+amt*np.array([0,y,z])
            if not test(g):return
    g[b]=m
    for amt in [12,22,32,42,52,62,72,82]:
        for ang in np.linspace(0,2*np.pi,18,endpoint=False):
            for r in [.61,.84,1.05,1.40]:
                g[b,:3,:3]=m[:,:3,:3]*r
                g[b,:3,3]=m[:,:3,3]+np.einsum('ijk,ik->ij',m[:,:3,:3]-g[b,:3,:3],B[b,:3,3])
                g[b,:3,3]+=amt*np.array([0,np.cos(ang),np.sin(ang)])
                if not test(g):return
    g[b]=m
for role in sys.argv[sys.argv.index('--')+1:]:
    path=W/(role+'_bake.npy')
    G=np.load(path)
    for k,g in enumerate(G):
        project(g)
        if role=='Strike':grip(g)
        if role=='Death':knee(g)
    np.save(path,G)
