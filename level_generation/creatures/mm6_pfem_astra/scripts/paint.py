"""Process the two Meshy returns on the frozen triangle layouts. Bind positions in mm."""
import sys,json,hashlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from numpy import exp,sin,cos,pi
from texels import P,sample
sys.path.insert(0,str(P.parent/'claude_shared'))
sys.path.insert(0,str(P.parents[2]/'tools'))
import material_classes_to_orm as classes
import normal_map_convention
import gutter_fill
work=P/'work'
out=P/'textures'
skin=np.array([210,151,115],dtype='f')
coloured=('Bodice','Hem lower','Hem upper')
labels={1:'Arm Skin Face Lip Neck Calf Foot Hand Ear',2:'Hair Braid Brow Lash',4:'Nail',
        6:'Pupil Eye Iris Limbus',8:'Cuff Chemise Sleeve Belt Sole Shoe Strap Band Tie Lining Skirt Bodice',9:'Brass'}
lookup={k:i for i,words in labels.items() for k in words.split()}
lookup.update({'Hem lower':8,'Hem upper':8})

def sat(x): return np.clip(x,0,1)
def mix(a,b,w): return a+(b-a)*sat(w)[:,None]
def img(data): return Image.fromarray(np.clip(data+.5,0,255).astype('uint8'))

def hairline(x,y,z):
    q=abs(x)
    boundary=1590+3.2*sat(q/9)-.009*q*q-.023*np.maximum(0,q-35)**2
    fine=.25*cos(3*q+.75*z)+.3*sin(q*2.2+.67*z)+.45*sin(q*.44+.28*z)
    root=sat(.58+(z-boundary+fine)/6)
    temple=sat(.5+(z-1515-.0158*np.minimum(y+21,0)**2+fine+np.maximum(q-74,0)*.62)/7)
    nape=sat((1498-z)/10)*sat((y-10-.19*(1481-z)+fine)/9)*sat((z-1433)/13)
    return np.maximum.reduce([root,temple,nape])

