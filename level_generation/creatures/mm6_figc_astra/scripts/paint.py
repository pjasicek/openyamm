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
from scipy.spatial import cKDTree
skin=np.array([147,94,58],dtype='f')
mail=['Sleeve','Collar','Mail']
steel='Dome Rim Nasal Cheek Crest Rivet Steel Thigh Knee Shin Calf'.split()
labels={1:'Face Lip Hand',4:'Nail Horn',6:'Eye Pupil Iris',
        8:'Sash Sole Belt Lining Binding Window Tabard Hem Strap Trim Grip Scabbard',
        9:'Brass '+' '.join(mail+steel)}
lookup={k:i for i,words in labels.items() for k in words.split()}
def sat(x):return np.clip(x,0,1)
def mix(a,b,w):return a+(b-a)*sat(w)[:,None]
def img(data):return Image.fromarray(np.clip(data+.5,0,255).astype('uint8'))
leg_plates=['Thigh','Knee','Shin','Calf']

def border(b,labels):
    t=b['tri'][np.isin(b['tag'],labels)]
    return set(map(tuple,np.sort(np.stack([t,np.roll(t,1,1)],2).reshape(-1,2))))

def edge_samples(points,step):
    lengths=np.linalg.norm(points[:,0]-points[:,1],axis=1)
    count=np.ceil(lengths/step).astype(int)
    return cKDTree(np.concatenate([np.linspace(u,v,n+1) for (u,v),n in zip(points,count)]))

def edges(leg=False):
    b=np.load(work/'bound.npz')
    pairs=sorted(border(b,leg_plates)&border(b,['Trim'])) if leg else b['sharp']
    return edge_samples(b['v'][pairs]*1000,.4)

def opening():
    b=np.load(work/'bound.npz')
    pairs=sorted(border(b,['Cheek','Dome'])&border(b,['Crest']))
    seg=b['v'][pairs]*1000
    # Exclude the longitudinal crown seams at x = ±10 mm.
    return edge_samples(seg[abs(seg.mean(1)[:,0])>11],.19)

def rolled_edge(tags,face,xyz):
    plate=np.isin(tags,leg_plates)[face]
    if plate.any():
        d=edges(True).query(xyz[plate],distance_upper_bound=12,workers=3)[0]
        plate[plate]=d<5.4
    return plate

def paint_tags(a,folder=work):
    tags=a['tags'].copy()
    # Six rows between shin and calf plates form a single leather binding on each side.
    tri=np.load(folder/'bound.npz')['tri'][a['which']]
    rows=((tri>=3501)&(tri<3585))|((tri>=4024)&(tri<4108))
    side=np.isin(tags,['Mail','Strap'])&rows.all(1)
    assert side.sum()==(0 if len(tags)==3512 else 48)
    tags[side]='Trim'
    return tags

def serpent(x,z):
    # Closed, upright outline over the front seam, in the coordinates of master 01.
    from PIL import ImageDraw
    from scipy.interpolate import CubicSpline
    contour=np.array([(557,388),(549,395),(556,410),(554,422),(544,429),(526,425),(499,418),
         (487,419),(485,427),(492,428),(509,421),(522,421),(532,426),(543,431),(541,436),(535,443),(524,439),(516,435),
         (509,437),(494,445),(478,445),(467,434),(468,419),(481,406),(499,403),(520,408),
         (538,414),(546,410),(544,397),(548,391),(557,388)])
    scale=7
    mask=Image.new('L',(128*scale,96*scale))
    path=CubicSpline(np.arange(len(contour)),contour,bc_type='periodic')(np.linspace(0,len(contour)-1,512))
    ImageDraw.Draw(mask).polygon([tuple(t) for t in (path-[448,368])*scale],fill=1)
    m=np.asarray(mask)>0
    dist=(nd.distance_transform_edt(m)-nd.distance_transform_edt(~m))/scale
    return nd.map_coordinates(dist,[(48-(z-1260)/1.34)*scale,(64+x/1.34)*scale],order=1,cval=-100)
noise=np.random.default_rng(763).standard_normal((73,73,73),dtype='f')
def skin_tone(rgb):
    grey=rgb@np.array([.2126,.7152,.0722],dtype='f')
    return .848*rgb+.152*grey[:,None]

