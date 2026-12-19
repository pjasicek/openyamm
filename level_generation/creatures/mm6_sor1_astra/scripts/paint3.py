"""Corrections to the two 4K paints in frozen bind space. Staff is painted separately."""
import sys,json
from PIL import Image
from texels import *
sys.path.insert(0,str(P.parent/'claude_shared'))
sys.path.insert(0,str(P.parents[2]/'tools'))
from gutter_fill import pad,coverage
import functools
from tier_textures import LUMA,srgb_to_linear,linear_to_srgb
from normal_map_convention import measure
work=P/'work'
out=P/'textures'
out.mkdir(exist_ok=True)
report=P/'review/s3'
wool=['Sleeve','Wing','Robe','Lining','Collar','Gather','Hem']
skin=[176,127,104]
purple=[56,35,88]
brass=[193,144,61]
def sat(a):
    return np.clip(a,0,1)
def mix(a,b,t):
    return a+(b-a)*t[...,None]
def tint(base,v):
    return v[...,None]*np.asarray(base,'f')
def smooth(a):
    a=sat(a)
    return a*a*(3-2*a)
@functools.lru_cache(maxsize=2)
def touched(part,n):
    uv=np.load(work/f'{part}_uv.npz')['uv']
    return coverage(uv*[1,-1]+[0,1],n,n)
def save(part,key,val,covered):
    assert np.isfinite(val).all()
    im=pad(np.uint8(np.clip(val+.5,0,255)),covered)
    Image.fromarray(pad(im,touched(part,len(im)))).save(out/f'sor1_{part}_{key}.png',compress_level=3)
def read(part,key,n):
    im=Image.open(P/f'meshy/{part}/texture_urls_0_{key}.png').convert('RGB')
    return np.asarray(im.resize((n,n),Image.Resampling.LANCZOS),'f')
def neck_return(p,tag):
    x,y,z=p.transpose(2,0,1)
    return tag('Robe')&(y>-25)&(z>1430)&(x*x+y*y<77*77)&((y<20)|(z>1452))
def wing_root(part,face):
    # The attachment edge is inside the wool. Gold only runs around the outer rim.
    a=np.load(work/f'{part}_uv.npz')
    d=np.load(work/'s2/rig.npz')
    groups=json.loads((work/'sections.json').read_text())['wings']
    root=[i for v in groups for i in v[:15]+v[60:75]]
    return np.isin(d['tri'][a['which']],root).all(1)[face]
def mask(part,n):
    face,p,inside=sample(part,n)
    tags=regions(np.load(work/f'{part}_uv.npz'))
    def tag(*names):return np.isin(tags,names)[face]
    if part=='staff':region=p[:,:,2]<-1027
    if part=='body':
        region=tag(*wool,"Binding")
        region[neck_return(p,tag)]=False
        region[wing_root(part,face)]=True
    if part=='head':
        region=tag('Neck')
        region[region]=shoulder(p[region])
    return p,inside,tag,region

