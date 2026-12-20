"""Fixed-camera comparisons and turntable of the clay candidate. All samples read from GLBs."""
from bind import *
from review import camera,draw,sheet,Image,ImageFont,ImageDraw,out
from company import Glb,Model,group
import donors as ref
import subprocess,sys
dest=out/'s2'
ref.n=12
ref.width=185;ref.height=242
symbols=dict(Standing='s',Walk2='w',Walking='w',Jog='w',Hit='n',Fidget='f',Death='d',Dead='x')
font=ImageFont.truetype('DejaVuSans-Bold.ttf',15)
def views(role):return [0,-90,180] if role in cycles else [0,-90]
def times(role):return np.linspace(0,1,ref.n,endpoint=role not in cycles)
def strip(images):
    w,h=images[0].size
    board=Image.new('RGB',(w*len(images),h))
    for j,item in enumerate(images):board.paste(item,(w*j,0))
    return board
def controls():
    installed=Model(Glb(work/'before_install/mm7_m372.glb'))
    for role in roles:
        who,clip=library[{'Walking':'Walk2','Dead':'Death'}.get(role,role)]
        for label,m,c in [('donor',source(who),clip),('installed',installed,role)]:
            seq=times(role)
            if role=='Dead' and label=='donor':seq=np.ones_like(seq)
            frames=[ref.pose(m,c,t*m.clip_times(c)[-1]) for t in seq]
            if role=='Fidget' and label=='donor':
                for v,tri,n,g in frames:
                    v[:,0]*=-1
                    n[:,:,0]*=-1
                    tri[:,[1,2]]=tri[:,[2,1]]
                    n[:,[1,2]]=n[:,[2,1]]
            for angle in views(role):
                strip(ref.render(frames,angle)).save(work/f'{role}_{label}{angle}.png')
        print(role,flush=True)

def still(role,seq):
    who,c=library[{'Walking':'Walk2','Dead':'Death'}.get(role,role)]
    w,h=ref.width,ref.height
    board=Image.new('RGB',(ref.n*w+144,(h*4+33)*len(views(role))),(28,33,40))
    pen=ImageDraw.Draw(board)
    for i,angle in enumerate(views(role)):
        y=i*(h*4+33)
        pen.text((10,y+6),role+'   /   '+{0:'Front',-90:'Side',180:'Back'}[angle],font=font,fill='#fed789')
        y+=33
        for label,im in [('Sprite',strip(ref.sprite(symbols[role],angle))),
            (who,Image.open(work/f'{role}_donor{angle}.png')),
            ('Installed',Image.open(work/f'{role}_installed{angle}.png')),
            ('Astra',strip(ref.render(seq,angle)))]:
            pen.text((10,y+h//2-10),label,font=font,fill='#fed789' if label=='Astra' else 'white')
            if who==label:pen.text((10,y+h//2+12),c+(' mirror' if role=='Fidget' else ''),font=ref.font,fill='#bdcbd5')
            board.paste(im,(144,y))
            y+=h
    board.save(dest/(role+'.png'))
    with Image.open(dest/(role+'.png')) as im:im.verify()

def sample(m,k,t):
    world=m.world(m.sample(k,t))
    (q,tri),=m.skinned_positions(world)
    v=1000*q[j]@C.T
    mat=world[m.joints]@m.inverse_binds
    R=C@mat[:,:3,:3]@C.T
    M=(R[idx]*weights[...,None,None]).sum(1)
    n=unit(mv(M[T],N))
    return v,T,n,tone

def shot(scene,angle,w,h,scale,dist=4350,centre=(0,0,850)):
    return draw(*scene,camera(angle),centre,w,h,scale,dist,ss=1)[0]
def video(k,frames):
    path=work/'video';path.mkdir(exist_ok=True)
    for i,im in enumerate(frames):
        im.save(path/f'{i:03}.png',compress_level=1)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-framerate','30','-i',str(path/'%03d.png'),
        '-frames:v',str(i+1),'-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',
        '-movflags','+faststart',str(dest/(k+'.mp4'))],check=True,timeout=100)
    assert (dest/(k+'.mp4')).stat().st_size>1000
def film(k,frames):
    fall=k in ['Death','Dead']
    for i,scene in enumerate(frames):
        c=(0,400 if fall else 0,850)
        scale=.237 if fall else .324
        im=strip([shot(scene,a,524,624,scale,4100,c) for a in (0,-90)])
        pen=ImageDraw.Draw(im)
        time=.875 if k=='Hit' and i==26 else i/30
        pen.text((14,12),f'{k}    {time:.2f} s',font=font,fill='#fed789')
        pen.text((540,12),'Side',font=font,fill='#eeeeee')
        yield im

def corpse(k,scene):
    pics=[];labels=[]
    for d in [3000,4000,5000]:
        for a in np.arange(9)*40:
            centre=np.array([0,474,178])
            axes=camera(a,np.degrees(np.arctan2(1500-centre[2],d)))
            pic=draw(*scene,axes,centre,430,245,565/np.hypot(d,1322),np.hypot(d,1322),ss=2)[0]
            pics.append(pic);labels.append(f'{k}    {a}°   /   {d//1000} m')
    sheet('s2/'+k+'_views',pics,3,labels)
if __name__=='__main__':
    if 'sources' in sys.argv:controls();sys.exit()
    j=np.unique(np.load(work/'corner_indices.npy'),return_index=True)[1]
    assert len(j)==len(V)
    m=Model(Glb(clay_path))
    for k,f in roles.items():
        if len(sys.argv)>1 and k not in sys.argv:continue
        seq=[sample(m,k,t*m.clip_times(k)[-1]) for t in times(k)]
        still(k,seq)
        if stage5 or stage6:continue
        if k in ('Hit','Fidget','Death'):
            back=ref.render(seq,180)
            sheet('s2/'+k+'_back',back,6,[f'{k}    {i+1}' for i in range(len(back))])
        if k=='Fidget':
            pics=[];labels=[]
            for moment in (.32,.78,1.8):
                scene=sample(m,k,moment)
                for angle in (-53,0,53):
                    pics.append(shot(scene,angle,496,314,.95,1450,(0,0,1140)))
                    labels.append(f'Fidget    {moment:.2f} s    {angle}°')
            sheet('s2/waist',pics,3,labels)
        if k in ['Death','Dead']:corpse(k,seq[-1])
        duration=m.clip_times(k)[-1]
        frames=np.arange(f+(k not in cycles))/30
        if k not in cycles:frames[-1]=duration
        video(k,film(k,(sample(m,k,t) for t in frames)))
        if k=='Standing':
            group(seq[0][:3])
            video('turntable',(shot(seq[0],a,600,720,.37) for a in range(0,360,3)))
        print(k,flush=True)
