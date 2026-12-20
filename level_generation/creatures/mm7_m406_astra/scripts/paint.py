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
from mail import panels,links
from scipy.ndimage import gaussian_filter
out.mkdir(exist_ok=True)
labels={1:'Arm Face Lash Lid Lip Nostril',2:'Dye Blue Tabard Panel Lining',3:'Beard Brow',
        6:'Pupil Eye Iris',8:'Belt Binding Strap Sole Glove Gusset',
        9:'Buckle Coif Mail KneeMail Crest Rim Lames Plate Band Knuckle Dome Rivet Gold'}
lookup={k:i for i,words in labels.items() for k in words.split()}
Y=np.array([.27,.63,.1],'f')
def img(x):return Image.fromarray(np.uint8(np.clip(x+.5,0,255)))
def mix(a,b,x):return a+(b-a)*np.clip(x[:,None],0,1)

def parts(a):
    labels=a['tags'].astype('U12')
    panels=json.loads((work/'sections.json').read_text())['panels']
    verts=[i for panel in panels for row in panel for side in row for i in side]
    hem=np.isin(np.load(work/'bound.npz')['tri'][a['which']],verts).all(1)&(labels=='Binding')
    labels[hem]='Lining'
    return labels

def clean_patch(rgb,valid):
    # Reuse a clean patch of this very return to cover misplaced features.
    radius=nd.distance_transform_edt(valid)
    i,j=np.unravel_index(radius.argmax(),radius.shape)
    d=int(.69*radius[i,j])
    assert d>=6,d
    patch=rgb[i-d:i+d,j-d:j+d].copy()
    print('sample',i,j,d,patch.mean((0,1)),flush=True)
    return patch

def stamp(patch,u,v):
    y=v+.63*sin(u*.091)
    x=u+.72*cos(v*.11)
    return np.stack([nd.map_coordinates(c,(y,x),order=1,mode='reflect') for c in patch.transpose(2,0,1)],1)

def repair(tags,face,xyz,rgb,inside,head):
    r,g,b=rgb.transpose(2,0,1)
    if head:
        # Projected rivets miss the mesh studs on the band and side straps. Clone the dome's steel.
        steel=np.isin(tags,['Dome','Band','Crest'])[face]
        source=(tags=='Dome')[face]&inside&(r-b<19)
        patch=clean_patch(rgb,source)
        warm=steel&(r-b>29)&(g-b>15)
        fade=gaussian_filter(nd.maximum_filter(warm,37).astype('f'),6)
        fade[(tags=='Band')[face]]=1
        m=steel&(fade>.01)
        x,y,z=xyz[m].T
        u=np.arctan2(x,-15-y)*680
        rgb[m]=mix(rgb[m],stamp(patch,u,7*z),fade[m])
        return
    arm=(tags=='Arm')[face]
    # A 90 px square of intact triceps texture on the frozen body atlas.
    spot=np.s_[1779:1869,1587:1677]
    assert arm[spot].all() and inside[spot].all()
    patch=rgb[spot].copy()
    # Blend back real, unmarked skin around the two painted slashes on each arm.
    marks=arm&(r-g>47)
    fade=gaussian_filter(nd.maximum_filter(marks,67).astype('f'),12)
    x,y,z=xyz[arm].T
    healthy=stamp(patch,2.49*y+1.23*abs(x),2.52*z-.94*abs(x))
    rgb[arm]=mix(rgb[arm],healthy,fade[arm])
    # Borrow the return's clean linen for the broken back projection, linings and stripe margins.
    cloth=np.isin(tags,['Blue','Tabard','Panel','Lining','Dye'])[face]
    source=(tags=='Panel')[face]&inside&(xyz[:,:,1]<-40)&(r>145)&(r-g<16)
    patch=clean_patch(rgb,source)
    x,y,z=xyz[cloth].T
    linen=stamp(patch,2.54*x+.72*y+1.74*sin(z*.09),2.51*z+1.4*cos(x*.08))
    old=rgb[cloth]
    amount=np.maximum((y+83)/31,1-(abs(x)-5)/6)
    amount[(tags=='Lining')[face][cloth]]=1
    amount[(x<0)&(z>1034)]=1
    amount[(z<1020)&(x<0)&(old[:,2]-old[:,0]<67)]=1
    amount[(x>0)&(old[:,2]-old[:,0]>25)]=1
    rgb[cloth]=mix(old,linen,amount)

