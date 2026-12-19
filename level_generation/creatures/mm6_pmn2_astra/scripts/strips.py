"""Perspective strips from the saved master. Framing changes with posture, eye height stays fixed."""
from clay import *
from motion import roles as ticks
roles={k:v/2 for k,v in ticks.items()}
import sys
from PIL import ImageFont

def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def panel(name,title,cells,cols):
    w,h=cells[0][0].size
    n=len(cells)//cols
    assert len(cells)==n*cols
    page=Image.new('RGB',(cols*(w+3)+17,n*(h+26)+50),(23,27,32))
    draw=ImageDraw.Draw(page)
    draw.text((12,10),title,font=font(19,True),fill=(234,222,199))
    for j,(im,txt) in enumerate(cells):
        x,y=10+(j%cols)*(w+3),41+(j//cols)*(h+26)
        page.paste(im,(x,y))
        draw.text((x+4,y+h+3),txt,font=font(13),fill=(201,211,219))
    page.save(folder/(name+'.png'))
    print(name,flush=True)
def pose(k,f):return frame(k,f,'_actual')
eye=176/99.944016
def auto(q,angle,w,h,centre,dist=4,margin=1.09,min_span=0):
    u=np.deg2rad(angle)
    d=np.array([dist*np.sin(u),-dist*np.cos(u),eye-centre[2]])
    a=unit(d)
    x=unit(np.cross([0,0,1],a))
    y=np.cross(a,x)
    points=q-centre
    size=np.abs(points@np.stack([x,y],1))*[h/w,1]
    span=2*margin*(size/(1-(points@a/np.linalg.norm(d))[:,None])).max()
    im,project=render(q,angle,w,h,centre,max(min_span,span),distance=dist,eye=eye)
    X,Y,Z=project(q).T
    assert min(X.min(),Y.min(),w-X.max(),h-Y.max())>2
    return im
samples=dict(Death=[0,9,15,21,27,42.5],Hit=[0,3,5,8,13,22.5],Fidget=[0,17,36,49,71,90],Attack=[0,6,12,19,29.5,36.5],Cast=[0,6,12,19,29.5,36.5])
def strip(k):
    frames=samples.get(k,np.linspace(0,roles[k],6,endpoint=k=='Dead'))
    parts=[]
    for a in ([0,90,180] if k in ('Standing','Walking','Fidget') else [0,90]):
        for f in frames:
            f=round(2*f)/2 if k!='Dead' else f
            q=pose(k,f)
            centre=np.array([0,0,.902])
            if k in ('Death','Dead'):centre=(q.min(0)+q.max(0))/2
            im=auto(q,a,267,372,centre,min_span=2.23 if k in ('Walking','Jog') else 2.06 if k not in ('Death','Dead') else 0)
            parts.append((im,'%s    /    %g f    /    %.3f s'%({0:'Front',90:'Left',180:'Rear'}[a],f,f/30)))
    panel(k,'MAGE     /     '+k+'     ·     30 fps     ·     %.3f s     ·     4 m'%(roles[k]/30),parts,6)
def orbit():
    q=pose('Standing',0)
    angles=range(0,360,10)
    views=[auto(q,a,338,507,[0,0,.902],min_span=2.06) for a in angles]
    for i in range(3):
        panel('turn'+str(i+1),'Standing     /     turntable',[(views[j],str(angles[j])+'°') for j in range(12*i,12*i+12)],4)

    path=folder/'Standing_turntable.webp'
    views[0].save(path,save_all=True,append_images=views[1:],lossless=True,duration=105,loop=0)
    with Image.open(path) as anim:
        assert anim.n_frames==len(angles)
        for i,view in enumerate(views):
            anim.seek(i)
            assert np.array_equal(np.asarray(anim.convert('RGB')),np.asarray(view))
def corpses():
    for k,f in [('Death',25),('Dead',0)]:
        for d in [3,4,5]:
            frames=[]
            for a in range(0,360,40):
                q=pose(k,f)
                im=auto(q,a,441,290,(q.min(0)+q.max(0))/2,d)
                frames.append((im,str(a)+'°'))
            panel(k+str(d),f'{k}     /     {f} f     ·     {d} m     ·     party eye height',frames,3)
def head():
    frames=[]
    for i,(yaw,pitch) in enumerate([(-60,0),(60,0),(0,35),(0,-35),(-60,35),(-60,-35),(60,35),(60,-35)]):
        q=frame('Look',i/2)
        for a in [0,155 if yaw>=0 else 205]:
            im=render(q,a,358,337,[0,.02,1.635],.612,eye=eye)[0]
            frames.append((im,f'Yaw {yaw:+}°    /    pitch {pitch:+}°'))
    panel('aim','Standing     /     engine head turns     ·     front and rear',frames,4)
def strike(k):
    frames=[]
    for angle,times in [(0,range(0,28,2))]+[(a,[28,29,29.5,*range(30,37),36.5]) for a in (0,-90)]:
        for f in times:
            q=pose(k,f)
            im=auto(q,angle,350,399,(q.min(0)+q.max(0))/2,4,min_span=2.15)
            label='Side' if angle else 'Front'
            frames.append((im,f'{label}   /   {f:g} f    ·    {f/30:.3f} s'+('   /   release' if f==29.5 else '')))
    panel(k+'_front',k+'     /     party view     ·     every frame from 28 through recovery',frames,6)
def armpits():
    cells=[]
    m=np.load(work/'motion.npz')
    spine=m['names'].tolist().index('mixamorig:Spine')
    for n,(k,t) in enumerate([('Standing',0),('Walking',21),('Running',14),('Attack',18),
                              ('Attack',29.5),('Attack',32),('Hit',5),('Death',19),('Dead',0)]):
        q=pose(k,t)
        basis=m[k+'R'][int(2*t),spine] if k in ('Death','Dead') else np.eye(3)
        for label,start,cap,sg in [('Right',5388,3218,-1),('Left',4770,3204,1)]:
            region=np.vstack([q[start:start+132],q[cap:cap+14]])
            middle=.5*(region.max(0)+region.min(0))
            for view,d in [('front',[0,-1,.10]),('side',[sg,0,.10])]:
                d=unit(basis@d)
                up=basis[:,2]
                across=unit(np.cross(up,d))
                span=max(.449,2.38*np.abs((region-middle)@np.column_stack([across,np.cross(d,across)])).max())
                im=render(q,w=450,h=438,center=middle,span=span,up=up,direction=d*2.7)[0]
                cells.append((im,f'{k}   /   {t:g} f     ·     {label} {view}'))
        row=Image.new('RGB',(1800,438))
        for i,(im,_) in enumerate(cells[-4:]):row.paste(im,(450*i,0))
        row.save(work/f'arm{n}.png')
    panel('arms','Elbows and armholes     /     front and outer side     ·     camera follows the fall',cells,4)
def portraits():
    q=pose('Standing',0)
    frames=[]
    for a in [0,35,90]:
        frames.append((render(q,a,694,732,[.008,-.025,1.614],.512,distance=2,eye=eye)[0],str(a)+'°'))
    prefix='' if folder.name=='s3a' else '../'
    panel(prefix+'head_game','Standing     /     2 m     ·     party eye height',frames,3)
    master=Image.open(work/'matte_09_head_back.png').convert('LA')
    raw=Image.open(P/'references_hd/09_head_back.png').convert('L')
    grey=Image.new('L',raw.size,49)
    grey.paste(raw,mask=master.getchannel('A'))
    frames=[(grey.convert('RGB').resize((540,540),Image.Resampling.LANCZOS),'Master 09')]
    for a in (135,180,225):
        im=render(q,a,540,540,[.008,-.022,1.644],.375,distance=2,eye=eye)[0]
        frames.append((im,str(a)+'°'))
    panel(prefix+'head_back','Standing     /     2 m     ·     rear hair and collar',frames,4)
def lineup():
    im=Image.open(work/'lineup.png').convert('RGBA')
    bg=Image.new('RGB',im.size,(45,49,55))
    bg.paste(im,mask=im.getchannel('A'))
    bg.save(folder.parent/'standing_lineup.png')
if __name__=='__main__':
    for name in sys.argv[1:] or [*roles,'turn','aim','floor','lineup','head','strike','arms']:
        if name in roles:strip(name)
        elif name=='strike':
            for k in ('Attack','Cast'):strike(k)
        else:dict(arms=armpits,turn=orbit,aim=head,floor=corpses,lineup=lineup,head=portraits)[name]()
