import proto2
from proto2 import *
from scipy.spatial import cKDTree
y=[(0,0),(.3,10),(.62,18),(.76,14),(.87,-26),(.93,-25),(1.1,0),(1.4,0)]
G3=[(.15,(.20,-.16,-.27)),(.28,(.20,-.20,-.05)),(.44,(.21,-.06,.08)),(.64,(.21,.06,.06)),(.76,(.20,.03,.08)),(.86,(.04,-.42,.13)),(.92,(.04,-.42,.11)),(1.04,(.17,-.14,.10)),(1.15,(.20,-.20,-.05)),(1.26,(.20,-.16,-.27))]
D3=[(.15,(.02,.30,-.95)),(.28,(-.02,-.62,-.78)),(.44,(-.05,-.95,-.25)),(.64,(-.12,-.97,-.17)),(.76,(-.14,-.96,-.20)),(.86,(-.17,-.92,-.33)),(.92,(-.17,-.91,-.35)),(1.04,(-.10,-.93,-.33)),(1.15,(-.02,-.62,-.78)),(1.26,(.02,.30,-.95))]
def keys2(t,ks,sig=1.2,_k=solve.keys):return _k(t,ks,.7)
proto.keys=keys2
_f=film.full;store={}
def full(c,k,f):store.update(c);r=_f(c,k,f);return r
film.full=full
build('one3',G3,D3,y,lean=.6)
fr=[7,15,19,22,24,26,30];F=[_f(store,'attack',f) for f in fr];fast.save([[fast.draw(*x,az,5,(0,-.35,.90),2.3,400,2) for x in F] for az in (0,270,320)],O+'one3b.png')
import film as fm
parts=np.array([str(p) for p in r_['parts']])[r_['part']]
print(sorted(set(parts)))
for f in range(0,43):
    v=fm.pose(store['attack|R'][f],store['attack|p'][f]);G,D=store['attack|G'][f],store['attack|D'][f]
    out=[]
    for nm in sorted(set(parts)):
        q=v[parts==nm]
        if nm=='skin':
            W=r_['W'];ok=W[:,[i for i,n in enumerate(N) if any(z in n for z in('L_Hand','L_Finger','L_Forearm'))]].sum(1)<.1;q=v[ok&(parts=='skin')]
        s=np.clip((q-G)@D,-.62,1.0);d=np.linalg.norm(q-G-s[:,None]*D,axis=1);out.append((nm,round(d.min()*1000)))
    m=sorted(out,key=lambda x:x[1])[:3]
    if f%2==0:print(f,m)
