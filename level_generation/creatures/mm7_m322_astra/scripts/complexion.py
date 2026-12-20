"""Stage 5 pigment and material response in the frozen open pose. Coordinates in mm."""
import sys
from functools import lru_cache
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from paint import compose
from texels import sample,P
from garments import details
from finish_head import at,guide,projected,registration,mix,smooth,gauss

def front(x,y,z):
    u,v=projected(x,y,z,6)
    du,dv=at(registration(),u/4,v/4).T
    return u+du,v+dv

def features(x,y,z):
    u,v=front(x,y,z)
    q=abs(x)
    w=smooth((-y-36)/27)
    # Follow the painted features, including the slight upward tilt of the eye.
    lid=(abs(u-633)-106)/54
    height=(v-498+7*lid)/21
    eye=w*smooth((1.10-lid**2-height**2)/.48)
    lip=w*smooth((1.04-((v-719)/36)**2-((u-633)/76)**2)/.36)
    nose=w*gauss(x/12)*gauss((z-1605)/22)
    cheek=smooth((-y-16)/29)*gauss((q-39)/22)*gauss((z-1606-.21*(q-36))/15)
    return eye,lip,nose,cheek

def vascular(x,y,z):
    # The collarbones descend into the notch. The neck tendons fan upward from its sides.
    q=abs(x)
    throat=smooth((10-y)/32)*smooth((80-q)/22)
    clav=z-1446-.105*q-1.6*np.sin(x*.076)
    collar=throat*smooth((q-9)/15)*gauss(clav/7)
    line=q-13-.285*(z-1444)
    tendon=throat*gauss((z-1482)/53)*gauss(line/8)
    shoulder=gauss((z-1418)/55)*gauss((q-164)/45)
    return collar,tendon,shoulder

def torso(x,y,z):
    q=abs(x)
    collar,tendon,shoulder=vascular(x,y,z)
    front=smooth((9-y)/29)*smooth((82-q)/20)
    # Fit the 06 clavicles and sternal notch to the lower, narrower yoke in this pose.
    u=630+x*3.48
    v=1088-3.18*(z-1446-.067*q)
    src,high=guide(6)
    hd=at(src,u,v)
    mid=at(src,1260-u,v)
    mask=front*smooth((1230-v)/51)*smooth((v-869)/76)*smooth((np.minimum(hd[:,1],mid[:,1])-98)/44)
    form=((.57*hd+.43*mid)[:,1]-170).clip(-32,24)
    pigment=(form*.74+at(high,u,v).clip(-7,7)*.46)*mask
    pigment+=11*collar+9*tendon+9*shoulder
    pigment-=front*8*gauss((z-1452-.105*q)/5)*smooth((q-13)/13)
    pigment-=front*(13*gauss(x/13)*gauss((z-1438)/13)+7*gauss((q-39)/24)*gauss((z-1469)/16))
    pigment-=7*gauss((q-35)/22)*gauss((z-1508)/59)*smooth((y+28)/35)
    pigment+=front*(7*gauss((q-38)/24)*gauss((z-1369)/47)-6*gauss(x/13)*gauss((z-1333)/52))
    pigment-=8*gauss((z-1519)/22)*smooth((-y+9)/24)*smooth((65-q)/30)
    pigment+=6*gauss((z-1500)/26)*gauss(x/14)*front
    return pigment[:,None]*[.91,1,.91]

