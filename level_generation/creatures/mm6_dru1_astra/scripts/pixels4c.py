"""Centre-sampled perspective proof of the delivered GLB, using the local desktop cook's BC7 levels."""
from frozen import *
from studio import img, linear, srgb, ramp
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import struct
job=w/'s4c'
proof=out/'s4c'
target=P/'export/mm6_dru1_astra.glb'
backup=target.with_name(P.name+'_v2.glb')
fit=np.load(w/'s4b/surface.npz')
lookup=cKDTree(fit['v'])
def cooked(key):
    if isinstance(key,Path):return key
    return job/key/'cooked/worlds/mm6/models/mm6_dru1.glb'

def decode(path):
    data=path.read_bytes()
    h=struct.unpack_from('<8s14Q',data)
    assert h[:2]==(b'OYTEX001',3) and h[2] in (1,3) and len(data)==120+h[11]
    mode,codec=('RGB',(5,'BC5')) if h[2]==3 else ('RGBA',(7,'BC7'))
    raw=C.create_string_buffer(h[9])
    zstd=C.CDLL('libzstd.so.1')
    assert zstd.ZSTD_decompress(raw,h[9],data[120:],h[11])==h[9]
    x,y=h[5:7]
    start=0
    levels=[]
    for i in range(h[7]):
        end=start+((x+3)//4)*((y+3)//4)*16
        levels.append(np.array(Image.frombytes(mode,(x,y),raw[start:end],'bcn',codec))[:,:,:3])
        start=end
        x,y=max(1,x//2),max(1,y//2)
    assert start==h[9]
    return levels

def blender(v):
    return v[:,[0,2,1]]*[1,-1,1]

def classify(t):
    labels=np.zeros(len(t),int)
    for k,key in enumerate(('Cloak','Hood')):
        a,b=np.array(section[key]).reshape(2,-1)
        if k==0:
            rail=np.array(section['rails'])
            a,b=np.r_[a,rail[:,0].ravel()],np.r_[b,rail[:,1].ravel()]
        outer,inner=np.isin(t,a),np.isin(t,b)
        labels[outer.all(1)]=1+3*k
        labels[inner.all(1)]=2+3*k
        labels[(outer|inner).all(1)&outer.any(1)&inner.any(1)]=3+3*k
    arch=np.array(section["arch"])
    hood=np.r_[np.ravel(section["Hood"]),arch.ravel()]
    extra=np.isin(t,hood).all(1)&(labels==0)
    for i,side in enumerate((0,2)):
        one=np.r_[np.ravel(section["Hood"][i]),arch[:,:,side].ravel()]
        labels[extra&np.isin(t,one).all(1)]=4+i
    labels[extra&(labels==0)]=6
    return labels

def geometry(g,pr):
    attr={k:g.accessor(x) for k,x in pr['attributes'].items()}
    t=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    err,v=lookup.query(blender(attr['POSITION']))
    if err.max()>1e-6:
        table=cKDTree(fit['v']+np.load(job/'offset.npy'))
        err,v=table.query(blender(attr['POSITION']))
    assert err.max()<1e-6
    return attr,t,v

def sample(mips,uv,lod):
    # Bilinear, with interpolation between mip levels. UV wraps as in the GLB.
    lod=np.clip(lod,0,len(mips)-1)
    result=np.zeros((len(lod),3))
    for k,m in enumerate(mips):
        use=np.abs(lod-k)<1
        if not use.any():continue
        pos=uv[use]*m.shape[1::-1]-.5
        a=np.floor(pos).astype(int)
        f=pos-a
        x,y=(a%m.shape[1::-1]).T
        r,s=((a+1)%m.shape[1::-1]).T
        u,v=f[:,0,None],f[:,1,None]
        c=(1-v)*((1-u)*m[y,x]+u*m[y,r])+v*((1-u)*m[s,x]+u*m[s,r])
        result[use]+=c*(1-abs(lod[use,None]-k))
    return result

def project(v,n,distance,angle):
    if distance=='tour':
        # Isolated tier A on the right, from after_v2/tour.yml. Eye relative to actor feet.
        theta=3.358990865-np.pi
        delta=theta-np.radians(12)
        side,deep=np.array([[np.sin(theta),-np.cos(theta)],[np.cos(theta),np.sin(theta)]])@[319,-104]
        pitch=.02
        right=np.array([np.cos(delta),np.sin(delta),0])
        forward=np.array([-np.sin(delta),np.cos(delta),0])
        at=(-side*right-deep*forward+[0,0,172.5])/110.4
    else:
        theta=np.radians(angle)
        right=np.array([np.cos(theta),np.sin(theta),0])
        forward=np.array([-np.sin(theta),np.cos(theta),0])
        at=np.array([0,0,1.52])-distance*forward
        pitch=np.arctan2(1.52-.843,distance)
    down=-np.sin(pitch)*forward-[0,0,np.cos(pitch)]
    axes=np.array([right,down,np.cross(right,down)])
    p=(v-at)@axes.T
    assert p[:,2].min()>0
    p[:,:2]=[800,450]+(450*np.sqrt(3))*p[:,:2]/p[:,2,None]
    return p,n@axes.T

class Scene:
    def __init__(self,key,level,tier=0):
        path=cooked(key)
        g=self.g=Glb(path)
        self.model=Model(g)
        self.parts=[]
        for i,pr in enumerate(g.json['meshes'][level]['primitives']):
            attr,t,ids=geometry(g,pr)
            mappings=pr['extensions']['KHR_materials_variants']['mappings']
            ref,=[m['material'] for m in mappings if tier in m['variants']]
            mat=g.json['materials'][ref]
            def chain(ref):
                return decode(path.parent/g.json['images'][g.json['textures'][ref['index']]['source']]['uri'])
            maps=chain(mat['pbrMetallicRoughness']['baseColorTexture'])
            ext=mat['extras']
            mask=chain(ext['openyamm_region_mask']) if 'openyamm_region_mask' in ext else []
            self.parts.append((attr,t,ids,maps,mask,ext))
        self.faces=np.vstack([ids[t] for a,t,ids,*_ in self.parts])
        self.labels=classify(self.faces)
        self.splits=np.cumsum([len(part[1]) for part in self.parts])
    def pose(self,clip,frame):
        model=self.model
        skin=model.world(model.sample(clip,frame/60))[model.joints]@model.inverse_binds
        vs=[];ns=[];ts=[];uvs=[]
        for a,t,ids,*_ in self.parts:
            b=np.einsum('vk,vkij->vij',a['WEIGHTS_0'],skin[a['JOINTS_0'].astype(int)])[:,:3]
            v=np.einsum('vij,vj->vi',b,np.c_[a['POSITION'],np.ones(len(ids))])
            n=np.einsum('vij,vj->vi',b[:,:,:3],a['NORMAL'])
            ts.append(t+sum(map(len,vs)))
            vs.append(blender(v))
            ns.append(unit(blender(n)))
            uvs.append(a['TEXCOORD_0'][t])
        self.pose_data=np.vstack(vs),np.vstack(ns),np.vstack(ts),np.vstack(uvs)

    def render(self,distance,angle,contour=False,exposure=1.):
        v,n,t,uv=self.pose_data
        p,n=project(v,n,distance,angle)
        xyz=p[t]
        if contour:
            shell=p.copy()
            shell[:,:2]+=1.25*unit(n[:,:2])
            xyz=np.concatenate([xyz,shell[t]])
        # Snap shared endpoints to the same subpixel grid before coverage testing.
        xyz[:,:,:2]=np.round(xyz[:,:,:2]*256)/256
        xy=xyz[:,:,:2]
        mat=xy[:,1:]-xy[:,:1]
        det=np.linalg.det(mat)
        back=det>0
        z=-1/xyz[:,:,2]
        data=np.dstack([xy,z,np.broadcast_to(np.arange(1,len(xyz)+1)[:,None],z.shape)])
        data[back]=data[back,::-1]
        if contour:data[len(t):][~back[len(t):]]=0
        data=np.ascontiguousarray(data,np.float32)
        ids=np.zeros((900,1600),'f')
        depth=np.zeros_like(ids)
        draw(1600,900,ids.ctypes.data,depth.ctypes.data,len(data),data.ctypes.data)
        y,x=np.nonzero(ids)
        k=np.rint(ids[y,x]).astype(int)-1
        f=k%len(t)
        valid=det!=0
        inv=np.zeros_like(mat)
        inv[valid]=np.linalg.inv(mat[valid])
        weights=np.einsum('ij,ijk->ik',np.c_[x,y]+.5-xy[k,0],inv[k])
        a=np.c_[1-weights.sum(1),weights]*z[k]
        a/=a.sum(1)[:,None]
        coord=np.einsum('ik,ikj->ij',a,uv[f])
        # Screen gradients of the perspective-correct UV interpolant.
        bary=np.concatenate([-inv.sum(2,keepdims=True),inv],axis=2)*z[:,None,:]
        grad=np.einsum('ijk,ikl->ijl',bary[k],uv[f])-bary.sum(2)[k,:,None]*coord[:,None]
        grad/=-depth[y,x,None,None]
        color=np.zeros((len(f),3))
        lod=np.zeros(len(f))
        for i,(_,_,_,maps,mask,ext) in enumerate(self.parts):
            take=(f>=([0,*self.splits][i]))&(f<self.splits[i])
            pos=coord[take]
            span=norm(grad[take]*maps[0].shape[1::-1],axis=2).max(1)
            lvl=np.log2(np.maximum(1,span))
            lod[take]=lvl
            rgb=sample(maps,pos,lvl)
            if mask:
                m=sample(mask,pos,lvl+np.log2(len(mask[0])/len(maps[0])))
                rgb=ramp(rgb[:,None],m[:,None],ext['openyamm_region_ramps'])[:,0]
            color[take]=rgb
        normal=unit(np.einsum('ik,ikj->ij',a,n[t[f]]))
        look=unit(np.c_[800-x-.5,450-y-.5,np.full(len(f),-450*np.sqrt(3))])
        edge=np.minimum(1,abs((normal*look).sum(1))/.55)
        shade=(.58+.42*np.maximum(0,normal@unit(np.array([-.45,-.66,-.75]))))*(.35+.65*edge**2*(3-2*edge))
        shade[k>=len(t)]=.18
        rgb=np.rint(srgb(linear(color/255.)*shade[:,None]*exposure)*255).clip(0,255).astype('uint8')
        world=[255,0,255]
        rgb[back[k]&(k<len(t))]=world
        pixels=np.full((900,1600,3),world,'uint8')
        pixels[y,x]=rgb
        labels=np.zeros((900,1600),'i')
        labels[y,x]=self.labels[f]
        self.trace=(x,y,k,f,lod,color,coord,edge)
        return pixels,labels
