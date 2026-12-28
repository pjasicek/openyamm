"""Proof sheets from the packaged GLB, using the embedded textures and palette variants."""
import draw
from review import *
from palettes import looks,swatches,bitmap
from glblib import Glb
from PIL import ImageChops
def native(pid,i=0,head=False):
    im=bitmap(pid,i)
    a=np.array(im)
    a[np.all(a==a[0,0],axis=2),3]=0
    im=Image.fromarray(a)
    im=im.crop(im.getbbox())
    if head:
        w,h=im.size
        im=im.crop((int(.247*w),0,int(.753*w),int(h*.48)))
    return im
def match(im,width,h):
    img=Image.new('RGB',(width,h+30),gray)
    if im.mode=='RGB':
        alpha=ImageChops.difference(Image.new('RGB',im.size,gray),im).convert('L').point(lambda x:255 if x>10 else 0)
        im=im.crop(alpha.getbbox()).convert('RGBA')
    size=round(im.width*h/im.height)
    im=im.resize((size,h),Image.Resampling.NEAREST if im.height<160 else Image.Resampling.LANCZOS)
    img.paste(im,((width-size)//2,21),im)
    return img
def looks_sheet():
    full=[];heads=[]
    fr=frame('Standing',0)
    for k,(key,pid) in enumerate(zip(looks,swatches)):
        draw.shader.look=k
        for crop,out in [(False,full),(True,heads)]:
            if crop:pic=shot(fr,0,1,H=.68,target=[0,1.008,.111],size=(369,489),ss=2)
            else:pic=shot(fr,0,1,H=1.44,target=[0,.65,.02],size=(405,510),ss=2)
            for im,lab in [(native(pid,head=crop),'ACT '+str(pid)),(pic,key)]:
                out.append(caption(match(im,306,416),lab))
    grid(full,6,'looks')
    grid(heads,6,'faces')
    draw.shader.look=list(swatches).index(58)
def turntable():
    fr=frame('Standing',0)
    out=[]
    for i,angle in enumerate(views):
        pic=shot(fr,angle,0,H=1.43,target=[0,.65,0],size=(470,592),ss=2)
        out.extend([caption(match(native(58,i),334,440),'sa'+str(i)),caption(match(pic,334,440),'LOD0')])
    grid([out[j] for j in [0,2,4,6,8,1,3,5,7,9]],5,'turn')
    for kind in ['weak','density']:
        draw.level(0,kind)
        grid([shot(fr,angle,10,.65,1.48,(346,494),ss=1) for angle in [0,-67,180,69]],4,kind)
    draw.level(0)
    details=[]
    for a,mid,h in [(0,[0,1.13,.14],.21),(-111,[-.3,.786,.0],.39),(159,[.04,.862,.04],.56),
                    (-58,[-.12,.41,-.09],.55),(-90,[-.12,.16,-.16],.37),(-45,[0,.86,.27],.44)]:
        details.append(shot(fr,a,0,H=h,size=(492,464),target=mid,ss=2))
    grid(details,3,'materials')
def tiers_sheet():
    tiers=[]
    for lev in range(4):
        draw.level(lev)
        for k,look in enumerate(looks):
            draw.shader.look=k
            tiers.append(caption(shot(frame('Standing',0),-19,4,.65,1.47,(163,230)),look))
    grid(tiers,9,'far_tiers')
    draw.level(0)
def levels():
    geom=Glb(model)
    moments=[('Standing',0,0),('Standing',0,-90),('Standing',0,180),('Attack',20/45,-90),('Jog',.27,-42),('Death',.72,50)]
    meters=[]
    for c,u,a in moments:
        lo,hi=geom.bounds(geom.frame(c,u*geom.end(c)))
        meters.append(np.linalg.norm(hi-lo))
    print('motion bounds diameters',meters)
    art={};sides=[]
    for lev in range(8):
        draw.level(lev)
        cells=[]
        for i,(c,u,az) in enumerate(moments):
            fr=frame(c,u)
            cells.append(shot(fr,az,6,H=[1.49,1.49,1.49,2.25,1.76,1.86][i],target=[0,[.66,.66,.66,.8,.71,.46][i],.25 if i==3 else -.31 if i==5 else 0],size=(356,394),ss=1))
        art[lev]=cells
        if lev<4:
            for angle in [-65,0,65,164]:
                sides.append(caption(shot(frame('Standing',0),angle,3,H=.59,target=[0,1.06,0],size=(332,339)),f'LOD{lev}'))
    tiers_sheet()
    grid(sides,4,'far_heads')
    for off,prefix,thresholds in [(0,'far',[500,200,80]),(4,'shadow',[256,192,64])]:
        grid([caption(x.copy(),str(i-off)) for i in range(off,off+4) for x in art[i]],6,prefix)
        for k,cut in enumerate(thresholds):
            pair=[]
            for i in [k+off,k+off+1]:
                for j,im in enumerate(art[i]):
                    h=round(cut*[1.49,1.49,1.49,2.25,1.76,1.86][j]/meters[j])
                    w=round(h*im.width/im.height)
                    pair.append(im.resize((w,h),Image.Resampling.LANCZOS))
            h=max(im.height for im in pair)
            w=max(im.width for im in pair)
            allpics=[]
            for j,im in enumerate(pair):
                cell=Image.new('RGB',(w,h+19),gray)
                cell.paste(im,((w-im.width)//2,(h-im.height)//2+18))
                allpics.append(caption(cell,f'{k+j//6} / {cut}'))
            grid(allpics,6,prefix+str(cut))
def heads():
    fr=frame('Standing',0)
    for pid,color in [(58,'brown'),(307,'white'),(303,'black'),(304,'blond')]:
        draw.shader.look=list(swatches).index(pid)
        compare=grid([match(native(pid,i,True),512,252) for i in range(5)],5)
        plate=grid([shot(fr,angle,0,H=.704,target=[0,.968,.043],size=(512,700),ss=2)
                    for angle in views],5)
        sheet=Image.new('RGB',(plate.width,plate.height+compare.height))
        sheet.paste(compare)
        sheet.paste(plate,(0,compare.height))
        sheet.save(R/f'head_{color}.jpg',quality=97,subsampling=0)
    draw.shader.look=list(swatches).index(58)
def profiles():
    pose=frame('Standing',0)
    side=shot(pose,-90,0,H=1.42,target=[0,.65,0],size=(690,792),ss=2)
    grid([caption(match(im,610,720),label) for im,label in [(native(58,2),'sa2'),(side,'LOD0')]],2,'side')
    for name,clips in [('beard_motion',[('Attack',[0,10,14,18,20,25],45),('Hit',[0,3,6,8,11,16],19),
                                        ('Walking',[0,8,16,24,32,40],48)]),
                       ('beard_follow',[('Fidget',[0,16,27,42,55,61],75),('Jog',[0,6,12,17,23,29],34),
                                        ('Death',[0,9,15,20,25,36],36)])]:
        out=[]
        for clip,keys,last in clips:
            for i in keys:
                pose=frame(clip,i/last)
                points=pose[0][np.isin(draw.parts,['hook','beard'])]
                center=(points.min(0)+points.max(0))/2
                h=max(.81,np.ptp(points[:,2])*1.39)
                pic=shot(pose,-90,0,H=h,target=center,size=(352,414),ss=2)
                out.append(caption(pic,f'{clip}   k{i}'))
        grid(out,6,name)

def repairs():
    heads()
    subset=['Rpalm','Rbrace','Rrivets','club']+['Rdigit'+str(i) for i in range(5)]
    out=[]
    for c,key,label in [('Standing',0,'Rest'),('Attack',13,'Wind-up'),('Attack',20,'Contact'),('Attack',25,'Follow-through')]:
        pose=frame(c,key/45)
        for az,el in [(0,28),(-90,8),(180,6),(90,13)]:
            center=pose[2]['Sword'][:3,3]+.025*pose[2]['B_R_Hand'][:3,1]
            out.append(caption(shot(pose,az,el,H=.25,target=center,size=(468,430),ss=2,only=subset),
                               f'{label}   k{key}    {az:+} / {el:+}'))
    grid(out,4,'grip')
    details=[]
    for angle,mid,h in [(-125,[0,.977,.06],.34),(-76,[-.14,.904,.046],.34),(155,[0,.965,.017],.36),
                        (178,[0,.719,.02],.34),(-87,[-.10,.195,-.14],.29),(0,[0,1.10,.16],.237),
                        (-15,[-.052,.599,.108],.183),(0,[-.038,1.113,.14],.114),(-35,[-.319,.603,.044],.209)]:
        details.append(shot(fr,angle,0,H=h,size=(574,507),target=mid,ss=2))
    grid(details,3,'fleece')
if __name__=='__main__':
    for job in sys.argv[1:]:globals()[job]()