def cloth(x,y,z,rgb,l,f,lining,fold):
    # The return projects the front blue onto random parts of the back. Recover weave
    # from both paints, rejecting the leaked edges before re-establishing the split.
    lanes=z+.57*x
    stripe=(lanes>1054)&(lanes<1190)&((lanes-1054)%48<32)
    dye=(x<0)&~stripe
    r,g,b=rgb.T
    sat=np.maximum(b-r,0)
    light=np.where(sat>55,(l-f-39)*.93,(l-f-165)*.37).clip(-19,16)
    weave=(f*np.where(sat>55,1.6,.74)).clip(-15,15)
    # Irregular warp and weft continuous across cuts, in millimetres.
    u=x+.19*y+.38*sin(.14*z+.21*x)
    v=z+.26*sin(.4*x-.06*y)
    weave+=8.7*sin(2.58*u)+8.7*cos(2.54*v)+4.2*sin(2.94*u)*cos(3.1*v)
    level=light+weave+fold
    if lining:level=level*.69-26
    base=(np.array([204,197,181],'f')+level[:,None])
    # Isolate two faded marks from the front reference. No transferred marks on other surfaces.
    stains=(y<0)&(x>16)&(((z-1280)**2+(x-75)**2<41**2)|((z-898)**2+(x-95)**2<39**2))
    fade=exp(-((z-1280)**2+(x-75)**2)/580)+exp(-((z-898)**2+(x-95)**2)/509)
    base=mix(base,base*[.79,.44,.35],stains*fade*np.clip((r-g-9)/71,0,.87))
    base[dye]=(1+level[dye,None]/158)*[53,92,170]
    return base,dye

