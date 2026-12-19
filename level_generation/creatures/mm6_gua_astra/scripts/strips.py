"""Clay review of the saved Blender keys, with the approved attachment transformed by Xbase."""
from clay import *
from anatomy import roles,hands,paths,arm0,size
import sys
from PIL import ImageFont
M=np.load(work/'motion.npz')
keys=M['names'].tolist()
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
def auto(q,angle,w,h,centre,dist=4,margin=1.09):
    u=np.deg2rad(angle)
    d=np.array([dist*np.sin(u),-dist*np.cos(u),176/107.27-centre[2]])
    a=unit(d)
    x=unit(np.cross([0,0,1],a))
    y=np.cross(a,x)
    points=q-centre
    size=np.abs(points@np.stack([x,y],1))*[h/w,1]
    span=2*margin*(size/(1-(points@a/np.linalg.norm(d))[:,None])).max()
    return render(q,angle,w,h,centre,span,distance=dist)[0]
samples=dict(Attack=[0,5.5,7.5,10.5,14,20],Attack2=[0,6,9,12.5,16,23],Death=[0,14,24,29,33,57],
             Hit=[0,4,8,13,18,27],Fidget=[0,12,24,32,43,56])
def strip(k):
    frames=samples.get(k,np.round(np.linspace(0,roles[k],6,endpoint=k=='Dead')*2)*.5)
    parts=[]
    for a in [0,90]:
        for f in frames:
            q=pose(k,f)
            centre=np.array([0,-.045,.942])
            if k=='Dead' or (k=='Death' and f>30):centre=[-.10,.03,.19]
            if k=='Death' and f==29:centre=[0,.03,.70]
            if k.startswith('Attack'):centre=[0,-.1,.98]
            im=auto(q,a,267,377,centre)
            parts.append((im,('%s    /    %g f    /    %.3f s'%('Front' if a==0 else 'Left',f,f/30))))
    panel(k,'GUARD     /     '+k+'     ·     30 fps     ·     %.3f s'%(roles[k]/30),parts,6)
def orbit():
    q=pose('Standing',0)
    angles=range(0,360,5)
    views=[auto(q,a,347,524,[-.06,-.06,.92]) for a in angles]
    panel('turn','Standing     /     turntable',[(views[a//5],str(a)+'°') for a in range(0,360,45)],4)
    path=folder/'Standing_turntable.webp'
    views[0].save(path,save_all=True,append_images=views[1:],lossless=True,duration=80,loop=0)
    with Image.open(path) as anim:
        assert anim.n_frames==len(angles)
        for i,view in enumerate(views):
            anim.seek(i)
            assert np.array_equal(np.asarray(anim.convert('RGB')),np.asarray(view))
def corpses():
    for k,f in [('Death',35),('Dead',0)]:
        for d in [3,4,5]:
            frames=[]
            for a in range(0,360,40):
                q=pose(k,f)
                im=auto(q,a,391,260,[-.07,.04,.16],d)
                frames.append((im,str(a)+'°'))
            panel(k+str(d),f'{k}     /     {f} f     ·     {d} m     ·     party eye height',frames,3)
def head():
    frames=[]
    for i,(yaw,pitch) in enumerate([(-60,0),(60,0),(0,35),(0,-35),(-60,35),(-60,-35),(60,35),(60,-35)]):
        q=frame('Look',(103*i+51)/2)
        for a in [0,155 if yaw>=0 else 205]:
            im=render(q,a,358,337,[0,.02,1.635],.612,eye=1.58)[0]
            frames.append((im,f'Yaw {yaw:+}°    /    pitch {pitch:+}°'))
    panel('aim','Standing     /     engine head turns     ·     front and rear',frames,4)
def close():
    cut=[]
    for k,f in [('Standing',0),('Walk2',8),('Attack',7),('Attack2',12)]:
        q=pose(k,f)
        X=M[k+'X'][int(2*f)]
        R=M[k+'R'][int(2*f)]
        def joint(n):return X[keys.index('Bip01 '+n)]
        p=joint('Head')+R[keys.index('Bip01 Head')]@[0.,-.02,.046]
        cut.append((render(q,10,406,428,p,.472,eye=p[2])[0],f'{k}    /    {f} f'))
        frames=[]
        for a in [-28,156]:
            for side in ['R','L']:
                c=joint(side+' UpperArm')
                centre=c+.23*(joint(side+' Forearm')-c)
                angle=a
                if k.startswith("Attack") and a<0:angle=-68 if side=='R' else 53
                im=render(q,angle,563,452,centre,.535,eye=centre[2]-.82,mask=labels!="Steel")[0]
                frames.append((im,(f'{angle}°')+'    /    '+side))
        panel(k+'_shoulders',f'{k}     /     shoulders and underarms, prop hidden     ·     {f} f',frames,2)
    panel('heads','Head     /     carry, walk and blows',cut,4)
    for k,f in [('Standing',0),('Attack',10),('Attack2',12)]:
        q=pose(k,f)
        frames=[]
        for s,side in enumerate(['R','L']):
            j=keys.index('Bip01 '+side+' Hand')
            Q=M[k+'R'][int(2*f),j]@hands[1-s]
            c=M[k+'X'][int(2*f),j]
            opened=k=='Standing' and s==1
            c+=Q@np.array([0,-.013 if opened else -.026,.089 if opened else .076])
            j0=arm0+(1-s)*size
            visible=(tri.min(1)>=j0+13*16)&(tri.max(1)<j0+size)
            if not opened:visible|=(labels=="Steel")
            for name,d in [('thumb',[-.7,-1.,-.12]),('knuckles',[-.43,.83,1.])]:
                im=render(q,0,475,476,c,.264 if opened else .199,up=Q@[0.,0.,1.],direction=Q@d*2,mask=visible)[0]
                frames.append((im,f'{side}    /    {name}'))
        panel(k+'_hands',f'{k}     /     isolated hands     ·     {f} f',frames,2)
if __name__=='__main__':
    for name in sys.argv[1:] or [*roles,'turn','aim','close','floor']:
        if name in roles:strip(name)
        else:dict(turn=orbit,aim=head,close=close,floor=corpses)[name]()
