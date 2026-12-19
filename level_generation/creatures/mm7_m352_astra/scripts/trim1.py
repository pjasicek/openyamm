"""M352 B, LOD1 only. Use lod_repair_claude/venv for trim1.py build bake,
pack_trim1.py, check_trim1.py and review_trim1.py. Then use rebuild.sh ankle4 trim
and switch_trim1.sh. All intermediate files stay in work/trim.
"""
import hashlib
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import cKDTree

P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'lod_repair_claude/scripts'),str(P.parents[2]/'tools')]
from build_actor_lods import read_glb,write_glb,accessor_bytes
from splice_lods import floats,tuck_shadow
from build_lods import source_faces,subset_primitive,rows,merge_body_shadow
import build_lods as lod
from unwrap_lods import unwrap
from transfer_textures import transfer,material_maps,closest_on_triangles

w=P/'work/trim'
w.mkdir(exist_ok=True)
source=P/'export/mm7_m352_astra.glb'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='1706bb6aa5ecfa18fdcc068ccea3c0006a6eb6dadb282b74dd3cb644abae8896'
doc,raw=read_glb(source)
binary=bytearray(raw)
lod0,near,far=doc['meshes'][:3]
body=lod0['primitives'][0]
m=np.load(P/'work/bound.npz')
v=m['v'][:,[0,2,1]]*[1,1,-1]
tree=cKDTree(v)
tags=m['tag'][~m['head']]
tri=m['tri'][~m['head']]
studs=tri[tags=='Brass'].reshape(44,12,3)
def lookup(p):
    dist,ids=tree.query(floats(doc,binary,p['attributes']['POSITION']))
    assert dist.max()<2e-7
    return ids[source_faces(doc,binary,p)]
old=lookup(near['primitives'][0])
low=lookup(far['primitives'][0])
assert np.array_equal(lookup(body),tri)

def flatten():
    # A dome originally split one quad into a 10-triangle rim and 12 brass faces.
    # Trace the actual four boundary edges after the first reduction.
    flat=[]
    for stud in studs:
        patch=old[np.isin(old,stud).any(axis=1)]
        edges={(a,b) for row in patch for a,b in zip(row,np.roll(row,-1))}
        rim={a:b for a,b in edges if (b,a) not in edges}
        assert len(patch)==22 and len(rim)==4
        a=min(rim)
        b=rim[a]
        c=rim[b]
        d=rim[c]
        def score(t):
            q=v[t]
            n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
            return (n[0]@n[1])/np.sum(n**2)
        flat.extend(max(([[a,b,c],[a,c,d]],[[a,b,d],[b,c,d]]),key=score))
    f=np.vstack([old[~np.isin(old,studs).any(1)],flat])
    assert len(f)==2246
    return f

def trim(target):
    import pymeshlab
    f=flatten()
    h=v[f,1]
    # Keep the protected joins as open boundaries during reduction.
    joint=((h.min(1)<.196)&(h.max(1)>.049))|((h.min(1)<.456)&(h.max(1)>.443))
    joint|=(h.min(1)<.745)&(h.max(1)>.65)&(np.abs(v[f,0]).max(1)<.23)
    joint|=np.isin(f,tri[np.isin(tags,['Cuff','Binding'])]).all(1)&(np.abs(v[f,0]).max(1)>.235)
    joint|=(h.max(1)>1.215)&(np.abs(v[f,0]).max(1)>.136)
    joint|=np.isin(f,tri[np.isin(tags,['Belt','Steel','Strap','Hole'])]).all(1)
    joint|=((h>1.135)&(abs(v[f,0])>.116)&(abs(v[f,0])<.207)).any(1)
    fixed=f[joint]
    ids,a=np.unique(f[~joint],return_inverse=True)
    x,y,z=v[ids].T
    priority=np.select([y<.036,y<.68,(y<.93)&(abs(x)>.23),y>1.3,
                        (abs(x)<.027)&(z>.125)&(abs(y-1.009)<.026)],[.05,.08,44.,8.,20.],1.)
    ms=pymeshlab.MeshSet()
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=v[ids],face_matrix=a.reshape(-1,3).astype('i'),
        v_scalar_array=priority,v_tex_coords_matrix=np.column_stack([ids,np.zeros(len(ids))])))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=target-len(fixed),qualitythr=.3,
        preserveboundary=True,optimalplacement=False,preservenormal=True,planarquadric=True,
        autoclean=False,preservetopology=True,qualityweight=True)
    mesh=ms.current_mesh()
    index=mesh.vertex_tex_coord_matrix()[:,0].astype(int)
    assert np.allclose(v[index],mesh.vertex_matrix(),rtol=0,atol=1e-8)
    result=np.vstack([fixed,index[mesh.face_matrix()]])
    assert len(result)==target
    return result

