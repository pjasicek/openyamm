"""Shade the approved paint in bind coordinates, keeping its masks, ramps, UVs and hair fibres."""
from grade import band, ramp01, scale, P, work, np, nd, Image, sample, tags
from gutter_fill import pad
import sys
stage=work/'s5'
paint=stage/'graded'
paint.mkdir(exist_ok=True)
original=P/'textures/graded'

def relief(part):
    a=np.load(stage/f'{part}_relief.npy')
    # Smooth the Monte Carlo component before taking the difference of the two reaches.
    ao,short,curvature=a.transpose(2,0,1)
    ao=nd.gaussian_filter(ao,1.35)
    short=nd.gaussian_filter(short,.93)
    cavity=(1-short+1.6*np.maximum(0,.499-nd.gaussian_filter(curvature,2))).clip(0,1)
    return 1-ao,cavity

def grain(n,rng):
    # Work at twice atlas density and integrate each footprint. A second bandwidth
    # carries subtler clusters into the first mip without independent per-mip noise.
    def field(sigma):
        v=nd.gaussian_filter(rng.standard_normal((n*2,n*2),dtype='f'),sigma)
        v=v.reshape(n,2,n,2).mean((1,3))
        return v/v.std()
    h=field(.8)
    h-=nd.gaussian_filter(h,1.3)
    h=h/h.std()+.19*field(2.8)
    return (h+.08*(h*h-1)).clip(-2.35,2.45)

def paint_skin(color,xyz,skin,ao,cavity,pores,part):
    x,y,z=xyz[skin].T
    u=abs(x)
    c=color[skin]
    warm=np.zeros_like(z)
    cool=np.zeros_like(z)
    light=np.zeros_like(z)
    seam=ramp01(abs(z-1419),5,27)
    # Both sides of the common ring use one continuous soft shadow. Fade out
    # chart-specific pointiness and individual pores at the actual UV split.
    side=ramp01(u,19,58)
    neck=band(z,1435,58)
    d=ao[skin]*seam+(1-seam)*(.10+.20*side+.30*ramp01(y,0,55))
    pit=cavity[skin]*seam
    detail=.22+.78*ramp01(abs(z-1419),2,23)
    cool+=neck*(.24+.72*side)+.7*band(z,1466,19)*band(y,-42,33)
    light+=neck*(7*band(u,22+.25*(z-1418),10)-5*band(u,41,12))*ramp01(-y,0,30)
    if part=='head':
        front=ramp01(-y,26,64)
        def spot(a,b,s,t):return band(u,a,s)*band(z,b,t)*front
        warm+=.88*spot(40,1545,21,18)+.76*spot(0,1541,12,9)+band(z,1541,32)*ramp01(u,58,75)
        light+=11*spot(0,1610,43,20)+11*spot(0,1565,7,24)+9*spot(39,1555,23,11)
        light+=18*spot(0,1522,20,24)+2*spot(34,1531,20,24)+6*spot(0,1488,20,12)
        # Follow the upper lid arc and inner socket, the wings of the nose,
        # the philtrum, mouth corners and the change of plane below the lip.
        lid=1580-.037*(u-32)**2
        light-=12*spot(31,lid,15,2.1)+11*spot(15,1572,5,6)+7*spot(29,1586,18,4)
        light-=14*spot(12,1541,4,9)+12*spot(8,1534,4,3)+8*spot(0,1525,3.8,7)
        light-=14*spot(26,1510,5,4)+18*spot(0,1499,13,3.7)
        light-=7*spot(19-.43*(z-1523),1523,3.4,11)
        grain_amp=5.75*(1-.66*band(z,1455,39))
    else:
        front=ramp01(-y,24,80)
        clavicle=1348+.43*u-0.0025*u*u
        ridge=band(u,49,47)*front*ramp01(u,4,22)
        light+=ridge*(13*band(z,clavicle,8)-9*band(z,clavicle+13,11)-5*band(z,clavicle-13,11))
        light-=12*band(u,0,17)*band(z,1358,15)*front
        cap=band(u,175,48)*band(z,1352,32)
        warm+=cap
        light+=8*cap-11*band(z,1308,34)*band(u,152,36)
        cool+=band(z,1252,60)*band(u,142,36)
        # The elbow itself is under the puff sleeve. Continue its warm tone down
        # the visible forearm. Articulate knuckles from the frozen finger joint centres.
        forearm=band(z,1024,58)*band(u,310,66)
        warm+=.75*forearm
        cool+=forearm*ramp01(-y,0,30)
        rig=np.load(work/'motion.npz')
        for name,(a,b,h) in zip(rig['names'],rig['h']*1000):
            if name.startswith(tuple('FHP L '+d for d in ('Thumb','Index','Middle','Ring','Pinky'))):
                r=13 if name.endswith('1') else 8
                joint=band(u,a,r)*band(y,b,r)
                warm+=1.35*joint*band(z,h,r)
                light+=joint*(13*band(z,h,r*.65)-18*band(z,h-6,r*.35))
        light+=6*band(z,909,36)*band(u,388,30)
        grain_amp=2.85
    c+=light[:,None]+warm[:,None]*[6,-3,-1]+cool[:,None]*[-12,-7,-2]
    c*=((1-.50*d)*(1-.35*pit)).clip(.47,1)[:,None]
    c+=(grain_amp*pores[skin]*detail)[:,None]
    color[skin]=c