def portrait(col,raw,p,tag,region,detail,ao):
    x,y,z=p.transpose(2,0,1)
    ax=abs(x)
    r,g,b=raw.transpose(2,0,1)
    # The upper neck was painted as a second collar. Borrow skin grain from the cheek.
    clean=smooth((r-b-18)/35)*smooth((r-114)/42)
    noise=np.random.default_rng(16).normal(0,1.8,z.shape)
    base=np.array(skin,'f')+(.66*(raw-[189,135,108])).clip(-37,25)+detail[...,None]*.32
    base*=1-.15*ao[...,None]
    neck=tag('Neck')
    natural=tint(skin,1-.085*ao-.04*smooth((1445-z)/22))+(noise+detail.clip(-9,9)*.35)[...,None]
    col[neck]=mix(natural,base,clean*.65*smooth((z-1445)/40))[neck]
    # The yoke rises sharply at the collarbone. Soften the change of light over this ridge.
    src=np.load(work/'head_uv.npz')['which'][sample('head',len(col))[0]]
    d=np.load(work/'s2/rig.npz')
    chest=json.loads((work/'sections.json').read_text())['chest'][0]
    yoke=neck&np.isin(d['tri'],chest).any(1)[src]
    col[yoke]*=1-.132*smooth((1440-z[yoke,None])/24)
    join=neck&(y>-39)&(z<1475)
    col[join]=mix(col[join],np.array([147,106,87])+np.clip(noise[join,None],-1,1),smooth((1475-z[join])/11)*smooth((y[join]+39)/12))
    col[region]=tint(purple,1+noise[region]*.032)
    ear=tag('Ear')
    col[ear]=(base+[9,5,4])[ear]
    face=tag('Face','Brow')
    # Preserve transitions in Meshy's swept hairline and short beard. Lift only the furrows.
    forehead=smooth((z-1600)/7)*smooth((1635-z)/13)*smooth((55-ax)/14)
    glabella=smooth((19-ax)/9)*smooth((z-1579)/12)
    soft=np.maximum(forehead,glabella)
    cheek=mix(base,natural,soft*.75)
    cheek=mix(cheek,raw*.97,smooth((175-r)/46)*(1-soft)*smooth((1575-z)/8))
    # Keep sideburns, temples and forehead wisps even where the geometry changes label.
    hair=tag('Hair','Beard')
    roots=smooth((1518-z)/22)*smooth((y+80)/25)
    strand=(raw-[55,44,36])*.94+[55,42,34]+detail[...,None]*.30
    strand=np.maximum(strand,[31,23,19])
    # Suppress the small purple spill behind the ears.
    spill=smooth((b-r+1)/18)*smooth((1544-z)/22)
    strand=mix(strand,tint([54,40,33],1+detail.clip(-15,15)/58),spill)
    strand*=1-.09*roots[...,None]
    # Signed distance from the lower beard edge, with sparse long wisps down the throat.
    from scipy.spatial import cKDTree
    d=np.load(work/'s2/rig.npz')
    t=d['tri']
    ids=np.intersect1d(t[d['tags']=='Beard'],t[d['tags']=='Neck'])
    edges=np.unique(np.sort(t[d['tags']=='Beard'][:,[[0,1],[1,2],[2,0]]].reshape(-1,2)),axis=0)
    a,c=d['v'][edges[np.isin(edges,ids).all(1)]].transpose(1,0,2)
    boundary=cKDTree((a[:,None]+(c-a)[:,None]*np.linspace(0,1,50)[:,None]).reshape(-1,3))
    near=(neck|tag("Beard"))&(z>1445)&(z<1550)&(y<-15)
    dist=np.full(z.shape,40.,'f')
    dist[near]=boundary.query(p[near],distance_upper_bound=24)[0].clip(0,30)
    wisps=np.sin(5.1*x+1.9*y+.33*z)+np.sin(2.4*x+2.7*y+.1*z)+.8*np.sin(1.8*x+1.2*y+.18*z)
    fade=smooth((np.where(neck,-dist,dist)+1+wisps*1.35)/12)*smooth((-y-17)/24)
    chin=mix(natural,tint([57,41,32],1+(wisps*4+detail.clip(-24,24))/48),fade)
    strand=mix(strand,chin,smooth((10-dist)/7))
    col[near&neck]=mix(col,chin,smooth((11-dist)/6))[near&neck]
    # Retain soft master transitions in the flesh zones, including the soul patch.
    keep=np.maximum.reduce([smooth((z-1620)/16),smooth((ax-42)/14),smooth((1546-z)/12)])
    cheek=mix(cheek,strand,keep*smooth((165-r)/64))
    transition=np.maximum(keep,smooth((y+64)/10)*smooth((z-1510)/16))
    edge=mix(cheek,strand,transition*smooth((177-r)/56))
    col[face]=edge[face]
    col[hair]=edge[hair]
    # Nape paint runs onto the neck. Use a broken line at the base of the hair.
    nape=(y>-23)&(neck|hair|face)&(z<1558)
    # Let the hairs flow down the nape, parallel to the locks above the ear.
    flow=ax+.14*z+.66*y
    fringe=np.sin(flow*2.7)+.62*np.sin(flow*4.1)+.52*np.sin(flow*1.1)
    hairline=1528+2.3*np.sin(x*.17)+2*fringe
    fade=smooth((z-hairline+7)/14)*smooth((y+23)/19)
    painted=mix(strand,tint([55,42,33],1+fringe*.10+detail.clip(-12,12)*.012),smooth((1544-z)/13))
    col[nape]=mix(natural,painted,fade)[nape]
    side=(neck|hair|face|ear)&(ax>45)&(y>-55)&(z>1515)
    bridge=smooth((z-1515)/20)*smooth((-y+35)/33)*smooth((ax-45)/13)
    # The temple and the very front of the ear straddle the same lock.
    lock=mix(base,strand,smooth((168-r)/70))
    col[side]=mix(col,lock,bridge)[side]
    # Keep the original lids and tapered brow hairs, including the paint outside the eye geometry.
    socket=tag('Face','Brow','Lash','Eye','Pupil','Iris','Limbus')
    window=smooth((z-1567)/9)*smooth((1609-z)/6)*smooth((ax-5)/8)*smooth((60-ax)/10)
    lifted=mix(raw*.947,cheek,smooth((16-ax)/8)*smooth((z-1594)/5)*.8)
    col[socket]=mix(col,lifted,window)[socket]
    eye=tag('Eye','Pupil','Iris','Limbus')
    rho=np.hypot(ax-30.7,z-1583.6)
    shade=smooth((z-1583.5)/2.3)
    iris=mix(raw*.87,tint([105,64,38],(.36+(r+g+b)/388).clip(.34,1.3)),smooth((6-rho)/1.8))
    iris*=1-.30*shade[...,None]
    dot=np.exp(-((x-np.sign(x)*30.7+1.65)**2+(z-1584.4)**2)/.52)
    col[eye]=mix(iris,np.array([255,236,206]),dot)[eye]
    stray=hair&(b>g*.96)&(y>-32)&(z<1564)&(col[:,:,0]<110)
    col[stray]=tint([53,40,32],1+detail[stray].clip(-16,16)/48)
    mouth=tag('Lip')
    col[mouth]=np.clip(raw[mouth]*.93,[86,43,38],[185,117,99])

