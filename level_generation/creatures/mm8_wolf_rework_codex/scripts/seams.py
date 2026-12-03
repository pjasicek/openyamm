"""Join adjacent small fur charts in free atlas space. All four original LOD footprints stay reserved."""
from common import *
from glb import Glb as Editor, png
from texture_quality import islands
from PIL import Image, ImageDraw
from scipy import ndimage, signal
sys.path.append(str(next((C/'sparrow_venv/py/lib').glob('python*/site-packages'))))
from shapely.geometry import Polygon
from shapely.ops import unary_union
from collections import defaultdict
from texlib import raster, corresponding_uv, bilinear, nearest
g=Editor(OLD); doc=g.doc
def mesh(i):
    pr=doc['meshes'][i]['primitives'][0]; a=pr['attributes']
    f=g.accessor(pr['indices']).reshape(-1,3)
    return g.accessor(a['POSITION'])[f],g.accessor(a['TEXCOORD_0'])[f],f
pos,uv,idx=mesh(0); labels=islands(uv,pos); charts={i:np.where(labels==i)[0] for i in np.unique(labels)}
area=np.linalg.norm(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]),axis=1)*.5
S=512
def mask(tris):
    im=Image.new('1',(S,S)); draw=ImageDraw.Draw(im)
    for tri in tris:draw.polygon([tuple(pt) for pt in tri],fill=1)
    return np.array(im)
strip=40  # 160 new texels beside the original 2048, at the same density.
used=np.zeros((S,strip),bool)
edges=defaultdict(list)
for i,t in enumerate(pos.round(6)):
    for a,b in [(0,1),(1,2),(2,0)]:
        key=tuple(sorted((tuple(t[a]),tuple(t[b]))))
        edges[key].append((i,(a,b) if tuple(t[a])==key[0] else (b,a)))
pairs=[]
for e in edges.values():
    if len(e)!=2: continue
    (f,fa),(h,ha)=e; l,r=labels[[f,h]]
    if l==r or min(len(charts[l]),len(charts[r]))>=8 or len(charts[l])+len(charts[r])<8:continue
    saved=sum(area[charts[i]].sum() for i in (l,r) if len(charts[i])<8)
    pairs.append((saved,f,fa,h,ha))
new=uv.copy(); moved=set(); receipts=[]
for gain,f,fa,h,ha in sorted(pairs,reverse=True):
    l,r=labels[[f,h]]; a,b=charts[l],charts[r]
    if l in moved or r in moved:continue
    A=uv[f,list(fa)];B=uv[h,list(ha)]
    def z(v):return v[...,0]+1j*v[...,1]
    aa,bb=z(A),z(B); ratio=(aa[1]-aa[0])/(bb[1]-bb[0])
    if not .88<abs(ratio)<1.14:continue
    pts=aa[0]+(z(uv[b])-bb[0])*ratio
    trans=np.stack([pts.real,pts.imag],-1)
    tris=np.concatenate([uv[a],trans])*S
    polys=[Polygon(t) for t in tris]
    if sum(p.area for p in polys)-unary_union(polys).area>.005:continue
    lo=np.floor(tris.min(axis=(0,1))); tris=tris-lo+2
    w,height=np.ceil(tris.max(axis=(0,1))).astype(int)+3
    if w>height:
        tris=tris[:,:,[1,0]]
        tris[:,:,0]=height-1-tris[:,:,0]
        w,height=height,w
    if w>=strip or height>=S:continue
    stamp=ndimage.binary_dilation(mask(tris)[:height,:w],iterations=2)
    collision=signal.fftconvolve(used.astype(float),stamp[::-1,::-1].astype(float),mode='valid')
    spots=np.argwhere(collision<.1)
    if not len(spots):continue
    y,x=spots[0];used[y:y+height,x:x+w]|=stamp
    faces=np.r_[a,b];new[faces]=(tris+[S+x,y])/S;moved.update((l,r))
    receipts.append(dict(charts=[int(l),int(r)],faces=faces.tolist(),pct=float(100*gain/area.sum())))
    if sum(v['pct'] for v in receipts)>.72:break
print('merged',len(receipts),'surface %',sum(v['pct'] for v in receipts),flush=True)
assert sum(v['pct'] for v in receipts)>.35
changed=np.concatenate([r['faces'] for r in receipts])
for i in range(8):
    pr=doc['meshes'][i]['primitives'][0]; pp,uu,ff=mesh(i)
    # Shadow topology can use a different vertex order. Match corners in bind position and original UV.
    key=lambda pt,tc:tuple(np.r_[pt,tc].round(6))
    mapping={key(pos[t,k],uv[t,k]):new[t,k] for t in changed for k in range(3)}
    corners=uu.copy()
    # Entire chart uses one transform. A seam endpoint may touch another old chart at a single UV point.
    table={tuple(sorted(key(p,t) for p,t in zip(pos[j],uv[j]))):j for j in changed}
    for t,(ps,ts) in enumerate(zip(pp,uu)):
        j=table.get(tuple(sorted(key(p,u) for p,u in zip(ps,ts))))
        if i in (0,4) and j is not None:
            for k,(p,u) in enumerate(zip(ps,ts)):
                c=next(k0 for k0 in range(3) if key(pos[j,k0],uv[j,k0])==key(p,u))
                corners[t,k]=new[j,c]
    corners[:,:,0]*=S/(S+strip)
    pairs0=np.c_[ff.ravel(),corners.reshape(-1,2)]
    vals,inv=np.unique(pairs0,axis=0,return_inverse=True)
    for k,j in pr['attributes'].items():
        g.set_accessor(j,vals[:,1:] if k=='TEXCOORD_0' else g.accessor(j)[vals[:,0].astype(int)])
    g.set_accessor(pr['indices'],inv.ravel())
def basis(xyz,u):
    dp=xyz[:,1:]-xyz[:,:1];du=u[:,1:]-u[:,:1];sgn=np.sign(np.linalg.det(du))[:,None]
    def norm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
    n=norm(np.cross(dp[:,0],dp[:,1]));t=norm((du[:,1,1,None]*dp[:,0]-du[:,0,1,None]*dp[:,1])*sgn)
    return np.stack((t,np.cross(n,t)*sgn,n),axis=2)
rot=basis(pos[changed],new[changed]).transpose(0,2,1)@basis(pos[changed],uv[changed])
for i in range(4):
    im=np.asarray(g.image(i)).copy();size=im.shape[0]
    fid,bary=raster(new[changed]-[1,0],size); cov,coords=corresponding_uv(fid,bary,uv[changed])
    color=(nearest if i==3 else bilinear)(im.astype(float),coords)
    if i==2:
        normal=np.einsum('vij,vj->vi',rot[fid[cov]],color[:,:3]/127.5-1)
        color[:,:3]=127.5*(1+normal/np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8))
    # Fill patch gutters alone so the existing distant LOD charts retain their original paint.
    dist,near=ndimage.distance_transform_edt(~cov,return_indices=True)
    patch=np.zeros_like(im);patch[cov]=color.round().clip(0,255).astype('u1')
    gutter=(dist>0)&(dist<=max(1,round(4*size/2048)))
    patch[gutter]=patch[near[0][gutter],near[1][gutter]]
    g.set_image(i,png(np.concatenate([im,patch[:,:round(size*strip/S)]],axis=1)))
g.save(P/'work/paint.glb');save(P/'review/after/chart-joins.json',receipts)
