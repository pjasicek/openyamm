"""Warlock review using the cleric's matte engine-light terms and linear tier ramps."""
from strips import *
from review import clay
from strips import read as read_clip
import json
import io,functools
from scipy.ndimage import map_coordinates
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply as tint, LUMA,linear_to_srgb,srgb_to_linear
tex=P/'textures'
review=P/'review/s3'
ext='KHR_materials_variants'
def image(a):
    return Image.fromarray(np.uint8(np.clip(a+.5,0,255)))
def unit3(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
def read(g,ref):
    d=g.json
    info=d['images'][d['textures'][ref['index']]['source']]
    view=d['bufferViews'][info['bufferView']]
    k=view.get('byteOffset',0)
    return np.array(Image.open(io.BytesIO(g.bin[k:k+view['byteLength']])))
def old(name,tier=0):
    world='mm7' if name=='m426' else 'mm6'
    g=Glb(P.parents[2]/'assets_source/worlds'/world/'models'/f'{world}_{name}.glb')
    model=Model(g)
    pose=model.world(model.sample('Standing',0))
    counts={}
    for (v,t),skin in zip(model.skinned_positions(pose),model.primitives):
        node=skin['node']
        k=counts.get(node,0)
        counts[node]=k+1
        p=g.json['meshes'][g.json['nodes'][node]['mesh']]['primitives'][k]
        a=p['attributes']
        n=g.accessor(a['NORMAL'])
        if skin['skinned']:
            r=(pose[model.joints]@model.inverse_binds)[:,:3,:3]
            n=np.einsum('vk,vkij,vj->vi',skin['weights'],r[skin['joints']],n)
        else:n=n@pose[node,:3,:3].T
        ix=p['material']
        if ext in p.get('extensions',{}):
            ix=next((m['material'] for m in p['extensions'][ext]['mappings'] if tier in m['variants']),ix)
        mat=g.json['materials'][ix]
        col=read(g,mat['pbrMetallicRoughness']['baseColorTexture'])
        extras=mat.get('extras',{})
        mask=extras.get('openyamm_region_mask')
        yield v[t]@C*1000,n[t]@C,g.accessor(a['TEXCOORD_0'])[t],np.zeros(len(t),int),(
            col,read(g,mask) if mask else None,extras.get('openyamm_region_ramps'),None)

    if name in ('cle','m426'):
        k=next(i for i,d in enumerate(g.json['nodes']) if d.get('name')=='Staff')
        suffix='staff_astra' if name=='cle' else 'wand'
        ref=Glb(P.parents[2]/'assets_source/worlds'/world/'models'/f'{world}_{name}_{suffix}.glb')
        for p in ref.json['meshes'][0]['primitives']:
            a=p['attributes']
            t=ref.accessor(p['indices']).astype(int).reshape(-1,3)
            q=ref.accessor(a['POSITION'])@pose[k,:3,:3].T+pose[k,:3,3]
            n=ref.accessor(a['NORMAL'])@pose[k,:3,:3].T
            mat=ref.json['materials'][p['material']]
            col=read(ref,mat['pbrMetallicRoughness']['baseColorTexture'])
            yield q[t]@C*1000,n[t]@C,ref.accessor(a['TEXCOORD_0'])[t],np.zeros(len(t),int),(col,None,None,None)

@functools.lru_cache(maxsize=10)
def textures(part,tier):
    prefix={'head':'m426_head','body':'m426','wand':'m426_wand'}[part]
    def get(label):return np.array(Image.open(tex/f'{prefix}_{label}.png').convert('RGB'))
    if tier=='raw' and part!='wand':
        record=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs'][part]
        raw=P/record['downloads']['texture_urls_0_base_color']['path']
        return np.array(Image.open(raw).convert('RGB')),None,None,None
    if part=='body':
        ramps=json.loads((tex/'m426_ramps.json').read_text())['materials'][0]['ramps']['m426_'+tier]
        return get('basecolor'),get('region_mask'),ramps,get('normal')
    return get('basecolor'),None,None,None if part=='wand' else get('normal')

@functools.lru_cache(None)
def layout(part):
    a=np.load(work/f'{part}_uv.npz')
    ix=a['which'] if part!='wand' else len(T)+np.arange(len(wand['tri']))
    return ix,a['uv']*[1,-1]+[0,1]

def parts(name='Standing',j=0,tier='a',mode='all'):
    if name=='neutral':v,t,n=bind,T,N
    else:
        v,t,n,_=body(name,j)
        q=read_clip(name)
        matrices=np.einsum('vj,jkl->vkl',weight,q['r'][j,:len(bones)])
        n[:len(T)]=np.einsum('nmij,nmj->nmi',matrices[T],N)
    for part in ('head','body','wand'):
        if part=='wand' and (mode not in ('all','wand') or tier=='raw' or name=='neutral'):continue
        if mode in ('head','wand') and part!=mode:continue
        ix,u=layout(part)
        yield v[t[ix]],n[ix],u,ix,textures(part,tier)

def sample(img,uv):
    xy=(uv*img.shape[1::-1]-.5).T[::-1]
    return np.stack([map_coordinates(c,xy,order=1,mode='nearest',output=np.float32) for c in img.transpose(2,0,1)],1)/255
def display(a):
    p=a.max(-1)
    a*=np.minimum(1,(.8+.2*(1-np.exp(-np.maximum(p-.8,0)/.2)))/np.maximum(p,.001))[...,None]
    return 255*linear_to_srgb(a)
def render3(batches,angle=0,size=(590,900),span=1940,center=(0,0,866),distance=0,tilt=0,gain=1.,stats=False,ss=1):
    w,h=np.array(size)*ss
    R=camera(angle,tilt).T
    batches=list(batches)
    t=np.concatenate([b[0] for b in batches])
    q=(t-center)@R
    scale=1 if not distance else 1/np.maximum(.05,1-q[:,:,2:]/distance)
    q[:,:,:2]=[w/2,h/2]+q[:,:,:2]*[1,-1]*(h/span)*scale
    q[:,:,2]=5-q[:,:,2]*.001
    buf=np.ascontiguousarray(np.dstack((q,np.broadcast_to(np.arange(len(q))[:,None],q.shape[:2]))),'f')
    idx=np.full((h,w),-1,'f')
    z=np.full_like(idx,20.)
    clay(int(w),int(h),idx.ctypes.data,z.ctypes.data,len(buf),buf.ctypes.data)
    idx=idx.round().astype(int)
    start=0
    im=np.zeros((h,w,3),'f')
    im[:]=np.linspace([63,70,80],[30,35,43],h)[:,None]
    code=np.full((h,w),-1,int)
    for pos,n,uv,ids,(rgb,mask,ramp,normal) in batches:
        y,x=np.where((idx>=start)&(idx<start+len(pos)))
        face=idx[y,x]
        j=face-start
        start+=len(pos)
        if not len(j):continue
        code[y,x]=ids[j]
        a=q[face,:,:2]
        ab=np.einsum('ij,ijk->ik',np.c_[x,y]+.5-a[:,0],np.linalg.inv(a[:,1:]-a[:,:1]))
        weights=np.c_[1-ab.sum(1),ab]
        if distance:
            weights*=scale[face,:,0]
            weights/=weights.sum(1,keepdims=True)
        def interp(q):return np.einsum('ij,ijk->ik',weights,q[j])
        texel=interp(uv)
        N=unit3(interp(n)@R)
        base=sample(rgb,texel)[:,:3]
        if mask is not None:base=tint(base,sample(mask,texel),ramp)
        if normal is not None:
            v=sample(normal,texel)*2-1
            tb=unit3(np.linalg.pinv(uv[:,1:]-uv[:,:1],rcond=1e-6)@(pos[:,1:]-pos[:,:1]))@R
            N=unit3(N*v[:,2:]+tb[j,0]*v[:,0:1]-tb[j,1]*v[:,1:2])
        sun=unit3(np.array([-.57,.71,.49]))
        light=.72*(.65+.35*np.maximum(N[:,1],0))+.39*np.maximum(N@sun,0)
        light*=.96*(.78+.22*np.minimum(1,abs(N[:,2])/.55))
        im[y,x]=display(srgb_to_linear(base)*light[:,None]*gain)
    if stats:return im,code
    pic=image(im)
    if ss>1:pic=pic.resize(size,Image.Resampling.LANCZOS)
    return pic
