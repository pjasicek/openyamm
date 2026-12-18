"""Perspective strips from the saved master. Framing changes with posture, eye height stays fixed."""
from clay import *
from poses_source import roles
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
eye=176*np.ptp(pose('Standing',0)[:,2])/(249*.699997)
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
samples=dict(Death=[0,10,16,23,32,60],Hit=[0,4,7,10,15,22],Fidget=[0,4,8,12,17,23])
def strip(k):
    frames=samples.get(k,np.linspace(0,roles[k],6,endpoint=k=='Dead'))
    parts=[]
    for a in ([0,90,180] if k in ('Standing','Walking','Fidget','Jog') else [0,90]):
        for f in frames:
            f=round(2*f)/2 if k!='Dead' else f
            q=pose(k,f)
            centre=np.array([0,0,.825])
            if k in ('Death','Dead'):centre=(q.min(0)+q.max(0))/2
            im=auto(q,a,267,372,centre,min_span=2.23 if k in ('Walking','Jog') else 2.06 if k not in ('Death','Dead') else 0)
            parts.append((im,'%s    /    %g f    /    %.3f s'%({0:'Front',90:'Left',180:'Rear'}[a],f,f/30)))
    panel(k,'PEASANT     /     '+k+'     ·     30 fps     ·     %.3f s     ·     4 m'%(roles[k]/30),parts,6)
def orbit():
    q=pose('Standing',0)
    angles=range(0,360,10)
    views=[auto(q,a,338,507,[0,0,.825],min_span=2.06) for a in angles]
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
            im=render(q,a,358,337,[0,.02,1.465],.612,eye=1.58)[0]
            frames.append((im,f'Yaw {yaw:+}°    /    pitch {pitch:+}°'))
    panel('aim','Standing     /     engine head turns     ·     front and rear',frames,4)
def details():
    import json
    arm0=json.loads((work/'sections.json').read_text())['arms']
    m=np.load(work/'motion.npz')
    left=(tri.min(1)>=arm0)&(surface["v"][tri,0].min(1)>0)
    hands=[]
    for k,f in [('Walking',6),('Jog',5),('Hit',6),('Dead',0)]:
        q=pose(k,f)
        x=m[k+'X'][int(2*f)]
        i=m['names'].tolist().index('B_L_Hand')
        centre=x[i]+(x[i]-x[i-1])*.64
        for a in (0,105,282 if k=='Dead' else 217):
            im=render(q,a,410,365,centre,.27,eye=centre[2]+.82,distance=2,mask=left)[0]
            hands.append((im,f'{k}    /    {f} f    /    {a}°'))
    panel('hands','Left hand     /     isolated arm     ·     three views',hands,3)
    shoulders=[]
    for k,f in [('Standing',0),('Walking',6),('Jog',5),('Death',15)]:
        q=pose(k,f)
        centre=m[k+'X'][int(2*f),3].copy()
        # Follow the rib cage as it tips back during the fall.
        axes=m[k+'R'][int(2*f),3]
        for s,angle in [(-1,'Front'),(1,'Rear')]:
            im=render(q,0,740,365,centre+axes[:,2]*.031,.355 if k=='Death' else .329,up=axes[:,2],direction=axes[:,1]*s*3)[0]
            shoulders.append((im,f'{k}    /    {f} f    /    {angle}'))
    panel('shoulders','Sleeve caps and underarms     /     camera follows the chest',shoulders,2)
    settle=[]
    for f in (25,29.5,32,35,38,60):
        q=pose('Death',f)
        im,project=render(q,0,504,568,[0,-.44,.145],2.36,direction=[0,0,4],up=[0,1,0])
        x,y,_=project(q).T
        assert min(x.min(),y.min(),504-x.max(),568-y.max())>2
        settle.append((im,f'Death    /    {f} f'+('    =    Dead' if f==60 else '')))
    panel('settle','Landing     /     fixed overhead camera     ·     30 fps',settle,3)
def hems():
    import json
    section=json.loads((work/'sections.json').read_text())
    cells=[]
    for role in ['Walking','Jog']:
        for f in np.linspace(0,roles[role],6,endpoint=False):
            f=round(2*f)/2
            q=pose(role,f)
            k=section['apron'][-1][-1]
            centre=q[k]+[0,.018,0]
            im=render(q,87,244,268,centre,.202,eye=.46,distance=2)[0]
            cells.append((im,f'{role}    /    {f:g} f'))
    panel('apron_lag','Free hem    /    left side    ·    apron and skirt',cells,6)
def lineup():
    im=Image.open(work/'standing_lineup.png')
    assert im.size==(1880,1120)
    bg=Image.new('RGB',im.size,(45,49,55))
    bg.paste(im,mask=im.getchannel('A'))
    bg.save(folder.parent/'standing_lineup.png')
    heads=Image.new('RGB',(4*890+9,770),(45,49,55))
    for j,a in enumerate((0,35,90,180)):
        with Image.open(work/f'head_game_{a}.png') as im:
            assert im.size==(890,770)
            heads.paste(im,(j*893,0),im.getchannel('A'))
    heads.save(folder.parent/'head_game.png')

if __name__=='__main__':
    for name in sys.argv[1:] or [*roles,'turn','aim','floor','lineup','details','hem']:
        if name in roles:strip(name)
        else:dict(turn=orbit,aim=head,floor=corpses,lineup=lineup,details=details,hem=hems)[name]()
