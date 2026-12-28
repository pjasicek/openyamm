from draw import *
from PIL import ImageChops
import draw
gray=(196,202,206)
def caption(img,lab):
    d=ImageDraw.Draw(img);d.text((4,4),lab,fill='#21283a',stroke_width=1,stroke_fill=gray)
    return img
def fit(img,H=365):
    im=Image.new('RGB',(int(H*.8),H+30),gray)
    if img.mode=='RGB':
        alpha=ImageChops.difference(Image.new('RGB',img.size,gray),img).convert('L').point(lambda x:255 if x>10 else 0)
        img=img.crop(alpha.getbbox()).convert('RGBA')
    else:img=img.crop(img.getbbox())
    img=img.resize((round(img.width*H/img.height),H),Image.Resampling.NEAREST if img.height<=175 else Image.Resampling.LANCZOS)
    im.paste(img,((im.width-img.width)//2,21),img)
    return im

views=[0,-45,-90,-135,180]
def compare(detail):
    native=P.parent/'mm7_m302'
    atlas=Image.open(native/'atlas/base_0.png')
    frames=json.loads((native/'manifest.json').read_text())['frames']
    orig=[];hd=[];model=[];high=[]
    for i,angle in enumerate(views):
        k=f'm302sa{i}'
        im=Image.open(native/'native'/(k+'.png')).convert('RGBA')
        a=np.array(im)
        a[np.all(a==a[0,0],axis=2),3]=0
        orig.append(caption(fit(Image.fromarray(a)),k+'   /   bitmap'))
        x,y,w,h=frames[k]['atlas_xywh']
        hd.append(caption(fit(atlas.crop((x,y,x+w,y+h))),'HD'))
        model.append(caption(fit(shot(frame('Standing',0),angle,0,.65,1.43,(416,555),ss=2)),'export'))
        high.append(caption(fit(detail[i]),'bake mesh'))
    grid([cell for row in zip(orig,model,high,hd) for cell in row],4,'compare')
    grid([fit(x.crop((0,21,x.width,x.height-9)),200) for row in (orig,model) for x in row],5,'play200')
    grid([fit(x.crop((0,21,x.width,x.height-9)),96) for row in (orig,model) for x in row],5,'play96')
def high():
    # Draw the same relief on the standing pose, with the original club.
    v,n,_=frame('Standing',0)
    save=draw.F,draw.color
    points=[v[-len(cv):]]
    norm=[n[-len(cv):]]
    tris=[cf]
    shades=[color[-len(cv):]]
    data=np.load(W/'tmp/sculpt.npz')
    for key in data.files:
        if not key.endswith('_f'):continue
        k=key[:-2]
        p=data[k+'_v'][:,3:]
        f=data[key]
        a,b,c=p[f].transpose(1,0,2)
        q=np.cross(b-a,c-a)
        norm.append(unit(np.column_stack([np.bincount(f.ravel(),weights=r.repeat(3),minlength=len(p)) for r in q.T])))
        tris.append(f+sum(map(len,points)))
        points.append(p)
        shades.append(np.tile(data[k+'_c'],(len(p),1)))
    fr=(np.vstack(points),np.vstack(norm),None)
    draw.F,draw.color=np.vstack(tris),np.vstack(shades)
    whole=[shot(fr,a,0,.65,1.43,(503,686),ss=2) for a in views]
    grid(whole,5,'high')
    use=fr[0][:,1]>.69
    allfaces=draw.F
    draw.F=allfaces[use[allfaces].any(1)]
    grid([shot(fr,a,2,H=.61,size=(444,532),target=[0,1.044,.014],ss=2) for a in (0,-40,-90,-135,180)],5,'high_head')
    detail=[]
    for a,mid,h in [(0,[0,1.13,.14],.21),(-111,[-.3,.786,.0],.39),(159,[.04,.862,.04],.56),
                    (-58,[-.12,.41,-.09],.55),(-90,[-.12,.16,-.16],.37),(-45,[0,.86,.27],.44)]:
        use=abs(fr[0][:,1]-mid[1])<h*.59
        draw.F=allfaces[use[allfaces].any(1)]
        detail.append(shot(fr,a,0,H=h,size=(550,515),target=mid,ss=2))
    grid(detail,3,'relief')
    draw.F,draw.color=save
    compare(whole)
def hands():
    fr=frame('Standing',0)
    out=[]
    for side,held in [('L',False),('R',False),('R',True)]:
        M=fr[2]['B_'+side+'_Hand']
        v=(fr[0]-M[:3,3])@M[:3,:3]
        n=fr[1]@M[:3,:3]
        subset=[side+'palm',side+'brace']+[side+'digit'+str(i) for i in range(5)]
        if held:subset+=['club']
        for angle in ([86,-85,41,151] if side=='R' else [-85,85,5,179]):
            out.append(shot((v,n,None),angle,-12,H=.256,size=(363,409),target=[.029 if side=="R" else -.018,-.064 if side=="R" else -.086,.017],only=subset,ss=2))
    grid(out,4,'hands')
def corners(live=False):
    frames=[]
    for c,u in [('Standing',.25),('Walking',.75),('Jog',.3),('Attack',.4444),('Fidget',.41),('Hit',.32)]:
        for yaw in ((-45,45) if live else (-30,30)):
            for pitch in ((-25,25) if live else (-15,15)):
                fr=frame(c,u,(yaw,pitch))
                p=fr[2]['B_Head'][:3,3]+[0,-.076,0]
                frames.append(caption(shot(fr,-yaw*.54,7,H=.79,size=(354,326),target=p,ss=2),f'{c}    {yaw:+}  {pitch:+}'))
    grid(frames,4,'live_corners' if live else 'corners')
def live():corners(True)
def walk():
    save=draw.F,draw.color
    frames=[]
    for angle in [0,-90]:
        old,skin,draw.F,draw.color=read(src/'mm7_m302.glb')
        t,m=old.world('Walking')
        draw.color[:-len(cv)]=[.46,.39,.33]
        for u in np.linspace(0,1,8,endpoint=False):
            M={k:v[abs(t-u*t[-1]).argmin()] for k,v in m.items()}
            frames.append(caption(shot((*skin(M),M),angle,5,.65,1.59,(342,344),ss=1),f'approved   {u:.3f}'))
        draw.F,draw.color=save
        for u in np.linspace(0,1,8,endpoint=False):
            frames.append(caption(shot(frame('Walking',u),angle,5,.65,1.59,(342,344)),f'new   {u:.3f}'))
    grid(frames,8,'walk_pair')
def close(c,release=False):
    ts=np.linspace(0,1,8)
    if c=='Attack':
        ts=np.array([10,14,16,18,19,21,22,23] if release else [0,8,13,17,20,24,31,42])/45
    out=[]
    for side in 'RL':
        for angle in (-58,122):
            for u in ts:
                fr=frame(c,u)
                M=fr[2]['B_'+side+'_Hand']
                center=M[:3,3]-.036*M[:3,1]
                subset=[k for k in set(parts) if k.startswith(tuple(side+b for b in ('brace','rivets','digit','palm'))) or k=='club' and side=='R' or k in ('beard','locks') and c=='Fidget' and side=='L']
                out.append(shot(fr,angle,10,H=.36,size=(287,320),target=center,only=subset,ss=1))
    grid(out,len(ts),'wrists_'+c+('_release' if release else ''))
    if c=='Attack' and not release:
        close(c,True)
    if release:
        grid([caption(shot(frame(c,u),a,6,H=2.18,size=(380,352),target=[0,.93,.045]),f'k{round(u*45)}    {u*1.5:.3f} s')
              for a in (0,-90) for u in ts],len(ts),'release')
def strike():
    ts=[*range(6,27,2),27]
    frames=[frame('Attack',i/45) for i in ts]
    for j in (0,6):
        out=[]
        for eye in (True,False):
            for i,fr in zip(ts[j:j+6],frames[j:j+6]):
                im=shot(fr,0 if eye else -90,22 if eye else 0,.91,2.74 if eye else 2.23,(460,445),target=[0,.74 if eye else .91,.14],eye=eye,ss=2)
                out.append(caption(im,f'k{i}    {i/30:.3f} s'+('  impact' if i==20 else '')))
        grid(out,6,'victim' if not j else 'contact')
    frames=[frame('Attack',i/45) for i in [8,12,15,17,18,19,20,22]]
    block=[]
    for angle in (0,-44,44,-90,90):
        for fr in frames:
            block.append(shot(fr,angle,5,H=1.14,size=(348,323),target=fr[2]['B_Spine2'][:3,3]+[0,.161,.075]))
    grid(block,len(frames),'shoulder')
def trace():
    paths=[]
    for a in g.j['animations']:
        c=a['name'];t,m=g.world(c)
        tip=cv[np.linalg.norm(cv,axis=1).argmax()]
        pts=np.array([(m['Sword']@np.r_[tip,1])[:,:3],m['B_R_Hand'][:,:3,3],m['B_L_Hand'][:,:3,3]])
        for axis in (0,2):
            attack=c=='Attack'
            scale=387 if attack else 122
            extent=1.13 if attack else 1
            centre=.17 if attack else (-.22 if c in ('Death','Dead') else 0)
            img=shot(frame(c,20/45 if attack else .5),0 if axis==0 else -90,0,H=2*extent,size=(scale*2,scale*2),target=[0,.73,centre])
            img=Image.blend(img,Image.new('RGB',img.size,'#f3efe7'),.59)
            d=ImageDraw.Draw(img)
            for path,col in zip(pts,['#be4427','#14638b','#16764a']):
                xy=[(int((1+(p[axis]-(centre if axis else 0))/extent)*scale),int((1+(.73-p[1])/extent)*scale)) for p in path]
                if attack:assert all(4<x<img.width-4 and 4<y<img.height-4 for x,y in xy)
                d.line(xy,col,2)
                for i,(x,y) in enumerate(xy):
                    r=6 if attack and i==20 else 3 if attack else 1
                    d.ellipse((x-r,y-r,x+r,y+r),fill=col if r<6 else '#ffcf2b',outline='#1d2534')
                    if attack and i in (15,18,19,20,21,22,25):d.text((x+4,y-15),str(i),fill=col)
            caption(img,c+'   /   '+('side' if axis else 'front'))
            if attack:
                paths.append(img.resize((244,244)))
                img.save(R/('arc_'+str(axis)+'.jpg'),quality=96)
            else:paths.append(img)
    grid(paths,4,'paths')
if __name__=='__main__':
    for job in sys.argv[1:]:
        if job=='wrists':
            for a in g.j['animations']:close(a['name'])
        else:globals()[job]()
