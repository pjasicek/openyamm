"""Transfer the original painted eye ID by triangle correspondence and guard its bilinear mip footprint."""
from revision_common import *
from triangle_points import closest
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from PIL import Image
import io
def surface(g,l):
    pr=g.json['meshes'][l]['primitives'][0];a=pr['attributes'];ix=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    return g.accessor(a['POSITION'])[ix],g.accessor(a['TEXCOORD_0'])[ix],g.json['materials'][pr['material']]
def texel(arr,tc):
    h,w=arr.shape[:2];xy=(tc*[w,h]).astype(int).clip(0,[w-1,h-1]);return arr[xy[:,1],xy[:,0]]
def patch(g):
    original=Glb(BODY);tri,uv,_=surface(original,0)
    classes=[np.asarray(Image.open(C/'mm7_m178_claude/textures'/f'm178_{t}material_classes.png')) for t in ('','head_')]
    ids=np.concatenate([classes[0],np.repeat(classes[0][:,-1:],16,1),np.repeat(classes[1][:,:1],16,1),classes[1]],axis=1)
    rng=np.random.default_rng(20261203);points=[];faces=[];bary=[]
    for group in np.array_split(np.flatnonzero(uv[:,:,0].max(1)>.50),18):
        fs=np.repeat(group,576);b=rng.random((len(fs),2));b=np.where(b.sum(1,keepdims=True)>1,1-b,b);b=np.column_stack([1-b.sum(1),b])
        q=np.einsum('nk,nkd->nd',b,uv[fs]);use=texel(ids,q)==6
        points.extend(np.einsum('nk,nkd->nd',b[use],tri[fs[use]]));bary.extend(b[use]);faces.extend(fs[use])
    points=np.array(points);bary=np.array(bary);faces=np.array(faces)
    assert len(points)>400
    normal=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
    stats={}
    for l in range(4):
        t,c,mat=surface(g,l);ot,ou,_=surface(original,l)
        keys=lambda a:[z.tobytes() for z in np.ascontiguousarray(a,dtype='f')]
        lookup={key:i for i,key in enumerate(keys(t))};exact=np.array([lookup.get(k,-1) for k in keys(tri)])
        origmatch=sum(k in lookup for k in keys(ot))
        nn=unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]));tree=cKDTree(t.mean(1))
        projected=[];weights=[];oldtest=[];distance=[];alignment=[]
        for ix in np.array_split(np.arange(len(faces)),max(1,len(faces)//400)):
            pt=points[ix];fi=faces[ix];near=tree.query(pt,k=32)[1]
            cp,b=closest(t[near].reshape(-1,3,3),np.repeat(pt,32,axis=0));vec=cp.reshape(-1,32,3)-pt[:,None]
            dd=np.linalg.norm(vec,axis=2);al=np.einsum('nkd,nd->nk',nn[near],normal[fi])
            # Use outward-facing neighbors, then the actual shortest point on their triangles.
            j=np.argmin(dd+np.maximum(0,.35-al)*.05,axis=1);i=np.arange(len(ix));face=near[i,j];bw=b.reshape(-1,32,3)[i,j].copy()
            keep=exact[fi]>=0;face[keep]=exact[fi[keep]];bw[keep]=bary[ix[keep]]
            projected.extend(face);weights.extend(bw)
            k=dd[:,:8].argmin(1);oldtest.extend(np.einsum('nk,nkd->nd',b.reshape(-1,32,3)[i,k],c[near[i,k]]))
            distance.extend(np.einsum('nd,nd->n',vec[i,j],normal[fi]));alignment.extend(al[i,j])
        face=np.array(projected);bw=np.array(weights);tc=np.einsum('nk,nkd->nd',bw,c[face]);oldtest=np.asarray(oldtest)
        ti=mat['extras']['openyamm_region_mask']['index'];im=g.json['images'][g.json['textures'][ti]['source']];bv=g.json['bufferViews'][im['bufferView']]
        arr=np.array(Image.open(io.BytesIO(g.bin[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])).convert('RGBA'));h,w=arr.shape[:2]
        stamp=np.zeros((h,w),bool)
        # Reserve one third of the original labelled points for an independent read of the BC7 payload.
        for uvset in (tc,):
            xy=(uvset[np.arange(len(face))%3!=0]*[w,h]).astype(int).clip(0,[w-1,h-1]);stamp[xy[:,1],xy[:,0]]=True
        dist=distance_transform_edt(~stamp)
        # A smooth narrow rim keeps neighbouring painted hide in its original native tier.
        radius=[4.2,3.8,2.1,1.25][l];blend=np.clip((dist-.4)/(radius-.4),0,1);blend=blend*blend*(3-2*blend)
        count=((blend<1)&(arr[:,:,:2].max(2)>0)).sum()
        arr[:,:,:2]=np.rint(arr[:,:,:2]*blend[:,:,None]).astype('u1')
        data=io.BytesIO();Image.fromarray(arr).save(data,'PNG');blob=data.getvalue();g.bin+=b'\0'*(-len(g.bin)%4)
        im['bufferView']=len(g.json['bufferViews']);g.json['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(blob)));g.bin+=blob
        test=np.arange(len(face))%3==0
        np.savez_compressed(W/f'eye-{l}.npz',tri=face[test],weights=bw[test],uv=tc[test],source_tri=faces[test],source_bary=bary[test],signed_m=np.array(distance)[test],normal_dot=np.array(alignment)[test])
        stats[l]=dict(labelled_samples=len(face),source_eye_faces=len(set(faces)),target_eye_faces=len(set(face)),matched_original_lod_triangles=origmatch,
                      target_triangles=len(t),eye_samples_exact=int((exact[faces]>=0).sum()),signed_distance_mm=np.percentile(distance,[0,5,50,95,100])*1000,
                      normal_dot=np.percentile(alignment,[0,5,50,95,100]),protected_changed_texels=int(count),mask_area_fraction=count/(w*h))
    save(V/'eye-transfer.json',stats)
if __name__=='__main__':
    g=Glb(Path(sys.argv[1]));patch(g);write_glb(g,Path(sys.argv[2]))
