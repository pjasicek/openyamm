"""graft.py <accepted glb> <glb with the new clips> <out> <clip> ...: writes only the named clips' keys into the accepted model; meshes, LODs, textures and all other clips stay byte for byte."""
import json, struct, sys, hashlib
a,b,o,*names=sys.argv[1:]
def load(p):
    r=bytearray(open(p,'rb').read()); n=struct.unpack_from('<I',r,12)[0]; return r,json.loads(r[20:20+n]),28+n
A,d,ba=load(a); B,e,bb=load(b); W={5126:4,5123:2,5120:1,5121:1,5122:2}; K={'SCALAR':1,'VEC3':3,'VEC4':4}
def span(x,base,i): c=x['accessors'][i]; v=x['bufferViews'][c['bufferView']]; assert 'byteStride' not in v; return base+v.get('byteOffset',0)+c.get('byteOffset',0),c['count']*W[c['componentType']]*K[c['type']],(c['componentType'],c['type'],c['count'],c.get('normalized'))
touched=0
for nm in names:
    x,y=(next(q for q in z['animations'] if q['name']==nm) for z in (d,e)); ch=lambda z,q:{(z['nodes'][c['target']['node']]['name'],c['target']['path']):q['samplers'][c['sampler']] for c in q['channels']}
    X,Y=ch(d,x),ch(e,y); assert X.keys()==Y.keys(),(nm,X.keys()^Y.keys())
    for k in X:
        assert X[k].get('interpolation')==Y[k].get('interpolation')
        for io in ('input','output'):
            p,l,t=span(d,ba,X[k][io]); q,m,u=span(e,bb,Y[k][io]); assert t==u,(nm,k,io,t,u); users=sum(s[z]==X[k][io] for w in d['animations'] for s in w['samplers'] for z in('input','output')); same=A[p:p+l]==B[q:q+l]
            if io=='input' or same: assert same,(nm,k,'times differ'); continue
            assert users==1; A[p:p+l]=B[q:q+l]; touched+=1; c,cn=d['accessors'][X[k][io]],e['accessors'][Y[k][io]]
            for f in('min','max'): assert (f in c)==(f in cn) and c.get(f)==cn.get(f)
open(o,'wb').write(A); print('tracks written',touched,'sha',hashlib.sha256(A).hexdigest()[:12],len(A),'bytes')
