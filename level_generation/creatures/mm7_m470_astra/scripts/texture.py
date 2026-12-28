"""Preview the GLB with the game's region ramps, culling, tangent maps and emissive eyes."""
import io
from functools import lru_cache
from common import *
from glblib import Glb
from PIL import Image
from rast import _l,ptr
sys.path.insert(0,str(C/'claude_shared'))
from tier_textures import apply
file=Glb(MODEL)
doc=file.d
@lru_cache(None)
def image(i):
    im=doc['images'][doc['textures'][i]['source']]
    v=doc['bufferViews'][im['bufferView']]
    k=v.get('byteOffset',0)
    return np.asarray(Image.open(io.BytesIO(file.B[k:k+v['byteLength']])))
@lru_cache(None)
def maps(i):
    m=doc['materials'][i]
    c=image(m['pbrMetallicRoughness']['baseColorTexture']['index'])
    ex=m.get('extras',{})
    if 'openyamm_region_mask' in ex:
        c=(255*apply(c/255,np.asarray(Image.fromarray(image(ex['openyamm_region_mask']['index'])).resize(c.shape[1::-1],Image.BILINEAR))/255,ex['openyamm_region_ramps'])).clip(0,255).astype('u1')
    return c,image(m['normalTexture']['index']),image(m['emissiveTexture']['index']) if 'emissiveTexture' in m else None
@lru_cache(None)
def geometry(level,tier):
    vs=[]; f=[]; uv=[]; mat=[]
    for p in doc['meshes'][level]['primitives']:
        a=p['attributes']
        k=file.acc(p['indices']).reshape(-1,3)
        f.append(k.astype(int)+sum(map(len,vs)))
        vs.append(file.acc(a['POSITION']))
        uv.append(file.acc(a['TEXCOORD_0']))
        mid=p['material']
        for m in p.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):
            if tier in m['variants']:mid=m['material']
        mat.extend([mid]*len(k))
    _,inv=np.unique(np.vstack(vs),axis=0,return_inverse=True)
    return np.vstack(f),np.vstack(uv),A(mat),inv.ravel()
def render(x,az,el,at,size,res,persp=None,ss=2,level=0,tier=0,flat=False):
    f,uv,mat,inv=geometry(level,tier)
    assert len(x)==len(uv)
    a,e=np.radians([az,el])
    d=A([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)])
    r=A([np.cos(a),0,-np.sin(a)])
    u=np.cross(d,r)
    q=x-at
    z=-q@d
    width=res*ss
    k=width/size*(persp/np.maximum(persp+z,.05) if persp else 1)
    screen=np.ascontiguousarray(np.c_[width/2+(q@r)*k,width/2-(q@u)*k,z],'f4')
    p0,p1,p2=x[f].transpose(1,0,2)
    fn=np.cross(p1-p0,p2-p0)
    front=((fn*(d*persp+at-p0)).sum(1) if persp else fn@d)>0
    vi=np.ascontiguousarray(f[front],'i4')
    dep=np.empty(width**2,'f4')
    face=np.empty(width**2,'i4')
    bary=np.empty((width**2,3),'f4')
    _l.rast(ptr(screen),ptr(vi),len(vi),width,width,ptr(dep),ptr(face),ptr(bary))
    yes=face>=0
    ix=np.flatnonzero(front)[face[yes]]
    bc=bary[yes]
    if persp:
        bc/=np.maximum(.05,persp+z[f[ix]])
        bc/=bc.sum(1,keepdims=True)
    st=np.einsum('ij,ijk->ik',bc,uv[f[ix]])
    rgb=np.zeros((len(st),3),'f4')
    nm=np.zeros_like(rgb)
    glow=np.zeros_like(rgb)
    for m in np.unique(mat):
        col,normal,emission=maps(m)
        mask=mat[ix]==m
        t=st[mask].clip(0,.999999)
        def sample(im):
            x,y=(t*im.shape[1::-1]).astype(int).T
            return im[y,x].astype('f4')
        rgb[mask]=sample(col)
        nm[mask]=sample(normal)/127.5-1
        if emission is not None: glow[mask]=sample(emission)
    if not flat:
        vn=np.zeros_like(x)
        for h in range(3):np.add.at(vn,inv[f[:,h]],unit(fn))
        n=unit(np.einsum('ij,ijk->ik',bc,unit(vn)[inv[f[ix]]]))
        o,b,c=uv[f].transpose(1,0,2)
        b,c=b-o,c-o
        sign=np.sign(b[:,0]*c[:,1]-b[:,1]*c[:,0])[:,None]
        tangent=unit(((p1-p0)*c[:,1,None]-(p2-p0)*b[:,1,None])*sign)[ix]
        tangent=unit(tangent-n*(tangent*n).sum(1,keepdims=True))
        bitangent=-sign[ix]*np.cross(n,tangent)
        n=unit(n*nm[:,2,None]+tangent*nm[:,0,None]+bitangent*nm[:,1,None])
        light=.44+.74*np.maximum(0,n@unit(-.46*r+.58*u+.76*d))+.20*np.maximum(0,n@unit(.9*r+.29*u+.28*d))
        rgb*=np.sqrt(light[:,None])
        rgb=np.sqrt(rgb**2+glow**2*.55)
    im=np.empty((width**2,3),'f4');im[:]=[89,95,103]
    im[yes]=rgb.clip(0,255)
    return Image.fromarray(im.reshape(res,ss,res,ss,3).mean((1,3)).astype('u1'))
