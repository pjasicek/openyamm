"""Render the frozen UVs, actual 1K mask and palette ramps in the Standing pose."""
from regions import *
import clay
from strips import panel,pose,eye
from PIL import ImageDraw,ImageFont
from scipy.ndimage import map_coordinates
names=['body','head','staff']
t=clay.tri
u=np.concatenate([data['uv'],np.load(work/'staff_uv.npz')['uv']])
u[:,:,1]=1-u[:,:,1]
part=np.r_[data['head'].astype(int),np.full(len(t)-len(tri),2)]
dyes=json.loads((tex/'pmn2_ramps.json').read_text())['materials'][0]['ramps']
mask=np.asarray(Image.open(tex/'pmn2_region_mask.png'))[:,:,0]
base=[np.asarray(Image.open(tex/f'{n}_preview.png').convert('RGB')) for n in names]
occlusion=[np.asarray(Image.open(tex/f'bakes/{n}_ao.png').convert('L')) for n in names]
density=np.array([json.loads((review/f'{n}_quality.json').read_text())['materials'][0]['median_px_m'] for n in names])

def atlas(name):
    k=names.index(name)
    a=np.load(work/f'{name}_uv.npz')
    size=1024
    ids=np.load(work/f'{name}_faces.npy')
    if k==0:ids=ids[::2,::2]
    h,w=ids.shape
    im=Image.new('RGB',(w+24,h+84),(26,31,37))
    draw=ImageDraw.Draw(im)
    report=json.loads((review/f'{name}_quality.json').read_text())['materials'][0]
    for y,sz,label in [(9,20,name.upper()+'    /    UV layout'),(39,14,
            f"{report['atlas_pct']}% used     ·     {report['islands']} islands     ·     {density[k]} px/m     ·     {report['stretch_p90']}× stretch at p90")]:
        draw.text((14,y),label,fill='#e8dfcd',font=ImageFont.truetype('DejaVuSans.ttf',sz))
    rgb=np.round(np.array(Image.fromarray(base[k]).resize((w,h)))*.83+35).astype('uint8')
    rgb[ids<0]=[37,42,49]
    im.paste(Image.fromarray(rgb),(12,68))
    for f in a['uv']:
        p=[tuple(x) for x in f*[w,-h]+[12,h+68]]
        draw.line(p+[p[0]],fill=(41,39,42))
    im.save(review/f'uv_{name}.png')

def sample(img,uv):
    ij=(uv*img.shape[1::-1]-.5)[:,::-1].T
    return map_coordinates(img,ij,order=1,mode='nearest',output='f')

