#!/usr/bin/env python3
"""stand_height.py <glb> <scale> [<glb> <scale> ...]: posed height of the coarsest and finest skinned mesh in the middle of Standing, times the scale of the actors.yml row (game units)."""
import json,struct,sys
import numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def run(p,scale):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); b=b[28+n:]
    def acc(i):
        a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; t=np.dtype(CT[a['componentType']]); c=N[a['type']]; s=v.get('byteStride',t.itemsize*c); o=v.get('byteOffset',0)+a.get('byteOffset',0)
        r=np.lib.stride_tricks.as_strided(np.frombuffer(b[o:o+s*(a['count']-1)+t.itemsize*c],np.uint8),(a['count'],t.itemsize*c),(s,1)).copy().view(t).astype(float).reshape(a['count'],c)
        return r/np.iinfo(t).max if a.get('normalized') else r
    T=[[np.array(x.get('translation',[0,0,0.])),np.array(x.get('rotation',[0,0,0,1.])),np.array(x.get('scale',[1,1,1.])),x.get('matrix')] for x in g['nodes']]
    A=next(a for a in g['animations'] if a['name']=='Standing')
    end=max(g['accessors'][s['input']]['max'][0] for s in A['samplers']); t=end/2
    for c in A['channels']:
        s=A['samplers'][c['sampler']]; k=acc(s['input'])[:,0]; v=acc(s['output']); i=int(np.clip(np.searchsorted(k,t)-1,0,max(len(k)-2,0))); w=0 if len(k)<2 else np.clip((t-k[i])/(k[i+1]-k[i]),0,1); j=min(i+1,len(k)-1); a,d=v[i],v[j]
        if c['target']['path']=='rotation' and a@d<0: d=-d
        q=a*(1-w)+d*w; T[c['target']['node']][{'translation':0,'rotation':1,'scale':2}[c['target']['path']]]=q/np.linalg.norm(q) if c['target']['path']=='rotation' else q
    def m(x):
        if x[3]: return np.array(x[3]).reshape(4,4).T
        X,Y,Z,W=x[1]; R=np.array([[1-2*(Y*Y+Z*Z),2*(X*Y-Z*W),2*(X*Z+Y*W)],[2*(X*Y+Z*W),1-2*(X*X+Z*Z),2*(Y*Z-X*W)],[2*(X*Z-Y*W),2*(Y*Z+X*W),1-2*(X*X+Y*Y)]]); M=np.eye(4); M[:3,:3]=R*x[2]; M[:3,3]=x[0]; return M
    G={}
    def walk(i,P):
        G[i]=P@m(T[i]); [walk(c,G[i]) for c in g['nodes'][i].get('children',[])]
    kids={c for x in g['nodes'] for c in x.get('children',[])}; [walk(i,np.eye(4)) for i in range(len(T)) if i not in kids]
    s=g['skins'][0]; I=acc(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); S=np.array([G[j]@I[k] for k,j in enumerate(s['joints'])])
    col=[x for x in g['meshes'] if 'Shadow' not in (x.get('name') or '')]; r=[]
    for x in (col[0],col[-1]):
        lo,hi=9e9,-9e9
        for q in x['primitives']:
            a=q['attributes']
            if 'JOINTS_0' not in a: continue
            P=np.c_[acc(a['POSITION']),np.ones(g['accessors'][a['POSITION']]['count'])]; y=0
            for e in range(2):
                if 'JOINTS_%d'%e in a: y=y+(acc(a['WEIGHTS_%d'%e])*np.einsum('nkc,nc->nk',S[acc(a['JOINTS_%d'%e]).astype(int),1],P)).sum(1)
            lo,hi=min(lo,y.min()),max(hi,y.max())
        r.append((hi-lo)*scale)
    print('%-42s %-22s finest %6.1f  %-22s %6.1f units'%('/'.join(p.split('/')[-3:]),col[0]['name'],r[0],col[-1]['name'],r[1]))
for i in range(1,len(sys.argv),2): run(sys.argv[i],float(sys.argv[i+1]))
