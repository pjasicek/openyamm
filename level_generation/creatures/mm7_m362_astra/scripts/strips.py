"""Clay contact sheets and videos. Comparisons use the same camera and light for each actor."""
from motion import *
from clay import Image,ImageDraw,ImageFont,clay,shade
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
def source(n,clip,count=12):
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
        frames.append((v,np.array(faces)))
    return frames

def sequence(role,count):
    q=np.load(work/(role+'_actual.npy'),mmap_mode='r')
    return [(v.astype(float),T) for v in q[np.linspace(0,len(q)-1,count).round().astype(int)]]
def tiles(frames,role,view,w=268,h=286,dist=0,ours=False):
    images=[]
    for v,tri in frames:
        c=(0,0,865 if dist else 980)
        if role in ('Death','Dead') and view==90:
            c=(0,(v[:,1].min()+v[:,1].max())*.5,865 if dist else 980)
        images.append(render(v,tri,view,w,h,2600 if dist else 2180,c,dist,ours))
    return images
def audition():
    for role,choices in casts.items():
        rows=[]
        labels=[]
        for i,cast in enumerate(choices):
            x,r=poses(role,i,8 if role=="Fidget" else 12)
            frames=[(skin(a,b),T) for a,b in zip(x,r)]
            for a in [0,90]:
                rows.append(tiles(frames,role,a,288,360,4800,True))
                labels.append(f'{role}     /     {cast} on M362     /     {a}° at 4.8 m')
        page('fidget_auditions' if role=='Fidget' else 'audition_'+role,rows,labels)
def sprite(code,n):
    path=P.parent/f'mm7_m362/native/m362{code}{n}.png'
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
def strips(role):
    donor,clip=casts['Death' if role=='Dead' else role][3 if role=='Fidget' else 0].split()
    a=source(donor,clip)
    old=source('old',role)
    if role=='Dead':
        a=[a[-1]]*12
        if role not in model('old').clips:old=[old[-1]]*12
    ours=sequence(role,12)
    rows=[]
    labels=[]
    views=[0,90,180] if role in ('Standing','Walking','Jog') else [0,90]
    for view in views:
        w=366 if role in ('Hit','Death','Dead') else 240
        h=328
        heading=f'{role}    /    '+{0:'Front',90:'Side',180:'Rear'}[view]+'    /    '
        rows.append(native(role,view,w,h))
        fallback=role in ('Death','Dead','Fidget') and view!=0
        labels.append(heading+'MM7 sprite'+('   (front only)' if fallback else '   (walk cycle)' if role=='Jog' else '')+('   (side reflected)' if view==90 and not fallback else ''))
        for label,seq in [(donor+' '+clip,a),('Installed',old),('Astra',ours)]:
            rows.append(tiles(seq,role,view,w,h,ours=seq is ours))
            labels.append(heading+label)
    page('strip_'+role,rows,labels)
    if role in ('Hit','Death','Jog'):
        rows=[tiles(s,role,0,368,410,4000,s is ours) for s in (a,ours)]
        page('player_'+role,rows,[f'{role}   /   4 m   /   {name}' for name in (donor,'Astra')])
    if role in ('Death','Dead'):
        rows=[]
        labels=[]
        for j in ([4,7,9,10,11] if role=='Death' else [11]):
            v,tri=ours[j]
            center=(0,(v[:,1].min()+v[:,1].max())*.5,(v[:,2].min()+v[:,2].max())*.5)
            for dist in [3000,4000,5000]:
                rows.append([render(v,tri,a,388,312,2870*dist/4000,center,dist,True) for a in range(0,360,40)])
                labels.append(f'{role}    /    {j/11*roles[role]/30:.2f} s    /    {dist//1000} m    /    0° to 320° in 40° steps')
        page('floor_'+role,rows,labels)
def video(role):
    rotation=role=='Turntable'
    seq=np.load(work/(('Standing' if rotation else role)+'_actual.npy'),mmap_mode='r')
    total=150 if rotation else roles[role]
    frames=work/('frames_'+role)
    frames.mkdir(exist_ok=True)
    for j in range(total):
        pos=seq[0 if rotation else 2*j].astype(float)
        im=Image.new('RGB',(1280,720),bg)
        for k,a in enumerate([360*j/total,360*j/total+90] if rotation else [0,90]):
            y=(pos[:,1].min()+pos[:,1].max())/2 if role in ('Death','Dead') else 0
            tile=render(pos,T,a,640,660,2010,(0,y,840),0,True)
            im.paste(tile,(k*640,52))
            title(im,('Astra    /    M362    /    '+role if k==0 else f'{j/30:.2f} s    /    30 fps')+f'    /    {a:.0f}°',(k*640+20,15),20)
        im.save(frames/f'{j:03}.png',compress_level=1)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-framerate','30','-i',str(frames/'%03d.png'),
        '-frames:v',str(total),'-c:v','libx264','-threads','3','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',
        str(out/(role+'.mp4'))],check=True,timeout=140)
    probe=subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-count_frames','-show_entries',
        'stream=width,height,r_frame_rate,nb_read_frames','-of','json',str(out/(role+'.mp4'))],timeout=60)
    data=json.loads(probe)['streams'][0]
    assert (data['width'],data['height'],data['r_frame_rate'],int(data['nb_read_frames']))==(1280,720,'30/1',total)
    for j in range(total):(frames/f'{j:03}.png').unlink()
    frames.rmdir()
    print(role,'video',total,flush=True)
def details():
    import sheets
    sheets.poses={'stand':sequence('Standing',1)[0][0]}
    sheets.compare()
    gap=json.loads((work/'Fidget_contacts.json').read_text())
    sel=[0,24,34,37,42,47,50,54,60,72]
    seq=np.load(work/'Fidget_actual.npy')
    rows=[]
    for a in [0,-54,54]:
        row=[]
        for f in sel:
            v=seq[2*f].astype(float)
            center=v[sections['sword']:sections['sword']+168][80:160].mean(0)
            image=render(v,T,a,286,328,427,center,0,True)
            title(image,f"{f}   /   {gap[2*f]['gap']:.1f} mm",(6,6),14)
            row.append(image)
        rows.append(row)
    page('grip',rows,[f'Left hand and hilt    /    {a}°    /    frame and sampled gap' for a in (0,-54,54)])
if __name__=='__main__':
    if 'audition' in sys.argv:audition()
    elif 'details' in sys.argv:details()
    else:
        if not sys.argv[1:]:details()
        for role in sys.argv[1:] or [*roles,'Turntable']:
            if role!='Turntable':strips(role)
            video(role)
