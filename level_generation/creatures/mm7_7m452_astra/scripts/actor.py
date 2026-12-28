from pathlib import Path
import numpy as np
from fk import G
from glbfig import GlbFig
import fast
P=Path(__file__).resolve().parents[1]
import os
final=bool(os.getenv('FINAL'))
O=P/('review/stop_b' if final else 'review/stop_a')
G0=P/'export/mm7_7m452.glb'
B0=P/'export/mm7_7m452_billhook_astra.glb'
if final:G0,B0=[P/'ready'/p.name for p in (G0,B0)]
g=G('',G0); bill=G('',B0);body=GlbFig(G0)
C=np.array([[1,0,0],[0,0,-1],[0,1,0]])
names=[g.n[i]['name'] for i in body.sk['joints']]
if final:
    # Rejoin only known chart duplicates after reading the actual GLB. Keep
    # every emitted triangle and verify bind transforms and weights per corner.
    source=np.load(P/'work/rig.npz')
    order=np.concatenate([np.load(P/f'work/{k}_uv.npz')['which'] for k in ('head','body')])
    dst=source['f'][order]
    src=body.F
    first=np.zeros(len(source['v']),int)
    first[dst]=src
    for attr in ('V','J','W'):
        a=getattr(body,attr)
        assert np.array_equal(a[first[dst]],a[src])
        setattr(body,attr,a[first])
    assert np.allclose(body.V@C.T,source['v'],atol=2e-7)
    body.F=dst
    normals=np.vstack([g.acc(m['attributes']['NORMAL']) for m in g.j['meshes'][0]['primitives']])[first]
owner=np.array(names)[body.J[np.arange(len(body.V)),body.W.argmax(1)]]
F=body.F
tags=np.concatenate([np.repeat(g.j['materials'][m['material']]['name'],g.j['accessors'][m['indices']]['count']//3) for m in g.j['meshes'][0]['primitives']])
if final:tags=source['mats'][source['mat'][order]]
tagsV=np.empty(len(body.V),dtype='<U24')
tagsV[F]=tags[:,None]
pv=[];pf=[];pc=[];k=0
for m in bill.j['meshes'][0]['primitives']:
    q=bill.acc(m['attributes']['POSITION'])
    pf.append(bill.acc(m['indices']).astype(int).reshape(-1,3)+k)
    pc.append(np.tile(bill.j['materials'][m['material']]['pbrMetallicRoughness']['baseColorFactor'][:3],(len(pf[-1]),1)))
    pv.append(q);k+=len(q)
pv,pf,pc=map(np.vstack,[pv,pf,pc])
assert np.allclose(body.W.sum(1),1) and len(F)<=12000 and len(names)<=110
faces=np.vstack([F,pf+len(body.V)])
rgb=np.vstack([body.C,pc])
ids=lambda x:np.char.startswith(owner,x)
rest=np.c_[body.V,np.ones(len(body.V))]
def pose(M):
    return np.einsum('vk,vkab,vb->va',body.W,(M@body.ib)[body.J],rest)[:,:3]@C.T
def vertices(W,k):
    M=np.stack([W[n][k] for n in names])
    return pose(M)
def prop(W,k):
    a=W['Sword'][k]
    return (pv@a[:3,:3].T+a[:3,3])@C.T
def scene(W,k):
    return np.vstack([vertices(W,k),prop(W,k)]),faces,rgb
def center(W,k,n):return C@W[n][k,:3,3]
def drawing(W,k,az,el,at,size,res=250,ss=2,**kwargs):return fast.draw(*scene(W,k),az,el,at,size,res,ss,**kwargs)