def pigment(tag,p,col,raw,fine,fade):
    x,y,z=p.T
    q=abs(x)
    r,g,b=raw.T
    # Raw face and torso have different base tints. Transfer deviations from their own
    # ground only in reliable material interiors, and fade to common pigment at joins.
    skin=smooth((r-128)/35)*smooth((g-77)/32)*smooth((g-b-5)/10)*smooth((92-r+g)/23)
    delta=torso(x,y,z) if tag in ('Face','Neck','Skin','Arm') else np.zeros_like(col)
    if tag=='Face':
        eye,lip,nose,cheek=features(x,y,z)
        u,v=front(x,y,z)
        rgb,high=guide(6)
        image=at(rgb,u,v)
        temple=smooth((q-44)/17)
        front_plane=smooth((-y-22)/29)*smooth((58-q)/13)
        # Preserve pupils, lids, brow shape and lip corners. Lift the surrounding grey socket.
        socket=gauss((q-30)/21)*gauss((z-1631)/11)*front_plane
        col=mix(col,np.array([222.,158.,131.]),.21*socket*(1-eye))
        plane=smooth((z-1545)/34)*smooth((1691-z)/20)*(1-eye)*(1-lip)
        weight=plane*skin*fade*(1-.96*np.maximum(socket,nose))*smooth((z-1582)/17)*smooth((-y-8)/28)
        delta+=weight[:,None]*((raw-[172,123,102]).clip(-18,20)*.50+.32*fine[:,None])
        # Band-limited pores, blush and cheek planes from the registered front and right portraits.
        a,b0=projected(-q,y,z,10)
        side=at(guide(10)[0],a,b0)
        pore=at(guide(10)[1],a,b0).clip(-6,6)
        side_weight=temple*smooth((-y+3)/18)*smooth((side[:,1]-91)/41)*plane
        delta+=side_weight[:,None]*(.35*(side-[202,146,119]).clip(-24,22)+pore[:,None])
        inner=plane*front_plane*smooth((image[:,1]-99)/48)
        delta+=inner[:,None]*(.31*(image-[222,167,139]).clip(-22,19)+.39*at(high,u,v).clip(-7,7)[:,None])
        ridge=gauss((z-1613-.19*(q-36))/8)*gauss((q-37)/20)*smooth((-y-8)/28)
        hollow=gauss((z-1584-.47*(q-36))/13)*gauss((q-46)/17)*smooth((-y+10)/34)
        delta+=ridge[:,None]*[10,9,7]-hollow[:,None]*[12,15,12]
        delta+=cheek[:,None]*[8,-9,-6]+nose[:,None]*[12,2,-1]
        delta+=smooth((-y-30)/33)[:,None]*(gauss((z-1548)/9)*gauss(x/16))[:,None]*[12,9,6]
        delta+=gauss((z-1665)/15)[:,None]*((gauss((q-11)/30)-.89*temple)*smooth((-y+4)/38))[:,None]*[10,7,3]
        delta*=((1-eye)*(1-lip))[:,None]
        col=hairline(p,col+delta,raw,fade)
        return col
    if tag=='Ear':
        # The Meshy return contains the sculpted inner fold on both sides.
        fold=(raw-[162,106,88]).clip(-39,38)
        delta+=smooth((q-57)/10)[:,None]*([5,-7,-5]+(fade*smooth((26-y)/15))[:,None]*fold*.82)
    else:
        hand=tag in ('Hand','Nail')
        dist=details()[2].query(p,distance_upper_bound=55)[0]
        # The return paints a wider, offset strap and a stitched trim on the hand.
        # Let the continuous object-space colour take over well before either edge.
        valid=fade*skin*smooth((1522-z)/41)*smooth((dist-20)/22)
        if tag in ('Skin','Neck'):
            valid*=smooth((z-1315)/34)*smooth((-y+10)/30)
        tone=[223,165,136] if hand else [205,152,122]
        delta+=valid[:,None]*((raw-tone).clip(-18,17)*.40+fine[:,None]*.07)
        if hand:
            ends=smooth((930-z)/73)
            delta+=ends[:,None]*[4,-9,-5]
        if tag=='Arm':
            elbow=gauss((z-1194-.33*(q-247))/30)
            delta+=elbow[:,None]*[3,-10,-6]
            # Shoulder cap, deltoid insertion and warm reflected colour in the elbow.
            cap=gauss((z-1410)/54)*gauss((q-172)/45)
            fall=gauss((z-1314-.42*(q-198))/19)*gauss((q-198)/49)
            delta+=cap[:,None]*[10,2,0]-fall[:,None]*[7,10,9]
            delta+=gauss((z-1278)/96)[:,None]*gauss((y+34)/27)[:,None]*[6,6,2]
        if tag in ('Skin','Arm','Hand','Neck'):
            delta-=gauss(dist/9)[:,None]*[13,16,13]
            delta+=gauss((dist-16)/10)[:,None]*[4,1,-1]
    return col+delta

