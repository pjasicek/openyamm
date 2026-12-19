"""Review the frozen paint in the house engine light, with glTF-reread pose samples."""
from raw import *
from ramps import sprite
from PIL import ImageOps
def shot(clip='Standing',j=0,a=0,w=418,h=448,span=480,p=(0,0,1240),tilt=0,tier='a',ss=1,d=0):
    return render3(parts(clip,j,tier),a,(w,h),span,p,d,tilt,ss=ss)
def portraits():
    group=[]
    for i,(angle,pitch,scale,u,v) in enumerate([(-2,-1,3.21,627,29),(-34,0,3.18,629,23),
             (90,0,3.10,607,28),(180,0,2.11,627,23),(-90,0,3.18,646,15)],6):
        src=next((P/'references_hd').glob(f'{i:02}*.png'))
        ref=Image.open(src).convert('RGBA')
        matte=Image.new('RGB',ref.size,(128,)*3)
        matte.paste(ref,mask=ref.getchannel('A'))
        center=np.array([0,-22,1770])+camera(angle,pitch).T@[(627-u)/scale,(v-627)/scale,0]
        pic=shot('neutral',0,angle,1254,1254,1254/scale,center,pitch)
        group.extend([(matte,src.stem),(pic,f'Warlock    {angle}°')])
    board('head_pairs',group,2)
    raw=heads('raw')
    grade=heads('a')
    board('paint_pairs',[(x,f'{s}   {a}°') for i,a in enumerate(angles) for x,s in
                         [(raw[i],'Raw'),(grade[i],'Final')]],4)
    textures.cache_clear()
    group=[]
    for d in (1300,2000,4000):
        for a in (0,-32):
            # Centre crop of a fixed focal length at 1500 mm eye height.
            center=np.array([22.,-18.,1552])
            group.append((shot(a=a,w=412,h=490,span=d*.420,p=center,d=d,ss=2),f'{d/1000:g} m    {a}°'))
    board('head_distance',group,2)
def comparisons():
    board('body_pairs',[(render3(parts(tier=t,mode='body'),a,(532,920)),f'{label}   {a}°')
                        for a in (0,-48,90,180) for t,label in [('raw','Raw'),('a','Final')]],4)
    board('chain_3m',[(shot(a=a,w=465,h=485,span=1260,p=[10,-25,1410],d=3000,ss=2),
                      f'3 m    {a}°') for a in [0,-35,35]],3)