# Short swept cuts in plate coordinates. Each cut tapers to zero within its own cell.
cuts=np.random.default_rng(1407).random((257,257,6),dtype='f')
def scratches(tag,x,y,z):
    a=abs(x)
    if tag in leg_plates:
        u,v=z,82*np.arctan2(a-190,-y)
    elif tag=='Steel':
        u=np.where(z>1280,x,np.where(z<150,y,z))
        v=np.where(z>1280,155*np.arctan2(y-36,z-1325),
                   np.where(z<150,x,54*np.arctan2(a-380+.54*(z-1040),-y)))
    else:
        u,v=z,90*np.arctan2(x,-y)
    # A shallow bias along each plate, with the size and direction varying cut by cut.
    v=v+.18*u+2.7*sin(u*.116)+1.2*sin(v*.067+u*.16)
    u=u+8*sin(.27*np.floor(v/7))
    i,j=np.floor(u/22).astype(int)%257,np.floor(v/7).astype(int)%257
    size,side,tilt,offset,width,depth=cuts[i,j].T
    length=1.5+7*size**1.65
    du=u%22-11+(offset-.5)*(19-2*length)
    dv=v%7-3.5+(side-.5)*2+(tilt-.5)*3*du/length
    taper=sat((length-abs(du))*1.36)*sat(3.5-abs(v%7-3.5))
    # FWHM of the incision is 0.30–0.70 mm in bind space.
    incision=exp(-(dv/(.18+.24*width))**2)
    return taper*(.21+.79*depth**1.1)*(incision-.58*exp(-((dv-.48)/.25)**2))

def pin(dx,dz,radius):
    r=np.hypot(dx,dz)/radius
    crown=sat((.99-r)*6)
    ring=exp(-((r-1.11)/.24)**2)
    glint=exp(-((dx/radius+.28)**2+(dz/radius-.38)**2)/.13)
    tone=crown*(15+38*dz/radius+97*glint)-54*ring+12*exp(-((r-1.48)/.18)**2)
    return tone,1.3*sat(1-r*r)-.21*ring

