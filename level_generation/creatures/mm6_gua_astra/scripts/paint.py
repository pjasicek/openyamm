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
skin=np.array([189,128,85],dtype='f')
mail=['Coif','Skirt','Hauberk','Coif trim']
regions=[['Sleeve','Cuff'],['Trousers'],mail]
labels={1:'Arm Face Lash Hand Collar',4:'Nail',6:'Eye Pupil Iris Limbus',
        8:'Sleeve Cuff Trousers Shoe Sole Belt Lining Binding Window',
        9:'Coif Skirt Hauberk Brass Crest Rivet Nasal Dome Rim'}
lookup={k:i for i,words in labels.items() for k in words.split()}
lookup['Coif trim']=9

def sat(x):return np.clip(x,0,1)
def mix(a,b,w):return a+(b-a)*sat(w)[:,None]
def img(data):return Image.fromarray(np.clip(data+.5,0,255).astype('uint8'))

def surface(tag,x,y,z,rgb,lum,detail):
    a=abs(x)
    f=detail.clip(-32,32)
    grain=.0025*f
    if tag in ('Crest','Rim','Nasal','Face','Lash','Belt','Shoe','Arm','Hand','Collar','Dome'):
        # Aperiodic tooling and pores. Sample the same 3D field on both sides of each UV cut.
        noise=np.random.default_rng(763).standard_normal((73,73,73),dtype='f')
        def grit(scale):
            return nd.map_coordinates(noise,[x*scale,y*scale,z*scale],mode='grid-wrap',order=1)
        stipple=.61*grit(1.25)+.35*grit(2.4)+.24*grit(.28)
    if tag in ('Pupil','Iris','Eye','Limbus'):
        dx=a-34
        dz=z-1712.65
        angle=np.arctan2(dz,dx)
        radius=np.hypot(dx,dz)
        edge=sat((radius-2.25)*1.6)*sat((6.15-radius)*1.05)
        fleck=sin(23*angle+.9*radius)+cos(39*angle-1.6*radius)
        eye=([32,19,15]+(edge*(1-.09*dz+.14*fleck+grain))[:,None]*[83,39,12])
        eye=mix([12,8,7],eye,sat((radius-2.19)*2.1))
        eye+=np.exp(-((x-np.sign(x)*34+1.55)**2+(dz-1.67)**2)/.265)[:,None]*[160,156,150]
        white=np.array([205,181,160])-(sat((abs(dx)-7)/8)+sat((dz-1)/5))[:,None]*[34,47,44]
        white-=sat((dz-.10*dx-1)/3)[:,None]*[52,49,46]
        return mix(eye,white,sat((radius-5.7)*1.9))
    if tag in ('Face','Lash'):
        u=(a-34)/15.2
        arc=1712+u*1.6
        shift=z-arc
        socket=exp(-.65*(u**2+(shift/8)**2))
        lid=exp(-((shift-7.5+3*u*u)/1.15)**2)*sat(1.7-abs(u))
        blush=exp(-((abs(shift)-5)/4)**2-.48*u*u)
        shade=1-.18*socket-.11*lid+.003*f
        rim=abs(shift)-np.where(shift>0,5.55,4.42)*np.sqrt(sat(1-u*u))*(1-.14*abs(u))
        crease=sat(2.2-abs(u)*1.6)*(exp(-((rim-2.55)/.64)**2)*.097+exp(-((rim-.25)/.8)**2)*.12)
        nose=sat((20-a)/11)
        shade+=.04-.046*nose-.088*sat((abs(u)-1)/1.5)-crease
        base=(skin+[3,5,6])*shade[:,None]+blush[:,None]*[11,-4,-2]
        base+=.19*(rgb-[137,82,63]).clip(-35,50)+1.2*sin(x*3.1+y*1.6+z*2.7)[:,None]
        base+=stipple[:,None]*[10,12,11]
        base-=exp(-((rim-5.3-.48*sin(6*u))/1.3)**2)[:,None]*(shift<0)[:,None]*[11,14,12]
        fiber=.4*sin(a*3.1+z*.83+.71*stipple)+.35*sin(a*6.7-z*2.7)+.33*stipple
        brow=1725.8-.0067*(a-35)**2-.011*np.maximum(a-42,0)**2
        hair=exp(-((z-brow+.52*fiber)/2.04)**2)*sat((a-14)/6)*sat((59-a)/10)
        return mix(base,[60,32,20],hair*(.86+.13*fiber))
    if tag=='Nail':return [196,139,104]+f[:,None]*.16
    if tag in ('Arm','Hand','Collar'):
        if tag=='Collar':
            shade=1-.12*exp(-((a-29+.4*(z-1500))/8)**2)-.08*sat((z-1494)/45)
            return (skin+[4,3,1])*shade[:,None]+stipple[:,None]*6
        # The same skin field crosses the wrist and digit loops. Model tendons from the wrist to each MCP.
        palm=np.stack([a-487,y-21,z-1038],1)
        along=palm@[.48,-.17,-.86]
        back=palm@[.86,-.20,.50]
        across=palm@[.24,.97,-.02]
        d=across-.08*along
        onback=sat(back/14+.10)
        veins=exp(-((d-9*sin(along*.033)-.048*along)/1.52)**2)
        veins+=exp(-((d-14+4*sin(along*.063)+.11*along)/1.23)**2)
        veins*=onback*sat((along+245)/100)*sat((76-along)/48)
        muscle=.036*cos(.12*d+.014*along)*sat(-along/70)
        tendons=0
        for offset in [-33,-10,11,33]:
            track=d-offset*(.42+.005*along)
            tendons+=.065*exp(-(track/3.5)**2)-.041*exp(-((track-4)/2.9)**2)
        tone=1+muscle+tendons*onback*exp(-((along-43)/74)**2)-sat((z-1150)/98)*.105
        base=skin*tone[:,None]+stipple[:,None]*10+.10*f[:,None]
        base+=veins[:,None]*[-22,-6,1]
        if tag=='Hand':
            from scipy.spatial import cKDTree
            joints=np.load(work/'motion.npz')
            knuckles=[i for i,k in enumerate(joints['names']) if any(
                k.startswith('Bip01 L '+digit) for digit in ['Thumb','Index','Middle','Ring','Pinky'])]
            dist,_=cKDTree(joints['h'][knuckles]*1000).query(np.stack([a,y,z],1))
            heat=exp(-(dist/13)**2)
            fold=exp(-((dist-11)/1.8)**2)
            base+=heat[:,None]*[5,-8,-6]-fold[:,None]*[8,9,7]
        return base
    if tag=='Lining':
        return np.where((z<125)[:,None],[101,57,34],[58,30,17])+grain[:,None]*34
    if tag in ('Binding','Window'):
        return (1+.6*grain)[:,None]*([62,34,19] if tag!='Window' else [46,25,14])
    if tag in ('Crest','Rivet','Brass'):
        warm=np.array([188,127,59] if tag=='Crest' else [222,163,78])
        if tag=='Crest':
            # The projected stud impressions were high of their actual centres.
            # Hammer marks follow the strips right up to the relief.
            edge=np.minimum(a,abs(y+9))
            bevel=sat((edge-10.4)/1.6)*sat((1850-z)/5)
            return warm+stipple[:,None]*[26,23,17]+.065*f[:,None]+bevel[:,None]*[19,21,23]
        return warm+.25*(rgb-warm).clip(-60,45)+.23*f[:,None]
    if tag in ('Dome','Rim','Nasal'):
        steel=np.array([82,78,75] if tag=='Dome' else [100,94,85])
        # Preserve the etched patina. Brass polished at the two rolled lips and edges of the bar.
        steel=steel+.76*(rgb-[61,51,44]).clip(-35,39)+.35*f[:,None]
        if tag=='Dome':
            gold=sat((rgb[:,0]-rgb[:,2]-29)/14)
            steel=mix(steel,[81,76,71]+.5*f[:,None],gold)
            spots=grit(.082)+.48*grit(.23)+.31*stipple
            patina=sat((spots+.16)*.85)
            steel=.79*steel+patina[:,None]*[45,25,9]+stipple[:,None]*14
            for i in range(7):
                path=x*cos(2*i)+y*sin(2*i)+z*cos(i+.4)
                scar=exp(-(sin(.095*path+i)*12)**2)*sat(2*grit(.036+.002*i)-.29)
                steel+=scar[:,None]*[47,39,30]
        if tag in ('Rim','Nasal'):
            # Prevent projected buttons disagreeing with their 3D seats on the rim.
            steel=[90,84,78]+stipple[:,None]*[28,26,22]+.24*f[:,None]
        if tag=='Rim':
            v=z+2*(1+(y+9)/110)
            wear=np.minimum(abs(v-1751),abs(v-1728))
            steel=mix(steel,[188,134,69],sat((1.62-wear)/1.12))
        if tag=='Nasal':
            wear=np.minimum(12-a,z-1651)
            steel=mix(steel,[180,132,72],sat((1.61-wear)/1.16))
        return steel
    if tag in ('Trousers','Cuff','Sleeve'):
        trouser=tag=='Trousers'
        val=lum-(34.6 if trouser else 20.2)
        # Exclude seams, bright chart edges and intrusions from adjacent materials.
        valid=sat((9-abs(val))/4)
        weave=sin(2.23*x+2.42*y+.39*z)*sin(2.15*z+1.6*y)
        shade=1+.009*val*valid+.006*valid*f+.035*weave+.023*sin(y*.18+z*.04)
        if trouser:
            shade+=.022*cos(x*.08+y*.12+.05*z)+.013*sin(z*.081+.03*y)
            step=(z-488)-.32*(a-144)-.19*y+5*cos(.052*x)
            bend=(z-164)-.25*(a-180)+.27*y+7*sin(.049*x+.038*y)
            for u,reach in [(step,71),(bend,53)]:
                shade+=exp(-(u/reach)**2)*(.073*sin(.119*u)-.049*cos(.21*u+.014*x))
            shade+=.062*sin(1.7*x+1.6*y+.87*z)*cos(1.9*z-.52*y+.45*x)
            return shade[:,None]*[16,57,57]
        if tag=='Cuff':
            edge=.83*(z-1250)-.56*(a-314)
            shade*=.93+.18*exp(-((edge-4.1)/1.45)**2)
        return shade[:,None]*[18,41,97]
    if tag=='Belt':
        edge=abs(z-1133.5)
        ground=np.array([83,37,25])
        rgb=ground+.22*(rgb-[90,31,6]).clip(-35,36)+stipple[:,None]*13
        shade=1+.22*exp(-((edge-25)/1.6)**2)-.23*exp(-((edge-22)/.86)**2)
        r=np.hypot((a-65)%28-14,z-1133.5)
        holes=(a>66)*(y<-60)*(x<0)
        shade+=.39*exp(-((r-3.85)/1.08)**2)*holes
        return mix(rgb*shade[:,None],[26,12,8],sat(3.1-r)*holes)
    if tag=='Sole':return (.78+.41*sat(z/13))[:,None]*[44,24,16]
    if tag=='Shoe':
        mid=a-185+(y-48)*.34
        toe=exp(-((z-42+.005*mid**2)/14)**2-(mid/43)**2)*sat((-y-98)/36)
        welt=exp(-((z-17+5*sat(-y/83))/1.66)**2)
        shade=.94+.30*toe+.18*welt+.11*sat((z-22)/36)+.074*stipple
        # A quarter seam, worn stitch line and a pair of shallow breaks over the instep.
        seam=y+43+.52*(z-42)-.14*mid
        shade+=.14*exp(-((seam-2.7)/1.5)**2)-.32*exp(-(seam/1.65)**2)
        shade+=.13*exp(-((seam-6)/1.1)**2)*sat(2*cos(z*1.17))
        for j in range(4):
            flex=y+88-8*j+.005*mid**2+1.9*sin(.083*mid+2*j)
            bend=sat((z-36)/22)*exp(-((mid+16*cos(j))/47)**4)
            shade+=bend*(.18*exp(-((flex+2)/1.25)**2)-.27*exp(-(flex/1.26)**2))
        return shade[:,None]*[80,44,26]+toe[:,None]*[6,10,10]
    raise ValueError(tag)

