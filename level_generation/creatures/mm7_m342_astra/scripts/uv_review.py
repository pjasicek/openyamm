"""Show packed triangles, and sample the saved masks and checker on the actual model."""
from regions import *
from poses import grid
folder=folder/'s2c'
uv=data['uv']
head=data['head']
v=data['v']*1000
normals=data['normals']
masks=[np.asarray(Image.open(tex/f'm342_{part}_region_mask.png'))[:,:,:3] for part in ('body','head')]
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
    from uv_sample import sample
    t,f,image,channel,y,x,view,up,right=sample(v,tri,uv,angle,center,span,w,h,tilt)
    region=np.zeros(len(t),int)
    for j,m in enumerate(masks):
        k=head[f]==j
        u,w0=np.floor(t[k]*len(m)).astype(int).T
        value=m[w0,u]
        region[k]=np.where(value.max(1)>=128,value.argmax(1)+1,0)
    checks=t*np.where(head[f],48,72)[:,None]
    pattern=np.floor(checks).astype(int).sum(1)%2
    squares=np.array([[68,101,132],[234,230,206]])[pattern]
    light=channel(.57+.57*np.maximum(normals@unit(view+up*.85-right*.64),0))[y,x]
    return image(colours[region]),image(squares*light[:,None])
plot('head')
flat=[]
checks=[]
for name,angle,center,span,pitch in [
        ('Front',0,[0,0,830],1770,0),('Back',180,[0,0,830],1770,0),('Side',90,[0,0,830],1770,0),
        ('Head',-25,[0,0,1510],428,0),('Slit and hem return',28,[0,-180,300],592,-16),
        ('Lining from below',10,[0,30,276],1080,-77)]:
    a,b=paint(angle,center,span,620,930,pitch)
    flat.append((a,name))
    checks.append((b,name))
grid(flat,3,folder/'regions.png')
legend(folder/'regions.png')
grid(checks,3,folder/'checker.png')
heads=[]
for name,angle in [('Front',0),('Side',78),('Back',180)]:
    heads.append((paint(angle,[0,0,1470],510,570,835)[1],name))
grid(heads,3,folder/'checker_head.png')