def surface(tag,x,y,z,rgb,lum,detail,relief):
    a=abs(x)
    f=detail.clip(-32,32)
    def grit(scale):
        return nd.map_coordinates(noise,[x*scale,y*scale,z*scale],mode='grid-wrap',order=1)
    stipple=.63*grit(1.25)+.35*grit(2.4)+.24*grit(.28)
    if tag in ('Pupil','Iris','Eye'):
        dx=(a-31.75)*.83
        dz=(z-1640.52)*.85
        angle=np.arctan2(dz,dx)
        radius=np.hypot(dx,dz)
        edge=sat((radius-1.85)*1.8)*sat((4.25-radius)*1.35)
        fleck=sin(23*angle+.9*radius)+cos(39*angle-1.6*radius)
        eye=([22,17,13]+(edge*(1-.09*dz+.14*fleck))[:,None]*[50,32,18])
        eye=mix([12,8,7],eye,sat((radius-1.85)*2.1))
        eye+=exp(-((x-np.sign(x)*31.75+1.23)**2+(dz-1.35)**2)/.39)[:,None]*[221,209,196]
        white=np.array([168,147,127])-(sat((abs(dx)-5)/7)+sat((dz-1)/5))[:,None]*[37,47,44]
        white-=sat((dz-.10*dx-1)/3)[:,None]*[52,49,46]
        return mix(eye,white,sat((radius-4.1)*2.5))*(1-.53*sat((dz-1.6)/1.8))[:,None]
    if tag in ('Face','Lip'):
        u=(a-31.75)/14
        shift=z-1640-.7*u
        socket=exp(-.55*(u**2+(shift/10)**2))
        lid=exp(-((shift-7.5+3*u*u)/1.15)**2)*sat(1.7-abs(u))
        blush=exp(-((abs(shift)-5)/4)**2-.48*u*u)
        shade=1-.34*socket-.19*lid+.002*f
        rim=abs(shift)-np.where(shift>0,5.25,4.1)*np.sqrt(sat(1-u*u))
        crease=sat(2.1-abs(u)*1.5)*(.16*exp(-((rim-2.45)/.7)**2)+.18*exp(-((rim-.25)/.87)**2))
        for i in [-1,0,1]:
            line=shift+1.75-(a-44)*(.31*i-.25)-i*1.65+.24*grit(.31)
            crease+=.235*exp(-(line/.81)**2-((a-48)/6)**2)
        crease+=.14*exp(-((a-19-.46*(1599-z)+.35*stipple)/2.3)**2-((z-1587)/17)**2)
        crease+=.18*exp(-((shift+11-2.7*u*u+sin(4*u))/1.0)**2-u*u)
        shade+=.04-.046*sat((20-a)/11)-.046*sat((abs(u)-1)/1.5)-crease
        base=skin*shade[:,None]+blush[:,None]*[11,-4,-2]
        base+=.31*(rgb-[137,95,69]).clip(-35,50)+stipple[:,None]*[13,14,12]
        fiber=.4*sin(a*3.1+z*.83+.71*stipple)+.35*sin(a*6.7-z*2.7)+.33*stipple
        brow=1651.3-.006*(a-35)**2-.012*np.maximum(a-42,0)**2
        hair=exp(-((z-brow+.51*fiber)/2.24)**2)*sat((a-14)/6)*sat((58-a)/10)
        base=mix(base,[54,36,23],hair*(.89+.15*fiber))
        seam=z-1573.48+.15*cos(.29*a)+.065*sin(.6*x)
        lips=exp(-(seam/np.where(seam>0,2.9,4.0))**2)*sat((26-a)/6)
        beard=sat((1592+.61*np.maximum(a-26,0)-z)/9)*sat((abs(seam)-2+np.maximum(0,a-21))/8)
        base-=beard[:,None]*([31,12,-2]+(26*stipple+18*sat(grit(.83)-.18))[:,None])
        base-=(sat((a-34)/20)*.4+sat((z-1645)/19)*.36)[:,None]*[47,40,33]
        base=mix(base,[124,74,53]+stipple[:,None]*7,lips*.87)
        shade=sat((25-a)/4)*(.67*exp(-(seam/.94)**2)+.09*exp(-((seam+6)/3)**2))
        shade+=.24*exp(-((a-22.8)/2.0)**2-(seam/1.26)**2)
        return skin_tone(base-shade[:,None]*[69,54,41])
    if tag=='Nail':return [163,112,81]+f[:,None]*.16
    if tag=='Hand':
        joints=np.load(work/'motion.npz')
        knuckles=[i for i,k in enumerate(joints['names']) if k.startswith('B_L_Finger')]
        dist=cKDTree(joints['h'][knuckles]*1000).query(np.stack([a,y,z],1))[0]
        heat=exp(-(dist/13)**2)
        fold=exp(-((dist-11)/1.8)**2)
        base=skin*[.90,.92,.92]+stipple[:,None]*10+.4*(rgb-[193,138,104]).clip(-50,43)
        return skin_tone(base+heat[:,None]*[5,-8,-6]-fold[:,None]*[9,11,8])
    if tag=='Horn':
        t=np.arctan2(z-1680,a-88)
        ring=sin(34*t+.12*y+.28*stipple)
        shade=.56+.59*sat((z-1660)/92)+.074*ring+.19*exp(-(ring/.19)**2)
        return shade[:,None]*[97,69,45]+.28*(rgb-[97,78,56]).clip(-46,38)+stipple[:,None]*8
    if tag=='Brass':return [175,129,70]+stipple[:,None]*17+f[:,None]*.4
    if tag in steel:
        pts=np.stack([x,y,z],1)
        distance=rims.query(pts,distance_upper_bound=12,workers=3)[0]
        if tag=='Steel':
            distance=np.minimum(distance,bands.query(pts,distance_upper_bound=12,workers=3)[0])
        wear=exp(-(distance/1.46)**2)
        recess=exp(-(distance/5.6)**2)
        shoulder=(tag=='Steel')&(z>1280)
        swell=grit(.016)
        # On the broad shoulder sheets reserve the slow tone for the crown and rim.
        # Keep the greave wear and cuts in millimetres. Limit broad incidental shading to ±4 codes.
        swell[shoulder]=swell[shoulder].clip(-.30,.30)
        scuff=grit(.052)
        grain=24*np.tanh(.57*swell+.44*scuff)
        grain[shoulder]=np.maximum(grain[shoulder],-7)
        grain+=8*grit(.188)+6*grit(.45)
        cut=scratches(tag,x,y,z)
        level=111 if tag in leg_plates else 94
        if tag=='Steel':
            level=np.where(z<150,111,np.where((z<1240)&(a>265),97,94))
        if shoulder.any():
            crown=exp(-((y[shoulder]-36)/34)**2)
            rim=exp(-((distance[shoulder]-4)/2.3)**2)
            level=level.astype('f')
            level[shoulder]=89+5*crown+7*rim
        value=level+grain-19*recess+32*wear+(74 if tag in leg_plates or tag=='Steel' else 48)*cut
        relief[:]=.005*grain+.15*wear-.13*cut
        if tag in ('Cheek','Crest','Dome','Rim','Rivet','Nasal'):
            d=face_rim.query(pts,distance_upper_bound=9,workers=3)[0]
            ridge=exp(-((d-1.14)/1.04)**2)
            groove=exp(-((d-3.16)/.99)**2)
            if tag=='Rim':
                ridge*=.2
                groove*=.3
            value+=42*ridge-40*groove+12*exp(-((d-4.9)/.75)**2)
            relief+=.66*ridge-.38*groove
            recess+=groove
            for cx,cy,cz,r in [(53,-67,1604,4.05),(53,-67,1550,4.05),(75,-39,1638.5,4.05),(0,-106,1664.18,3.8)]:
                dx=(.86*(a-cx)+.51*(y-cy)) if cx==53 else (.88*(y-cy)+.45*(a-cx) if cx else x)
                m=(abs(y-cy)<15)&(abs(a-cx)<12)&(abs(z-cz)<9)
                shade,raise_mm=pin(dx[m],z[m]-cz,r)
                value[m]+=shade
                relief[m]+=raise_mm
        if tag in leg_plates:
            centre={'Knee':[(224,-50,532),(230,-46,483)],'Thigh':[(224,-28,583),(219,-30,738)],
                    'Shin':[(244,-8,404),(252,6,171)],'Calf':[(190,72,422),(210,73,165)]}[tag]
            for u,v,h in centre:
                dx,dy=(a-u if tag=='Calf' else y-v),z-h
                shade,raise_mm=pin(dx,dy,5.5)
                value+=shade
                relief+=raise_mm
        tone=value[:,None]*[.994,1,1.016]+recess[:,None]*[5,0,-6]
        if tag=='Steel':
            return mix(tone,[53,35,22],sat((18-z)/3))
        return tone
    if tag=='Belt':
        edge=abs(z-1075)
        ground=np.array([47,34,27])
        rgb=ground+.15*(rgb-[51,40,33]).clip(-35,36)+stipple[:,None]*9
        shade=1+.22*exp(-((edge-18)/1.6)**2)-.18*exp(-((edge-15)/1.06)**2)
        r=np.hypot((a-49)%26-13,z-1075)
        holes=(a>35)*(y<-60)*(x<0)
        shade+=.39*exp(-((r-3.85)/1.08)**2)*holes
        return mix(rgb*shade[:,None],[26,12,8],sat(3.1-r)*holes)
    if tag in ('Strap','Grip','Scabbard','Sole','Window','Lining','Binding'):
        val={'Strap':[57,41,31],'Sole':[46,30,19],'Grip':[76,41,23],'Scabbard':[71,50,37],
             'Lining':[54,40,30],'Window':[37,26,18],'Binding':[69,47,28]}[tag]
        leather=val+10*stipple[:,None]+.17*f[:,None]
        if tag=='Strap':
            for cx,cz,slope in [(166,725,.18),(188,604,0),(193,496,0)]:
                dx,dz=(a-cx)*1.08,z-cz-slope*(a-cx)
                frame=np.maximum(abs(dx)-12,abs(dz)-10)
                clasp=sat(2.6-abs(frame))*(y>38)
                leather=mix(leather,[140,127,111]+(3*dz+12*stipple)[:,None],clasp)
                hole=np.hypot(dx+23,dz)
                leather*=1-(.73*sat(3.5-hole)*(y>38))[:,None]
        return leather
    if tag=='Sash':
        fold=z+.135*x+2.3*sin(.039*x)+1.2*sin(.1*y+.024*z)
        return (1+.115*sin(fold*.407)+.055*cos(.78*fold))[:,None]*[89,78,94]+7*stipple[:,None]
    if tag in ('Tabard','Hem'):
        weave=sin(2.23*x+2.42*y+.39*z)*sin(2.15*z+1.6*y)
        shade=1+.041*weave+.039*stipple
        shade+=.037*sin(x*.085+y*.11+.042*z)+.02*sin(z*.081+.03*y)
        shade+=.08*sin(x*.14+.035*z+.017*y)*exp(-((z-1100)/110)**2)
        return shade[:,None]*[148,140,126]
    raise ValueError(tag)