def surface(tag,x,y,z,rgb,l,f):
    r,g,b=rgb.T
    broad=l-f
    if tag in ('Face','Lid','Lash'):
        # Keep the projected whiskers and cheek colour. Lift the brow sockets and quiet the furrows.
        socket=exp(-((abs(x)-26)/21)**4-((z-1506)/11)**2)
        bridge=exp(-(x/11)**2-((z-1510)/7)**2)
        skin=rgb*[1.17,1.14,1.015]+[1,1,1]
        shadow=((126-broad).clip(0,89)*(.79*socket+1.08*bridge))
        skin+=shadow[:,None]*[1.2,.87,.61]
        return skin-.27*f[:,None]
    if tag in ('Eye','Iris','Pupil'):
        # Keep the pigment of the projected iris within the actual lid aperture.
        if tag=='Eye':return [182,158,135]+(.35*(l-98)).clip(-27,19)[:,None]
        rad=np.hypot(abs(x)-29.7,z-1499.1)
        tint=(.47*(l-90)+10*cos(22*np.arctan2(z-1499,abs(x)-29.7))).clip(-25,22)
        col=[88,58,33]+tint[:,None]
        col[rad>4.6]*=.58
        if tag=='Pupil':col=col*.12+4
        return col+185*exp(-((abs(x+1.15)-29.8)**2+(z-1500.8)**2)/.73)[:,None]
    if tag=='Beard':return rgb*[1.18,1.12,1.1]+.3*f[:,None]
    if tag=='Brow':return rgb*[1.16,1.11,1.05]+[23,16,11]
    if tag=='Lip':return rgb*[1.05,1.1,1.04]
    if tag=='Nostril':return rgb*[1.10,1.08,1.0]
    if tag=='Arm':
        # Red marks depress green and blue. Inpaint these areas from nearby clean skin.
        skin=rgb*[1.42,1.33,1.19]-.63*f[:,None]
        return mix(skin,((broad-104).clip(-19,20)*.77+.43*f)[:,None]+[187,127,85],.4+(r-g-35)*.084)
    if tag=='Binding' and z.min()>1300:
        return [86,52,30]+.36*(l-np.median(l)).clip(-26,22)[:,None]
    if tag=='Sole' and z.max()>18:
        leather=[50,34,22]+.43*(l-92)[:,None]
        return mix(leather,[140,145,151]+.77*(l-92)[:,None],(z-15)/2)
    if tag in ('Gold','Rivet'):
        level=(broad-134).clip(-47,39)*1.05+.71*f.clip(-42,52)
        return (1+level[:,None]/171)*[221,159,40]
    if tag in ('Plate','Lames','Dome','Crest','Knuckle','Band','Buckle','Rim'):
        # The dark grain in the return is very sharp. Keep the larger scratches and worn seams.
        peak=177 if tag=='Rim' else 158
        med=np.median(broad)
        shade=(broad-med).clip(-73,69)*.94+.5*f.clip(-48,49)
        bright=peak+shade
        steel=bright[:,None]+(rgb-l[:,None]).clip(-18,20)*.42+[-7,0,6]
        if tag in ('Dome','Band','Crest'):
            steel=mix(steel,np.array([peak-3,peak,peak+5]),(r-b-19)/28)
        return steel
    tint={'Belt':[75,45,24],'Sole':[47,32,22],'Gusset':[43,34,29],'Glove':[64,43,29],
          'KneeMail':[84,81,80],'Strap':[91,53,28],'Binding':[85,52,32]}[tag]
    return (1+.0068*((broad-np.median(broad))*.85+.68*f).clip(-63,73))[:,None]*tint

