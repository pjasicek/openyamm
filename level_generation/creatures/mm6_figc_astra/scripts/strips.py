"""Party-height clay, with the original equipment attached to the sampled sockets."""
from motion import *
from clay import render,folder,Image,ImageDraw,ImageFont
m=np.load(work/'motion.npz')
font=ImageFont.truetype('DejaVuSans.ttf',14)
def sheet(name,pictures,cols):
    w,h=pictures[0][1].size
    canvas=Image.new('RGB',(w*cols,(h+25)*((len(pictures)+cols-1)//cols)),(29,32,38))
    draw=ImageDraw.Draw(canvas)
    for i,(caption,pic) in enumerate(pictures):
        x,y=i%cols*w,i//cols*(h+25)
        canvas.paste(pic,(x,y+25))
        draw.text((x+10,y+3),caption,font=font,fill=(227,222,210))
    canvas.save(folder/(name+'.png'))
def pose(k,f):
    return np.load(work/(k+'_skin.npy'),mmap_mode='r')[f]/1000
def clips():
    for k in roles:
        samples=np.linspace(0,len(timekeys(k))-1,6).round().astype(int)
        frames={'Attack':[0,22,39,48,51,62],'Death':[0,35,43,59,82,117],'Hit':[0,5,10,14,21,30]}.get(k,samples)
        pages=[]
        for a,label in [(0,'front'),(-90,'side')]:
            for f in frames:
                q=pose(k,f)
                center=[0,-.17 if a else 0,.90]
                w,h,span=258,404,2.1
                if k=='Attack':span=2.35;center=[0,-.25,1.04]
                if k in ('Dead','Death'):
                    center=[0,.50 if f>=80 else .08,.66 if f>=80 else .79]
                    w,h,span=330,338,2.56
                    if k=='Dead':w,h,span=308,212,1.68;center=[0,.54,.10]
                if k in gaits:
                    center,w,span=[0,-.045,.90],319,2.24
                # Allow for feet, axe tips and the shield at the edge of a cell.
                for _ in range(10):
                    pic,project=render(q,a,w,h,center,span,distance=4)
                    xy=project(q)[:,:2]
                    if xy.min()>=6 and (xy.max(0)<[w-6,h-6]).all():break
                    span*=1.05
                else:raise ValueError((k,a,f))
                pages.append((f'{k}   /   {label}   {timekeys(k)[f]:.3f} s',pic))
        sheet(k,pages,6)
        print(k,flush=True)
def around():
    q=pose('Standing',0)
    seq=[]
    for a in range(0,360,5):
        pic,project=render(q,a,431,552,[0,-.09,.86],2.08)
        xy=project(q)[:,:2]
        assert xy.min()>0 and (xy.max(0)<[431,552]).all(),(a,xy.min(0),xy.max(0))
        seq.append(pic)
    sheet('turn',[(f'Standing   /   {i*5}°',seq[i]) for i in range(0,72,9)],4)
    seq[0].save(folder/'Standing_turntable.webp',save_all=True,append_images=seq[1:],duration=64,loop=0,quality=91)
    sheet('collapse',[(f'Death   /   {f/60:.3f} s',render(pose('Death',f),-90,574,353,[0,.46,.61],2.08,distance=4)[0]) for f in (60,70,78,87,97,117)],2)
    for k,f in [('Death',87),('Dead',0)]:
        q=pose(k,f)
        sheet(k+'_nine',[(f'{k}   /   {a}°',render(q,a,492,337,[0,.5,.26 if k=='Death' else .16],1.93,distance=3.1)[0]) for a in range(0,360,40)],3)
def details():
    shots=[]
    for f in (36,45):
        q=pose('Attack',f)
        for label,a in [('front',0),('back',180),('above',0)]:
            extra={} if label!='above' else dict(direction=[0,0,2.7],up=[0,1,0])
            shots.append((f'Attack   /   {f/60:.2f} s   /   {label}',render(q,a,514,478,[-.26,-.11,1.60],1.13,eye=1.48,**extra)[0]))
    sheet('raised',shots,3)
    for k,what,views in [
        ('Standing','arms',[(0,[0,0,1.275]),(180,[0,0,1.275]),(-102,[-.27,-.11,1.22]),(119,[.27,-.11,1.22])]),
        ('Sprint','knees',[(0,[0,0,.61]),(180,[0,0,.61]),(84,[0,.0,.61]),(-100,[0,0,.61])])]:
        q=pose(k,0 if k=='Standing' else 5)
        sheet(what,[(f'{k}   /   {a}°',render(q,a,604,440,c,.87,eye=1.43 if what=='arms' else .83)[0]) for a,c in views],2)
    shots=[]
    for b,a in [(sides[0],110),(sides[1],-54)]:
        for k,f,angle in [('Standing',0,a),('Attack',39,108 if a>0 else 204),('Death',42,a)]:
            c=pose(k,f)[d['regions'][sides.index(b)][228:]].mean(0)
            shots.append((f'{k}   /   {b[2]} hand   /   {f/60:.2f} s',render(pose(k,f),angle,446,384,c,.295,eye=c[2]+.32,distance=1.2)[0]))
    sheet('hands',shots,3)
    shots=[]
    for a,b in [(a,b) for b in (-35,0,35) for a in (-60,0,60)]:
        q=frame('Standing',0,a,b).points()/1000
        shots.append((f'Yaw {a}°    pitch {b}°',render(q,0,420,336,[0,0,1.534],.59,eye=1.56)[0]))
    sheet('look',shots,3)
    if (folder/'bend.png').exists():return
    q=np.load(work/'flex.npy')/1000
    shots=[]
    for name,c in [('Knee',[.16,.09,.476]),('Elbow',[.32,-.1,1.12])]:
        for a in (63,118,180):
            shots.append((f'{name}   /   {a}°',render(q,a,402,384,c,.54,eye=c[2]+.21,mask=(tris.max(1)<len(V))&(labels!="Sword"))[0]))
    sheet('bend',shots,3)
def compare():
    old=folder.parent/'before_2b'
    for k in ('Attack','Sprint','Death','turn'):
        a,b=[Image.open(path/(k+'.png')) for path in (old,folder)]
        w,h=a.size
        slots=(1,3,4) if k=='Attack' else (3,4,5) if k=='Death' else (0,1,2)
        cells=[]
        if k=='turn':
            for j in [2,6]:
                x,y=j%4*w//4,j//4*h//2
                for pic,stage in [(a,'2'),(b,'2b')]:
                    cells.append(('Stage '+stage,pic.crop((x,y,x+w//4,y+h//2))))
        else:
            for j in slots:
                for pic,stage in [(a,'2'),(b,'2b')]:
                    view=Image.new('RGB',(w//3,h//2))
                    for i in (0,1):
                        view.paste(pic.crop((w*j//6,h*i//2,w*(j+1)//6,h*(i+1)//2)),(w*i//6,0))
                    cells.append(('Stage '+stage,view))
        sheet('change_'+k,cells,2)
if __name__=='__main__':
    for fn in (clips,around,details,compare):
        if not sys.argv[1:] or fn.__name__ in sys.argv:fn()