def regions(faces):
    # Assign the centroid to its closest LOD0 surface. A stud belongs to its mounting band.
    q=v[faces].mean(1)
    ids=cKDTree(v[tri].mean(1)).query(q,k=48)[1]
    dist,_=closest_on_triangles(q,*v[tri[ids]].transpose(2,0,1,3))
    label=tags[ids[np.arange(len(q)),dist.argmin(1)]]
    x,h,z=q.T
    label[(label=='Brass')&(h>1.30)]='Collar'
    label[(label=='Brass')&(abs(x)>.2)]='Sleeve'
    label[label=='Brass']='Belt'
    return label

def counts(f):
    names=('Collar and tunic','Sleeves and cuffs','Arms and hands','Waist and strap','Hem','Legs','Shoes')
    def split(t):
        label=regions(t)
        x,h,z=v[t].mean(1).T
        a=np.select([h<.151,np.isin(label,['Hand','Nail','Arm']),np.isin(label,['Belt','Strap','Hole','Steel']),
            np.isin(label,['Sole','Shoe','Turn']),label=='Trousers',(h<.98)&(abs(x)<.23),
            np.isin(label,['Cuff','Sleeve','Lining'])|((label=='Binding')&(abs(x)>.205))],[6,2,3,6,5,4,1],0)
        return np.bincount(a)
    result=dict(zip(names,np.stack([split(t) for t in (old,f,low)],axis=1).tolist()))
    print(result,flush=True)
    return result

def build(new):
    # Reuse the house builder's chart and normal seam choices on the retained LOD0 points.
    def retained(points,faces,*args):
        err,index=cKDTree(points).query(v[new])
        assert err.max()<2e-7
        return index
    lod.collapse=retained
    corners,added=lod.decimate_primitive(doc,binary,body,len(new)/len(tri))
    p=subset_primitive(doc,binary,body,corners,added)
    assert np.array_equal(lookup(p),new)
    p['material']=near['primitives'][0]['material']
    p['extensions']=near['primitives'][0]['extensions']
    near['primitives'][0]=p
    attrs=p['attributes']
    pos=floats(doc,binary,attrs['POSITION'])
    face=source_faces(doc,binary,p)
    normals=floats(doc,binary,attrs['NORMAL'])
    chest=(pos[:,1]>1.09)&(pos[:,1]<1.395)&(abs(pos[:,0])<.263)
    # Share the source smooth normals across split UV corners at the armpits.
    ids=tree.query(pos)[1]
    avg=np.zeros_like(v)
    np.add.at(avg,ids,normals)
    shared=avg[ids[chest]]
    assert np.linalg.norm(shared,axis=1).min()>.99
    normals[chest]=shared/np.linalg.norm(shared,axis=1,keepdims=True)
    view=doc['bufferViews'][doc['accessors'][attrs['NORMAL']]['bufferView']]
    i=view['byteOffset']
    binary[i:i+view['byteLength']]=normals.astype('<f4').tobytes()
    width=768
    uv=unwrap(pos,face,width)
    np.savez(w/'bake/lod1.npz',p0_uv=uv,p0_size=width)
    write_glb(w/'reduced.glb',doc,bytes(binary))

def bake():
    doc,binary=read_glb(w/'reduced.glb')
    p=doc['meshes'][1]['primitives'][0]
    f=source_faces(doc,binary,p)
    uv=np.load(w/'bake/lod1.npz')
    original=floats(doc,binary,p['attributes']['TEXCOORD_0'])[f]
    images,coverage=transfer(doc,binary,doc['meshes'][0]['primitives'][0],p,f,uv['p0_uv'],
        int(uv['p0_size']),param_uv=original)
    for k,img in images.items():img.save(w/f'bake/lod1_p0_{k}.png')
    print('Coverage',coverage,'parameter matches',transfer.param_share,flush=True)

if __name__=='__main__' and 'build' in sys.argv:
    new=trim(2036)
    counts(new)
    np.save(w/'faces.npy',new)
    (w/'bake').mkdir(exist_ok=True)
    build(new)
if __name__=='__main__' and 'bake' in sys.argv:bake()
