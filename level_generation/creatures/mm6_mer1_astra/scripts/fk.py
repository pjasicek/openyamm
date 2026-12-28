import json, numpy as np
C='/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
T={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def qm(q):
    x,y,z,w=np.moveaxis(q,-1,0); n_=np.sqrt(x*x+y*y+z*z+w*w); x,y,z,w=x/n_,y/n_,z/n_,w/n_; return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(*q.shape[:-1],3,3)
class G:
    def __init__(s,m,path=None):
        d=open(path or f'{C}{m}_opus/ready/{m}.glb','rb').read(); n=int.from_bytes(d[12:16],'little'); s.j=json.loads(d[20:20+n]); s.b=d[20+n+8:]
        s.n=s.j['nodes']; s.name={x.get('name'):i for i,x in enumerate(s.n)}; s.par={c:i for i,x in enumerate(s.n) for c in x.get('children',[])}
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; t=T[a['componentType']]; k=N[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); sz=np.dtype(t).itemsize*k
        if st and st!=sz: r=np.stack([np.frombuffer(s.b,t,k,o+st*q) for q in range(a['count'])])
        else: r=np.frombuffer(s.b,t,k*a['count'],o).reshape(-1,k)
        return r/float(np.iinfo(t).max) if a.get('normalized') else r
    def world(s,clip,at=None):
        a=next(x for x in s.j['animations'] if x['name']==clip); times=s.acc(a['samplers'][0]['input'])[:,0]
        c30=[t for t in (s.acc(q['input'])[:,0] for q in a['samplers']) if len(t)==len(times)] or [times]      # the keys of the body; the held club has denser ones of its own (final review 2)
        times=c30[0] if at is None else np.asarray(at,float)
        F=len(times); tr={}
        for c in a['channels']:
            q=a['samplers'][c['sampler']]; t=s.acc(q['input'])[:,0]; v=s.acc(q['output']).astype(float)
            if len(t)!=F or np.abs(t-times).max()>1e-6: v=np.stack([np.interp(times,t,v[:,k]) for k in range(v.shape[1])],1)
            tr[c['target']['node'],c['target']['path']]=v
        W={}
        def go(i):
            if i in W: return W[i]
            x=s.n[i]; M=np.tile(np.eye(4),(F,1,1))
            if 'matrix' in x: M[:]=np.array(x['matrix']).reshape(4,4).T
            else:
                sc=tr.get((i,'scale'),np.tile(np.array(x.get('scale',[1,1,1.])),(F,1)))
                M[:,:3,:3]=qm(tr.get((i,'rotation'),np.tile(np.array(x.get('rotation',[0,0,0,1.])),(F,1))))*sc[:,None,:]
                M[:,:3,3]=tr.get((i,'translation'),np.tile(np.array(x.get('translation',[0,0,0.])),(F,1)))
            W[i]=go(s.par[i])@M if i in s.par else M; return W[i]
        return times,{x.get('name'):go(i) for i,x in enumerate(s.n)}