def labels_at(a,face,xyz):
    tags=a['tags']
    strip=np.load(work/'hem.npz')['strip'][a['which']][face]
    x,y,z=xyz.transpose(2,0,1)
    wings=(tags=='Collar')[face]&(abs(x)>.56*(z-1474.9))
    return strip,wings,np.isin(tags,mail)[face]|wings

def compose(part):
    head=part=='head'
    prefix='gua_head' if head else 'gua'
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
    tags=a['tags']
    face,xyz,inside=sample(part,4096)
    rgb=np.array(load('base_color').convert('RGB'),'f')
    strip,wings,chain=labels_at(a,face,xyz)
    corr=np.empty((1024,1024,3),'uint8')
    for ch,parts in enumerate(regions):
        weight=chain if ch==2 else np.isin(tags,parts)[face]&~strip
        corr[:,:,ch]=Image.fromarray(weight.astype('uint8')*255).resize((1024,1024),Image.Resampling.BOX)
    Image.fromarray(corr).save(out/f'{prefix}_region_mask.png')
    height=np.zeros((4096,4096),'f')
    value,height[chain]=links(a,layout,face[chain],xyz[chain])
    lum=rgb@np.array([.27,.63,.1],dtype='f')
    detail=lum-gaussian_filter(lum,3)
    level=lum[chain]
    patina=.97+.00108*(level-np.median(level)).clip(-76,76)+.00085*detail[chain]
    rgb[chain]=(value*patina)[:,None]*[235,171,89]
    rgb[strip]=[36,18,8]
    for tag in sorted(set(tags)-set(mail)):
        m=(tags==tag)[face]&~strip&~wings
        rgb[m]=surface(tag,*xyz[m].T,rgb[m],lum[m],detail[m])
    assert np.isfinite(rgb).all()
    base=img(rgb).resize((size,size),Image.Resampling.LANCZOS)
    base.save(work/f'{part}_base.png')
    del xyz,face,rgb,inside,chain,lum,detail
    face,xyz,inside=sample(part,1024)
    code=np.array([lookup[k] for k in tags],dtype='uint8')[face]
    strip,wings,chain=labels_at(a,face,xyz)
    code[chain]=9
    covered=gutter_fill.coverage(uv,1024,1024)
    Image.fromarray(code*covered).save(out/f'{prefix}_material_classes.png')
    rough=np.asarray(load('roughness').convert('L').resize((1024,1024),Image.Resampling.LANCZOS),'f')/255
    spec=np.array([0]+[classes.TABLE[i][3] for i in range(1,12)])[code]
    metal=np.where(chain,.26,(code==9)*.86)
    spec[code==6]=.035
    roughness=classes.roughness_map(code,rough,1)
    h=np.array(Image.fromarray(height).resize((1024,1024),Image.Resampling.LANCZOS))
    # Occlude the recessed ground independently from the outward-facing wire.
    spec[chain]=.52*sat((h[chain]+.18)*.83)
    roughness[np.isin(tags,['Crest','Rim','Nasal'])[face]]=.385
    roughness[(tags=='Shoe')[face]]=np.clip(roughness[(tags=='Shoe')[face]]-.076,.65,.71)
    roughness[(tags=='Dome')[face]]=.45
    roughness[(tags=='Trousers')[face]]=.84
    roughness[chain]=(.43-h[chain]*.058).clip(.30,.45)
    orm=np.stack((spec,roughness,metal),axis=-1)
    img(255*orm).save(out/f'{prefix}_orm.png')
    normal=load('normal').convert('RGB')
    correlation=normal_map_convention.measure(np.array(normal))
    assert abs(correlation)>.15
    n=np.asarray(normal.resize((1024,1024),Image.Resampling.LANCZOS),'f')/127.5-1
    if correlation<0: n[:,:,1]*=-1
    gain=np.select([code==1,code==6,chain,code==9],[.16,0,.048,.53],.27)
    gain[(tags=='Trousers')[face]]=.09
    gain[(tags=='Collar')[face]]=0
    gain[np.isin(tags,['Rim','Crest','Rivet','Shoe'])[face]]=.12
    gain[np.isin(tags,['Crest','Rim','Nasal'])[face]]=0
    n[:,:,:2]*=gain[:,:,None]
    n[:,:,2]=np.maximum(n[:,:,2],.6)
    # Height is in mm, tangent +v goes up the image. Match the physical relief on both sets.
    dy,dx=np.gradient(h)
    density=json.loads((P/f'review/s3/{part}_before.json').read_text())['materials'][0]['median_px_m']
    n[chain,:2]+=.91*density/size*np.stack([-dx[chain],dy[chain]],1)
    result=img(127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True))
    result.save(out/f'{prefix}_normal.png')
    print(part,len(tags),'triangles, normal correlation',correlation,'to',normal_map_convention.measure(np.array(result)),flush=True)

if __name__=='__main__':
    layout=panels()
    for name in sys.argv[1:] or ['head','body']: compose(name)