def gold(raw,detail,ao,p,tag):
    x,y,z=p.transpose(2,0,1)
    # Recover the engraved lines from variation in the yellow channel, not brightness alone.
    line=(raw[:,:,1]-nd.gaussian_filter(raw[:,:,1],3)).clip(-32,31)
    cut=((raw[:,:,1]-208)*.18+line*.76+detail*.32).clip(-64,34)
    shine=np.sin(.079*z+.036*x+.051*y)
    v=1+cut/167+shine*.072-.13*ao
    col=tint(brass,v)
    col+=tint([4,13,29],sat(shine*.72+cut/55)**2)
    return col

def silk(col,tag,detail):
    # Straighten the three-leaf repeat at the lower right of master 01.
    src=np.asarray(Image.open(P/'requests/views/01_front.png'),'f')
    n=len(col)
    strips=json.loads((report/'brocade.json').read_text())
    row,colx=np.where(tag('Brocade')&sample('body',len(col))[2])
    u=(colx+.5)/n
    v=1-(row+.5)/n
    assigned=np.zeros(len(u),bool)
    for name,(x,y,w,h) in strips.items():
        m=(u>=x)&(u<=x+w)&(v>=y)&(v<=y+h)
        assigned|=m
        t=(u[m]-x)/w
        cross=(v[m]-y)/h
        if name.endswith('_R'):cross=1-cross
        count=9.0 if name.startswith('skirt') else 3.
        along=t*count
        if name=='collar':
            # Narrowing towards the two turned ends. Mirror at the centre back.
            along=np.minimum(t,1-t)*5.5
            cross=(1-cross)*2.87
        h0=1267+(along%1)*139
        w0=574.4+(h0-1335)*.069+(cross.clip(0,1)-.5)*29
        flower=np.stack([nd.map_coordinates(c,[h0,w0],order=1) for c in src.transpose(2,0,1)],-1)
        leaf=smooth((flower[:,1]-48)/94)
        red=(flower*.50+[67,5,11]).clip([108,12,23],[164,36,39])
        silk=mix(red,flower*[.94,.88,.79],leaf)
        border=np.minimum(cross,1-cross)
        silk=mix(silk,np.array([222,163,65]),smooth((.081-border)/.045))
        if name=='collar':
            silk=mix(silk,red,smooth((cross-.84)/.13))
        if name.startswith('return'):silk=red
        idx=row[m],colx[m]
        col[idx]=silk*(1+detail[idx].clip(-15,15)[:,None]*.003)
    assert assigned.all()