def portrait(rgb,x,y,z,tag):
    q=abs(x)
    if tag in ('Hair','Braid'):
        # Lift the undercuts beside the ears more than the sunlit parting.
        low=sat((1540-z)/43)*sat((104-y)/49)*sat((q-37)/26)
        shadow=sat((160-rgb[:,0])/125)
        rgb=rgb*[.96,1.02,1.16]+[7,5,5]+shadow[:,None]*([19,12,8]+low[:,None]*[75,47,30])
    if tag=='Braid':
        # The Meshy fibres run lengthwise. Shade the alternating tucks on the 52 mm pitch of locks.py.
        d=1660-z
        u=(x-14*exp(-((d-298)/42)**2))/np.clip(46-(d-250)*.15,21,41)
        light=np.ones_like(d)
        for i in range(7):
            side=u*(-1)**i
            dist=d-(259+26*i)+side*(47-21*side)
            turn=sat((side+.38)/.34)*sat((1.2-side)/.63)
            light+=turn*(.16*exp(-((dist+13)/10)**2)-.32*exp(-(dist/6.2)**2))
        front=sat((y-104)/19)*sat((d-244)/10)*sat((409-d)/9)
        rgb=mix(rgb,(rgb*.68+[32,18,9])*light[:,None],front)
    if tag=='Tie':
        # Dark leather at the root and tip with a shallow groove between each wrap.
        rgb=(rgb*.68+[17,6,1])*(.94+.14*cos((z+.14*x)*.82))[:,None]
    if tag in ('Face','Ear','Hair'):
        # Meshy followed the loose wisps on 06 and 08. Keep the swept hair, clean the exposed skin.
        temple=sat((q-49)/6)*sat((8-y)/17)*sat((1569-z)/12)*sat((z-1469)/24)
        if tag=='Face':
            temple*=sat((y+70)/14)+sat((q-51)/6)
        if tag=='Ear': temple*=sat((1-y)/7)
        edge=hairline(x,y,z)
        feather=sat((.94-edge)*1.75)
        bare=skin*(.995-.15*edge)[:,None]
        rgb=mix(rgb,bare,temple*feather)
        # Blend through the jawline to the same neutral skin ground on both sets.
        if tag=='Face':
            jaw=sat((1458-z)/22)*sat((43-y)/15)
            rgb=mix(rgb,skin+[0,4,8],jaw)
        # Pull the isolated cool patch under each earlobe back into the cheek tone.
        lobe=sat((1487-z)/9)*sat((z-1439)/17)*sat((y+13)/9)*sat((29-y)/10)
        rgb=mix(rgb,skin*(1-.12*exp(-((z-1479)/6)**2))[:,None],lobe)
        if tag=='Ear':
            rgb=mix(rgb,skin*.95,.68*sat((1489-z)/8)*sat((16-y)/10))
    if tag in ('Eye','Iris','Limbus','Pupil'):
        # Warm the olive irises to hazel without lifting the pupil.
        rgb*=np.array([1.13,1.015,.97],dtype='f')
    if tag in ('Face','Brow'):
        if tag=='Face':
            # Suppress the vertical furrow down to the bridge without erasing brow hairs.
            calm=sat((z-1534)/11)*sat((27-q)/9)*sat((1586-z)/13)*sat((-y-67)/14)
            hair=sat((q-10)/3)*sat((1549-z)/4)*sat((177-rgb[:,0])/43)
            rgb=mix(rgb,[214,154,119],.92*calm*(1-hair))
        weight=sat((q-6)/5)*sat((53-q)/9)*sat((z-1536)/4)*sat((1554-z)/7)
        rgb=mix(rgb,skin,(.29+.23*sat((26-q)/12))*weight*sat((171-rgb[:,0])/60))
    if tag in ('Face','Eye'):
        # The painted lower lid is ink-dark under AO. Leave the lash roots darker above.
        rim=sat((17-abs(q-31))/4)*sat((z-1519)/4)*sat((1529-z)/3)
        rgb=mix(rgb,skin,.18*rim*sat((122-rgb[:,0])/50))
    if tag=='Lip': rgb*=np.array([1.07,1.02,.97],dtype='f')
    return rgb

def skin_detail(tag,x,y,z,detail):
    # The arms and hands picked up a woven grain. Retain the smaller variations in the paint.
    tone=1+.0022*detail
    if tag=='Neck':
        tone=1+.00075*detail*sat((1410-z)/20)
        tone-=.054*exp(-((abs(x)-23+.21*(z-1381))/6)**2)*sat(-y/28)*sat((1420-z)/16)
        throat=sat((z-1398)/31)*sat((31-y)/28)
        return skin*tone[:,None]+throat[:,None]*[0,4,8]
    elif tag=='Skin':
        tone+=.055*exp(-((z-1342-.18*abs(x))/6)**2)*sat(-y/28)
    elif tag=='Nail':
        return np.array([224,157,129],dtype='f')*tone[:,None]
    elif tag=='Hand':
        # Reinforce the creases and fingertip colour at the joint rings in arms.py.
        h=np.array([.54,-.15,-.835])
        n=np.cross(h,[.62,.78,.26])
        n/=np.linalg.norm(n)
        a,b,w=(np.stack([abs(x)-396,y-1,z-919],1)@np.array([np.cross(n,h),n,h]).T).T
        k=np.clip(np.round((a+28.5)/19),0,3).astype(int)
        shift=(k-1.5)*19
        t=(w-92+8*(shift/38)**2+3*shift/38)/np.take([68.5,75.5,69.7,54.5],k)
        for ring in [.405,.705]:
            dist=(t-ring)*70+.65*sin(a*.33)
            tone+=.009*exp(-((dist-2.6)/1.6)**2)-.018*exp(-(dist/1.8)**2)
        tone=1+.52*(tone-1)+.038*cos((a+8)*pi/9.5)*sat((w-7)/20)*sat((94-w)/21)*sat((b+5)/9)
        return mix(skin,[211,121,99],.29*sat((w-94)/43))*tone[:,None]
    return skin*tone[:,None]

