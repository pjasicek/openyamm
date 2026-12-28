"""Compares two GLBs block by block: leadg_same.py <old.glb> <new.glb>. Prints whether clips, skeleton and every mesh are byte-identical and which images changed."""
import sys,hashlib
from pygltflib import GLTF2
N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}; S={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}
def load(f):
    g=GLTF2().load(f); b=g.binary_blob()
    def acc(i):
        a=g.accessors[i]; v=g.bufferViews[a.bufferView]; n=N[a.type]*S[a.componentType]; o=(v.byteOffset or 0)+(a.byteOffset or 0); s=v.byteStride or n
        return hashlib.md5(b''.join(b[o+k*s:o+k*s+n] for k in range(a.count))).hexdigest()
    an={(x.name,g.nodes[c.target.node].name,c.target.path):(acc(x.samplers[c.sampler].input),acc(x.samplers[c.sampler].output)) for x in g.animations for c in x.channels}
    sk=[([g.nodes[j].name for j in s.joints],acc(s.inverseBindMatrices)) for s in g.skins]
    im={i.name or k:hashlib.md5(b[(g.bufferViews[i.bufferView].byteOffset or 0):(g.bufferViews[i.bufferView].byteOffset or 0)+g.bufferViews[i.bufferView].byteLength]).hexdigest() for k,i in enumerate(g.images)}
    me={(m.name,k):[g.accessors[p.indices].count//3,acc(p.indices)]+[(n,acc(x)) for n,x in vars(p.attributes).items() if isinstance(x,int)] for m in g.meshes for k,p in enumerate(m.primitives)}
    return an,sk,im,me
a,b=load(sys.argv[1]),load(sys.argv[2])
print('clips same',a[0]==b[0],[k[:2] for k in b[0] if a[0].get(k)!=b[0][k]][:8],'| skeleton same',a[1]==b[1])
print('images changed',[n for n in b[2] if a[2].get(n)!=b[2][n]])
print('meshes changed',[(k,a[3].get(k,[0])[0],b[3][k][0]) for k in b[3] if a[3].get(k)!=b[3][k]],'| triangles',{k[0]+str(k[1]):v[0] for k,v in b[3].items()})
