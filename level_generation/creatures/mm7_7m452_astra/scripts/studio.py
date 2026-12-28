"""Sample the GLBs directly. Camera-space lighting is only for the studio sheets."""
from actor import *
from bake import unit,normal_frame,tangent,raster,interp
from tier_ramps import linear,srgb
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import io
assert final
bg=(76,82,87)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
def label(im,t):
    d=ImageDraw.Draw(im)
    d.text((7,5),str(t),font=font,fill='#fcf1d8',stroke_width=1,stroke_fill='#181712')
    return im
def sheet(rows,path):
    im=Image.new('RGB',(max(sum(q.width for q in r) for r in rows),sum(max(q.height for q in r) for r in rows)),bg)
    y=0
    for r in rows:
        x=0
        for q in r:
            im.paste(q,(x,y));x+=q.width
        y+=max(q.height for q in r)
    im.save(O/f'{path}.png')
    print(path,im.size,flush=True)
@lru_cache(None)
def tex(a,idx):
    key=a.j['textures'][idx]['source']
    v=a.j['bufferViews'][a.j['images'][key]['bufferView']]
    i=v.get('byteOffset',0)
    return np.asarray(Image.open(io.BytesIO(a.b[i:i+v['byteLength']])))
@lru_cache(None)
def data(level):
    chunks=[]
    for src in (g,bill):
        for m in src.j['meshes'][level]['primitives']:
            a={k:src.acc(i) for k,i in m['attributes'].items()}
            chunks.append((src,m,a,src.acc(m['indices']).reshape(-1,3).astype(int)))
    return chunks
@lru_cache(None)
def world(clip):return g.world(clip)[1]
def frame(clip,k,level):
    w=world(clip)
    skin=np.stack([w[n][k] for n in names])@body.ib
    for src,m,a,f in data(level):
        p=a['POSITION']
        A=np.einsum('ij,ijkl->ikl',a['WEIGHTS_0'],skin[a['JOINTS_0']]) if src==g else w['Sword'][k][None,:,:]
        v=(np.einsum('ijk,ik->ij',A[:,:3,:3],p)+A[:,:3,3])@C.T
        n=unit(np.einsum('ijk,ik->ij',A[:,:3,:3],a['NORMAL'])@C.T)
        yield src,m,a,f,v,n
def shade(src,m,a,f,v,n,idx,w,row,d,r,u):
    mid=m['material']
    if src==g:mid=m['extensions']['KHR_materials_variants']['mappings'][row]['material']
    mat=src.j['materials'][mid]
    pbr=mat['pbrMetallicRoughness']
    tri=f[idx]
    uv=a['TEXCOORD_0']
    xy=interp(uv[tri],w)[:,::-1]
    def pixel(q):
        im=tex(src,q['index'])
        return im[tuple((xy*im.shape[0]).astype(int).clip(0,im.shape[0]-1).T)]/255.
    bind=linear(pixel(pbr['baseColorTexture']))
    if src==g:
        e=mat['extras']
        mask=pixel(e['openyamm_region_mask'])
        lum=bind@[.2126,.7152,.0722]
        for j,ramp in enumerate(e['openyamm_region_ramps']):
            ids=np.flatnonzero(mask[:,j])
            if not len(ids):continue
            val=np.linspace(*ramp['range'],16)
            c=np.stack([np.interp(lum[ids],val,t) for t in np.array(ramp['colors']).T],axis=1)
            bind[ids]+=(c-bind[ids])*mask[ids,j:j+1]
    t=tangent(unit(interp(n[tri],w)),normal_frame(v[f],uv[f])[idx])
    norm=unit(np.einsum('ij,ijk->ik',pixel(mat['normalTexture'])*2-1,t))
    ao,rough,metal=pixel(pbr['metallicRoughnessTexture']).T
    light=unit(.53*r+.61*u+.57*d)
    diffuse=np.maximum(norm@light,0)
    bounce=np.maximum(norm@unit(-.86*r+.13*u+.24*d),0)
    spec=np.maximum(norm@unit(light+d),0)**(12+84*(1-rough))
    sky=.5+.5*(norm@u)
    sun=np.array([1.06,1.00,.89])*diffuse[:,None]
    ambient=np.array([.78,.91,1.08])*(.22+.16*sky+.21*bounce)[:,None]
    color=bind*(sun+ambient)*(.88+.12*ao)[:,None]
    color+=spec[:,None]*((1-rough)**2*.36+metal*.41)[:,None]
    return np.clip(color,0,1)
def view(clip='Standing',k=0,level=0,az=0,el=0,h=352,at=None,size=None,width=None,row=7,ss=2,persp=None,only=None):
    chunks=list(frame(clip,k,level))
    axes=np.array(fast.view_axes(az,el))
    r,u,d=axes
    tr=np.concatenate([v[f] for src,m,a,f,v,n in chunks])
    spans=np.cumsum([0]+[len(q[3]) for q in chunks])
    if only=='bill':tr[:spans[-2]]=0
    if at is None:
        box=tr.reshape(-1,3)@axes.T
        mid=(box.min(0)+box.max(0))/2
        at=mid@axes
        if size is None:size=np.ptp(box[:,:2],axis=0).max()*1.08
    H=h*ss
    projected=(tr-at)@axes.T
    z=-projected[:,:,2].copy()
    if persp:
        dist=np.maximum(persp+z,.005)
        projected[:,:,:2]*=(persp/dist)[:,:,None]
    projected[:,:,:2]=projected[:,:,:2]*(H/size)+H/2
    projected[:,:,2]=z
    y,x,idx,w=raster(projected,H,True)
    if persp:
        w=w/dist[idx];w/=w.sum(1,keepdims=True)
    pixels=np.empty((H,H,3),'f4')
    pixels[:]=linear(np.array(bg)/255)
    if level>=4:pixels[y,x]=.013
    else:
        for i,chunk in enumerate(chunks):
            pick=np.flatnonzero((idx>=spans[i])&(idx<spans[i+1]))
            for ii in np.array_split(pick,len(pick)//140000+1):
                if len(ii):pixels[y[ii],x[ii]]=shade(*chunk,idx[ii]-spans[i],w[ii],row,d,r,u)
    result=srgb(pixels.reshape(h,ss,h,ss,3).mean((1,3)))[::-1]
    if width:
        start=(h-width)//2
        result=result[:,start:start+width]
    return Image.fromarray(np.rint(result*255).astype('u1'))
if __name__=='__main__':
    sheet([[view(az=a,at=[0,-.045,1.56],size=.49,h=460) for a in (0,-45,-90,170)]],'head')
    sheet([[view(h=488,az=a,width=364) for a in [0,-45,-90,-135,180]]],'body')
    sheet([[label(view(level=l,az=a,at=[0,-.045,1.56],size=.49,h=332),f'LOD{l}') for a in (-90,-45,0,90,180)]
           for l in range(4)],'headLevels')