def trim_edges(a,tags):
    b=np.load(work/'bound.npz')
    t=b['tri'][a['which'][tags=='Trim']]
    all_edges=np.sort(np.stack([t,np.roll(t,1,1)],2).reshape(-1,2))
    pairs,count=np.unique(all_edges,axis=0,return_counts=True)
    seg=b['v'][pairs[count==1]]*1000
    lengths=np.linalg.norm(seg[:,0]-seg[:,1],axis=1)
    n=np.ceil(lengths/.24).astype(int)
    # A whole number of stitches on each segment keeps the spacing across vertices.
    phase=np.concatenate([np.linspace(0,2*pi*max(1,round(l/6)),k+1) for l,k in zip(lengths,n)])
    tree=edge_samples(seg,.24)
    assert len(phase)==tree.n
    return tree,phase

def binding(pts,rolled,phase):
    d,idx=bands.query(pts,workers=3)
    d[rolled]=np.minimum(d[rolled],5.4-d[rolled])
    x,y,z=pts.T
    grain=nd.map_coordinates(noise,[x*.63,y*.63,z*.63],mode='grid-wrap',order=1)
    worn=nd.map_coordinates(noise,[x*.12,y*.12,z*.12],mode='grid-wrap',order=1)
    groove=exp(-((d-2.95)/1.23)**2)
    stitch=sat(.94-1.6*cos(phase[idx]))*exp(-((d-3.1)/.68)**2)
    edge=exp(-(d/1.53)**2)
    value=128+15*grain+11*worn-42*edge-19*groove+79*stitch
    return value[:,None]*[1.055,1,.89],.04*grain+.42*stitch-.21*groove-.32*edge