def folds(p,sel):
    # Interpolate radial variation measured on the seven modelled rings.
    d=np.load(work/'s2/rig.npz')
    ring=json.loads((work/'sections.json').read_text())['outer']
    x,y,z=d['v'][ring].transpose(2,0,1)
    y-=np.array([0,2,7,13,19,25,32])[:,None]
    radius=np.hypot(x,y*np.array([1.10,1.18,1.24,1.35,1.414,1.45,1.50])[:,None])
    wave=radius-nd.gaussian_filter1d(radius,2.1,axis=1,mode='nearest')
    wave/=np.maximum(np.std(wave,axis=1,keepdims=True),2.)
    weights=np.zeros(len(d['v']))
    weights[ring]=wave
    faces=sample('body',len(p))[0][sel]
    indices=d['tri'][np.load(work/'body_uv.npz')['which'][faces]]
    out=np.empty(len(indices))
    pts=p[sel]
    for j in range(0,len(indices),80000):
        sl=slice(j,j+80000)
        ix=indices[sl]
        v=d['v'][ix]
        mat=v[:,1:]-v[:,:1]
        delta=pts[sl]-v[:,0]
        ab=np.linalg.solve(mat@mat.transpose(0,2,1),mat@delta[:,:,None])[:,:,0]
        out[sl]=(weights[ix]*np.c_[1-ab.sum(1),ab]).sum(1)
    return out

