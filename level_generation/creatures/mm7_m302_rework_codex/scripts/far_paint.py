"""Bake the reviewed high paint onto welded coarse charts, projecting only to the same anatomical shell."""
from pathlib import Path
import sys,subprocess
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from PIL import Image
P=Path(__file__).resolve().parents[1];C=P.parent
sys.path[:0]=[str(C/'mm7_m398_rework_codex/scripts'),str(C/'mm7_m302_texpass_claude/scripts')]
import review_mesh as mesh
from glb import Glb as Paint, png
from detached_parts_audit import closest_on_triangles
file=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else P/'export/mm7_m302.glb'
assert file.is_relative_to(P)
g=mesh.Glb(file);paint=Paint(file);src,srcf=mesh.geom(g,g.json['meshes'][0])
srcpos=src['POSITION'][srcf];srcuv=src['TEXCOORD_0'][srcf]
shell=mesh.components(src['POSITION'],srcf)
centres=srcpos.mean(1);tree=cKDTree(centres)
def unit(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
def frames(pos,uv,norm):
    e=pos[:,1:]-pos[:,:1];d=uv[:,1:]-uv[:,:1]
    det=d[:,0,0]*d[:,1,1]-d[:,0,1]*d[:,1,0];sign=np.where(det<0,-1.,1.)
    t=(e[:,0]*d[:,1,1,None]-e[:,1]*d[:,0,1,None])*sign[:,None]
    t=unit(t-norm*np.sum(norm*t,axis=1)[:,None])
    return np.stack((t,np.cross(norm,t)*sign[:,None],norm),axis=2)
maps=[np.array(paint.image(i)) for i in range(4)]
outs={}
for level,size in [(2,512),(3,256)]:
    me=g.json['meshes'][level];a,f=mesh.geom(g,me)
    inp=P/f'work/far{level}.npz';out=P/f'work/far{level}_uv.npy'
    np.savez(inp,pos=a['POSITION'],faces=f)
    subprocess.run([C/'claude_shared/xatlas_venv/bin/python',P/'scripts/far_charts.py',inp,out,str(size)],check=True)
    from merge_charts import merged_uv
    uv=merged_uv(a['POSITION'],f,np.load(out).astype(float),size,level);tri=a['POSITION'][f]
    # Source and reduced vertices retain exact bind positions. Use them to identify shells, including the eyes.
    _,near=cKDTree(src['POSITION']).query(a['POSITION']);labels=np.zeros(len(src['POSITION']),int);labels[srcf.ravel()]=np.repeat(shell,3)
    groups=labels[near[f[:,0]]];n=2*size
    shading=a['NORMAL'][f]
    if level==3:
        from far_normals import fit
        shading=fit(tri,groups,src,srcf,shell)
    face=np.full((n,n),-1,int);barys=np.zeros((n,n,3),'f')
    for i,coords in enumerate(uv*n-.5):
        lo=np.maximum(0,np.ceil(coords.min(0)).astype(int));hi=np.minimum(n-1,np.floor(coords.max(0)).astype(int))
        if (hi<lo).any():continue
        y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1];mat=(coords[1:]-coords[0]).T
        if abs(np.linalg.det(mat))<1e-8:continue
        bc=(np.stack([x,y],-1)-coords[0])@np.linalg.inv(mat).T
        b=np.concatenate((1-bc.sum(-1,keepdims=True),bc),axis=-1);ok=b.min(-1)>=-1e-5
        face[y[ok],x[ok]]=i;barys[y[ok],x[ok]]=b[ok]
    ys,xs=np.where(face>=0);ids=face[ys,xs];b=barys[ys,xs]
    positions=np.einsum('nk,nkj->nj',b,tri[ids]);ns=unit(np.einsum('nk,nkj->nj',b,shading[ids]))
    source_face=np.zeros(len(ids),int);source_b=np.zeros_like(b)
    for k in np.unique(groups):
        sf=np.flatnonzero(shell==k);lookup=cKDTree(centres[sf]);take=np.flatnonzero(groups[ids]==k)
        for start in range(0,len(take),4096):
            ix=take[start:start+4096];nn=min(40 if level==3 else 12,len(sf));dist,found=lookup.query(positions[ix],k=nn)
            hits=sf[found.reshape(len(ix),nn)];t=srcpos[hits].reshape(-1,3,3)
            q,bb=closest_on_triangles(np.repeat(positions[ix],nn,axis=0),*t.transpose(1,0,2))
            cost=np.linalg.norm(q.reshape(-1,nn,3)-positions[ix,None],axis=-1)
            normals=unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])).reshape(-1,nn,3)
            cost+=(.042 if level==3 else .009)*np.maximum(0,1-(normals*ns[ix,None]).sum(-1))
            j=cost.argmin(1);source_face[ix]=hits[np.arange(len(ix)),j];source_b[ix]=bb.reshape(-1,nn,3)[np.arange(len(ix)),j]
    sample_uv=np.einsum('nk,nkj->nj',source_b,srcuv[source_face])
    coords=(sample_uv[:,::-1]*2048-.5).T
    nearest=ndimage.distance_transform_edt(face<0,return_distances=False,return_indices=True)
    for i,new_idx in enumerate(([4,5,7,6] if level==2 else [8,9,11,10])):
        colours=np.stack([ndimage.map_coordinates(chan.astype('f'),coords,order=1,mode='nearest') for chan in maps[i].transpose(2,0,1)],-1)
        if i==2:
            for start in range(0,len(ids),16384):
                sl=slice(start,start+16384);si=source_face[sl];di=ids[sl]
                sn=unit(np.einsum('nk,nkj->nj',source_b[sl],src['NORMAL'][srcf[si]]))
                transform=frames(tri[di],uv[di],ns[sl]).transpose(0,2,1)@frames(srcpos[si],srcuv[si],sn)
                colours[sl,:3]=(unit(np.einsum('nij,nj->ni',transform,colours[sl,:3]/127.5-1))+1)*127.5
        tex=np.zeros((n,n,colours.shape[1]),np.uint8);tex[ys,xs]=np.uint8(np.clip(colours+.5,0,255))
        # Packed RGBA mask channels are independent scalar fields, including when alpha is zero.
        padded=tex[tuple(nearest)].reshape(size,2,size,2,-1)
        down=((padded.sum(axis=(1,3),dtype=np.uint16)+2)//4).astype(np.uint8)
        if i==3:
            assert np.array_equal(down.max(axis=(0,1))>128,maps[i].max(axis=(0,1))>128)
        outs[new_idx]=png(Image.fromarray(down))
    keys,inv=np.unique(np.c_[f.ravel(),uv.reshape(-1,2),shading.reshape(-1,3)],axis=0,return_inverse=True)
    attrs={k:v[keys[:,0].astype(int)] for k,v in a.items()};attrs['TEXCOORD_0']=keys[:,1:3];attrs['NORMAL']=keys[:,3:6]
    mesh.put(g,me,attrs,inv.reshape(-1,3))
    print('baked',level,size,len(ys),flush=True)
mesh.pack(g,file);g=Paint(file)
for i,payload in outs.items():g.set_image(i,payload)
g.save(file)