def response(part,files,base,code,orm,gain,normal):
    n=len(code)
    face,xyz,inside=sample(part,n)
    tags=np.load(P/f'work/{part}_uv.npz')['tags']
    which=np.isin(tags,'Face Lip Brow Iris Eye Lash Pupil Limbus Arm Neck Hand Skin Ear'.split())[face]&(code!=9)
    p=xyz[which]
    x,y,z=p.T
    collar,tendon,shoulder=vascular(x,y,z)
    raw=np.array(Image.open(files['base_color']).convert('RGB').resize((n,n),Image.Resampling.LANCZOS))
    r,g,b=raw[which].astype('f').T
    # Block false bumps at the raw neck, misplaced hardware, garment edges and eyelids.
    valid=smooth((r-128)/40)*smooth((g-77)/32)*smooth((94-r+g)/22)
    valid*=smooth((nd.distance_transform_edt(inside)[which]-1)/5)
    valid*=smooth((base[which,1].astype(float)-90)/39)
    local=orm[which,1]-.8
    sheen=.07*shoulder+.08*collar+.05*tendon
    rough=.748-.84*sheen+.65*local
    spec=.265+sheen-.25*local
    strength=valid*.83
    if part=='head':
        eye,lip,nose,cheek=features(x,y,z)
        forehead=gauss((z-1664)/17)*gauss(x/31)*smooth((-y-32)/30)
        gloss=.13*cheek+.21*nose+.12*forehead
        rough-=gloss
        spec+=gloss
        wet=np.maximum(eye,lip)
        rough=rough*(1-wet)+.33*lip+.16*eye
        spec=spec*(1-wet)+.59*lip+eye
        strength*=1-.88*gauss((z-1632)/14)*smooth((-y-29)/34)
        strength*=1-eye
        strength+=.26*lip
        hair=(tags=='Hair')[face]
        gain[hair]=.46
        shine=smooth((base[hair,0].astype(float)-125)/83)
        orm[hair,0]=.08+.16*shine
        orm[hair,1]=.78-.19*shine
    else:
        strength*=np.maximum(smooth((z-1315)/42),smooth((abs(x)-129)/55))
        strength*=smooth((details()[2].query(p,distance_upper_bound=48)[0]-19)/19)
        strength*=smooth((nd.minimum_filter(raw[:,:,1],size=15)[which].astype('f')-80)/48)
        strength*=smooth((1540-z)/38)
    # Limit slopes where a dark edge in the return has generated a spurious normal.
    gain[which]=np.minimum(strength,.091/np.maximum(np.linalg.norm(normal[which,:2],axis=1),.01))
    orm[which,0]=spec.clip(.16,1)
    orm[which,1]=rough.clip(.14,.86)

@lru_cache(None)
def tresses(i):
    # Extract the HD lock structure at two scales. Extrapolate only from copper strands
    # so the background, ear silhouette and leather cannot print into the moving hair.
    rgb,_=guide(i)
    r,g,b=rgb.transpose(2,0,1)
    valid=(r>55)&(g<123)&(b<96)&(r>1.72*g)&(r>2.12*b)&(r-g>34)
    if i==9:
        v,u=np.indices(valid.shape)
        valid&=(abs(u-627)<215+.055*v)
    value=.58*r+.42*g
    # Never extend individual strokes sideways past a silhouette.
    support=nd.gaussian_filter(valid.astype('f'),12)
    soft=nd.gaussian_filter(value*valid,12)/np.maximum(.05,support)
    fine=(value-soft)*valid
    broad=nd.gaussian_filter((soft-105)*support,4)
    return (fine.clip(-30,30)+.49*broad.clip(-40,40)).astype('f')

def roots(p):
    x,y,z=p.T
    # Arclength along the widow's peak and down each temple, shared across the shell boundary.
    d=details()[5].query(p,distance_upper_bound=40)[0]
    temple=smooth((y+78)/60)*smooth((abs(x)-36)/16)
    arc=np.sign(x)*(.93*abs(x)+.65*(y+89)+.30*(1683-z))
    return np.minimum(d,40),arc,temple