def costume(col,raw,p,tag,region,detail,ao):
    x,y,z=p.transpose(2,0,1)
    # Keep fold and fine detail from the paint, cap the broad shadow, little baked occlusion.
    l=raw@LUMA.astype('f')
    weave=np.random.default_rng(45).standard_normal(z.shape,dtype='f')
    weave=weave*.93+.36*np.sin(1.87*z+.47*y+1.88*x)*np.sin(.41*z+2.03*y-1.6*x)
    for name in wool:
        m=tag(name)
        cloth=l[m]
        middle=np.median(cloth)
        form=((cloth-middle-detail[m])*.016).clip(-.18,.13)-.12*ao[m]
        if name in ['Gather','Hem','Collar']:form*=.31
        if name=='Lining':form*=.76
        gain=(.70 if name=='Lining' else (.83 if name=='Hem' else 1))
        form*=1.35
        lo=np.full(len(form),.735)
        hi=np.full(len(form),1.187)
        if name=='Robe':
            skirt=m&(z<1129)
            ix=skirt[m]
            shape=folds(p,skirt)
            form[ix]=form[ix]*.54+np.where(shape>0,.169,.246)*shape
            form-=.108*np.exp(-((z[m]-1128)/53)**2)
            lo[ix]=.622
            hi[ix]=1.173
        value=np.clip(1+form,lo,hi)+(detail[m]*.012).clip(-.055,.055)+weave[m]*.071
        col[m]=tint(purple,gain*value)
    hand=tag('Hand','Wrist','Nail')
    c=np.array(skin)+(raw[hand]-[212,149,121]).clip(-44,33)*.79+detail[hand,None]*.7
    c+=tint([7,-3,-4],np.exp(-((z[hand]-955)/19)**2))
    col[hand]=c
    wrist=hand&(z>989)
    col[wrist]=mix(col[wrist],np.array(skin),smooth((z[wrist]-989)/19)*.73)
    col[tag('Nail')]+=[20,16,16]
    for name,color in [('Insert',[109,123,141]),('Trousers',[36,36,62]),('Sole',[43,30,24]),('Shoe',[86,58,40]),
                       ('Belt',[66,35,22])]:
        m=tag(name)
        t=l[m]
        col[m]=tint(color,1+(((t-np.median(t))*.015).clip(-.25,.25)-ao[m]*.2+detail[m].clip(-8,8)*.009))
    trim=tag('Gold','Binding','Cuff')
    col[trim]=gold(raw,detail,ao,p,tag)[trim]
    # Engrave a winding stem and pairs of leaves between the darker turned rims.
    m=tag('Cuff')
    v=p[m].copy()
    v[:,0]=abs(v[:,0])
    axis=np.array([46.3,-23.63,-63.42])/82.
    u=np.cross(axis,[0,1,0])
    u/=np.linalg.norm(u)
    rel=v-[329.39,-26.63,1085.50]
    h=rel@axis
    a=np.arctan2(rel@np.cross(axis,u),rel@u)
    scroll=6*a
    flow=h-44-13*np.sin(scroll)
    line=np.exp(-(flow/1.26)**2)
    for sign in [-1,1]:
        phase=(scroll+1.3*sign+np.pi)%(2*np.pi)-np.pi
        t=np.clip(phase/1.12,-1,1)
        leaf=abs(h-44-15*sign-t*8)-6*(1-t*t)
        line+=np.exp(-(leaf/1.2)**2)*(abs(phase)<1.12)
    rim=.24*np.exp(-((h-9)/3.2)**2)+.24*np.exp(-((h-79)/3)**2)
    col[m]=(.5*col[m]+.5*tint([211,158,66],1+.09*np.cos(3*a)))*(1-rim-.35*line.clip(0,1))[:,None]
    col[tag('Binding')]=purple
    gem=tag('Gem')
    dx=x[gem]
    dz=z[gem]-1371
    col[gem]=tint([173,17,26],1.22-(dx**2+dz**2)/470)+tint([107,152,119],np.exp(-((dx+4)**2+(dz-6)**2)/10))
    silk(col,tag,detail)
    col[neck_return(p,tag)]=[147,106,87]
    col[wing_root("body",sample("body",len(col))[0])]=purple

def pole(p,tag,region):
    x,y,z=p.transpose(2,0,1)
    a=np.arctan2(y,x)
    noise=np.random.default_rng(7).standard_normal(z.shape)
    grain=23*a+2*np.sin(.018*z+3*a)+.5*np.sin(.056*z+6*a)
    col=tint([133,90,42],.96+.12*np.sin(grain)+.063*np.cos(2*grain)+.032*noise+.095*np.cos(5*a))
    for centre in [-638,-625,396]:
        col*= (1-.42*np.exp(-((z-centre)/3.8)**2)+.33*np.exp(-((z-centre-5)/2.6)**2))[...,None]
    wrap=tag('Wrap')
    edge=(z/10-a/(2*np.pi))%1
    col[wrap]=tint([151,76,45],(1-.42*np.exp(-((edge-.15)/.095)**2)+.18*np.exp(-((edge-.32)/.14)**2)+.04*noise)[wrap])
    metal=tag('Claw','Gold')
    phase=(a%(np.pi/2)-np.pi/4)
    cross=np.sin(phase)*np.hypot(x,y)
    width=np.interp(z,[539,586,626,635,651,667,681],[10,15,16,15,13,10,7])
    lane=abs(cross)/width
    grooves=np.exp(-((lane-.51)/.132)**2)+.7*np.exp(-(lane/.13)**2)
    band=np.exp(-((z-580)/3)**2)
    sheen=.97+.108*np.cos(a*4+.014*z)+.02*noise
    cut=smooth((z-525)/34)
    sheen+=cut*(.17-.34*grooves-.40*smooth((lane-.70)/.32)-.25*band+.17*np.exp(-((z-585)/3)**2))
    sheen-=.31*smooth((z-668)/14)+.13*smooth((z-675)/6)*lane.clip(0,1)**2
    col[metal]=tint(brass,sheen[metal])
    col[region]=tint([65,119,187],sheen[region])
    gem=tag('Gem')
    core=np.exp(-((z-675)/21)**2)
    glint=np.exp(-((x+12)**2+(z-690)**2+(y+28)**2)/54)
    col[gem]=(tint([135,7,19],np.ones_like(x))+tint([111,22,25],core)+tint([123,182,154],glint))[gem]
    return col