def compose(part):
    global bands
    head=part=='head'
    prefix='figc_head' if head else 'figc'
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
    tags=paint_tags(a)
    bands,phase=trim_edges(a,tags)
    face,xyz,inside=sample(part,4096)
    rgb=np.array(load('base_color').convert('RGB'),'f')
    chain=np.isin(tags,mail)[face]
    tri=np.load(work/'bound.npz')['tri'][a['which']]
    panel=(tri.min(1)>=5223)&(tri.max(1)<5607)
    cloth=((tags=='Tabard')|(panel&np.isin(tags,['Lining','Hem','Binding'])))[face]
    piping=((tags=='Hem')&~panel)[face]
    x,y,z=xyz.transpose(2,0,1)
    emblem=cloth&(y<-76)&(abs(x)<95)&(abs(z-1260)<68)
    dist=serpent(x[emblem],z[emblem])
    cloth[emblem]&=dist<-1.15
    rolled=rolled_edge(tags,face,xyz)
    badge=np.zeros_like(cloth)
    badge[emblem]=dist>=-1.15
    # The engine mixes in order. With R=1 the effective weights are (1-G, G).
    corr=np.empty((1024,1024,4),'uint8')
    for ch,weight in enumerate([cloth,(cloth&(x>=0))|piping,(tags=='Trim')[face]|rolled,badge]):
        corr[:,:,ch]=Image.fromarray(weight.astype('uint8')*255).resize((1024,1024),Image.Resampling.BOX)
    # One texel on either side suffices for bilinear reconstruction of the oblique edges.
    blue=corr[:,:,2].astype('f')
    for axis in (0,1):
        blue=nd.convolve1d(blue,[.145,.71,.145],axis=axis)
    corr[:,:,2]=np.rint(np.clip((blue-9)*(255/237),0,255))
    Image.fromarray(corr).save(out/f'{prefix}_region_mask.png')
    height=np.zeros((4096,4096),'f')
    lum=rgb@np.array([.27,.63,.1],dtype='f')
    detail=lum-gaussian_filter(lum,3)
    if chain.any():
        value,height[chain]=links(a,layout,face[chain],xyz[chain])
        level=lum[chain]
        patina=.98+.00108*(level-np.median(level)).clip(-76,76)+.00085*detail[chain]
        dark=(z[chain]>1515)|((tags=='Mail')[face[chain]]&(z[chain]>1090))
        rgb[chain]=(value*patina*np.where(dark,.62,1))[:,None]*[161,163,166]
    for tag in sorted(set(tags)-set(mail)-{'Trim'}):
        m=(tags==tag)[face]
        relief=np.zeros(m.sum(),'f')
        rgb[m]=surface(tag,*xyz[m].T,rgb[m],lum[m],detail[m],relief)
        height[m]=relief
    trim=(tags=='Trim')[face]|rolled
    rgb[trim],height[trim]=binding(xyz[trim],rolled[trim],phase)
    rgb[(panel&(tags=='Lining'))[face]]=[108,99,93]
    rgb[(panel&(tags=='Binding'))[face]]=[104,93,85]
    rgb[(panel&(tags=='Hem'))[face]]*=.78
    u,v=x[emblem]/1.34+512,416-(z[emblem]-1260)/1.34
    thread=sin(3.35*u-.91*v)
    eye=np.hypot(u-534,v-431.2)
    jaw=sat((u-526)/3)*exp(-((v-435-.37*(u-532))/.91)**2)
    grey=125+19*thread+21*exp(-((dist-1.9)/1.17)**2)-80*jaw-102*sat((2.1-eye)*1.7)
    grey+=101*exp(-((eye-2.27)/.51)**2)
    rgb[emblem]=mix(rgb[emblem],mix([39,35,32],grey[:,None]*[1,.988,.97],sat((dist-.85)*1.6)),sat((dist+1.15)*2))
    height[emblem]=sat(dist+1.15)*(.86+.12*thread-.38*jaw)
    assert np.isfinite(rgb).all()
    base=img(rgb).resize((size,size),Image.Resampling.LANCZOS)
    base.save(work/f'{part}_base.png')
    del xyz,face,rgb,inside,chain,lum,detail,x,y,z,cloth,piping,emblem,weight,m
    face,xyz,inside=sample(part,1024)
    code=np.array([lookup[k] for k in tags],dtype='uint8')[face]
    chain=np.isin(tags,mail)[face]
    code[xyz[:,:,2]<16]=8
    code[chain]=9
    covered=gutter_fill.coverage(uv,1024,1024)
    Image.fromarray(code*covered).save(out/f'{prefix}_material_classes.png')
    rough=np.asarray(load('roughness').convert('L').resize((1024,1024),Image.Resampling.LANCZOS),'f')/255
    spec=np.array([0]+[classes.TABLE[i][3] for i in range(1,12)])[code]
    metal=np.where(chain,.26,(code==9)*.18)
    spec[code==6]=.035
    roughness=classes.roughness_map(code,rough,1)
    h=np.array(Image.fromarray(height).resize((1024,1024),Image.Resampling.LANCZOS))
    # Occlude the recessed ground independently from the outward-facing wire.
    spec[chain]=.52*sat((h[chain]+.18)*.83)
    roughness[code==9]=.58
    fabric=np.isin(tags,['Tabard','Hem','Sash','Binding','Lining'])[face]
    spec[fabric]=.022
    roughness[fabric]=.91
    spec[(code==9)&~chain]=.32
    plate=np.isin(tags,steel)[face]&(corr[:,:,2]<128)&(code==9)
    spec[plate]=.32+.094*h[plate].clip(-.6,1)
    roughness[plate]=.58-.068*h[plate].clip(-.6,1)
    roughness[chain]=(.43-h[chain]*.058).clip(.30,.45)
    orm=np.stack((spec,roughness,metal),axis=-1)
    img(255*orm).save(out/f'{prefix}_orm.png')
    normal=load('normal').convert('RGB')
    correlation=normal_map_convention.measure(np.array(normal))
    assert abs(correlation)>.15
    n=np.asarray(normal.resize((1024,1024),Image.Resampling.LANCZOS),'f')/127.5-1
    if correlation<0: n[:,:,1]*=-1
    gain=np.select([code==1,code==6,chain,code==9],[.16,0,.048,.53],.27)
    gain[np.isin(tags,steel+['Trim','Tabard'])[face]]=0.
    n[:,:,:2]*=gain[:,:,None]
    n[:,:,2]=np.maximum(n[:,:,2],.6)
    # Height is in mm, tangent +v goes up the image. Match the physical relief on both sets.
    dy,dx=np.gradient(h)
    density=json.loads((P/f'review/s3/{part}_before.json').read_text())['materials'][0]['median_px_m']
    trim=(corr[:,:,2]>127)
    relief=nd.binary_erosion(plate|trim)
    n[relief,:2]+=.78*density/size*np.stack([-dx[relief],dy[relief]],1)
    badge=(corr[:,:,3]>0)
    n[badge,:2]+=.64*np.stack([-dx[badge],dy[badge]],1)
    n[chain,:2]+=.91*density/size*np.stack([-dx[chain],dy[chain]],1)
    result=img(127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True))
    result.save(out/f'{prefix}_normal.png')
    print(part,len(tags),'triangles, normal correlation',correlation,'to',normal_map_convention.measure(np.array(result)),flush=True)

if __name__=='__main__':
    rims=edges()
    face_rim=opening()
    layout=panels()
    for name in sys.argv[1:] or ['head','body']: compose(name)