def compose(part):
    head=part=='head'
    prefix='m406_head' if head else 'm406'
    size=1024 if head else 2048
    job=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs'][part]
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
    a=np.load(work/f'{part}_uv.npz')
    tags=parts(a)
    face,xyz,inside=sample(part,4096)
    rgb=np.array(load('base_color').convert('RGB'),'f')
    chain=np.isin(tags,['Mail','Coif'])[face]
    height=np.zeros((4096,4096),'f')
    value,height[chain]=links(a,layout,face[chain],xyz[chain])
    repair(tags,face,xyz,rgb,inside,head)
    lum=rgb@Y
    detail=lum-gaussian_filter(lum,3)
    level=lum[chain]
    patina=.98+.0013*(level-np.median(level)).clip(-82,100)+.00085*detail[chain]
    rgb[chain]=(value*patina)[:,None]*[213,217,221]
    dye=np.zeros_like(chain)
    if not head:
        # Accentuate the actual relief in the hanging flutes and folds above the belt.
        cloth_mask=np.isin(tags,['Dye','Tabard','Panel','Blue'])[face].astype('f')
        avg=lambda q:nd.uniform_filter(q,95)
        depth=abs(xyz[:,:,1])
        fold=np.clip((depth-avg(cloth_mask*depth)/np.maximum(.01,avg(cloth_mask)))*1.45,-16,13)
    for tag in sorted(set(tags)-{'Mail','Coif'}):
        m=(tags==tag)[face]
        args=(*xyz[m].T,rgb[m],lum[m],detail[m])
        if lookup[tag]==2:
            rgb[m],dye[m]=cloth(*args,tag=='Lining',fold[m])
        else:rgb[m]=surface(tag,*args)
    if head:
        # A narrow dark seat and bright roll at each raised stud and cross strap.
        for region,tags_under in [('Rivet',['Binding','Crest','Band','Dome']),('Crest',['Dome'])]:
            dist=nd.distance_transform_edt((tags!=region)[face])
            under=np.isin(tags,tags_under)[face]
            rgb[under]*=(1-.45*exp(-dist[under]/6.3))[:,None]
    assert np.isfinite(rgb).all()
    base=img(rgb).resize((size,size),Image.Resampling.LANCZOS)
    mask=np.zeros((1024,1024,3),'uint8')
    mask[:,:,0]=Image.fromarray(dye.astype('uint8')*255).resize((1024,1024),Image.Resampling.BOX)
    assert bool(mask.any())!=head
    del xyz,face,rgb,inside,chain,lum,detail,dye
    face,xyz,inside=sample(part,1024)
    code=np.array([lookup[k] for k in tags],dtype='uint8')[face]
    chain=np.isin(tags,['Mail','Coif'])[face]
    covered=gutter_fill.coverage(uv,1024,1024)
    def save(kind,data):
        pixels=np.asarray(data)
        hit=covered if len(pixels)==1024 else gutter_fill.coverage(uv,size,size)
        result=gutter_fill.pad(pixels,hit)
        Image.fromarray(result).save(out/f'{prefix}_{kind}.png')
    # A 4x4 box can straddle the belt or a chevron. Keep antialiasing on the dyed side only.
    if not head:
        x,_,z=xyz.transpose(2,0,1)
        lane=z+.57*x
        white=(lane>=1054)&(lane<1182)&((lane-1054)%48<32)
        mask[(code!=2)|(x>=0)|white]=0
    save('region_mask',mask)
    save('basecolor',base)
    Image.fromarray(code*covered).save(out/f'{prefix}_material_classes.png')
    rough=np.asarray(load('roughness').convert('L').resize((1024,1024),Image.Resampling.LANCZOS),'f')/255
    spec=np.array([0]+[classes.TABLE[i][3] for i in range(1,12)])[code]
    metal=np.where(chain,.37,(code==9)*.74)
    gold=np.isin(tags,['Rivet','Gold'])[face]
    metal[gold]=0
    metal[((tags=='Sole')[face])&(xyz[:,:,2]>16)]=.74
    spec[gold]=.71
    spec[code==6]=.058
    roughness=classes.roughness_map(code,rough,1)
    h=np.array(Image.fromarray(height).resize((1024,1024),Image.Resampling.LANCZOS))
    spec[chain]=.59*np.clip((h[chain]+.18)*.83,0,1)
    roughness[chain]=(.45-h[chain]*.058).clip(.30,.46)
    save('orm',img(255*np.stack((spec,roughness,metal),axis=-1)))
    normal=load('normal').convert('RGB')
    correlation=normal_map_convention.measure(np.array(normal))
    assert abs(correlation)>.15
    n=np.asarray(normal.resize((1024,1024),Image.Resampling.LANCZOS),'f')/127.5-1
    if correlation<0:n[:,:,1]*=-1
    gain=np.select([code==1,code==6,chain,code==9,code==2],[.12,0,.05,.48,.15],.29)
    gain[np.isin(tags,['Band','Rim','Crest','Rivet','Buckle'])[face]]=.12
    gain[(tags=='Arm')[face]]=0
    gain[np.isin(tags,['Band','Crest','Dome'])[face]]=0
    gain[code==2]=0
    n[:,:,:2]*=gain[:,:,None]
    n[:,:,2]=np.maximum(n[:,:,2],.6)
    dy,dx=np.gradient(h)
    density=json.loads((P/f'review/s3/{part}_before.json').read_text())['materials'][0]['median_px_m']
    n[chain,:2]+=.91*density/size*np.stack([-dx[chain],dy[chain]],1)
    result=img(127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True))
    save('normal',result)
    print(part,len(tags),'triangles, normal correlation',correlation,'to',normal_map_convention.measure(np.array(result)),flush=True)

if __name__=='__main__':
    layout=panels()
    for name in sys.argv[1:] or ['head','body']:compose(name)
