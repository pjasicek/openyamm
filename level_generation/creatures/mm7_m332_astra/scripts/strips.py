"""Clay contact sheets. Comparisons use the same camera and light for each actor."""
from motion import *
from clay import Image,ImageDraw,ImageFont,clay,shade
from sheets import grid,actor
from clay import photo
bg=(32,38,47)
def title(im,text,pt=(10,6),size=16,col=(229,223,204)):
    ImageDraw.Draw(im).text(pt,text,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size),fill=col)
def render(v,tri,a,w,h,span=1900,center=(0,0,842),dist=0,ours=False):
    # Two samples per axis, perspective from the viewer's eye for the player plates.
    a=np.radians(a)
    u=np.array([np.cos(a),np.sin(a),0])
    front=np.cross(u,Z)
    if dist:front=unit(front*dist+Z*(1500-center[2]))
    basis=np.array([u,np.cross(front,u),front]).T
    q=(v-center)@basis
    s=h*2/span
    if dist:s=s*norm(front*dist)/(norm((np.array(center)-[0,0,1500]))**2+dist**2)**.5*dist/(dist-q[:,2])
    proj=np.stack([w+s*q[:,0],h-s*q[:,1],5000-q[:,2]],1)
    p0,p1,p2=v[tri].transpose(1,0,2)
    raw=unit(np.cross(p1-p0,p2-p0))
    n=np.zeros_like(v)
    for k in range(3):np.add.at(n,tri[:,k],raw)
    n=unit(n)@basis
    g=76+141*np.maximum(n@unit(np.array([-.57,.86,.61])),0)+63*np.maximum(n@unit(np.array([.74,.33,-.57])),0)**3
    g=g[tri]
    if ours:g*=np.sqrt(shade/.4)
    buf=np.ascontiguousarray(np.dstack((proj[tri],g)),np.float32)
    img=np.zeros((h*2,w*2),np.float32)
    z=np.full_like(img,16000)
    clay(2*w,2*h,img.ctypes.data,z.ctypes.data,len(buf),buf.ctypes.data)
    for d in (4,-4):
        for axis in (0,1):
            gap=z-np.roll(z,d,axis)
            img-=np.clip(gap*.44,0,9)*(gap<210)
    rgb=np.empty((*img.shape,3),np.uint8)
    rgb[:]=bg
    if not dist:
        row=round(h+2*h*center[2]/span)
        rgb[row:]=[44,51,60]
        rgb[row:row+2]=[81,89,93]
    keep=z<15000
    rgb[keep]=np.clip(img[keep,None]*[1,.988,.97],0,255)
    return Image.fromarray(rgb).resize((w,h),Image.Resampling.LANCZOS)
def page(name,rows,labels,rowh=32):
    w,h=rows[0][0].size
    result=Image.new('RGB',((w+2)*len(rows[0]),(h+rowh)*len(rows)),(18,23,29))
    for j,(row,label) in enumerate(zip(rows,labels,strict=True)):
        y=(h+rowh)*j
        title(result,label,(9,y+6))
        for i,pic in enumerate(row):result.paste(pic,((w+2)*i,y+rowh))
    result.save(out/(name+'.png'))
    print(name,result.size,flush=True)
def source(n,clip,count=12,mirror=False):
    o=model(n)
    if clip=='Dead' and clip not in o.clips:clip='Death'
    frames=[]
    duration=o.clip_times(clip)[-1]
    for f in np.linspace(0,duration,count):
        v=[]
        faces=[]
        for points,tri in o.skinned_positions(o.world(o.sample(clip,f))):
            faces.extend(tri+len(v))
            v.extend(points)
        v=np.asarray(v)@C.T*1000
        if n=='lib':v[:,2]-=v[:,2].min()
        if mirror:v[:,0]*=-1
        frames.append((v,np.array(faces)[:,::-1] if mirror else np.array(faces)))
    return frames

def sequence(role,count):
    q=np.load(work/(role+'_actual.npy'),mmap_mode='r')
    return [(v.astype(float),T) for v in q[np.linspace(0,len(q)-1,count).round().astype(int)]]
def tiles(frames,role,view,w=268,h=286,dist=0,ours=False):
    images=[]
    for v,tri in frames:
        c=(0,0,865 if dist else 926)
        span=2600 if dist else 2000
        if role in ('Death','Dead'):
            # Include the donor's raised dagger and both heels in the same frame.
            span=2300
            c=(0,(v[:,1].min()+v[:,1].max())*.5,1050)
        images.append(render(v,tri,view,w,h,span,c,dist,ours))
    return images
def sprite(code,n):
    path=P.parent/f'mm7_m332/native/m332{code}{n}.png'
    im=Image.open(path).convert('RGBA')
    return im.crop(im.getchannel('A').getbbox())
