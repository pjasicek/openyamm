"""Show packed triangles, and sample the saved masks and checker on the actual model."""
from regions import *
from sheets import grid
uv=data['uv']
head=data['head']
v=data['v']*1000
normals=data['normals']
masks=[np.asarray(Image.open(tex/f'm352_{part}_region_mask.png'))[:,:,:3] for part in ('body','head')]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
def legend(path):
    img=Image.open(path)
    page=Image.new('RGB',(img.width,img.height+48),(32,36,41))
    draw=ImageDraw.Draw(page)
    for i,(name,col) in enumerate(zip(names,colours)):
        x=15+i*img.width//4
        draw.rectangle((x,14,x+17,31),fill=tuple(col))
        draw.text((x+30,11),name,font=font,fill='#ece9e1')
    page.paste(img,(0,48))
    page.save(path)
def plot(part):
    which=head==(part=='head')
    n=1536
    canvas=Image.new('RGB',(2*n,2*n),(25,29,35))
    draw=ImageDraw.Draw(canvas)
    for a,i in zip(uv[which],ids[which]):
        t=a*[2*n,-2*n]+[0,2*n]
        draw.polygon([tuple(p) for p in t],fill=tuple(colours[i]),outline=(52,57,65),width=1)
    path=folder/f'uv_{part}.png'
    canvas.resize((n,n),Image.Resampling.LANCZOS).save(path)
    legend(path)
def paint(angle,center,span,w,h,tilt=0):
    a,p=np.radians([angle,tilt])
    view=np.array([np.sin(a)*np.cos(p),-np.cos(a)*np.cos(p),np.sin(p)])
    right=unit(np.cross([0,0,1],view))
    up=np.cross(view,right)
    xyz=(v-center)@np.column_stack([right,up,-view])*[2*h/span,-2*h/span,1]+[w,h,3000]
    def channel(x):
        buf=np.ascontiguousarray(np.dstack((xyz[tri],x)),np.float32)
        res=np.zeros((h*2,w*2),np.float32)
        z=np.full_like(res,16000)
        clay(2*w,2*h,res.ctypes.data,z.ctypes.data,len(buf),buf.ctypes.data)
        return res
    face=channel(np.broadcast_to(np.arange(1,len(tri)+1)[:,None],tri.shape)).round().astype(int)-1
    y,x=np.where(face>=0)
    f=face[y,x]
    t=np.column_stack([channel(a)[y,x] for a in uv.transpose(2,0,1)])*[1,-1]+[0,1]
    region=np.zeros(len(t),int)
    for j,m in enumerate(masks):
        k=head[f]==j
        u,w0=np.floor(t[k]*len(m)).astype(int).T
        value=m[w0,u]
        region[k]=np.where(value.max(1)>=128,value.argmax(1)+1,0)
    def image(pixels):
        rgb=np.empty((*face.shape,3),np.uint8)
        rgb[:]=[35,41,51]
        rgb[y,x]=np.clip(pixels,0,255)
        return Image.fromarray(rgb).resize((w,h),Image.Resampling.LANCZOS)
    checks=t*np.where(head[f],48,72)[:,None]
    pattern=np.floor(checks).astype(int).sum(1)%2
    squares=np.array([[68,101,132],[234,230,206]])[pattern]
    light=channel(.57+.57*np.maximum(normals@unit(view+up*.85-right*.64),0))[y,x]
    return image(colours[region]),image(squares*light[:,None])
for name in ['head','body']:plot(name)
flat=[]
checks=[]
for name,angle,center,span,pitch in [
        ('Front',0,[0,0,830],1770,0),('Back',180,[0,0,830],1770,0),('Side',90,[0,0,830],1770,0),
        ('Head',-25,[0,0,1500],418,0),('Hem returns',20,[0,-59,738],464,-29),
        ('Cuff lining',33,[286,4,974],392,-37)]:
    a,b=paint(angle,center,span,620,930,pitch)
    flat.append((name,a))
    checks.append((name,b))
grid('regions',3,flat)
legend(folder/'regions.png')
grid('checker',3,checks)
heads=[]
for name,angle in [('Front',0),('Side',78),('Back',180)]:
    heads.append((name,paint(angle,[0,0,1470],415,570,835)[1]))
grid('checker_head',3,heads)