def grade(part):
    n=1024 if part=='head' else 2048
    rng=np.random.default_rng(591 if part=='head' else 592)
    f,xyz,valid=sample(part,n)
    coverage=valid
    label=tags[np.load(work/f'{part}_uv.npz')['which'][f]]
    def is_a(s):return np.isin(label,s.split())
    def read(name):return np.array(Image.open(original/f'{part}_{name}.png'),dtype='f')
    skin=is_a('Skin Neck Ear Face Arm Hand Nail')
    cloth=is_a('Skirt Return Lining Band Bodice Inset Petticoat Ruffle Sleeve Frill Cuff')
    hair=is_a('Hair')
    ao,cavity=relief(part)
    color=read('basecolor')
    factors=np.select([cloth,hair,is_a('Eye Pupil Iris Lash')],[.4,.6,.1],.32)
    shade=((1-factors*ao)*(1-.20*cavity)).clip(.43,1)
    shade[skin]=1
    color*=shade[:,:,None]
    pores=grain(n,rng)
    paint_skin(color,xyz,skin,ao,cavity,pores,part)
    # Keep open linen at its measured game value while deepening its folds.
    linen=is_a('Sleeve Frill Cuff Ruffle Petticoat')
    color[linen]*=1.025
    # Tangent slopes from the same pore field. Crossed threads follow the two
    # chart directions, with a slow phase change to keep the weave irregular.
    normal=read('normal')
    h=pores*skin*ramp01(abs(xyz[:,:,2]-1419),6,25)
    if part=='body':
        y,x=np.indices((n,n),dtype='f')
        weave=np.sin(x*1.14+.42*np.sin(.29*y))+.68*np.cos(.94*y+.37*np.sin(.47*x))
        h+=cloth*(weave*.66+.34*pores)
        h=h.reshape(1024,2,1024,2).mean((1,3))
        active=(skin|cloth).reshape(1024,2,1024,2).all((1,3))
        valid=valid.reshape(1024,2,1024,2).any((1,3))
    else:active=skin
    dy,dx=np.gradient(h)
    on=nd.binary_erosion(active)
    normal[on,0]-=dx[on]*6.2
    normal[on,1]+=dy[on]*6.2
    normal[on,2]=127.5+np.sqrt(np.maximum(0,127.5**2-((normal[on,:2]-127.5)**2).sum(1)))
    for kind,img,cover in [('basecolor',color,coverage),('normal',normal,valid)]:
        assert np.isfinite(img).all()
        dest=paint/f'{part}_{kind}.png'
        Image.fromarray(pad(scale(img),cover)).save(dest)
        print(dest,flush=True)
if __name__=='__main__':
    for part in sys.argv[1:] or ['head','body']:grade(part)