def hairline(p,col,raw,fade):
    x,y,z=p.T
    d,_,temple=roots(p)
    # Wisps sweep out onto the temple as low-contrast root shadow, without dyeing the skin.
    tip=gauss((y+17)/18)*smooth((abs(x)-48)/12)
    drop=d/(1+.48*temple+.8*tip)
    a,b=projected(-abs(x),y,z,10)
    # Map the actual fine, loose strands in the side portrait, fading before the eyebrow.
    wisps=at(guide(10)[1],a+6,b+4)
    wisp=smooth((-wisps-2)/14)*smooth((834-a)/22)
    # The raw front has fine baby hair on the skin side of the material boundary.
    # Transfer just its shadow, preserving the pigment of every hair variant.
    r,g,b=raw.T
    shadow=smooth((r-g-49)/27)*smooth((123-g)/51)*fade
    u,v=projected(x,y,z,6)
    baby=at(guide(6)[1],u+10,v+4)
    tuft=smooth((-baby+1)/10)*smooth((60-abs(x))/20)
    shade=gauss(drop/7)*.23+gauss(drop/3)*.10+.32*shadow*gauss(drop/11)
    shade+=smooth((14-drop)/9)*wisp*(.23+.40*tip)*temple
    shade+=gauss(drop/6)*tuft*.34
    return mix(col,np.array([118.,63.,47.]),shade.clip(0,.84)*smooth((z-1582)/25)*smooth((13-y)/20))

def hair(p,raw,fine,fade):
    x,y,z=p.T
    q=abs(x)
    d,arc,temple=roots(p)
    # Dominant view changes over the turn behind the ears. Warp the rear HD field
    # monotonically along the full fall to keep its individual locks through the tips.
    fall=smooth((1650-z)/95)
    back=smooth((y-28)/65)
    forehead=smooth((-y-23)/55)*smooth((z-1615)/63)
    u,v=projected(x,y,z,6)
    u+=10+1.9*np.sin((z-1681)/14)
    crown=at(tresses(6),u,v-14)
    a,b=projected(-q,y,z,10)
    side=at(tresses(10),a-6,b-16+2.7*np.sign(x))
    a,b=projected(x,y,z,9)
    a=627+(a-627)*(.96-.14*fall)
    b=np.interp(b,[0,185,470,820,1260,1520],[0,183,415,661,1000,1192])
    rear=at(tresses(9),a,b)
    # The inward-facing locks use the central fall from 09 to avoid its outer silhouette.
    inner=at(tresses(9),627-1.65*x+.19*y,410+(1580-z)*2.12)
    sweep=side+(crown-side)*forehead
    sweep+=fall*(inner-sweep)
    hd=sweep+(rear-sweep)*back
    r,g,_=raw.T
    match=smooth((r-g-32)/26)*fade
    raw_tone=(.61*r+.39*g-105).clip(-47,47)
    part=x-.01*(z-1720)-.7*np.sin(y*.086)
    divide=smooth((z-1665)/20)*smooth((68-y)/47)
    light=.979+.027*(1-fall)+.088*gauss((z-1435)/81)-.107*smooth((1375-z)/139)
    light-=fall*(.21*(1-back)+.078*gauss((z-1565)/65))+.12*temple*gauss(d/35)
    light+=.0068*hd+match*(.0039*raw_tone+.0014*fine)
    light+=divide*(.019*gauss((q-24)/19)-.165*gauss(part/4)+.065*gauss(part/1.45))
    light-=.057*smooth((z-1640)/54)*smooth((33-y)/69)
    light-=.18*gauss(d/9)
    # Compress highlights before the brightest steps of the nine fixed ramps.
    light=1.04+.26*np.tanh((light-1.04)/.26)+np.minimum(light-.9,0)*.64
    col=light[:,None]*[158,73,48]+(light-1)[:,None]*[0,14,12]
    # The taper is irregular in both width and depth. Restrict tint to hair texels.
    distance=d+.076*hd+.056*raw_tone+.41*np.sin(.29*arc)
    root=smooth((distance+1.1)/(8.8+1.5*temple))
    root=np.where((y<12)&(z>1600),root,1.)
    scalp=divide*gauss(part/.97)*(.49+.009*hd)
    tint=root*(1-scalp)
    skin=[169,111,88]+scalp[:,None]*[56,48,38]+(.32*hd+.36*raw_tone)[:,None]
    return mix(skin,col,tint),tint.clip(0,1)

if __name__=='__main__':
    compose(sys.argv[1],sys.modules[__name__])