def body(rgb,xyz,face,tags):
    def region(*names): return np.isin(tags,names)[face]
    lum=rgb.mean(-1)
    detail=(lum-nd.gaussian_filter(lum,4)).clip(-16,16)
    for tag in ('Arm','Skin','Hand','Nail','Neck','Calf','Foot'):
        m=region(tag)
        rgb[m]=skin_detail(tag,*xyz[m].T,detail[m])
    nail=region('Nail')
    rgb[nail&~nd.binary_erosion(nail,iterations=2)]*=.86
    # Move the paint boundaries to the garment seams. Normalise both cloth colours
    # to the same fold brightness, excluding transition pixels from the local average.
    r,g,b=rgb.transpose(2,0,1)
    green=(g>r*.96)&(b<g*.76)
    flax=(b>g*.81)&(r>g)&(r<1.23*g)
    wool=region(*coloured)
    border=region('Skirt')&(xyz[:,:,2]<400)
    olive=nd.binary_erosion(green,iterations=4)
    cream=nd.binary_erosion(flax,iterations=4)
    valid=(olive|cream)&(wool|border)
    level=(g/np.where(green,80.,182.)).clip(.63,1.22).astype('f')
    weight=nd.gaussian_filter(valid.astype('f'),6)
    smooth=nd.gaussian_filter(level*valid,6)
    smooth=(smooth+.005)/(weight+.005)
    # Only repair overflow on linen. Preserve the deep shadows between pleats.
    spill=border&nd.binary_dilation(green,iterations=4)
    rgb[spill]=smooth[spill,None]*np.array([199,182,161])
    fix=region('Bodice')&~olive
    shade=smooth[fix]+.72*valid[fix]*(level[fix]-smooth[fix])
    rgb[fix]=shade[:,None]*np.array([69,80,42])
    hem=region('Hem lower','Hem upper')
    # Carry the fine weave across the old stripe edge without stretching the last row of pixels.
    weave=nd.gaussian_filter(lum,1)-nd.gaussian_filter(lum,3)
    relief=weave[hem]/np.where(green[hem],80.,158.)
    shade=smooth[hem]+.55*valid[hem]*relief.clip(-.14,.14)
    rgb[hem]=shade[:,None]*np.array([69,80,42])
    # Carry the pleat shading through the full white stripe including the narrow return.
    stripe=border&(xyz[:,:,2]<326)
    rgb[stripe]=np.array([199,182,161])*(.26+.74*smooth[stripe]+.002*detail[stripe])[:,None]
    leather=region('Belt','Shoe','Strap','Sole')
    rgb[leather]=rgb[leather]*[.88,.96,1.08]+[3,3,7]
    # Curved light on the vamp, a thin welt and a rolled edge on the ankle strap.
    for tag in ('Shoe','Strap','Sole'):
        m=region(tag)
        x,y,z=xyz[m].T
        x=abs(x)-133+(y-12)*.137
        grain=.0035*detail[m]+.12*(lum[m]/64-1).clip(-.6,.6)
        if tag=='Shoe':
            toe=exp(-((z-28+.005*x*x)/8)**2-(x/30)**2)*sat((-y-110)/28)
            lip=exp(-((z-14)/1.6)**2)
            light=.88+.16*sat((z-16)/20)+.235*toe+.15*lip+grain
            rgb[m]=light[:,None]*[130,83,56]+toe[:,None]*[4,8,11]
        elif tag=='Strap':
            h=z-85+7*np.clip((17-y)/51,-1,1)
            light=1+.26*exp(-((abs(h)-4)/1.4)**2)-.27*sat((abs(h)-4)/2)+grain
            rgb[m]=light[:,None]*[116,69,41]
        else:
            rgb[m]=(.86+.36*sat(z/10)+grain)[:,None]*[69,42,26]
    # The skirt lining is shaded linen. It must not stay bright green on the other tiers.
    m=region('Lining')
    rgb[m]=np.array([94,80,62])*(lum[m]/60).clip(.7,1.2)[:,None]
    return rgb

