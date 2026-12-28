"""proof against the accepted state: clips, skeleton, weights, triangles, UVs, staff; what moved"""
import numpy as np, hashlib
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/'; A=P+'work/accepted_stopB/'
h=lambda f: hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]; print('clips.npz', h(P+'work/clips.npz')==h(A+'clips.npz')); print('geo_Staff', h(P+'work/frozen/geo_Staff.npz')==h(A+'geo_Staff.npz'))
for a,b in (('work/rig.npz','rig.npz'),('work/frozen/geo_Body.npz','geo_Body.npz'),('work/frozen/geo_Head.npz','geo_Head.npz')):
    x,y=np.load(P+a,allow_pickle=True),np.load(A+b,allow_pickle=True); print(b,'differs in',[k for k in y.files if not np.array_equal(x[k],y[k])])
x,y=np.load(P+'work/rig.npz',allow_pickle=True),np.load(A+'rig.npz',allow_pickle=True); g=np.load(A+'frozen_rig.npz'); PN=[str(s) for s in g['parts']]; d=np.linalg.norm(x['v']-y['v'],axis=1)*1000
for i,n in enumerate(PN):
    if d[g['part']==i].max(initial=0)>1e-6: print(' moved',n,'max mm',d[g['part']==i].max().round(1))
import json,struct
def glb(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); return j,b[28+n:]
def acc(j,B,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; s=v.get('byteOffset',0)+a.get('byteOffset',0); k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]*{5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}[a['componentType']]*a['count']; return B[s:s+k]
for m in ('mm7_m270.glb','mm7_m270_staff_opus.glb'):
    a,b=glb(P+'export/'+m),glb(A+m); print(m,'nodes',a[0].get('nodes')==b[0].get('nodes'),'clips',[x['name'] for x in a[0].get('animations',[])])
    for u,w in zip(a[0].get('animations',[]),b[0].get('animations',[])): assert u['channels']==w['channels'] and all(acc(*a,s[k])==acc(*b,t[k]) for s,t in zip(u['samplers'],w['samplers']) for k in ('input','output')), u['name']
    print('  all clip bytes equal; skins', all(acc(*a,s['inverseBindMatrices'])==acc(*b,t['inverseBindMatrices']) and s['joints']==t['joints'] for s,t in zip(a[0].get('skins',[]),b[0].get('skins',[]))))
    for M,N in zip(a[0]['meshes'],b[0]['meshes']):
        for p,q in zip(M['primitives'],N['primitives']): print('  ',M.get('name'),{k:acc(*a,p['attributes'][k])==acc(*b,q['attributes'][k]) for k in p['attributes']},'index',acc(*a,p['indices'])==acc(*b,q['indices']))
