"""Sorcerer review using the cleric's matte engine-light terms and linear tier ramps."""
from plates import *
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
def old(name,tier):
    rootdir=root/'assets_source/worlds/mm6/models'
    stem='mm6_'+name
    shaft=None
    for part in [stem,stem+('_staff_astra' if name=='cle' else '_staff')]:
        g=Glb(rootdir/(part+'.glb'))
        model=Model(g)
        pose=model.world(model.sample('Standing',0) if model.clips else {})
        nodes=g.json['nodes']
        node,=[n for n in nodes if 'mesh' in n]
        mesh=g.json['meshes'][node['mesh']]
        if part==stem:
            shaft=pose[next(i for i,n in enumerate(nodes) if n.get('name') in ('Staff','B_Staff'))]
        for (v,t),p,skin in zip(model.skinned_positions(pose),mesh['primitives'],model.primitives):
            a=p['attributes']
            n=g.accessor(a['NORMAL'])
            if part!=stem:
                v=v@shaft[:3,:3].T+shaft[:3,3]
                n=n@shaft[:3,:3].T
            else:
                r=(pose[model.joints]@model.inverse_binds)[:,:3,:3]
                n=np.einsum('vk,vkij,vj->vi',skin['weights'],r[skin['joints']],n)
            ix=p['material']
            if ext in p.get('extensions',{}):
                ix=next(m['material'] for m in p['extensions'][ext]['mappings'] if tier in m['variants'])
            mat=g.json['materials'][ix]
            col=read(g,mat['pbrMetallicRoughness']['baseColorTexture'])
            extras=mat.get('extras',{})
            mask=extras.get('openyamm_region_mask')
            yield v[t]@C.T*1000,n[t]@C.T,g.accessor(a['TEXCOORD_0'])[t],np.zeros(len(t),int),(
                col,read(g,mask) if mask else None,extras.get('openyamm_region_ramps'),None)
@functools.lru_cache(maxsize=15)
def textures(part,tier):
    def get(label):return np.array(Image.open(tex/f'sor1_{part}_{label}.png'))
    if tier in ('raw','guide') and part!='staff':
        if tier=='raw':a=np.array(Image.open(work/(part+'_draw.png')))
        else:a=read(Glb(work/(part+'.glb')),dict(index=0))
        return a,None,None,None
    ramps=json.loads((tex/'sor1_ramps.json').read_text())['materials']
    ramp=next(p for p in ramps if p['name']==part)['ramps']['sor1_'+tier]
    return get('basecolor'),get('region_mask'),ramp,get('normal')
corner=np.load(work/'corners.npz')['normals']
staff=np.load(work/'staff_uv.npz')
def parts(g,tier='c',mode='all'):
    v=skinning(g)
    m=np.einsum('nk,nkij->nij',weight,g[joints,:3,:3])
    for part in ['body','head','staff']:
        if part=='staff':
            if mode!='all' and mode!='staff' or tier in ('raw','guide'):continue
            u=staff['uv']
            pole=g[index['B_Staff']]@bind[index['B_Staff']]
            points=apply(pole,wood[pfaces])
            n=staff['normals']@pole[:3,:3].T
            ix=np.arange(len(pfaces))+len(tri)
        else:
            if mode=='staff' or mode=='head' and part!='head':continue
            data=np.load(work/(part+'_uv.npz'))
            ix=data['which']
            sel=np.ones(len(ix),bool)
            if mode=='lining':sel=np.isin(tags[ix],['Lining','Hem'])
            if mode=='throat':sel=~np.isin(tags[ix],['Collar','Brocade'])
            u=data['uv'][sel]
            ix=ix[sel]
            points=v[tri[ix]]
            n=np.einsum('nfij,nfj->nfi',m[tri[ix]],corner[ix])
        yield points,n,u*[1,-1]+[0,1],ix,textures(part,tier)
def sample(img,uv):
    xy=(uv*img.shape[1::-1]-.5).T[::-1]
    return np.stack([map_coordinates(c,xy,order=1,mode='nearest',output=np.float32) for c in img.transpose(2,0,1)],1)/255
def display(a):
    p=a.max(-1)
    a*=np.minimum(1,(.8+.2*(1-np.exp(-np.maximum(p-.8,0)/.2)))/np.maximum(p,.001))[...,None]
    return 255*linear_to_srgb(a)
def render3(batches,angle=0,size=(590,900),span=1940,center=(0,0,866),distance=0,tilt=0,gain=1.,stats=False,ss=1):
    w,h=np.array(size)*ss
    R=turn(Z,angle)@turn(X,-tilt)@C
    batches=list(batches)
    t=np.concatenate([b[0] for b in batches])
    q=(t-center)@R
    scale=1 if not distance else 1/np.maximum(.05,1-q[:,:,2:]/distance)
    q[:,:,:2]=[w/2,h/2]+q[:,:,:2]*[1,-1]*(h/span)*scale
    q[:,:,2]=5-q[:,:,2]*.001
    buf=np.ascontiguousarray(np.dstack((q,np.broadcast_to(np.arange(len(q))[:,None],q.shape[:2]))),'f')
    idx=np.full((h,w),-1,'f')
    z=np.full_like(idx,20.)
    draw(int(w),int(h),idx.ctypes.data,z.ctypes.data,len(buf),buf.ctypes.data)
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
            tb=unit3(np.linalg.inv(uv[:,1:]-uv[:,:1])@(pos[:,1:]-pos[:,:1]))@R
            N=unit3(N*v[:,2:]+tb[j,0]*v[:,0:1]-tb[j,1]*v[:,1:2])
        sun=unit(np.array([-.57,.71,.49]))
        light=.72*(.65+.35*np.maximum(N[:,1],0))+.39*np.maximum(N@sun,0)
        light*=.96*(.78+.22*np.minimum(1,abs(N[:,2])/.55))
        im[y,x]=display(srgb_to_linear(base)*light[:,None]*gain)
    if stats:return im,code
    pic=image(im)
    if ss>1:pic=pic.resize(size,Image.Resampling.LANCZOS)
    return pic
if __name__=='__main__':
    for name in ['sor1','cle','pmn2']:
        render3(old(name,2)).save(work/(name+'_day.png'))