def frame(angle,w,h):
    q=pose('Standing',0)
    center=[0,0,.91]
    pic,project=clay.render(q,angle,w,h,center,2.06,eye=eye,distance=4,mask=slice(0,0))
    projected=project(q)[t]
    projected[:,:,:2]*=2
    projected[:,:,2]=-1/projected[:,:,2]
    ids=np.broadcast_to(np.arange(1,len(t)+1)[:,None],t.shape)
    p=np.ascontiguousarray(np.dstack([projected,ids]),dtype='f')
    buf=np.zeros((h*2,w*2),'f')
    z=np.full_like(buf,20.)
    clay.clay(w*2,h*2,buf.ctypes.data,z.ctypes.data,len(t),p.ctypes.data)
    y,x=np.nonzero(buf)
    f=buf[y,x].astype(int)-1
    a,b,c=projected[f].transpose(1,0,2)
    dx,dy=(np.stack([x,y],1)+.5-a[:,:2]).T
    bx,by=(b-a)[:,:2].T
    cx,cy=(c-a)[:,:2].T
    det=bx*cy-cx*by
    r,s=(dx*cy-dy*cx)/det,(dy*bx-dx*by)/det
    weights=np.column_stack([1-r-s,r,s])*projected[f,:,2]
    weights/=weights.sum(1,keepdims=True)
    uv=np.einsum('ij,ijk->ik',weights,u[f])
    a,b,c=q[t].transpose(1,0,2)
    normal=clay.unit(np.cross(b-a,c-a))
    n=np.zeros((clay.corners.max()+1,3))
    for i in range(3):np.add.at(n,clay.corners[:,i],normal)
    n=clay.unit(n)
    from tailor import polish
    polish(n,clay.corners,clay.labels,t)
    N=clay.unit(np.einsum('ij,ijk->ik',weights,n[clay.corners[f]]))
    theta=np.radians(angle)
    front=np.array([np.sin(theta),-np.cos(theta),0])
    right=np.array([np.cos(theta),np.sin(theta),0])
    key=clay.unit(front-.65*right+[0,0,.9])
    rim=clay.unit(-front+.65*right+[0,0,.55])
    raw=np.zeros_like(N)
    fade=np.zeros(len(y))
    dye=np.zeros(len(y))
    checker=np.zeros(len(y),bool)
    for k in range(3):
        at=part[f]==k
        for j in range(3):raw[at,j]=sample(base[k][:,:,j],uv[at])/255
        fade[at]=sample(occlusion[k],uv[at])/255.
        if k==0:dye[at]=sample(mask,uv[at])/255.
        grid=uv[at]*base[k].shape[1::-1]/(density[k]*.032)
        checker[at]=np.floor(grid).sum(1)%2==0
    illum=.40+.76*np.clip(N@key,0,1)+.54*np.clip(N@rim,0,1)**3+.16*np.clip(N@front,0,1)
    illum*=.46+.54*fade
    canvas=np.array(pic.resize((w*2,h*2))).copy()
    # Use the same backdrop and floor for all tiers.
    def image(rgb):
        canvas[y,x]=np.uint8(np.clip(rgb,0,255))
        return Image.fromarray(canvas).resize((w,h),Image.Resampling.LANCZOS)
    checks=image(np.where(checker[:,None],[220,223,208],[57,113,133])*illum[:,None])
    flat=image(np.array([73,84,100])+dye[:,None]*[174,98,-42])
    linear=rv.srgb_to_linear(raw)
    tiers=[]
    for name in dyes:
        ramp=dyes[name][0]
        lo,hi=ramp['range']
        stops=np.array(ramp['colors'])
        indices=np.clip((linear@rv.LUMA-lo)/(hi-lo),0,1)*15
        rgb=np.stack([np.interp(indices,np.arange(16),v) for v in stops.T],axis=1)
        mixed=linear+dye[:,None]*(rgb-linear)
        srgb=np.where(mixed<.0031308,12.92*mixed,1.055*mixed**(1/2.4)-.055)
        tiers.append(image(srgb*illum[:,None]*255))
    return checks,flat,tiers

if __name__=='__main__':
    for name in names[:2]:atlas(name)
    views=['Front','Three-quarter','Rear']
    poses=[frame(a,454,640) for a in (0,35,180)]
    panel('mask','1K region mask     /     gold changes with the tier     ·     slate stays fixed',
        [(r[1],v) for r,v in zip(poses,views)],3)
    tiers=['A    ·    801 red','B    ·    802 green','C    ·    803 blue','D    ·    violet']
    cells=[(r[2][k],name+'     /     '+v) for k,name in enumerate(tiers) for r,v in zip(poses,views)]
    for i in range(4):
        row=Image.new('RGB',(454*3,640))
        for j,(im,_) in enumerate(cells[i*3:i*3+3]):row.paste(im,(454*j,0))
        row.save(work/f'tier{i}.png')
    panel('tiers','Mage     /     local colours, baked AO and native ramps     ·     Standing',cells,3)
    panel('checker','UV check     /     32 mm squares at the median density',
          [(frame(a,650,970)[0],v) for a,v in [(0,'Front'),(180,'Rear')]],2)
