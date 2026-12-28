"""leadg_loops.py <model.glb>: the four joints that jump most (mm) between last and first key of each gait and of Standing."""
import sys,numpy as np,pygltflib
g=pygltflib.GLTF2().load(sys.argv[1]); b=g.binary_blob()
def acc(i):
    a=g.accessors[i]; v=g.bufferViews[a.bufferView]; n={'SCALAR':1,'VEC3':3,'VEC4':4}[a.type]; s=v.byteStride or 4*n; o=(v.byteOffset or 0)+(a.byteOffset or 0)
    return np.stack([np.frombuffer(b,np.float32,n,o+k*s) for k in range(a.count)])
par={c:i for i,n in enumerate(g.nodes) for c in (n.children or [])}
def R(q):
    x,y,z,w=q/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
J=sorted({j for s in g.skins for j in s.joints})
for an in g.animations:
    if an.name not in ('Walk','Run','Walk2','Walking','Running','Jog','Sprint','Standing'): continue
    ch={(c.target.node,c.target.path):acc(an.samplers[c.sampler].output) for c in an.channels if c.target.path in('rotation','translation','scale')}
    def M(n,t):
        d=g.nodes[n]; f=lambda p,de:(ch[(n,p)][0 if t==0 else -1] if (n,p) in ch else np.array(getattr(d,p) or de,float))
        m=np.eye(4); m[:3,:3]=R(f('rotation',[0,0,0,1]))*f('scale',[1,1,1]); m[:3,3]=f('translation',[0,0,0]); return M(par[n],t)@m if n in par else m
    d=sorted(((np.linalg.norm(M(j,0)[:3,3]-M(j,1)[:3,3])*1000,g.nodes[j].name) for j in J),reverse=True)[:4]
    print(an.name,[(n,round(float(x),1)) for x,n in d])
