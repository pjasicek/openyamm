from common import *
from PIL import Image
from scipy.ndimage import map_coordinates
import io
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x):return 255*np.where(x<=.00313,12.92*x,1.055*x**(1/2.4)-.055)
def lum(x):return x@np.array([.2126,.7152,.0722])
def image(g,i):
    v=g.json['bufferViews'][g.json['images'][g.json['textures'][i]['source']]['bufferView']]
    return np.array(Image.open(io.BytesIO(g.bin[v['byteOffset']:v['byteOffset']+v['byteLength']])).convert('RGB'))
def sample(a,uv):
    h,w=a.shape[:2];c=[uv[:,1]*h-.5,uv[:,0]*w-.5]
    return np.stack([map_coordinates(ch.astype('f'),c,order=1,mode='nearest') for ch in a.transpose(2,0,1)],axis=1)/255.
palettes=[np.frombuffer((REPO/f'assets_dev/worlds/mm7/textures/pal{n:03}.act').read_bytes()[:768],'u1').reshape(256,3) for n in (44,45,46)]
def codes(rgb):
    return rgb.astype(int)@np.array([65536,256,1])
idxs=[]
lookup={v:i for i,v in enumerate(codes(palettes[0]))}
for p in sorted((C/'mm7_m178/native').glob('*.png')):
    im=np.array(Image.open(p).convert('RGBA'));idxs.extend([lookup.get(c,-1) for c in codes(im[im[:,:,3]>0,:3])])
idx=np.array(idxs);reg=json.loads((C/'mm7_m178/variants.json').read_text())['variants'][0]['regions']
stats={}
for j,pal in enumerate(palettes):
    stats[j]={}
    for r,ind in enumerate(reg):
        vals=pal[idx[np.isin(idx,ind['native_indices'])]]/255
        stats[j]['native_'+str(r)]=np.quantile(lum(lin(vals)),[.1,.5,.9])
for side,path in [('before',BODY),('after',EXPORT)]:
    g=Glb(path)
    for l in range(4):
        pr=g.json['meshes'][l]['primitives'][0];a=pr['attributes'];tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        vv=g.accessor(a['POSITION'])[tri];ar=np.linalg.norm(np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]),axis=1)
        rng=np.random.default_rng(178);f=rng.choice(len(tri),50000,p=ar.astype(float)/ar.astype(float).sum())
        bw=rng.random((len(f),2));bw=np.where(bw.sum(1,keepdims=True)>1,1-bw,bw);b=np.column_stack([1-bw.sum(1),bw])
        uv=np.einsum('tc,tcd->td',b,g.accessor(a['TEXCOORD_0'])[tri[f]]);xyz=np.einsum('tc,tcd->td',b,vv[f])
        for j,mp in enumerate(pr['extensions']['KHR_materials_variants']['mappings']):
            mat=g.json['materials'][mp['material']];c=lin(sample(image(g,mat['pbrMetallicRoughness']['baseColorTexture']['index']),uv))
            mask=sample(image(g,mat['extras']['openyamm_region_mask']['index']),uv);v=lum(c);cc=c.copy()
            for k,rr in enumerate(mat['extras']['openyamm_region_ramps']):
                lo,hi=rr['range'];frac=np.clip((v-lo)/(hi-lo),0,1)*15
                rgb=np.column_stack([np.interp(frac,np.arange(16),ch) for ch in np.array(rr['colors']).T])
                cc=cc*(1-mask[:,k,None])+rgb*mask[:,k,None]
            for k in (0,1):
                take=mask[:,k]>.85
                stats[j][side+f'_lod{l}_{k}']=np.quantile(lum(cc[take]),[.1,.5,.9]) if take.any() else []
            bright=(c.min(1)>.38)&((c.max(1)-c.min(1))<.2)
            stats[j][side+f'_ivory_mask{l}']=np.quantile(mask[bright,:2].max(1),[.5,.95,1]) if bright.any() else []
save(ROOT/'review/shade.json',stats)
