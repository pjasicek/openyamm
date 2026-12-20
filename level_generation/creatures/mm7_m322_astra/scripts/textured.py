"""Sample the GLB-space UVs, native linear-light ramps and preserved split normals in the stage 2 cameras."""
from details import *
from scipy.ndimage import map_coordinates
from functools import lru_cache
import io
sys.path.insert(0,str(C/'claude_shared'))
import tier_textures as tt
tex=P/'textures'
S=out/'s4'
data=np.load(W/'motion.npz')
tri=np.load(W/'tris.npz')['tri']
partnames=['body','head']
layers=np.full(len(tri),2)
uv=np.zeros((*tri.shape,2))
for i,part in enumerate(partnames):
    a=np.load(W/f'{part}_uv.npz')
    uv[a['which']]=a['uv']
    layers[a['which']]=i
uv[:,:,1]=1-uv[:,:,1]
prop=Glb(R/'assets_source/worlds/mm7/models/mm7_m322_staff.glb')
def corners(glb,p,k):
    return glb.accessor(p['attributes'][k])[glb.accessor(p['indices']).astype(int).reshape(-1,3)]
def image(glb,ref):
    idx=glb.json['textures'][ref['index']]['source']
    v=glb.json['bufferViews'][glb.json['images'][idx]['bufferView']]
    start=v.get('byteOffset',0)
    return np.array(Image.open(io.BytesIO(glb.bin[start:start+v['byteLength']])))
pole,=prop.json['meshes'][0]['primitives']
uv[len(T):]=corners(prop,pole,'TEXCOORD_0')
stick=image(prop,prop.json['materials'][pole['material']]['pbrMetallicRoughness']['baseColorTexture'])
def sample_pixels(img,coords):
    yx=(coords[:,::-1]*img.shape[:2]-.5).T
    return np.stack([map_coordinates(c,yx,order=1,mode='nearest',output='f') for c in img.transpose(2,0,1)],1)
def view(v,t,n,b,at,scale,w,h,dist=0,coords=uv,groups=layers,ss=2):
    q=project(v,b,at,dist)*[scale,scale,1]+[w/2,h/2,0]
    def field(vals): return draw(q,t,w,h,ss,vals)[0]
    group,z=draw(q,t,w,h,ss,np.broadcast_to(groups[:,None],t.shape))
    mask=z<1e5
    g=group[mask].round().astype(int)
    st=np.stack([field(u)[mask] for u in coords.transpose(2,0,1)],1)
    norm=unit(np.stack([field(u)[mask] for u in n.transpose(2,0,1)],1))
    u,down,back=b
    key=unit(-back-.41*u-.78*down)
    edge=norm@unit(.65*back+.7*u-.45*down)
    light=.65+.26*np.maximum(0,norm@key)+.08*np.maximum(0,norm@-back)+.36*np.maximum(0,edge)**2
    for s in (2,7):
        for axis in (0,1):
            for d in (-s*ss,s*ss):
                gap=(z-np.roll(z,d,axis))[mask]
                light-=np.clip(gap*.006,0,.033)*(gap<130)
    def draw_image(maps,ramps=None,flat=False):
        pixels=np.empty((len(st),3),'f')
        for i,art in enumerate(maps):
            m=g==i
            if not m.any():continue
            base=sample_pixels(art[0],st[m])[:,:3]
            if ramps and len(art)>1:
                weight=sample_pixels(art[1],st[m])/255
                base=255*tt.apply(base/255,weight,ramps[i])
            pixels[m]=base
        if not flat:pixels*=light[:,None]
        frame=np.full((*mask.shape,3),[43,51,61],'uint8')
        frame[mask]=np.clip(pixels+.5,0,255)
        return Image.fromarray(frame).resize((w,h),Image.Resampling.LANCZOS)
    draw_image.samples=(mask,g,st,light)
    return draw_image
def open_view(az,at,scale,w,h,dist=0,el=0,ss=2):
    return view(V,T,N,basis(az,el),at,scale,w,h,dist,uv[:len(T)],layers[:len(T)],ss)
samples=np.load(W/'sampled.npz')
def pose(k='Standing',f=0):
    q=np.load(W/(k+'_combined.npy'),mmap_mode='r')[f]
    if k=='Look': return q,normals(q,tri)
    r=samples[k+'R'][f]
    A=(data['weights']@r.reshape(len(r),9)).reshape(-1,3,3)
    body=unit(np.einsum('nkij,nkj->nki',A[T],np.load(W/'corner.npy')))
    return q,np.vstack((body,normals(q,tri[len(T):])))
def posed(az,at,scale,w,h,dist=0,el=0,k='Standing',f=0,ss=2):
    q,n=pose(k,f)
    return view(q,tri,n,basis(az,el),at,scale,w,h,dist,ss=ss)
def maps(kind='basecolor'):
    if kind=='raw':
        from paint import receipt
        return [[np.array(Image.open(receipt(part)['base_color']).convert('RGB'))] for part in partnames]+[[stick]]
    return [[np.array(Image.open(tex/f'{p}_{k}.png')) for k in (kind,'region_mask')]
             for p in partnames]+[[stick]]

if __name__=='__main__':
    checkers=[]
    for n in (2048,1024):
        y,x=np.mgrid[:n,:n]
        checkers.append([np.where(((x//24+y//24)%2)[:,:,None],[178,210,212],[57,113,139]).astype('uint8')])
    sheet('s4/check',3,[(f'{a}°   /   24 px cells',open_view(a,at,scale,400,480)(checkers))
                       for at,scale in [([0,0,1610],1.48),([0,0,1140],.73)] for a in [0,-65,180]])