def tiers():
    for close in (False,True):
        group=[]
        size,span,center=((360,420),655,(0,-25,1463)) if close else ((370,600),1950,(0,0,866))
        for t in 'abc':
            for label,mesh in [('Installed',old('m426','abc'.index(t))),('Astra',parts(tier=t))]:
                pic=render3(mesh,0,size,span,center,ss=2)
                group.append((pic,f'{t.upper()}    {label}'))
        board('tiers_close' if close else 'tiers_full',group,6)
    group=[]
    for n in (256,128,64):
        for t in 'abc':
            mesh=[]
            for pos,ns,uv,ids,maps in parts(tier=t):
                def mip(img):
                    if img is None:return
                    h,w=img.shape[:2]
                    return np.asarray(Image.fromarray(img).resize((n,n) if h==w
                                      else (n//2,n),Image.Resampling.BOX))
                rgb,mask,ramp,normal=maps
                mesh.append((pos,ns,uv,ids,(mip(rgb),mip(mask),ramp,mip(normal))))
            group.append((render3(mesh,0,(204,324),1960,(0,0,866),ss=2),f'{t.upper()}    {n} px mip'))
    board('tier_mips',group,3)
def standing():
    for t,col in zip('abc',['Fire','Water','Air']):
        group=[]
        for i,a in enumerate([0,-45,-90,-135,180]):
            source=sprite(i,t)
            src=source.crop(source.getbbox())
            tile=Image.new('RGB',(202,586),(42,47,55))
            src=src.resize((src.width*2,src.height*2),Image.Resampling.NEAREST)
            src.thumbnail((198,524),Image.Resampling.NEAREST)
            tile.paste(src,((202-src.width)//2,(586-src.height)//2),src)
            view=shot(a=a,w=362,h=586,span=1910,p=[0,-106,872],tier=t,ss=2)
            result=Image.new('RGB',(564,586))
            result.paste(tile)
            result.paste(view,(202,0))
            group.append((result,f'{col} Warlock    {t.upper()}     m426sa{i}    {a}°'))
        board('Standing_'+t.upper(),group,3)
    board('company',[(render3(a,0,(436,704),2020,(46,0,865),ss=2),k) for k,a in
          [('Peasant F   /   pfem',old('pfem')),('FMP',old('fmp')),('Cleric   /   cle',old('cle')),
           ('Warlock   /   installed',old('m426')),('Warlock   /   Astra',parts())]],5)
def details():
    board('chest',[(shot(a=a,w=520,h=483,span=408,p=[18,-75,1320],ss=2),f'Keyhole, bow and collar    {a}°') for a in [0,-35,44]],3)
    group=[]
    for name,j,k,a in [('Standing',0,'L_Hand',59),('Standing',0,'R_Hand',-48),
                       ('Attack',40,'L_Hand',62),('Cast',48,'R_Hand',-37)]:
        q=read_clip(name)
        which=np.flatnonzero([bones[t].startswith(k[:2]+'Finger') for t in J[:,0]])
        p=mix(q['p'][j,index(k)],q['v'][j,which].mean(0),.57)
        group.append((shot(name,j,a,418,358,289,p,14,ss=2),f'{name}   {k}   {j/60:.2f} s'))
    board('hands',group,2)
    board('metalwork',[(shot(a=a,span=h,p=p,ss=2),label) for a,h,p,label in
        [(0,234,[15,-75,1050],'Plates and cords'),(85,228,[246,-120,1225],'Armband'),
         (61,224,[254,-249,1045],'Left cuff'),(-78,216,[-222,-91,948],'Right cuff')]],2)
    board('feet',[(shot(a=a,w=478,h=340,span=370,p=[0,-90,125],tilt=tilt,ss=2),f'Feet   {a}°') for a,tilt in [(0,9),(-60,12),(90,13),(180,6)]],2)
    board('fabric',[(shot(a=a,w=496,h=525,span=h,p=p,tilt=tilt,ss=2),title) for a,h,p,tilt,title in
        [(0,989,[0,0,583],0,'Skirt'),(180,1320,[0,48,726],0,'Back flutes'),
         (37,573,[73,-100,280],3,'Outer hem'),(-15,814,[0,0,237],-23,'Inner fold')]],2)
    board('cloak_5m',[(shot(a=a,w=422,h=510,span=2070,p=[0,0,854],ss=2,d=5000),f'5 m     {a}°') for a in [145,180,-145]],3)
    pole=np.load(work/'wand_uv.npz')
    mesh=[(pole['positions']*1000,pole['normals'],pole['uv']*[1,-1]+[0,1],np.arange(len(pole['tags'])),textures('wand','a'))]
    board('wand',[(render3(mesh,a,(376,530),203,(0,0,350),ss=2),f'Wings and crystal    {a}°') for a in [0,-54,145]],3)
def action(name,j,a):
    tilt=21 if name=='Dead' else 0
    v=body(name,j)[0]
    axes=camera(a,tilt)
    proj=v@axes.T
    mid=(proj.min(0)+proj.max(0))/2
    span=max(np.ptp(proj[:,1]),np.ptp(proj[:,0])*1.15)*1.09
    return (shot(name,j,a,476,544,span,mid@axes,tilt,ss=2),f'{name}    {j/60:.3f} s    {a}°')
def actions():
    details=[]
    for name,frames in [('Attack',[24,40]),('Cast',[24,48])]:
        board(name+'_paint',[action(name,j,a) for j in frames for a in [0,90,180]],3)
        for j in frames:
            for k,a in [('L_UpperArm',54),('R_UpperArm',-64)]:
                p=read_clip(name)['p'][j,index(k)]
                details.append((shot(name,j,a,346,322,360,p,-12,ss=2),f'{name}    {j/60:.2f} s   {k}'))
    board('armholes',details,4)
    board('motion',[action(k,j,a) for k,j in [('Walking',16),('Hit',17),('Dead',4)] for a in [0,90,180]],3)
if __name__=='__main__':
    for job in sys.argv[1:] or ['portraits','comparisons','tiers','standing','details','actions']:
        dict(portraits=portraits,comparisons=comparisons,tiers=tiers,standing=standing,details=details,actions=actions)[job]()
