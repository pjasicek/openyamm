"""Neutral, orthographic LOD0 review. Interpolate UVs and vertex light in the clay depth pass."""
from review import *
from regions import rgb
import io
sys.path.insert(0,str(P.parent/'claude_shared'))
import region_variants as rv
folder=out/'s3c'
tex=P/'textures'
tex.mkdir(exist_ok=True)
body=np.load(w/'body_uv.npz')
uv=np.zeros((*T.shape,2))
uv[body['which']]=body['uv']
uv[:,:,1]=1-uv[:,:,1]
swatch=np.array([rgb[k] for k in G])
def buffer(xyz,values,width,height):
    pic=np.zeros((height,width),np.float32)
    depth=np.full_like(pic,20.)
    data=np.ascontiguousarray(np.dstack((xyz,values)),np.float32)
    draw(width,height,pic.ctypes.data,depth.ctypes.data,len(xyz),data.ctypes.data)
    return pic
def linear(x):return rv.srgb_to_linear(np.clip(x,0,1))
def srgb(x):return np.where(x<=.0031308,12.92*x,1.055*np.maximum(x,0)**(1/2.4)-.055)
def ramp(pic,mask,ramps):
    result=linear(pic/255.)
    lum=result@rv.LUMA
    for j,r in enumerate(ramps):
        weight=mask[:,:,j:j+1]/255.
        if not weight.any():continue
        lo,hi=r['range']
        u=np.clip((lum-lo)/(hi-lo),0,1)*15
        i=np.minimum(u.astype(int),14)
        stops=np.array(r['colors'])
        tint=stops[i]+(stops[i+1]-stops[i])*(u-i)[:,:,None]
        result+=(tint-result)*weight
    return np.clip(srgb(result)*255,0,255)
def render(texture,angle,center=(0,0,.849),span=1.84,size=(600,1320),core=None,aa=2):
    v,t,n,coords=core if core else (V,T,N,uv)
    q,b=camera(v,angle,center)
    width,height=np.array(size)*aa
    p=q[t]*[height/span,-height/span,-1]+[width/2,height/2,6]
    ids=buffer(p,np.repeat(np.arange(1,len(t)+1)[:,None],3,1),width,height).astype(int)-1
    y,x=np.where(ids>=0)
    f=ids[y,x]
    u,vv=[np.clip((buffer(p,u,width,height)[y,x]*s).astype(int),0,s-1) for u,s in zip(coords.transpose(2,0,1),texture.shape[1::-1])]
    raw=texture[vv,u].astype(float)
    if core is None:
        head=~np.isin(f,body['which'])
        raw[head]=swatch[f[head]]
    nd=n@b.T
    light=.65+.35*np.maximum(0,nd@unit(np.array([-.44,.64,.76])))+.09*np.maximum(0,nd@unit(np.array([.89,.32,-.4])))
    shading=buffer(p,light,width,height)[y,x]
    image=np.full((height,width,3),bg,np.uint8)
    image[y,x]=np.clip(raw*shading[:,None],0,255)
    return Image.fromarray(image).resize(size,Image.Resampling.LANCZOS)
def img(m,index):
    spec=m.json['images'][m.json['textures'][index]['source']]
    v=m.json['bufferViews'][spec['bufferView']]
    i=v.get('byteOffset',0)
    return Image.open(io.BytesIO(m.bin[i:i+v['byteLength']]))
