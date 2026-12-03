"""Conservatively project painted eye, tooth and ivory classes to actual reduced geometry and protect their footprints."""
from common import *
from triangle_points import closest
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter
from merge_head_material import compact
from PIL import Image
import io
g=Glb(Path(sys.argv[1]));src=Glb(BODY)
def surface(g,l):
    pr=g.json['meshes'][l]['primitives'][0];a=pr['attributes'];ix=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    return g.accessor(a['POSITION'])[ix],g.accessor(a['TEXCOORD_0'])[ix],g.json['materials'][pr['material']]
def tex(g,ti):
    idx=g.json['textures'][ti]['source'];bv=g.json['bufferViews'][g.json['images'][idx]['bufferView']]
    return np.asarray(Image.open(io.BytesIO(g.bin[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])).convert('RGBA')).copy()
def replace(ti,arr):
    b=io.BytesIO();Image.fromarray(arr).save(b,format='PNG');data=b.getvalue()
    g.bin+=b'\0'*(-len(g.bin)%4);i=g.json['textures'][ti]['source']
    g.json['images'][i]['bufferView']=len(g.json['bufferViews']);g.json['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(data)));g.bin+=data
def pixels(uv,im):
    h,w=im.shape[:2];xy=(uv*[w,h]).astype(int).clip(0,[w-1,h-1]);return xy[:,1],xy[:,0]
classes=[np.asarray(Image.open(C/'mm7_m178_claude/textures'/f'm178_{t}material_classes.png')) for t in ('','head_')]
cl=np.concatenate([classes[0],np.repeat(classes[0][:,-1:],16,1),np.repeat(classes[1][:,:1],16,1),classes[1]],axis=1)
tri,uv,srcmat=surface(src,0);base=tex(src,srcmat['pbrMetallicRoughness']['baseColorTexture']['index'])
rng=np.random.default_rng(17846);sp=[];colors=[];labels=[]
# All original triangles, including small teeth and eye islands, receive an equal stratified sample count.
for split in np.array_split(np.arange(len(tri)),14):
    ids=np.repeat(split,175);b=rng.random((len(ids),2));b=np.where(b.sum(1,keepdims=True)>1,1-b,b);b=np.column_stack([1-b.sum(1),b])
    tc=np.einsum('nk,nkd->nd',b,uv[ids]);ss=cl[pixels(tc,cl)];keep=np.isin(ss,[4,5,6]);sp.extend(np.einsum('nk,nkd->nd',b[keep],tri[ids[keep]]))
    colors.extend(base[pixels(tc[keep],base)][:,:3]);labels.extend(ss[keep])
sp=np.array(sp);colors=np.array(colors);labels=np.array(labels);stats={}
for l in (0,2,3):
    t,c,m=surface(g,l);tree=cKDTree(t.mean(1));ti=m['extras']['openyamm_region_mask']['index'];bi=m['pbrMetallicRoughness']['baseColorTexture']['index']
    mask=tex(g,ti);color=tex(g,bi);h,w=mask.shape[:2];hits=np.zeros((h,w),np.uint32);acc=np.zeros((h,w,3));ids=np.zeros((h,w),np.uint8)
    for indices in np.array_split(np.arange(len(sp)),max(1,len(sp)//3500)):
        pts=sp[indices];nearest=tree.query(pts,k=8)[1];face=t[nearest].reshape(-1,3,3)
        cp,bary=closest(face,np.repeat(pts,8,axis=0));dist=np.linalg.norm(cp.reshape(-1,8,3)-pts[:,None],axis=2);k=dist.argmin(1);rr=np.arange(len(pts))
        match=nearest[rr,k];bw=bary.reshape(-1,8,3)[rr,k];tc=np.einsum('nk,nkd->nd',bw,c[match]);ij=pixels(tc,mask)
        np.add.at(hits,ij,1);np.maximum.at(ids,ij,labels[indices]);np.add.at(acc,ij,colors[indices])
    active=hits>0;guard=maximum_filter(active,size=3);change=guard&(mask[:,:,:2].max(2)>0)
    mask[guard,:2]=0;replace(ti,mask)
    if l>=2:
        # Preserve the existing far shade and ramp outside the actual protected features.
        paint=.70;mean=acc[active]/hits[active,None];color[active,:3]=np.rint((1-paint)*color[active,:3]+paint*mean).clip(0,255).astype('u1');replace(bi,color)
    stats[l]=dict(projected=int(active.sum()),changed_mask=int(change.sum()),footprint_fraction=guard.mean(),eye_pixels=int((ids==6).sum()))
g.json,g.bin=compact(g.json,g.bin);g.write(Path(sys.argv[2]));save(ROOT/'review/protected-surfaces.json',stats)
