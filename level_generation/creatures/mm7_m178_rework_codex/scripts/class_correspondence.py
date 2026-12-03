"""Measure eye/tooth/ivory coverage on the native near triangles whose three corner positions still match."""
from common import *
from PIL import Image
import io
def face(g):
    pr=g.json['meshes'][0]['primitives'][0];a=pr['attributes'];tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    return g.accessor(a['POSITION'])[tri],g.accessor(a['TEXCOORD_0'])[tri]
g=Glb(EXPORT);old=Glb(BODY);pts,uv=face(g);orig,ou=face(old)
keys=lambda tri:np.ascontiguousarray(tri.astype('f')).reshape(len(tri),9).view(np.dtype((np.void,36))).ravel()
lookup={v.tobytes():i for i,v in enumerate(keys(orig))};matched=np.array([lookup.get(v.tobytes(),-1) for v in keys(pts)])
classes=[np.asarray(Image.open(C/'mm7_m178_claude/textures'/f'm178_{t}material_classes.png')) for t in ('','head_')]
cl=np.concatenate([classes[0],np.repeat(classes[0][:,-1:],16,1),np.repeat(classes[1][:,:1],16,1),classes[1]],axis=1)
ti=g.json['materials'][0]['extras']['openyamm_region_mask']['index'];bv=g.json['bufferViews'][g.json['images'][g.json['textures'][ti]['source']]['bufferView']]
mask=np.array(Image.open(io.BytesIO(g.bin[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])).convert('RGBA'))
def tex(im,uv):
    h,w=im.shape[:2];px=(uv*[w,h]).astype(int).clip(0,[w-1,h-1]);return im[px[:,1],px[:,0]]
rng=np.random.default_rng(5467);results={c:[] for c in (4,5,6)}
for fs in np.array_split(np.flatnonzero(matched>=0),12):
    ids=np.repeat(fs,125);b=rng.random((len(ids),2));b=np.where(b.sum(1,keepdims=True)>1,1-b,b);b=np.column_stack([1-b.sum(1),b]);near=np.einsum('nk,nkd->nd',b,uv[ids]);native=np.einsum('nk,nkd->nd',b,ou[matched[ids]])
    typ=tex(cl,native);values=tex(mask,near)[:,:2].max(1)/255
    for k,out in results.items():out.extend(values[typ==k])
save(ROOT/'review/exact-feature-sampling.json',dict(matched=int((matched>=0).sum()),classes={k:dict(n=len(v),p95=float(np.percentile(v,95)),over_tenth=float(np.mean(np.array(v)>.1))) for k,v in results.items()}))
