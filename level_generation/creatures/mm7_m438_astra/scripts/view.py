"""Read back both GLBs. CPU projection with the shared spider triangle rasterizer and back-face culling."""
from mesh import *
from scipy.spatial.transform import Rotation
from PIL import Image,ImageDraw,ImageFont
import ctypes
from functools import lru_cache
def turn(yaw,pitch):
    R=Rotation.from_euler('YX',[yaw,-pitch],degrees=True)
    return R.as_matrix(),Rotation.from_rotvec(.5*R.as_rotvec()).as_matrix()
raster=ctypes.CDLL(str(W/'raster.so')).projectFaces
raster.argtypes=[ctypes.c_int,ctypes.c_int]+[ctypes.c_void_p]*5+[ctypes.c_bool]
raster.restype=None
bg=(41,50,62)
cream=(232,230,216)
gold=(242,182,106)
def draw(im,x,y,s,size=15,color=cream):
    ImageDraw.Draw(im).text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size),fill=color)
@lru_cache(None)
def texture(model,i,tier):
    import io
    def pixels(key):
        img=model.j['images'][model.j['textures'][key['index']]['source']]
        view=model.j['bufferViews'][img['bufferView']]
        off=view.get('byteOffset',0)
        return np.asarray(Image.open(io.BytesIO(model.b[off:off+view['byteLength']])))
    mat=model.j['materials'][i+(tier if model==g else 0)]
    rgb=(pixels(mat['pbrMetallicRoughness']['baseColorTexture'])/np.float32(255))**2.2
    if 'extras' in mat:
        meta=mat['extras'];r=meta['openyamm_region_ramps'][0]
        lo,hi=r['range']
        w=pixels(meta['openyamm_region_mask'])/np.float32(255)
        if len(w)!=len(rgb):w=w.repeat(2,0).repeat(2,1)
        luma=(rgb@np.array([.2126,.7152,.0722],'f')-lo)/(hi-lo)
        for k,ramp in enumerate(np.array(r['colors']).T):
            rgb[:,:,k]+=w*(np.interp(luma,np.linspace(0,1,16),ramp)-rgb[:,:,k])
    return rgb
def sample(ids,q,tier):
    co=np.empty((len(q),3),'f')
    for model,attr,offset,actor in [(g,a,0,ids<len(f)),(prop,b,len(f),ids>=len(f))]:
        for mat in np.unique(attr['mat']):
            sub=np.flatnonzero(actor)
            sub=sub[attr['mat'][ids[sub]-offset]==mat]
            if not len(sub):continue
            t=texture(model,mat,tier)
            uv=np.einsum('ij,ijk->ik',q[sub],attr['uv'][ids[sub]-offset])
            u,v=np.clip(uv*len(t),0,len(t)-1).astype(int).T
            co[sub]=t[v,u]
    return co
def render(mesh,az=0,el=0,center=(0,0,.91),span=2.,size=410,w=None,dist=None,mode='clay',aa=1,mask=None,faces=None,tier=0):
    v,nor=mesh
    w=w or size
    rot=Rotation.from_euler('ZX',[az,el],degrees=True).as_matrix()
    # Right, up, away from eye
    basis=rot[:,[0,2,1]]
    v=(v-center)@basis;no=nor@basis
    S=max(w,size)*aa
    p=v.copy()
    p[:,2]+=dist or 32.
    if dist:p[:,:2]*=dist/p[:,2:]
    p[:,:2]=p[:,:2]*[size*aa/span,-size*aa/span]+S/2
    p=np.ascontiguousarray(p,'f8')
    ids=np.full((S,S),-1,'i4');bc=np.zeros((S,S,2),'f4');z=np.zeros((S,S),'f4')
    if faces is None:faces=tri if mask is None else tri[mask[tri].all(1)]
    raster(S,len(faces),*[x.ctypes.data for x in (faces,p,ids,bc,z)],False)
    sel=ids>=0
    img=np.full((S,S,3),bg,np.uint8)
    F=faces[ids[sel]]
    q=bc[sel];q=np.c_[q,1-q.sum(1)]
    N=unit(np.einsum('ij,ijk->ik',q,no[F]))
    co=np.array([.42,.42,.42]) if mode=='stone' else np.einsum('ij,ijk->ik',q,colors[F])
    if textured and mode=='clay':
        ix=ids[sel] if mask is None else np.flatnonzero(mask[tri].all(1))[ids[sel]]
        co=sample(ix,q,tier)
    if mode=='sil':co[:]=[.85,.85,.85]
    key=np.maximum(0,N@unit(np.array([.50,.74,-.62])))
    fill=np.maximum(0,N@unit(np.array([-.83,.26,-.5])))
    rim=np.maximum(0,N@unit(np.array([-.65,.4,.76])))
    light=.25+key*1.04+fill*.38+rim**3*.76+.10*N[:,1]
    rgb=(co*light[:,None])**(1/2.2)*255
    rgb+=np.maximum(0,N@unit(np.array([.33,.4,-1.])))[:,None]**24*11
    img[sel]=cream if mode=='sil' else np.clip(rgb,0,255)
    l=(S-w*aa)//2;top=(S-size*aa)//2
    result=Image.fromarray(img[top:top+size*aa,l:l+w*aa])
    return result if aa==1 else result.resize((w,size),Image.Resampling.LANCZOS)
def strip(label,steps=12,size=352):
    t,_=frames(label)
    picks=np.linspace(0,len(t)-1,steps).round().astype(int)
    if label=='Attack':picks=[0,5,9,12,13,14,15,16,17,18,19,20,23,27,36,51]
    if label=='Fidget':picks=[0,12,17,21,23,25,30,34,36,38,47,66]
    steps=len(picks)
    meshes=[pose(label,i) for i in picks]
    views=[0,-90]
    bounds=np.vstack([m[0] for m in meshes])
    center=(bounds.max(0)+bounds.min(0))/2
    extent=np.ptp(bounds,axis=0)+.105
    span=max(1.84,extent[2]);w=max(222,int(size*max(extent[:2])/span)+2)
    im=Image.new('RGB',(w*((steps+1)//2),4*(size+22)),bg)
    for j,(i,mesh) in enumerate(zip(picks,meshes)):
        for k,az in enumerate(views):
            view=render(mesh,az,center=center,span=span,size=size,w=w,aa=2)
            x=(j%(steps//2))*w;y=(j//(steps//2)+k*2)*(size+22)
            im.paste(view,(x,y+21))
            draw(im,x+6,y+2,f'{label}   {i:02}   {t[i]:.2f}s',13,gold if k==0 else cream)
    im.save(D/(label+'.jpg'),quality=94,subsampling=0)
if __name__=='__main__':
    mesh=pose('Standing',0)
    width=700
    im=Image.new('RGB',(5*width,925),bg)
    for i,az in enumerate([0,-45,-90,-135,180]):
        im.paste(render(mesh,az,center=(0,0,.884),span=1.84,size=925,w=width,aa=2),(i*width,0))
    im.save(D/'turn.jpg',quality=95)
    # show.py owns the three-tier portrait sheet for a textured export.
    if not textured:
        im=Image.new('RGB',(1800,460),bg)
        for i,az in enumerate([0,-38,-90,180]):
            im.paste(render(mesh,az,center=point('Standing','B_Head',0)+[0,-.02,.067],span=.31,size=460,w=450,aa=2),(i*450,0))
        im.save(D/'head.jpg',quality=96)
    for label in sys.argv[1:] or labels:
        print(label,flush=True)
        strip(label)
