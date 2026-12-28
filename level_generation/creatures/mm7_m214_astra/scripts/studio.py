"""Sample the GLB textures and palette metadata in the clay camera."""
from render import *
from fk import G
from tier_textures import apply
from functools import lru_cache
from scipy.ndimage import map_coordinates
import io
asset=G('')
j=asset.j
@lru_cache(None)
def image(i):
    idx=j['textures'][i]['source']
    v=j['bufferViews'][j['images'][idx]['bufferView']]
    a=v['byteOffset']
    return np.asarray(Image.open(io.BytesIO(asset.b[a:a+v['byteLength']])).convert('RGB'))
def sample(im,u):
    yx=(u[:,1]*len(im)-.5,u[:,0]*im.shape[1]-.5)
    return np.stack([map_coordinates(c,yx,order=1,mode='nearest',output='f') for c in im.transpose(2,0,1)],1)
@lru_cache(None)
def geometry(lod):
    if lod==0:
        t=T
        ids=np.arange(len(V))
        head=np.isin(np.arange(len(T)),np.load(P/'work/geo_Head.npz')['tri'])
    else:
        z=np.load(P/('work/lod/'+('shadow'+str(lod-4) if lod>=4 else 'lod'+str(lod))+'.npz'))
        t=z['f']
        ids=z['src']
        head=z['head'] if lod<4 else np.zeros(len(t),'i')
    uv=np.zeros((*t.shape,2),'f')
    normal=np.zeros((len(ids),3),'f')
    mats=[]
    for i,prim in enumerate(j['meshes'][lod]['primitives']):
        f=asset.acc(prim['indices']).reshape(-1,3)
        rows=head==i
        attrs=prim['attributes']
        assert np.allclose(asset.acc(attrs['POSITION'])[f],V[ids[t[rows]]][:,:,[0,2,1]]*[1,1,-1])
        if lod>=4:continue
        uv[rows]=asset.acc(attrs['TEXCOORD_0'])[f]
        normal[t[rows]]=asset.acc(attrs['NORMAL'])[f][:,:,[0,2,1]]*[1,-1,1]
        mats.append([j['materials'][m['material']] for m in prim['extensions']['KHR_materials_variants']['mappings']])
    return t,ids,head,uv,normal,mats
def photo(v,az,w,h,center,span,el=0,ss=2,visible=None,tier=1,lod=0):
    t,ids,head,uv,normal,mats=geometry(lod)
    b=basis(az,el)
    u,down,back=b
    p=v[ids]
    q=project(p,b,center)*(h/span)+[w/2,h/2,0]
    a,c,d=q[t].transpose(1,0,2)
    face=(c[:,0]-a[:,0])*(d[:,1]-a[:,1])<(c[:,1]-a[:,1])*(d[:,0]-a[:,0])
    if visible is not None:face &= visible
    ti=np.flatnonzero(face)
    f=t[ti]
    im,z=draw(q,f,w,h,ss,np.broadcast_to(ti[:,None],f.shape))
    inside=z<1e4
    ix=im[inside].round().astype(int)
    canvas=np.broadcast_to(np.linspace((57,65,75),(99,108,119),h*ss,dtype='f')[:,None],(*z.shape,3)).copy()
    if lod>=4:
        canvas[:]=217
        canvas[inside]=42
    else:
        def plot(i):
            return draw(q,f,w,h,ss,np.broadcast_to(np.eye(3)[i],f.shape))[0][inside]
        y,x=plot(1),plot(2)
        bary=np.c_[1-y-x,y,x]
        # Rotate the bind normals with the local triangle frames. UV tangent y points up the atlas.
        def frame(v):
            a,c,d=v[t].transpose(1,0,2)
            X=unit(c-a); Z=unit(np.cross(X,d-a))
            return np.stack([X,np.cross(Z,X),Z],axis=1)
        R=frame(V[ids]).transpose(0,2,1)@frame(p)
        n=np.zeros_like(normal)
        for k in t.T:np.add.at(n,k,np.einsum('ij,ijk->ik',normal[k],R))
        n=unit(n)
        tangent=np.linalg.solve((uv[:,1:]-uv[:,:1])*[1,-1],p[t[:,1:]]-p[t[:,:1]])
        pic=np.empty((len(ix),3),'f')
        for k in range(0,len(ix),180000):
            region=slice(k,k+180000)
            ids_=ix[region]
            def interp(a):return np.einsum('ij,ijk->ik',bary[region],a)
            st=interp(uv[ids_])
            N=unit(interp(n[t[ids_]]))
            for i,tiers in enumerate(mats):
                sel=head[ids_]==i
                if not sel.any():continue
                mat=tiers[tier]
                def channel(field):return sample(image(field['index']),st[sel])/255
                bcol=channel(mat['pbrMetallicRoughness']['baseColorTexture'])
                props=mat['extras']
                base=apply(bcol,channel(props['openyamm_region_mask']),props['openyamm_region_ramps'])
                tx,ty,tz=(channel(mat['normalTexture'])*2-1).T
                U,Y=tangent[ids_[sel]].transpose(1,0,2)
                nm=N[sel]
                X=unit(U-nm*(U*nm).sum(1,keepdims=True))
                B=np.cross(nm,X)
                B*=np.sign((B*Y).sum(1,keepdims=True))
                nm=unit(X*tx[:,None]+B*ty[:,None]+nm*tz[:,None])
                key=np.maximum(0,nm@unit(-.86*back-.46*u-.71*down))
                bounce=np.maximum(0,nm@unit(.52*back+.79*u-.42*down))
                fill=np.maximum(0,nm@unit(-back+.63*u))
                lum=.42+.52*key+.35*bounce**2+.20*fill
                pic[region][sel]=base*lum[:,None]*255
        canvas[inside]=pic
        for step in (3,10,26):
            for d in (-step,step):
                for axis in (0,1):
                    gap=z-np.roll(z,d,axis)
                    canvas*=1-.027*((gap>step)&(gap<.17*h/span))[:,:,None]
    return Image.fromarray(canvas.clip(0,255).astype('u1')).resize((w,h),Image.Resampling.LANCZOS)
