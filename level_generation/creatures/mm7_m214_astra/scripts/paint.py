"""Source materials, one shared skin and native palette ramps. All grading is in sRGB."""
from surface import *
from pigment import pigment
from scipy.ndimage import distance_transform_edt
from PIL import Image
import json,sys
M=P/'work/maps'
B=P/'review/stop_b'
M.mkdir(exist_ok=True)
def fill(mask):
    return tuple(distance_transform_edt(~mask,return_distances=False,return_indices=True))
def byte(x):return np.clip(np.round(x),0,255).astype('u1')
def resize(img,n):
    return np.asarray(Image.fromarray(img).resize((n,n),Image.Resampling.LANCZOS))
def lin(a):return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a):return np.where(a<.0031308,12.92*a,1.055*a**(1/2.4)-.055)
def luma(x):return lin(x/255.)@[.2126,.7152,.0722]
def palette(p):
    return np.fromfile(P.parents[2]/f'assets_dev/worlds/mm7/textures/pal{p}.act','u1',count=768).reshape(256,3)
def bitmap(p,i):
    a=np.asarray(Image.open(P.parents[2]/f'assets_legacy/sprites_mm7_monsters_20261021/assets_dev/engine/sprites/m214sa{i}.bmp'))
    assert a.ndim==2
    return Image.fromarray(np.dstack([palette(p)[a],(a!=0).astype('u1')*255]))
def ramps():
    pal=np.stack([palette(i) for i in [215,216,217]]).astype(float)
    frames=[np.asarray(Image.open(P.parents[2]/f'assets_legacy/sprites_mm7_monsters_20261021/assets_dev/engine/sprites/m214sa{i}.bmp')) for i in range(5)]
    changed=np.ptp(pal,axis=0).max(1)>8
    tiers={s:[] for s in 'abc'}
    for channel,(lo,hi,stem) in enumerate([(104,172,'m214'),(62,104,'m214_head')]):
        m=np.asarray(Image.open(M/f'{stem}_region_mask.png'))[:,:,channel]
        b=resize(np.asarray(Image.open(M/f'{stem}_basecolor.png')),1024)
        l=luma(b[m>240])
        a,z=np.percentile(l,[1.5,98.5])
        ids=np.concatenate([f[(f>=lo)&(f<hi)&changed[f]] for f in frames])
        ids=ids[np.argsort(luma(pal[1,ids]))]
        # Select a lit midtone within the native family. The sprite includes cast shadow.
        # Keep the character's own baked lighting and texture variation around that hue.
        for k,key in enumerate('abc'):
            hue=pal[k,ids]
            if channel==1 and k!=1:
                hue=hue[np.ptp(hue,axis=1)>18]
            hue=hue[np.argsort(luma(hue))]
            loq,hiq=(.60,.91) if channel==0 else (.51,.93)
            mid=hue[int(len(hue)*loq):int(len(hue)*hiq)].mean(0)
            rgb=[]
            for j in np.linspace(a,z,16):
                value=srgb(j)/srgb(np.median(l))
                if channel==0:
                    gain=.761*value**(2.07 if value<1 else 1.30)
                    tint=mid*gain*[.99,.951,1.027][k]
                    if k==2:tint*=[.88,1.015,1.06]
                else:
                    # Straw in the sun, silver and chestnut. Keep the darker roots warm.
                    gain=1.134*value**1.32
                    tint=mid*gain*[[1.04,.95,.93],[1,1,1],[1.03,1.03,1.43]][k]
                    tint+=max(0,value-1)*np.array([[2,9,38],[0,0,0],[2,19,25]][k])
                rgb.append(np.clip(tint,0,254))
            colors=lin(np.asarray(rgb)/255)
            tiers[key].append(dict(range=[float(a),float(z)],colors=colors.round(6).tolist()))
            print(stem,key,len(l),len(ids),a,z,byte(rgb)[[1,7,14]])
    (M/'ramps.json').write_text(json.dumps(dict(palettes=[215,216,217],regions=['cloth','hair'],tiers=tiers),indent=2))
