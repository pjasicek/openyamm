"""Read the final primitives and undo the seam splits for the existing measurement probes."""
from parts import *
from PIL import Image
from functools import lru_cache
import io
from scipy import ndimage
import rast

variant='KHR_materials_variants'
def image(g,i):
    data=g.j['images'][g.j['textures'][i]['source']]
    v=g.j['bufferViews'][data['bufferView']]
    buf=g.b if hasattr(g,'b') else g.B
    return np.asarray(Image.open(io.BytesIO(buf[v['byteOffset']:v['byteOffset']+v['byteLength']])).convert('RGB'))
@lru_cache(maxsize=18)
def color(g,material):
    m=g.j['materials'][material]
    base=image(g,m['pbrMetallicRoughness']['baseColorTexture']['index'])
    extras=m.get('extras',{})
    if 'openyamm_region_mask' in extras:
        mask=image(g,extras['openyamm_region_mask']['index'])
        if mask.shape!=base.shape:mask=np.asarray(Image.fromarray(mask).resize((base.shape[1],base.shape[0])))
        for i,r in enumerate(extras['openyamm_region_ramps']):
            weight=mask[:,:,i].astype('f4')/255
            c=(base.astype('f4')/255)**2.2
            y=c@np.array([.2126,.7152,.0722],'f4')
            lo,hi=r['range']
            s=((y-lo)/(hi-lo)).clip(0,1)*15
            index=np.minimum(s.astype(int),14)
            curve=np.array(r['colors'],dtype='f4')
            val=curve[index]+(curve[index+1]-curve[index])*(s-index)[:,:,None]
            base=(np.maximum(0,c+(val-c)*weight[:,:,None])**(1/2.2)*255).clip(0,255).astype('u1')
    return base
def material(p,tier):
    if variant in p.get('extensions',{}):
        return next(x['material'] for x in p['extensions'][variant]['mappings'] if tier in x['variants'])
    return p['material']
def sample(image,uv):
    coords=(uv*image.shape[:2][::-1]-.5)[:,::-1].T
    return np.stack([ndimage.map_coordinates(image[:,:,i],coords,order=1,mode='nearest') for i in range(3)],1)/255.
@lru_cache(maxsize=12)
def unified(g,level=0):
    club='skins' not in g.j
    keys=['Club'] if club else (['Body','Head'] if level==0 else ['Far'+str(level)])
    result={}
    size=0
    batches=[]
    for p,key in zip(g.j['meshes'][level]['primitives'],keys,strict=True):
        q=np.load(P/f'work/frozen/{key}.npz')
        sel=q['lab']=='Club'+str(level) if club else np.ones(len(q['ids']),bool)
        idx=q['ids'][sel]
        tri=q['original'][q['f'][sel]]
        if club:tri=tri-tri.min()
        size=max(size,int(tri.max())+1)
        ix=g.acc(p['indices']).reshape(-1,3)
        assert np.array_equal(g.acc(p['attributes']['TEXCOORD_0'])[ix],q['uv'][sel])
        batches.append((idx,tri,ix,p))
    f=np.full((sum(len(b[0]) for b in batches),3),-1)
    uv=np.zeros((*f.shape,2))
    slot=np.zeros(len(f),int)
    for i,(idx,tri,ix,p) in enumerate(batches):
        f[idx]=tri
        slot[idx]=i
        uv[idx]=g.acc(p['attributes']['TEXCOORD_0'])[ix]
        for k in (['POSITION'] if club else ['POSITION','JOINTS_0','WEIGHTS_0']):
            x=g.acc(p['attributes'][k])
            if k not in result:result[k]=np.zeros((size,x.shape[1]),x.dtype)
            result[k][tri]=x[ix]
            assert np.array_equal(result[k][tri],x[ix])
    assert f.min()==0 and len(np.unique(f))==size
    return result,f,uv,slot
def shade(g,level,ids,bc,tier):
    _,_,uv,slots=unified(g,level)
    t=np.einsum('ij,ijk->ik',bc,uv[ids])
    out=np.zeros((len(ids),3))
    for k,p in enumerate(g.j['meshes'][level]['primitives']):
        keep=slots[ids]==k
        if keep.any():out[keep]=sample(color(g,material(p,tier)),t[keep])
    return out
def render(w,faces,g,stick,az,res,ss,level=0,tier=0,selection=None,**kw):
    count=len(unified(g,level)[1])
    def paint(pt,ids,base,bc):
        if selection is not None:ids=selection[ids]
        rgb=np.empty((len(ids),3))
        for obj,pick,offset in [(g,ids<count,0),(stick,ids>=count,count)]:
            if pick.any():rgb[pick]=shade(obj,level,ids[pick]-offset,bc[pick],tier)
        return rgb
    return rast.view(w*.001,faces,az=az,res=res,ss=ss,paint=paint,**kw)
