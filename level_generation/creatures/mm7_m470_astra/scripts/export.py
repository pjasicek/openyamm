"""Adapted from the wave's m422 clay writer, with Blender normals and clip seconds."""
from shape import *
import struct,json
from scipy.spatial.transform import Rotation
out=MODEL
blob=bytearray()
doc=dict(asset=dict(version='2.0', generator='OpenYAMM ghoul'),scene=0,scenes=[],nodes=[],meshes=[],
         accessors=[],bufferViews=[],materials=[],skins=[],animations=[])
J=len(names)
par=parent
def acc(a, typ, comp='f4', mm=False):
    a = np.ascontiguousarray(a, comp); assert np.isfinite(a).all(); blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes)); blob.extend(a.tobytes())
    d = dict(bufferView=len(doc['bufferViews']) - 1, componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[comp], count=len(a), type=typ)
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    doc['accessors'].append(d); return len(doc['accessors']) - 1
def quat(M):
    q = Rotation.from_matrix(M).as_quat()
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q

R0=np.tile(np.eye(3),(J,1,1))
p0=rest*.001
def local(R, p):
    lr, lp = R.copy(), p.copy()
    for j in range(J):
        if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
    return lr, lp
lr, lp = local(R0[None], p0[None])
for j in range(J):
    ch = [k for k in range(J) if par[k] == j]; doc['nodes'].append(dict(name=names[j], translation=lp[0, j].tolist(), rotation=quat(lr[:, j])[0].tolist(), **({'children': ch} if ch else {})))
ib = np.zeros((J, 4, 4)); ib[:, 3, 3] = 1; ib[:, :3, :3] = R0.transpose(0, 2, 1); ib[:, :3, 3] = -np.einsum('jba,jb->ja', R0, p0)
doc['skins'].append(dict(name='GhoulRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4')))

if '--final' in sys.argv:
    import pack
    out=W/'uncoloured.glb'
    pack.build(doc,blob,acc)
else:
    n=np.load(W/'normals.npy')
    prims=[]
    for name,color in clay.items():
        sub=tri[A(materials)==name]
        if not len(sub): continue
        idx,inv=np.unique(sub.ravel(),return_inverse=True)
        top=np.argsort(-skin[idx],axis=1)[:,:4]
        w=np.take_along_axis(skin[idx],top,axis=1)
        assert np.allclose(w.sum(1),1)
        mat=dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[*color,1],metallicFactor=0,
                 roughnessFactor=.37 if name in ('Metal','Nail') else .76))
        if name=='Eye': mat['emissiveFactor']=[1,.72,0]
        doc['materials'].append(mat)
        prims.append(dict(attributes=dict(POSITION=acc(verts[idx]*.001,'VEC3',mm=True),
                      NORMAL=acc(n[idx],'VEC3'),JOINTS_0=acc(top,'VEC4','u1'),WEIGHTS_0=acc(w,'VEC4')),
                      indices=acc(inv.reshape(-1),'SCALAR','u2'),material=len(prims)))
    doc['meshes'].append(dict(name='Ghoul',primitives=prims))
doc['nodes'].extend([dict(name='Ghoul',mesh=0,skin=0),dict(name='Rig',children=[0,J])])
doc['scenes'].append(dict(name='Scene',nodes=[J+1]))
c=np.load(W/'clips.npz')
for clip in dict.fromkeys(k.split('|')[0] for k in c.files):
    r,t=local(c[clip+'|R'],c[clip+'|p']*.001)
    T=acc(c[clip+'|s'],'SCALAR',mm=True)
    a=dict(name=clip,channels=[],samplers=[])
    for j in range(J):
        for path,val,typ in (('rotation',quat(r[:,j]),'VEC4'),('translation',t[:,j],'VEC3')):
            if path=='translation' and j and not names[j].startswith('Hair'):
                assert np.max(abs(val-lp[0,j]))<1e-5
                continue
            a['samplers'].append(dict(input=T,output=acc(val,typ),interpolation='LINEAR'))
            a['channels'].append(dict(sampler=len(a['samplers'])-1,target=dict(node=j,path=path)))
    doc['animations'].append(a)
blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, out.stat().st_size, 'triangles', len(tri), 'joints', J)
