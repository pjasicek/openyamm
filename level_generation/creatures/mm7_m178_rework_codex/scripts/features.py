"""Cross-check physical ivory, eye and tooth samples against the two mask channels at every LOD."""
from common import *
from PIL import Image
from scipy.spatial import cKDTree
from triangle_points import closest
import io
original=Glb(BODY)
def surface(g,l):
    pr=g.json['meshes'][l]['primitives'][0];a=pr['attributes'];tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    return g.accessor(a['POSITION'])[tri],g.accessor(a['TEXCOORD_0'])[tri],pr['material']
def im(g,ti):
    bv=g.json['bufferViews'][g.json['images'][g.json['textures'][ti]['source']]['bufferView']];return np.asarray(Image.open(io.BytesIO(g.bin[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])).convert('RGB'))
def sample(im,uv):
    h,w=im.shape[:2];px=(uv*[w,h]).astype(int).clip(0,[w-1,h-1]);return im[px[:,1],px[:,0]]
classes=[np.asarray(Image.open(C/'mm7_m178_claude/textures'/f'm178_{t}material_classes.png')) for t in ('','head_')]
cl=np.concatenate([classes[0],np.repeat(classes[0][:,-1:],16,1),np.repeat(classes[1][:,:1],16,1),classes[1]],axis=1)
tri,uv,_=surface(original,0);ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
rng=np.random.default_rng(4456);sel=rng.choice(len(tri),180000,p=ar.astype(float)/ar.astype(float).sum())
b=rng.random((len(sel),2));b=np.where(b.sum(1,keepdims=True)>1,1-b,b);b=np.column_stack([1-b.sum(1),b]);q=np.einsum('nk,nkd->nd',b,uv[sel]);ids=sample(cl,q)
out={}
for side,path in [('before',BODY),('after',EXPORT)]:
    g=Glb(path);out[side]={}
    for l in range(4):
        t,c,mi=surface(g,l);tree=cKDTree(t.mean(1));m=g.json['materials'][mi];mask=im(g,m['extras']['openyamm_region_mask']['index'])
        rows=out[side][l]={}
        for k,name in [(4,'ivory'),(5,'teeth'),(6,'eyes')]:
            where=np.flatnonzero(ids==k);where=where[np.linspace(0,len(where)-1,min(4500,len(where))).astype(int)]
            xyz=np.einsum('nk,nkd->nd',b[where],tri[sel[where]])
            nearest=tree.query(xyz,k=8)[1];face=t[nearest].reshape(-1,3,3)
            cp,bary=closest(face,np.repeat(xyz,8,axis=0));cp=cp.reshape(-1,8,3);dist=np.linalg.norm(cp-xyz[:,None],axis=2);idx=np.arange(len(cp));j=dist.argmin(1)
            match=nearest[idx,j];bw=bary.reshape(-1,8,3)[idx,j]
            tex=np.einsum('nk,nkd->nd',bw,c[match]);values=sample(mask,tex)[:,:2].max(1)/255;dd=dist[idx,j]
            # One far texel often contains both bone and hide. Keep its nonzero value in the receipts.
            rows[name]=dict(count=len(values),mask_p50_p95_max=np.quantile(values,[.50,.95,1]),fraction_over_10pct=np.mean(values>.1),surface_match_p95_mm=np.percentile(dd,95)*1000)
save(ROOT/'review/feature-sampling.json',out)
