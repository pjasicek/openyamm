"""same_shape.py: the painted file in ready/ against the frozen grey (triangles, weights, normals aside) and frozen clips, bytes of the dagger, hashes of the frozen files"""
import json,struct,hashlib,subprocess
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1];F=P/'work/claude/frozen'
T={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'};N=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
class Glb:
    def __init__(s,p):b=Path(p).read_bytes();n=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+n]);s.b=b[28+n:]
    def acc(s,i):a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];n=N[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);d=np.dtype(T[a['componentType']]);st=v.get('byteStride',0) or d.itemsize*n;r=np.lib.stride_tricks.as_strided(np.frombuffer(s.b,'u1')[o:],(a['count'],st)) if a['count']*st+o<=len(s.b) else None;return np.frombuffer((r[:,:d.itemsize*n] if r is not None else np.stack([np.frombuffer(s.b,'u1',d.itemsize*n,o+k*st) for k in range(a['count'])])).tobytes(),d).reshape(-1,n)
def tri(v,j,w,f):
    w=np.round(w.astype(float)/np.maximum(w.sum(1,keepdims=True),1e-9),3);o=np.argsort(-w,1,kind='stable');w=np.take_along_axis(w,o,1);j=np.where(w>0,np.take_along_axis(j.astype(int),o,1),0);x=np.c_[np.round(v*1e5),w*1000,j].astype(int);return x
q=np.load(F/'mesh0.npz');g=Glb(P/'ready/mm7_m430.glb');ps=g.j['meshes'][0]['primitives'];A=[]
def soup(v,j,w,f):
    W=np.zeros((len(v),len(g.j['skins'][0]['joints'])));np.add.at(W,(np.arange(len(v))[:,None],j.astype(int)),w/np.maximum(w.sum(1,keepdims=True),1e-9));return np.round(v[f],5),W,f
key=lambda c:np.lexsort(np.round(c.reshape(len(c),-1),4).T)
S=[];Wt=[]
for p in ps:a=p['attributes'];f=g.acc(p['indices']).reshape(-1,3).astype(int);s,W,f=soup(g.acc(a['POSITION']),g.acc(a['JOINTS_0']),g.acc(a['WEIGHTS_0']).astype(float),f);S.append(s);Wt.append(W[f])
S=np.concatenate(S);Wt=np.concatenate(Wt);s0,W0,f0=soup((q['v'][:,[0,2,1]]*[1,1,-1]).astype('f4'),q['j'],q['w'].astype(float),q['f']);W0=W0[f0]
from scipy.spatial import cKDTree
canon=lambda s,w:(lambda k:(np.take_along_axis(s,k[...,None],1),np.take_along_axis(w,k[...,None],1)))((np.arange(3)[None]+np.lexsort(np.round(s,5).transpose(2,0,1),axis=1)[:,:1])%3)
a,wa=canon(S,Wt);b,wb=canon(s0,W0);d,i=cKDTree(b.reshape(len(b),9)).query(a.reshape(len(a),9));print('triangles',len(a),'frozen',len(b),'largest corner distance mm',round(float(d.max()*1000),4),'frozen triangles used',len(np.unique(i)),'largest weight difference',round(float(abs(wa-wb[i]).max()),4))
h=Glb(F/'anim.glb');n=0;m=0.;ok=[x['name'] for x in g.j['animations']]==[x['name'] for x in h.j['animations']]
for x,y in zip(g.j['animations'],h.j['animations']):
    for c,e in zip(x['channels'],y['channels']):
        ok&=c['target']['path']==e['target']['path'] and g.j['nodes'][c['target']['node']]['name']==h.j['nodes'][e['target']['node']]['name'];sa,sb=x['samplers'][c['sampler']],y['samplers'][e['sampler']]
        for k in('input','output'):u,v=g.acc(sa[k]),h.acc(sb[k]);ok&=u.shape==v.shape;m=max(m,float(abs(u.astype(float)-v).max()));n+=1
print('clips the same',bool(ok),n,'tracks, largest difference',m);H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();print('dagger the same',H(P/'ready/mm7_m430_dagger_astra.glb')==H(F/'mm7_m430_dagger_astra.glb'));print('RESULT','PASS' if len(a)==len(b)==len(np.unique(i)) and d.max()<2e-5 and abs(wa-wb[i]).max()<.01 and ok and m==0 else 'FAIL')
