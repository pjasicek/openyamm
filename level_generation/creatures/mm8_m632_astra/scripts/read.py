"""Sample the GLBs including the separate prop and additive look at the two pivots."""
from pathlib import Path
import numpy as np
from fk import G
P=Path(__file__).resolve().parents[1]
g=G('',P/'export/mm8_m632.glb');b=G('',P/'export/mm8_m632_crossbow_astra.glb')
import os
final='M632_FINAL' in os.environ
review=P/('review/b' if final else 'review/a')
names=np.load(P/'work/groups.npz')['names']
def prim(g):return g.j['meshes'][0]['primitives'][0]
def attr(g,k):return g.acc(prim(g)['attributes'][k]).astype(float)
def faces(g):return g.acc(prim(g)['indices']).reshape(-1,3).astype(int)
def hom(v):return np.c_[v,np.ones(len(v))]
V=hom(attr(g,'POSITION'));bow=hom(attr(b,'POSITION'));F=np.vstack((faces(g),faces(b)+len(V)))
color=np.vstack((attr(g,'COLOR_0'),attr(b,'COLOR_0')))**(1/2.2)
J=attr(g,'JOINTS_0').astype(int);W=attr(g,'WEIGHTS_0');sk=g.j['skins'][0]
bones=[g.n[i]['name'] for i in sk['joints']]
ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
if final:
    # Reassemble the checked arrays in original point order, welding UV splits only.
    for prop in (0,1):
        orig=b if prop else g
        cooked=G('',P/'ready'/('mm8_m632_crossbow_astra.glb' if prop else 'mm8_m632.glb'))
        assert orig.n==cooked.n and orig.j.get('animations') and len(cooked.j['animations'])==10 if not prop else orig.n==cooked.n
        if not prop:
            assert np.array_equal(ib,cooked.acc(cooked.j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1))
            for a1,a2 in zip(orig.j['animations'],cooked.j['animations']):
                assert a1['channels']==a2['channels'] and a1['name']==a2['name']
                for s,t in zip(a1['samplers'],a2['samplers']):
                    for key in ('input','output'):assert np.array_equal(orig.acc(s[key]),cooked.acc(t[key]))
        keys=['POSITION','NORMAL']+([] if prop else ['JOINTS_0','WEIGHTS_0'])
        count=len(bow if prop else V)
        reached=np.zeros(count,bool)
        for p,q in zip(cooked.j['meshes'][0]['primitives'],['Bow'] if prop else ['Body','Head']):
            st=np.load(P/'work/uv'/f'{q}.npz')
            ind=cooked.acc(p['indices']).ravel().astype(int)
            old=st['f'].ravel()-(len(V) if prop else 0)
            assert np.array_equal(st['f'],F[st['ix']])
            assert np.array_equal(cooked.acc(p['attributes']['TEXCOORD_0'])[ind],st['uv'].reshape(-1,2))
            reached[old]=True
            for key in keys:
                data=cooked.acc(p['attributes'][key])[ind]
                assert np.array_equal(data,attr(orig,key)[old])
                if key=='POSITION':(bow if prop else V)[old,:3]=data
                if key=='JOINTS_0':J[old]=data
                if key=='WEIGHTS_0':W[old]=data
        assert reached.all()
        if prop:b=cooked
        else:g=cooked
    print('LOD0 attributes, UVs, all triangles, skin and animation keys verified against the frozen cage.')
corners=[(y,p) for y in (-25,25) for p in (-15,15)]
clips=[c['name'] for c in g.j['animations']]
def share(y,p):
    y,p=np.radians([y,p]);s=np.sin;c=np.cos
    r=np.array([[c(y),s(y)*s(p),s(y)*c(p)],[0,c(p),-s(p)],[-s(y),c(y)*s(p),c(y)*c(p)]])
    u,_,v=np.linalg.svd(np.eye(3)+r)
    return u@v
def sample(world,i,turn=(0,0)):
    z=np.stack([world[k][i] for k in bones])
    if turn!=(0,0):
        r=share(*turn)
        for k in ('B_Neck','B_Head'):
            o=z[bones.index(k),:3,3].copy()
            for h in (k,'B_Head') if k=='B_Neck' else (k,):
                m=z[bones.index(h)]
                m[:3,:3]=r@m[:3,:3];m[:3,3]=o+r@(m[:3,3]-o)
    v=np.einsum('vk,vkab,vb->va',W,(z@ib)[J,:3],V)
    return np.vstack([v,bow@world['Crossbow'][i,:3].T])*1000
assert len(names)==len(V)+len(bow)
