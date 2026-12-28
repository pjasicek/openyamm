"""Sample the embedded GLB colours and variant ramps. Common diffuse review light, no engine effects."""
import io,numpy as np
from PIL import Image
from functools import lru_cache
from guides import raster,unit,fast

@lru_cache(maxsize=40)
def pixels(g,index):
    i=g.j['images'][g.j['textures'][index]['source']]
    v=g.j['bufferViews'][i['bufferView']];off=v.get('byteOffset',0)
    return np.array(Image.open(io.BytesIO(g.b[off:off+v['byteLength']])))
def load_mesh(body,knife,level):
    f=[];uv=[];m=[];mats=[];off=0
    for g in (body,knife):
        for p in g.j['meshes'][level]['primitives']:
            a=p['attributes']
            tri=g.acc(p['indices']).reshape(-1,3).astype('i')
            f.append(tri+off)
            u=g.acc(a['TEXCOORD_0'])
            uv.append(u);off+=len(u)
            m.extend([len(mats)]*len(tri));mats.append((g,p))
    return np.vstack(f),np.vstack(uv),np.array(m),mats
def base(g,prim,tier,uv):
    ix=prim['material']
    for mapping in prim.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):
        if tier in mapping['variants']:ix=mapping['material']
    mat=g.j['materials'][ix]
    def sample(ref):
        a=pixels(g,ref['index'])
        x,y=np.clip(uv*a.shape[1::-1],0,np.array(a.shape[1::-1])-1).astype(int).T
        return a[y,x].astype('f')/255.
    col=sample(mat['pbrMetallicRoughness']['baseColorTexture'])[:,:3]**2.2
    ex=mat.get('extras',{})
    if 'openyamm_region_mask' in ex:
        mask=sample(ex['openyamm_region_mask']).reshape(len(uv),-1)
        lum=col@np.array([.2126,.7152,.0722],'f')
        for k,r in enumerate(ex['openyamm_region_ramps']):
            for i,ramp in enumerate(np.array(r['colors']).T):
                col[:,i]+=mask[:,k]*(np.interp(lum,np.linspace(*r['range'],len(ramp)),ramp)-col[:,i])
    return col
def draw(paint,v,az,el,at,size,res,persp=None,ss=1,tier=0,mask=False):
    f,uv,mat,src=paint
    r,u,d=fast.view_axes(az,el)
    S=res*ss
    proj=np.ascontiguousarray((v-at)@np.stack([r,-u,-d],1),'d')
    proj[:,2]+=persp or 32
    if persp:proj[:,:2]*=persp/np.maximum(.05,proj[:,2:])
    proj[:,:2]=(.5+proj[:,:2]/size)*S
    ids=np.full((S,S),-1,'i4')
    bc=np.empty((S,S,2),'f4')
    z=np.zeros((S,S),'f4')
    raster(S,len(f),*[a.ctypes.data for a in (f,proj,ids,bc,z)],False)
    if mask:return ids>=0
    rgb=np.empty((S,S,3),'u1');rgb[:]=[89,95,103]
    y,x=np.where(ids>=0)
    h=ids[y,x];tri=f[h];a=bc[y,x];b=np.c_[a,1-a.sum(1)]
    def interp(arr):return np.einsum('ij,ijk->ik',b,arr[tri])
    tex=interp(uv)
    col=np.empty((len(x),3),'f')
    for j,(g,pr) in enumerate(src):
        k=mat[h]==j
        if k.any():col[k]=base(g,pr,tier,tex[k])
    _,ix,weld=np.unique(v,axis=0,return_index=True,return_inverse=True)
    N=unit(interp(fast.vnormals(v[ix],weld[f])[weld]))
    light=.51+.85*(N@(-.42*r+.60*u+.67*d)).clip(0,1)+.26*(N@(.55*r+.3*u)).clip(0,1)
    rgb[y,x]=np.clip((col*light[:,None])**(1/2.2)*255,0,255)
    im=Image.fromarray(rgb)
    return im.resize((res,res),Image.Resampling.LANCZOS) if ss>1 else im