def native(role,view,width,height,count):
    code=dict(Standing='sa',Walking='wabcdefgh',Jog='wabcdefgh',Hit='nabcdef',
              Death='dabcd',Dead='dd',Fidget='fabcd')[role]
    n={0:0,90:2,180:4}[view] if code[0] in 'swn' else 0
    seq=[sprite(code[0]+c,n) for c in code[1:]]
    scale=min((height-29)/sprite('sa',0).height,(width-6)/max(pic.width for pic in seq),
              (height-19)/max(pic.height for pic in seq))
    row=[]
    for j in np.linspace(0,len(seq)-1,count).round().astype(int):
        im=seq[j]
        tile=Image.new('RGB',(width,height),bg)
        im=im.resize(tuple(round(scale*i) for i in im.size),Image.Resampling.NEAREST)
        if view==90 and n==2:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        tile.paste(im,((width-im.width)//2,height-im.height-12),im)
        row.append(tile)
    return row
def strips(role):
    donor,clip=casts['Death' if role=='Dead' else role][0].split()
    count=7
    a=source(donor,clip,count,mirror=role=='Fidget')
    if role=='Dead':a=[a[-1]]*count
    ours=sequence(role,count)
    w=292 if role in ('Hit','Death','Dead','Jog') else 229
    h=299
    rows=[native(role,0,w,h,count)]
    labels=[role+'     /     MM7 native'+(' walk' if role=='Jog' else '')]
    a0=90 if role in ('Jog','Walking','Death','Dead') else 0
    rows.append(tiles(a,role,a0,w,h))
    labels.append(f'MM9     /     {donor} {clip}'+('   reflected X' if role=='Fidget' else '')+('     /     profile' if a0 else '     /     front')+'     /     equal phase')
    for angle in ([90,0,180] if a0 else [0,-90,180]):
        rows.append(tiles(ours,role,angle,w,h,ours=True))
        labels.append(f'Elf     /     {role}    {roles[role]/30:.3f} s     /     '+{0:'Front',90:'Left',-90:'Right',180:'Back'}[angle])
    page('S2_'+role,rows,labels)

def fallen():
    v=sequence('Dead',1)[0][0]
    c=(100,907,145)
    panels=[]
    for a in range(0,360,40):
        panels.append((f'{a}°    /    4 m    /    eye 1.5 m',render(v,T,a,481,290,2440,c,4000,True)))
    grid('S2_party',3,panels)
    panels=[]
    f=np.load(work/'Death_actual.npy',mmap_mode='r')
    for i in [31,40,47,66]:
        v=f[i]
        mid=[(v[:,j].min()+v[:,j].max())*.5 for j in range(3)]
        panels.append((f'Death   /   {i/60:.3f} s' if i!=66 else 'Dead   /   overhead',photo(v,0,700,683,mid,1980,89.999)[0]))
    grid('S2_overhead',2,panels)

def lineup():
    base=P.parents[2]/'assets_source/worlds'
    data={}
    for name,file in [('MM6 man','mm6_pman_v2'),('MM6 woman','mm6_pfem'),('MM7 m352','mm7_m352'),
                      ('Previous m332','mm7_m332')]:
        data[name]=actor(base/file[:3]/'models'/(file+'.glb'))
    data['Elf']=sequence('Standing',1)[0]
    panels=[]
    for a in [0,180]:
        for label,(v,t) in data.items():
            height=np.ptp(v[:,2])
            panels.append((f'{label}   /   {height/1000:.3f} m',photo(v,a,350,792,(0,0,927),1912,mesh=t)[0]))
    grid('S2_lineup',5,panels)
    grid('lineup',5,panels[:5])

def details():
    poses=[('Standing',0),('Walking',14),('Jog',20),('Hit',8),('Fidget',65),('Fidget',122)]
    panels=[]
    for angle in [0,-94,-157]:
        for role,i in poses:
            q=np.load(work/(role+'_actual.npy'),mmap_mode='r')[i]
            c=q[dagger].mean(0)
            panels.append((f'{role}   /   {i/2:g}   /   {angle}°',photo(q,angle,313,412,c,707)[0]))
    grid('S2_sheath',6,panels)
    panels=[]
    for role,i in [('Standing',0),('Fidget',81),('Jog',23)]:
        q=np.load(work/(role+'_actual.npy'),mmap_mode='r')[i]
        for j,(start,end,rows) in enumerate(armspec):
            c=q[rows[-1]].mean(0)
            c=.52*c+.48*q[np.asarray(paths[5*j+2][-1])].mean(0)
            for a in [38,119]:
                pic=photo(q,(1-2*j)*a,381,420,c,341,10,mask=T.min(1)>=start if j==1 else T.max(1)<end)[0]
                panels.append((role+'    /    '+('Right' if j else 'Left')+f'    /    {a}°',pic))
    grid('S2_wrists',4,panels)
    q=np.load(work/'Look_skin.npy',mmap_mode='r')
    rows=json.loads((work/'angles.json').read_text())
    panels=[]
    for role,frame in [('Standing',0.),('Walking',21.)]:
        for yaw,pitch in [(-45,25),(45,-25),(-60,35),(60,-35)]:
            v=q[rows.index([role,frame,yaw,pitch])]
            c=v[sections['tail'][3]].mean(0)-Z*87
            for angle in [-136,144]:
                panels.append((f'{role}  {frame:g}    /   {yaw}°   {pitch}°',photo(v,angle,398,394,c,580,11)[0]))
    grid('S2_turn',4,panels)

if __name__=='__main__':
    for role in sys.argv[1:] or [*roles,'fallen','lineup','details']:
        if role in roles:strips(role)
        else:globals()[role]()
