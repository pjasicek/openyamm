"""Only read the candidate. Keep the rest labels for mesh probes."""
from parts import *
from fk import G
import rast

import os
import textured
final=os.environ.get('FINAL')=='1'
root=P/('ready' if final else 'export')
g=G('',root/'mm6_mer1.glb')
stick=G('',root/'mm6_mer1_club_astra.glb')
def geometry(g,i=0):
    if final:
        a,f,_,_=textured.unified(g,i)
        v=a['POSITION']@C.T*1000
        return v,f,np.ones_like(v),a
    p=g.j['meshes'][i]['primitives'][0];a=p['attributes']
    v=g.acc(a['POSITION'])@C.T*1000
    return v,g.acc(p['indices']).reshape(-1,3).astype(int),g.acc(a['COLOR_0'])**(1/2.2),{k:g.acc(i) for k,i in a.items()}
v,F,col,a=geometry(g)
B,D,wood,_=geometry(stick)
bind=V.copy()
if final:
    from touchup import adjusted
    bind=adjusted()
    bind[168:192,2]+=24  # inner edge of the collar, see package.py
assert np.allclose(v,bind,atol=.001)
weights,joints=a['WEIGHTS_0'],a['JOINTS_0']
ib=g.acc(g.j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
ids=[g.n[i]['name'] for i in g.j['skins'][0]['joints']]
allfaces=np.r_[F,D+len(v)]
colors=np.r_[col,wood]
roles=[a['name'] for a in g.j['animations']]
def matrices(role):
    t,h=g.world(role)
    m=np.stack([h[n] for n in ids],1)
    m[:,:,:3,:3]=C@m[:,:,:3,:3]@C.T
    m[:,:,:3,3]=m[:,:,:3,3]@C.T*1000
    return m
def joint(M,k):return M[...,ids.index(name(k)),:3,3]
def posemat(M):
    T=M.copy()
    T[:,:3,3]+=np.einsum('iab,ib->ia',T[:,:3,:3],ib[:,:3,3]@C.T*1000)
    return T
def scene(M):
    T=posemat(M)
    body=np.einsum('vk,vkab,vb->va',weights,T[joints,:3],np.c_[v,np.ones(len(v))])
    return np.r_[body,B@M[ids.index('Club'),:3,:3].T+joint(M,'Club')]
def draw(w,az=0,res=250,ss=1,**kw):
    if final:return textured.render(w,allfaces,g,stick,az,res,ss,**kw)
    return rast.view(w*.001,allfaces,colors,az=az,res=res,ss=ss,**kw)
if __name__=='__main__':
    for role in roles:
        if role in ('Walking','Running','Dead'):continue
        M=matrices(role)
        idx=[2,5,8,12,16,19,21,23,26,30,39,49,54] if role=='Attack' else np.round(np.linspace(0,len(M)-1,10)).astype(int)
        cells=[scene(M[i]) for i in idx]
        rast.sheet([draw(w,az,res=184,at=(0,-.17,.87),size=2.06) for az in (0,-90) for w in cells],len(idx),P/f'work/tmp/{role}.jpg')