def compose(part):
    head=part=='head'
    prefix='pfem_head' if head else 'pfem'
    size=1024 if head else 2048
    job=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs'][part+'_curlfree']
    assert job['status']=='SUCCEEDED'
    def asset(key):
        record=job['downloads'][key]
        path=P/record['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256']
        return path
    def load(kind):
        im=Image.open(asset('texture_urls_0_'+kind))
        n=2048 if kind=='roughness' else 4096
        assert im.size==(n,n)
        return im
    uv=gutter_fill.uv_triangles(work/f'{part}.glb')
    assert np.array_equal(uv,gutter_fill.uv_triangles(asset('model_urls_glb')))
    tags=np.load(work/f'{part}_uv.npz')['tags']
    face,xyz,inside=sample(part,4096)
    rgb=np.array(load('base_color').convert('RGB'),'f')
    if head:
        for tag in ('Face','Ear','Hair','Braid','Tie','Brow','Eye','Iris','Limbus','Pupil','Lip'):
            m=(tags==tag)[face]
            rgb[m]=portrait(rgb[m],*xyz[m].T,tag)
    else:
        rgb=body(rgb,xyz,face,tags)
        mask=np.isin(tags,coloured)[face]
        m=np.zeros((1024,1024,3),'uint8')
        for channel,parts in enumerate([['Bodice'],['Hem lower','Hem upper']]):
            weight=np.isin(tags,parts)[face]
            m[:,:,channel]=Image.fromarray(weight.astype('uint8')*255).resize((1024,1024),Image.Resampling.BOX)
        Image.fromarray(m).save(out/'pfem_region_mask.png')
        np.save(work/'body_core.npy',(mask&inside).reshape(size,2,size,2).all((1,3)))
    assert np.isfinite(rgb).all()
    base=img(rgb).resize((size,size),Image.Resampling.LANCZOS)
    base.save(work/f'{part}_base.png')
    del xyz,face,rgb,inside
    face,xyz,inside=sample(part,1024)
    code=np.array([lookup[k] for k in tags],dtype='uint8')[face]
    x,y,z=xyz.transpose(2,0,1)
    if head:
        fringe=hairline(x,y,z)
        code[((tags=='Face')[face]|((tags=='Ear')[face]&((z>1500)|(z<1482))))&(fringe>.5)]=2
        code[(tags=='Hair')[face]&(z<1483)&(y<34)&(fringe<.5)]=1
    covered=gutter_fill.coverage(uv,1024,1024)
    Image.fromarray(code*covered).save(out/f'{prefix}_material_classes.png')
    rough=np.asarray(load('roughness').convert('L').resize((1024,1024),Image.Resampling.LANCZOS),'f')/255
    spec=np.array([0]+[classes.TABLE[i][3] for i in range(1,12)])[code]
    orm=np.stack((spec,classes.roughness_map(code,rough,1),np.zeros_like(rough)),axis=-1)
    throat=(code==1)&(z>1413)&(z<1448)&(y<36)
    orm[throat,1]=np.median(orm[code==1,1]).clip(*classes.TABLE[1][2])
    img(255*orm).save(out/f'{prefix}_orm.png')
    normal=load('normal').convert('RGB')
    correlation=normal_map_convention.measure(np.array(normal))
    assert abs(correlation)>.15
    n=np.asarray(normal.resize((1024,1024),Image.Resampling.LANCZOS),'f')/127.5-1
    if correlation<0: n[:,:,1]*=-1
    gain=np.select([code==1,code==2,code==6],[.14,.55,0],.72)
    if not head:
        gain[np.isin(tags,['Hand','Strap','Shoe','Hem upper','Hem lower'])[face]]=.095
    gain[throat]=0
    n[:,:,:2]*=gain[:,:,None]
    n[:,:,2]=np.maximum(n[:,:,2],.2)
    result=img(127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True))
    result.save(out/f'{prefix}_normal.png')
    print(part,len(tags),'triangles, normal correlation',correlation,'to',normal_map_convention.measure(np.array(result)),flush=True)

if __name__=='__main__':
    for name in sys.argv[1:] or ['head','body']: compose(name)
