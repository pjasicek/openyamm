"""Same light for all sheets. Distance views are centre crops with one focal length."""
from daylight import *
from PIL import ImageFilter
stand=load_clip('Standing')[0]
angles=[0,43,90,180,-90]
names=['Front','Three-quarter','Left','Back','Right']
head=anchor(stand,'Head')+[0,0,11]
bg=(25,29,36)
cream=(243,231,201)
def board(name,title,cells,cols):
    w=max(p.width for label,p in cells)
    h=max(p.height for label,p in cells)
    pad=7
    pic=Image.new('RGB',(cols*(w+pad)+pad,55+((len(cells)+cols-1)//cols)*(h+38)),bg)
    pen=ImageDraw.Draw(pic)
    pen.text((14,12),title,fill=cream,font=font(21,True))
    for k,(label,im) in enumerate(cells):
        x=pad+k%cols*(w+pad)
        y=51+k//cols*(h+38)
        pic.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
        pen.text((x+4,y+h+5),label,fill=(207,217,226),font=font(16))
    pic.save(review/(name+'.png'),compress_level=3)
    print(name,pic.size,flush=True)
def close(center,span,a=0,mode='body',size=(390,390),tier='c',g=stand,tilt=0,ss=2):
    return render3(parts(g,tier,mode),a,size,span,center,tilt=tilt,ss=ss)
def heads():
    pairs=[]
    for j,(label,angle) in enumerate(zip(names,angles),6):
        pic=close(head,322,angle,size=(1560,1704),ss=1)
        pic.save(review/f'head_{j:02}.png')
        pic=pic.resize((435,475),Image.Resampling.LANCZOS)
        source=Image.open(next((P/'requests/views').glob(f'{j:02}_*.png')))
        pairs.extend([(f'{j:02}    /    Colour master',source.resize((475,475),Image.Resampling.LANCZOS)),(label+'    /    Standing',pic)])
    board('head_pairs','SOR1     /     Portrait studies      ·      06–10',pairs,2)
    cells=[]
    for d in (1300,2000,4000):
        for label,a in zip(names,angles):
            cells.append((f'{label}   ·   {d/1000:g} m',render3(parts(stand,'c','body'),a,(334,337),337*d/1220,head,d,ss=2)))
    board('head_distance','PORTRAIT     /     Perspective at party height      ·      1,220 px focal length',cells,5)

def tiers():
    for k,(t,label) in enumerate(zip('abc',['Sorcerer','Magician','Warlock'])):
        native=[]
        pics=[]
        for i in range(5):
            mat=Image.open(P.parent/f'mm6_sor1/native_variants/sor1sta{i}_{819+k}.png').convert('RGBA')
            mat=mat.crop(mat.getbbox())
            tile=Image.new('RGB',(324,450),(49,55,64))
            mat=ImageOps.contain(mat,(298,434),Image.Resampling.NEAREST)
            tile.paste(mat,((324-mat.width)//2,442-mat.height),mat)
            native.append((f'sor1sta{i}   /   {819+k}',tile))
            pics.append((f'{-45*i}°',render3(parts(stand,t),-45*i,(324,450),1860,(0,-21,880),ss=2)))
        board('standing_'+t,'STANDING     /     '+t.upper()+'    ·    '+label,pics+native,5)
    cells=[(name,render3(old(model,2),size=(442,640),span=2070,center=((-86 if model=="sor1" else 0),0,928),ss=2))
           for model,name in [('cle','Cleric'),('pmn2','Mage'),('sor1','Previous sorcerer')]]
    cells.append(('Astra    /    Warlock',render3(parts(stand),size=(442,640),span=2070,center=(0,0,928),ss=2)))
    board('lineup','STANDING     /     Tier C     ·     shared scale and exposure',cells,4)

def details():
    cells=[]
    bare=skinning(stand)
    for sign,label,aa in [(1,'Left',[22,110,183]),(-1,'Right',[-15,-72,-153])]:
        v=tri[(tags=='Hand') & (V[tri,0].mean(1)*sign>0)].ravel()
        pts=bare[v]
        center=(pts.min(0)+pts.max(0))*.5
        for a in aa:
            cells.append((f'{label}    /    {a}°',close(center,228,a,'all',tilt=7)))
    board('hands','HANDS     /     Relaxed fingers and staff grip',cells,3)
    cells=[]
    for label,point,span,a,tilt in [
        ('Necklace and insert',(0,-93,1365),248,0,3),('Silk above the belt',(0,-87,1257),315,0,0),
        ('Rosettes',(0,-90,1126),300,0,3),('Turned hem',(0,-170,205),326,5,0),
        ('Collar lining',(54,-25,1463),253,12,16),('Front rim',(162,-10,1398),261,32,14),
        ('Wing and sleeve',(155,-10,1380),326,111,12),('Back rim',(-150,0,1380),295,-152,8),
        ('Sleeve cut',(-194,-14,1230),400,-140,0)]:
        cells.append((label,close(point,span,a,tilt=tilt)))
    textile=[]
    for t in 'abc':
        for name,z in [('Chest',1280),('Girdle',1128),('Hem',227)]:
            textile.append((t.upper()+'    /    '+name,render3(parts(stand,t,'body'),0,(287,264),264*2000/1220,(0,-90,z),2000,ss=2)))
    board('brocade','BROCADE     /     2 m     ·     1,220 px focal length',textile,3)
    board('trim','WOOL AND METAL     /     Brocade, jewellery and shoulders',cells,3)
    cells=[]
    for label,point,span,a,tilt in [
        ('Staff wrist',anchor(stand,'R Forearm')*.22+anchor(stand,'R Hand')*.78,193,-61,18),
        ('Left bracer',anchor(stand,'L Forearm')*.22+anchor(stand,'L Hand')*.78,189,63,5)]:
        cells.append((label,close(point,span,a,'all',tilt=tilt)))
    m=stand[index['B_Staff']]@bind[index['B_Staff']]
    for label,z,span,a,t in [('Ruby and claw',622,214,21,'c'),('Grip and turn',-125,209,0,'c'),
                              ('Foot    /    A',-979,173,0,'a'),('Foot    /    B',-979,173,0,'b'),('Foot    /    C',-979,173,0,'c'),
                              ('Crown',681,134,96,'c')]:
        cells.append((label,close(m[:3,3]+m[:3,2]*z,span,a,'staff',tier=t,tilt=28 if label=='Crown' else 0)))
    board('staff','STAFF     /     Turned wood, copper bindings and enamel foot',cells,4)
    cells=[]
    for t in 'abc':
        cells.extend([(t.upper()+'    /    Cutaway',close((0,0,606),1170,19,'lining',tier=t)),
                      (t.upper()+'    /    Hem and shoes',close((0,-57,129),445,16,'body',tier=t,tilt=-19))])
    board('lining','LINING     /     Inside surface isolated at left',cells,2)

def comparison():
    cells=[]
    for label,point,span,a in [('Standing',(0,0,866),1850,0),('Face',head,298,0),('Profile',head,324,74),
                               ('Hand',anchor(stand,'L Hand')-[0,19,44],283,60),('Chest',(0,-101,1280),421,0),
                               ('Sleeve seam',(-192,-18,1296),376,-152)]:
        for t in ['raw','c']:
            im=close(point,span,a,'body',(387,446),t)
            cells.append((label+('   /   Raw' if t=='raw' else '   /   Corrected'),im))
    board('raw_final','COLOUR     /     Meshy and corrected paint     ·     identical cameras',cells,4)
    cells=[]
    for t in 'abc':
        for mode in ('old','new'):
            def subject():return old('sor1','abc'.index(t)) if mode=='old' else parts(stand,t)
            label=t.upper()+('   /   Previous' if mode=='old' else '   /   Astra')
            pic=render3(subject(),size=(332,485),span=1940,center=(-79,0,877),ss=2)
            cells.append((label,pic))
            cells.append((label+'   ·   close',render3(subject(),size=(308,485),span=829,center=(0,-16,1328),ss=2)))
            mip=pic.resize((70,102),Image.Resampling.BOX).resize((210,306),Image.Resampling.NEAREST)
            cells.append((label+'   ·   102 px',mip))
    board('distance','PALETTE     /     Previous and new at the same scale    ·    distance by area reduction',cells,6)
def actions():
    for role,steps in [('Attack',[35,45]),('Cast',[24,51,53]),('Strike',[20,36])]:
        cells=[]
        near=[]
        phases=['Load','Release','Apex'] if role=='Cast' else ['Apex','Release' if role!='Strike' else 'Impact']
        for phase,k in zip(phases,steps):
            g=load_clip(role)[k]
            pts=posed(g)[0]
            center=(pts.min(0)+pts.max(0))/2
            span=max(np.ptp(pts,axis=0))*1.12
            for a in [0,90,180]:
                label=f'{phase}   /   {k/60:.3f} s   /   {a}°'
                cells.append((label,render3(parts(g),a,(524,565),span,center,ss=2)))
                shoulder=anchor(g,'L UpperArm' if a!=180 else 'R UpperArm')
                near.append((label,close(shoulder-[0,0,62],532,a,'body',size=(386,362),g=g,tilt=-17)))
        board(role,role.upper()+'     /     Staff and hand silhouettes',cells,3)
        board('armholes_'+role,role.upper()+'     /     Sleeve joins from below',near,3)
    g=load_clip('Dead')[0]
    pts=posed(g)[0]
    target=(pts.min(0)+pts.max(0))/2
    cells=[]
    for a in (0,90,180,-90):
        cells.append((str(a)+'°',render3(parts(g),a,(792,486),1757,target,tilt=32,ss=2)))
    board('Dead','DEAD     /     Final pose from four directions',cells,2)
if __name__=='__main__':
    for job in sys.argv[1:] or ['heads','tiers','details','comparison','actions']:
        globals()[job]()
