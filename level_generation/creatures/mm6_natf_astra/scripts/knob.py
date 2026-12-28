"""Shade the actual split normals, including the pommel which the clay preview flat-shades."""
from stage import *
g=G('',P/'export/mm6_natf_blade_astra.glb')
p=next(p for p in g.j['meshes'][0]['primitives'] if g.j['materials'][p['material']]['name']=='Pommel')
n=g.acc(p['attributes']['NORMAL'])
v=g.acc(p['attributes']['POSITION'])
assert np.abs(np.linalg.norm(n,axis=1)-1).max()<1.e-6
assert np.max(np.ptp(n[np.linalg.norm(v-v[0],axis=1)<.00001],axis=0))<1.e-5
s=Stage().load('Standing')
V,F,c=s.scene(12,keep=['ForearmBlade'])
N=vnorm(V,F)
ok=np.r_[np.zeros(len(s.v),bool),s.props['ForearmBlade'][3]=='Pommel']
N[ok]=n@s.B['ForearmBlade'][12,:3,:3].T@C.T
board([view(V,F,c,n=N,at=V[ok].mean(0),az=a,size=.23,res=384,ss=2) for a in [0,-65,-105,180]],4,A/'25_knob.png')
