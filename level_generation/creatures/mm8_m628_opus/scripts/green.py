"""Sign of the green channel: world normals rebuilt from the exported GLB (glTF rule: bitangent against image v) with green as it is and turned over, against the normals of the detailed parts at the same place"""
import json, struct, io, sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]; b=(P/'export/mm8_m628.glb').read_bytes(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
Q=[];M=[]
for f in ('skull','coif','coat','glove','legs'):
    z=np.load(P/f'work/frozen/s_{f}.npz',allow_pickle=True)
    for k in map(str,z['names']):
        if k.startswith(('Lining','Dark')): continue
        v=np.asarray(z[k+'|hv'],float); t=z[k+'|hf']; c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); Q.append(v[t].mean(1)); M.append(c/(np.linalg.norm(c,axis=1,keepdims=True)+1e-12))
Q=np.concatenate(Q);M=np.concatenate(M);T=cKDTree(Q)
for p in j['meshes'][0]['primitives'][:2]:
    a=p['attributes']; X=acc(a['POSITION']);N=acc(a['NORMAL']);U=acc(a['TEXCOORD_0']);I=acc(p['indices']).reshape(-1,3).astype(int); m=j['materials'][p['material']]; im=j['images'][j['textures'][m['normalTexture']['index']]['source']]; v=j['bufferViews'][im['bufferView']]; I_=np.asarray(Image.open(io.BytesIO(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGB'),float)/127.5-1
    e1,e2=X[I[:,1]]-X[I[:,0]],X[I[:,2]]-X[I[:,0]]; d1,d2=U[I[:,1]]-U[I[:,0]],U[I[:,2]]-U[I[:,0]]; D=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; ok=np.abs(D)>1e-9; D=np.where(ok,D,1); tg=(e1*d2[:,1:]-e2*d1[:,1:])/D[:,None]; bt=(e2*d1[:,:1]-e1*d2[:,:1])/D[:,None]
    r=np.random.default_rng(1); S=[[],[]]; w=r.dirichlet((1,1,1),len(I)*6).reshape(-1,6,3)
    for k in range(6):
        W=w[:,k,:,None]; x=(X[I]*W).sum(1); nn=(N[I]*W).sum(1); nn/=np.linalg.norm(nn,axis=1,keepdims=True); u=(U[I]*W).sum(1); h=I_.shape[0]; c=I_[np.clip((u[:,1]*h).astype(int),0,h-1),np.clip((u[:,0]*h).astype(int),0,h-1)]
        t=tg-nn*(tg*nn).sum(1,keepdims=True); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-12; bb=np.cross(nn,t); bb*=np.sign((bb*-bt).sum(1,keepdims=True))       # up in the image
        q=np.stack([x[:,0],-x[:,2],x[:,1]],1); dist,i=T.query(q); hn=np.stack([M[i][:,0],M[i][:,2],-M[i][:,1]],1); s=ok&(np.abs(c[:,1])>.25)&(dist<.008)&((hn*nn).sum(1)>.3)
        for g,o in ((1,0),(-1,1)): y=t*c[:,:1]+bb*c[:,1:2]*g+nn*c[:,2:]; S[o]+=((y*hn).sum(1)[s]).tolist()
    print(m['name'],len(S[0]),'places; agreement with the detailed parts: as it is',round(np.mean(S[0]),3),' green turned over',round(np.mean(S[1]),3))
