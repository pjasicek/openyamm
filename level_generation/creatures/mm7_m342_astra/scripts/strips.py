"""Clay contact sheets and videos. Comparisons use the same camera and light for each actor."""
from motion import *
from clay import Image,ImageDraw,ImageFont,clay,bind
shade=bind[1]
import subprocess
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
    if ours:g*=np.sqrt(shade/.48)*bind[2]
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

def sprite(code,n):
    path=P.parent/f'mm7_m342/native/m342{code}{n}.png'
    im=Image.open(path).convert('RGBA')
    return im.crop(im.getchannel('A').getbbox())
def native(role,view,width,height):
    code=dict(Standing='sa',Walking='wabcdefgh',Jog='wabcdefgh',Hit='nabcdef',
              Death='dabcd',Dead='dd',Fidget='fabcd')[role]
    n={0:0,90:2,180:4}[view] if code[0] in 'swn' else 0
    seq=[sprite(code[0]+c,n) for c in code[1:]]
    scale=min((height-29)/sprite('sa',0).height,(width-6)/max(pic.width for pic in seq),
              (height-19)/max(pic.height for pic in seq))
    row=[]
    for j in np.linspace(0,len(seq)-1,12).round().astype(int):
        im=seq[j]
        tile=Image.new('RGB',(width,height),bg)
        im=im.resize(tuple(round(scale*i) for i in im.size),Image.Resampling.NEAREST)
        if view==90 and n==2:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        tile.paste(im,((width-im.width)//2,height-im.height-12),im)
        row.append(tile)
    return row
def video(role):
    rotation=role=='Turntable'
    seq=np.load(work/(('Standing' if rotation else role)+'_actual.npy'),mmap_mode='r')
    total=150 if rotation else roles[role]
    frames=work/'frames'
    frames.mkdir(exist_ok=True)
    for j in range(total):
        pos=seq[0 if rotation else 2*j].astype(float)
        im=Image.new('RGB',(1280,720),bg)
        for k,a in enumerate([360*j/total,360*j/total+90] if rotation else [0,90]):
            y=(pos[:,1].min()+pos[:,1].max())/2 if role in ('Death','Dead') else 0
            tile=render(pos,T,a,640,660,2140 if role in ("Death","Dead") else 2010,(0,y,840),0,True)
            im.paste(tile,(k*640,52))
            title(im,('Astra    /    M342    /    '+role if k==0 else f'{j/30:.2f} s    /    30 fps')+f'    /    {a:.0f}°',(k*640+20,15),20)
        im.save(frames/f'{j:03}.png',compress_level=1)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-framerate','30','-i',str(frames/'%03d.png'),
        '-frames:v',str(total),'-c:v','libx264','-threads','3','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',
        str(out/(role+'.mp4'))],check=True,timeout=140)
    for j in range(total):(frames/f'{j:03}.png').unlink()
    print(role,'video',total,flush=True)

def audition():
    for role,choices in casts.items():
        for j,name in enumerate(choices):
            frames=[]
            for t in np.linspace(0,1,12):
                x,r=fit(role,t,j,True)
                q=skin(x,r)
                q[:,2]-=q[:,2].min()
                frames.append(q)
            np.save(work/f'{role}{j}_try.npy',frames)
        old=source('old',role)
        np.savez(work/(role+'_old.npz'),v=[v for v,t in old],tri=old[0][1])
        print('auditioned',role,flush=True)
def strips(role):
    key={'Walk2':'Walking','Dead':'Death'}.get(role,role)
    old=np.load(work/(key+'_old.npz'))
    ours=np.load(work/(role+'_actual.npy'),mmap_mode='r')
    takes=[np.load(work/f'{key}{j}_try.npy') for j in range(2)]
    rows=[]
    labels=[]
    views=[0,90]+([180] if key in ['Standing','Walking','Jog'] else [])
    for a in views:
        w,h=(163,161) if key=='Death' else (132,164)
        rows.append(native('Walking' if role=='Walk2' else role,a,w,h))
        labels.append(f'{role}    /    {a}°    /    native'+('    (single direction)' if role in ('Death','Dead','Fidget') else ''))
        samples=[(label,seq,T) for label,seq in zip(casts[key],takes)]
        samples.append(('installed',old['v'],old['tri']))
        if role in ('Hit','Jog'):
            samples.append(('Astra stage 2',np.load(work/'s2'/(role+'_actual.npy')),T))
        samples.append(('Astra stage 2b',ours,T))
        for label,seq,mesh in samples:
            if role=='Dead':seq=seq[-1:]
            tiles=[]
            for f in np.linspace(0,len(seq)-1,12).round().astype(int):
                v=seq[f].astype(float)
                y=np.ptp(v[:,1])*.5+v[:,1].min() if key=='Death' else 0
                tiles.append(render(v,mesh,a,w,h,2190 if key=='Death' else 2010,(0,y,840),5000,mesh is T))
            rows.append(tiles)
            labels.append(f'{a}°    /    {label}    /    5 m')
    page(role,rows,labels,26)
def fallen(role):
    seq=np.load(work/(role+'_actual.npy'),mmap_mode='r')
    for dist in [3,4,5]:
        rows=[]
        labels=[]
        for f in ([32,47,63,82,108] if role=='Death' else [0]):
            q=seq[f].astype(float)
            center=(0,(q[:,1].min()+q[:,1].max())/2,np.max(q[:,2])*.46)
            rows.append([render(q,T,a,220,210,2700*dist/4,center,dist*1000,True) for a in range(0,360,40)])
            labels.append(f'{role}    /    {f/60:.2f} s    /    {dist} m    /    eye at 1.50 m    /    0° to 320° in steps of 40°')
        page(f'{role}_{dist}m',rows,labels)
def details():
    from clay import photo
    from poses import grid
    standing=np.load(work/'Standing_actual.npy')[0].astype(float)
    company=[]
    for name in ['mm6_pfem','mm6_fmp','mm6_dru1','mm7_m352','mm7_m342','Astra']:
        own=name=='Astra'
        file=np.load(work/(('mm7_m342' if own else name)+'.npz'))
        q=standing if own else file['v'].copy()
        scale=float(file['scale'])
        q=(q-[0,0,min(q[:,2])])*scale/1000
        pic=photo(q,0,263,540,(0,0,97),204,mesh=T if own else file['tri'])[0]
        company.append((pic,f"{name}     {q[:,2].max():.2f}"))
    grid(company,6,out/'lineup.png')
    samples=[]
    rows=json.loads((work/'Fidget_contacts.json').read_text())
    j=np.argmin([r['gap'] for r in rows])
    for name,i,a,c,z in [('Fidget',j,0,(0,-260,1070),385),('Fidget',j,45,(0,-260,1070),385),
                          ('Hit',15,0,(0,110,1280),1250),('Death',37,0,(0,550,1330),1320)]:
        q=np.load(work/(name+'_actual.npy'),mmap_mode='r')[i].astype(float)
        samples.append((render(q,T,a,608,426,z,c,0,True),f'{name}    /    {i/60:.3f} s    /    {a}°'))
    grid(samples,2,out/'gesture.png')
if __name__=='__main__':
    if 'audition' in sys.argv:audition()
    elif 'video' in sys.argv:
        for role in sys.argv[2:] or [*roles,'Turntable']:video(role)
    else:
        details()
        for role in sys.argv[1:] or roles:
            strips(role)
            if role in ('Death','Dead'):fallen(role)