def bake(which,N,surface):
    stem='m214' if which=='Body' else 'm214_head'
    base=2048 if which=='Body' else 1024
    g=dict(np.load(P/'work/rig.npz'))
    mask,src,h=sample(which,N,surface)
    print(which,N,'mapped',len(src),'unmatched',np.isnan(h).any(1).sum())
    brush=pigment(g)
    out=np.empty((len(h),9),'f')
    for j in range(0,len(h),360000):
        z=slice(j,j+360000)
        out[z]=brush(src[z],h[z])
    # Compile a class mask without padded pixels, and nearest-covered indices for each output size.
    def place(a):
        dst=np.zeros((N,N)+a.shape[1:],a.dtype)
        dst[mask]=a
        return dst
    valid={size:resize(mask.astype('u1')*255,size)>127 for size in {1024,base}}
    refill={s:fill(v) for s,v in valid.items()}
    edge=fill(mask)
    def write(name,a,size=1024):
        img=resize(a[edge],size)[refill[size]]
        Image.fromarray(img).save(M/f'{stem}_{name}.png')
        return img
    ids=place(out[:,4].astype('u1'))
    indices=np.asarray(Image.fromarray(ids[edge]).resize((1024,1024),Image.Resampling.NEAREST))
    Image.fromarray(indices*valid[1024]).save(M/f'{stem}_material_classes.png')
    if which=='Head':
        projected=np.load(P/'work/repaint/head.npy')
        alpha=projected[:,:,4:]
        original=resize(place(byte(out[:,:3]))[edge],base)
        albedo=byte(original*(1-alpha)+projected[:,:,:3]*alpha)
        region=np.zeros_like(albedo)
        region[:,:,1]=byte(projected[:,:,3]*255)
        for name,img in [('basecolor',albedo),('region_mask',region)]:
            Image.fromarray(img[refill[base]]).save(M/f'{stem}_{name}.png')
    else:
        write('basecolor',place(byte(out[:,:3])),base)
        write('region_mask',place(byte(out[:,6:9])))
    occ=h[:,6].copy()
    skin=out[:,4]==1
    occ[skin]=1-(1-occ[skin])/3
    write('orm',place(byte(np.c_[occ*255,out[:,3],np.zeros(len(h))])))
    # Fine fibre and pore height in mm. Positive tangent Y points up the atlas.
    b=place(out[:,5])[edge]
    strength=1 if which=='Body' else .5
    ny,nx=np.gradient(b)
    if which=='Body':
        # Continue the abdominal shading normal across the narrow hollow between the ties.
        x,y,z=h[:,:3].T
        inset=skin & (abs(x)<49) & (y<-75) & (z>1110) & (z<1271)
        w=np.clip(np.minimum.reduce([(49-abs(x[inset]))/24,(z[inset]-1110)/58,(1271-z[inset])/42]),0,1)
        w=(w*w*(3-2*w))[:,None]
        assert len(w)>100 and w.max()>.99
        h[inset,3:6]=unit(h[inset,3:6]*(1-w)+w*[0,-1,.105])
    hn=place(h[:,3:6])
    detail=relief(which,mask,hn)
    detail[:,:,2]=np.maximum(.35,detail[:,:,2])
    detail[:,:,:2]*=.84
    if which=='Head':
        # The backs of the small locks share the scalp highlight at the root.
        hair=g['mats'].tolist().index('Hair')
        k=mask & (place(g['mat'][src].astype('u1'))==hair)
        detail[k]=unit(.24*detail[k]+[0,0,.76])
    detail[:,:,0]-=nx*strength
    detail[:,:,1]+=ny*strength
    norm=write('normal',byte(127.5+127.5*unit(detail)))
    print('normal xy mean',np.abs(norm[:,:,:2].astype(float)-128).mean())
    # Check UV coverage at the destination texel centres.
    q=dict(np.load(P/f'work/geo_{which}.npz'))
    face=np.full((1024,1024),-1,'i')
    for i,r,c,_ in tri_raster((q['uv']*[1,-1]+[0,1])*1024,1024,1024,0):face[r,c]=q['tri'][i]
    inside=face>=0
    weak=inside&~valid[1024]
    for j,m in enumerate(g['mats']):
        a=inside&(g['mat'][face]==j)
        if a.any():print(which,m,'centre pixels',a.sum(),'edge refill',weak[a].sum(),'weak after fill',0)
    Image.fromarray(np.where(weak[:,:,None],[255,72,46],np.where(inside[:,:,None],[86,169,143],[39,42,46])).astype('u1')).save(B/f'coverage_{which}.png')
if __name__=='__main__':
    data=prep()
    for which in sys.argv[1:] or ['Head','Body']:bake(which,4096,data)
    ramps()