def paint(part):
    n={'body':2048,'head':1024,'staff':512}[part]
    p,inside,tag,region=mask(part,n)
    if part=='staff':
        col=pole(p,tag,region)
    else:
        raw=read(part,'base_color',n)
        l=raw@LUMA.astype('f')
        detail=l-nd.gaussian_filter(l,1.4)
        ao=1-np.asarray(Image.open(work/(part+'_ao.png')).convert('L'),'f')/255
        col=raw.copy()
        (portrait if part=='head' else costume)(col,raw,p,tag,region,detail,ao)
    save(part,'basecolor',col,inside)
    if part=='body':
        p,inside,tag,region=mask(part,1024)
        n=1024
    if part=='staff':
        grad=np.gradient(col@LUMA)
        normal=np.stack([-grad[1]*.004,grad[0]*.004,np.ones_like(grad[1])],-1)
        rough=np.full((n,n),158.)
    else:
        normal=read(part,'normal',n)/127.5-1
        score=measure(normal*127.5+127.5)
        print(part,'source normal',score)
        if score<0:normal[:,:,1]*=-1
        normal[:,:,:2]*=.25
        normal[tag('Hand','Wrist','Nail'),:2]*=.5
        normal[tag('Brocade','Neck','Eye','Brow','Face','Iris','Lip','Lash','Limbus','Pupil'),:2]*=.18
        rough=read(part,'roughness',n)[:,:,0]*.42+110
    normal/=np.maximum(.001,np.linalg.norm(normal,axis=-1,keepdims=True))
    spec=np.full((n,n),42.)
    spec[region]=18
    spec[tag('Hair','Beard','Brocade')]=74
    metal=tag('Claw','Cuff','Gold','Binding')
    spec[metal]=168
    rough[metal]=104
    spec[tag('Eye','Gem','Iris')]=179
    rough[tag('Eye','Gem','Iris')]=89
    save(part,'region_mask',tint([255,0,0],region),inside)
    save(part,'normal',(normal+1)*127.5,inside)
    save(part,'orm',np.stack([spec,rough,np.zeros_like(spec)],-1),inside)
    print(part,'done',flush=True)

def ramps():
    variants=['sor1_a','sor1_b','sor1_c']
    data=[]
    for part in ['body','head','staff']:
        staff=part=='staff'
        source=[65,119,187] if staff else purple
        targets=[source,source,[210,76,32]] if staff else [[59,44,1],[114,1,1],[66,41,103]]
        lum=srgb_to_linear(np.array(source)/255)@LUMA
        stops=np.linspace(.18,1.68,16)*lum
        levels=linear_to_srgb(stops)/linear_to_srgb(lum)
        r={}
        for name,target in zip(variants,targets):
            colors=srgb_to_linear(np.minimum(1,tint(target,levels)/255))
            r[name]=[dict(range=stops[[0,-1]].tolist(),colors=colors.round(7).tolist())]
        data.append(dict(name=part,ramps=r))
    (out/'sor1_ramps.json').write_text(json.dumps(dict(variants=variants,materials=data),indent=2))
if __name__=='__main__':
    for part in sys.argv[1:] or ['body','head','staff']:
        if part!='ramps':paint(part)
    ramps()
