"""Local corrections on the original 4K paint in bind coordinates, mm."""
from swatches import *
from texels import sample
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import ImageFilter
skin=np.array([206,144,111],dtype='f')
def mix(a,b,x):return a+(b-a)*x[...,None]
def sat(x):return np.clip(x,0,1)
def band(x,centre,width):
    return np.exp(-((x-centre)/width)**2)
def ramp01(x,a,b):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def scale(a):return np.clip(np.round(a),0,255).astype('u1')
def blur(a,sigma):
    return np.array(Image.fromarray(scale(a)).filter(ImageFilter.GaussianBlur(sigma)),dtype='f')
def edge(a,b):
    pairs=np.sort(np.stack([tri,np.roll(tri,1,1)],-1),axis=2)
    src=pairs[np.isin(tags,a.split())].reshape(-1,2)
    dst=pairs[np.isin(tags,b.split())].reshape(-1,2)
    key=lambda v:v[:,0]*10000+v[:,1]
    sel=src[np.isin(key(src),key(dst))]
    p,q=(data['v'][sel]*1000).transpose(1,0,2)
    return cKDTree((p[:,None]+(q-p)[:,None]*np.linspace(0,1,101)[None,:,None]).reshape(-1,3))
class Paint:
    def __init__(self,part):
        self.part=part
        f,self.xyz,self.valid=sample(part,4096)
        self.face=np.load(work/f'{part}_uv.npz')['which'][f].astype('i')
        self.labels,code=np.unique(tags,return_inverse=True)
        self.code=code.astype('u1')[self.face]
        self.paint=raw(part,'base_color')
        self.y=self.paint@LUMA.astype('f')
        self.high=self.y-blur(self.y,3.8)
        self.rgb=np.empty_like(self.paint)
        self.done=np.zeros(self.code.shape,bool)
        self.mask=np.zeros((*self.code.shape,4),'u1')
        self.rough=np.zeros_like(self.code)
        self.relief=np.full_like(self.y,.65)
        self.ao=np.array(Image.open(work/(part+'_ao.png')).convert('L').resize((4096,)*2,Image.Resampling.BILINEAR),dtype='f')/255
    def select(self,names):
        return np.isin(self.code,np.where(np.isin(self.labels,names.split()))[0])
    def add(self,k,rgb,rough,relief=.6):
        assert not self.done[k].any()
        self.done[k]=True
        self.rgb[k]=scale(rgb)
        self.rough[k]=rough
        self.relief[k]=relief
    def finish(self):
        assert self.done.all(),self.labels[np.unique(self.code[~self.done])]
        n=1024 if self.part=='head' else 2048
        def reduce(a,size=1024):
            return np.array(Image.fromarray(a).resize((size,size),Image.Resampling.LANCZOS))
        # Extend every chart before filtering. The fourth mask channel must stay independent of RGB.
        iy,ix=distance_transform_edt(~self.valid,return_distances=False,return_indices=True)
        if self.part=='head':
            Image.fromarray(self.rgb).save(work/'s4c/graded4k.png',compress_level=1)
        rgb=reduce(self.rgb[iy,ix],n)
        mask=np.stack([np.asarray(Image.fromarray(c[iy,ix]).resize((n,n),Image.Resampling.BOX))
                       for c in self.mask.transpose(2,0,1)],-1)
        normal=raw(self.part,'normal').astype('f')-127.5
        normal[:,:,:2]*=self.relief[...,None]*np.array([1,-1],'f')
        if self.part=='body':
            # Stitch and flex lines on smooth leather replace the woven normal.
            dv,du=np.gradient(self.leather)
            normal[:,:,0]-=du*4
            normal[:,:,1]+=dv*4
        normal[:,:,2]=np.sqrt((127.5**2-(normal[:,:,:2]**2).sum(2)).clip(1))
        norm=reduce(scale(normal[iy,ix]+127.5))
        rough=raw(self.part,'roughness')[:,:,0].astype('f')
        rough=scale(reduce(self.rough[iy,ix])+.25*(reduce(scale(rough)).astype('f')-reduce(scale(blur(rough,6)))))
        orm=np.stack((reduce(scale(255*self.ao[iy,ix])),rough,np.zeros((1024,1024),'u1')),-1)
        save(self.part,dict(basecolor=rgb,normal=norm,orm=orm,mask=mask))
        print('Graded',self.part,flush=True)
def under_ear(xyz,ear,rgb,mask,high):
    x,y,z=xyz.T
    # Geometric shading already darkens the lower lobe. Cross the Ear, Beard
    # and Neck UV boundaries with a single soft skin shadow.
    fade=ramp01(z,1502,1488)*ramp01(z,1401,1423)*ramp01(abs(x),41,52)*ramp01(y,-25,-14)
    limit=8+2*ramp01(z,1450,1483)
    fade*=ramp01(y,limit+7,limit-4)*ramp01(abs(x),75,65)
    shade=band(z,1490,24)*11+ramp01(y,-12,16)*16
    tint=skin+high.clip(-4,4)[:,None]*.44-shade[:,None]*[1,.9,.71]
    pigment=mix(rgb.astype('f'),tint,fade)
    pigment*=(1-.17*ear*ramp01(z,1493,1484)*ramp01(y,-18,-9))[:,None]
    pigment*=(1-.46*ear*band(z,1487,5)*ramp01(y,1,13))[:,None]
    return scale(pigment),scale(mask*(1-fade[:,None]))
def head(a):
    # The ear in this mesh includes the narrow upper fold tagged Forelock.
    ear=a.select('Ear')|(a.select('Forelock')&(a.xyz[:,:,1]>=-21))
    for k in [ear,a.select('Face Neck Brow Beard Hair Forelock')&~ear]:
        x,y,z=a.xyz[k].T
        u=abs(x)
        l=a.y[k]
        micro=a.high[k].clip(-15,15)
        ao=a.ao[k]
        pigment=a.paint[k].astype('f')
        if k is ear:
            # Remove locks projected onto the helix, retain warm recesses.
            rgb=skin+((pigment-[198,137,107]).clip(-23,17)*.61)
            rgb*= (.91+.09*ao)[:,None]
            rgb+=[4,3,3]
            lobe=band(z,1470,30)
            rgb=mix(rgb,skin-lobe[:,None]*[12,11,8],ramp01(z,1498,1485))
            concha=band(y,-7,7)*band(z,1513,13)
            rgb-=concha[:,None]*[24,27,23]
            a.add(k,rgb+[5,7,4],203,.19)
            continue
        top=a.select('Hair')[k]
        brow=(z>1544)&(z<1559)&(u>7)&(u<52)&(y<-55)
        jaw=(z<1524)&(z>1411)&(y<14)&~top
        front=(z>1559)|((z>1520)&(u>52))
        # Keep the actual individual hairs of the painted edge on both sides of the sculpted border.
        ink=sat((163-l)/137)
        alpha=ramp01(ink,.12,.87)
        sm=np.zeros_like(a.y,dtype='u1')
        sm[k]=scale(255*alpha*jaw)
        diffuse=blur(sm,25)[k]/255
        # The source edge is narrow under the lip and wide on the cheeks.
        feather=.29+.31*ramp01(u,38,23)
        beard=sat((1-feather)*alpha+feather*diffuse+.009*micro*(alpha-.5))
        beard=sat(beard+.24*ramp01(u,30,44)*(diffuse-.5))
        beard=np.where(jaw,beard,0)
        # Reposition the raw hairs in the front plane. Keep the arch, trim from below.
        bu,bz=u[brow],z[brow]
        plane=np.column_stack([x[brow],bz])
        lift=.3+3.45*band(bu,14,9)
        hit=cKDTree(plane).query(plane-np.column_stack([np.zeros_like(lift),lift]))[1]
        strand=l[brow][hit]
        bottom=1550.59+1.65*band(bu,16,8)+.42*band(bu,36,7)-1.9*ramp01(bu,40,49)
        bottom+=.017*micro[brow][hit]
        taper=ramp01(bz,bottom-.76,bottom+1.01)*ramp01(bu,50,42)*ramp01(bu,12,20)
        beard[brow]=ramp01(strand,140,41)*taper
        hair=np.where(top|((front|((y>=14)&(u>59)))&~brow),alpha,0.)
        hair[top&((y>40)|(z>1602)|(u>81))]=1.
        temple=(y<-20)&(y>-44)&(u>60)&(z>1492)&(z<1534)
        weight=ramp01(z,1504,1526)
        beard[temple]=(alpha*(1-weight))[temple]
        hair[temple]=(alpha*weight)[temple]
        # Exclude mouth corners and painted nostrils from the dye.
        nose=(u<17)&(z>1495)&(z<1517)&(y<-108)&(pigment[:,0]-pigment[:,2]>35)
        beard[nose]=0
        # The central tuft and both moustache edges cross the old pigment threshold.
        fringe=jaw&(u<32)&(y<-85)&(z<1497)&~nose&((z>1476)|((u<11)&(z>1457)&(z<1469)))
        beard[fringe]=np.maximum(beard[fringe],ramp01(l[fringe],128,65))
        beard[fringe&(l<62)]=1
        # The back edge of the cheek turns into a continuous skin shadow under the ear.
        turn=ramp01(y,-25,-7)*ramp01(z,1504,1480)*ramp01(u,77,64)
        nape=np.maximum(turn,ramp01(y,-5,10)*ramp01(z,1507,1470)*ramp01(u,72,61))
        # Continue the locks behind the lobe. The Hair triangles turn inwards at the nape.
        edge_y=6+3*band(z,1494,17)
        nape*=ramp01(y,edge_y+6,edge_y-5)
        locks=top&(z<1508)&(y>0)
        hair[locks]=1
        hair*=1-nape
        beard*=1-nape
        hair*=1-beard
        # The measured cheek was too bright. Keep skin contrast intact with a small common offset.
        base=pigment-[5,3,2]
        neck=a.select('Neck')[k]
        base[neck]=skin+np.clip(pigment[neck]-[209,151,117],-27,24)
        # Attenuate only the etched forehead and glabella, leaving sockets and temples untouched.
        centre=ramp01(u,13,6)*ramp01(z,1542,1549)
        horizontal=ramp01(z,1557,1562)*ramp01(u,52,36)
        relax=np.maximum(centre,horizontal)*ramp01(z,1590,1580)*ramp01(-y,49,71)
        field=blur(a.paint,56)[k].astype('f')-[5,3,2]
        field=np.maximum(field,skin-[5,6,5])
        # Replace the crease contrast with nearby pore texture at the same scale.
        pore=np.roll(a.high,(57,37),axis=(0,1))[k].clip(-5,5)
        base=mix(base,field+pore[:,None]*.82,.88*relax)
        cheek=band(u,32,28)*band(z,1514,18)*ramp01(-y,43,60)
        base-=cheek[:,None]*[4,4,3]
        # Clean contaminated skin next to the beard, without replacing cheek or lip detail.
        shadow=skin+np.clip(micro,-6,6)[:,None]-band(z,1470,30)[:,None]*[12,11,8]
        base=mix(base,shadow,nape)
        base-=((1-hair)*nape*ramp01(y,-6,9))[:,None]*[22,20,16]
        base=mix(base,skin+np.clip(micro,-4,4)[:,None],sat(ink*1.6)*jaw*~nose*(1-nape)*ramp01(u,14,20))
        # Lift the socket and nose root. Replace the shaved strip with forehead pores.
        socket=ramp01(u,4,11)*ramp01(u,47,38)*ramp01(-y,59,70)
        socket*=ramp01(z,1531,1539)*ramp01(z,1554,1546)
        restore=skin+pore[:,None]+[5,5,4]
        base[brow]=mix(base[brow],restore[brow],ramp01(l[brow],155,118))
        base+=socket[:,None]*np.minimum((base*.42).clip(0),np.maximum(0,restore+[8,8,7]-base))
        # Expand the Meshy strand detail to a shared midtone before dyeing.
        shade=130+1.42*(l.clip(9,43)-22)+.73*micro
        shade+=7*np.sin((z+.35*y)*.085)*top+12*band(z,1631,13)*top
        shade+=top*(17*band(z+.22*u,1644,7)+15*band(z+.28*u,1532,24)+11*band(z-.16*u,1414,27))
        shade-=24*(1-ao)
        shade-=12*band(z,1596,7)*ramp01(-y,71,91)
        back=(y>53)&(z<1480)&top
        xx=x[back]
        zz=z[back]
        q=xx+.15*(zz-1330)*np.sin(.041*xx)+1.2*np.sin(.07*zz+xx*.1)
        valley=np.zeros_like(xx)
        for x0,y0,z0 in data['v'][json.loads((work/'locks.json').read_text())['notches']]*1000:
            valley+=band(q,x0,2.1+.093*np.maximum(zz-z0,0))*ramp01(zz,z0+85,z0)
        shade[back]-=73*valley+36*ramp01(zz+9*np.sin(q*1.76)+5*np.sin(q*3.1),1351,1316)
        shade[back]+=16*np.sin(q*2.7+.13*zz)*ramp01(zz,1440,1340)
        shade=np.where(jaw,128+.94*micro+.53*(l.clip(12,57)-22)-12*(1-ao),shade)
        strength=sat(hair+beard)
        shade[brow]=np.clip(74+.48*micro[brow][hit]+.045*(strand-40),60,81)
        # Tint the entire carrier with skin chroma, including the mip neighbours.
        # The engine uses its luminance to pick a dye, then blends in linear light.
        # Preserve linear-light value at the lookup, including the accepted hair ramps.
        intensity=np.arange(256)
        tint=(intensity[:,None]*(skin/(skin@LUMA))).clip(0,255)
        matched=np.interp(srgb_to_linear(shade.clip(45,197)/255),srgb_to_linear(tint/255)@LUMA,intensity)
        carrier=matched[:,None]*(skin/(skin@LUMA))
        dye=strength>0
        contaminated=dye&~brow&~nose&((l<131)|((base[:,0]-base[:,2])<48))
        base[contaminated]=skin+pore[contaminated,None]-[6,5,4]
        blend=ramp01(strength,.60,.995)
        # Bring fine hairs onto the brow stops before the brighter beard tones show through.
        blend[brow]=ramp01(strength[brow],.02,.92)**.62
        base=mix(base,carrier,blend)
        # Return the original high frequencies lost in the soft beard and temple transitions.
        pores=ramp01(u,11,20)*ramp01(u,64,57)*ramp01(z,1493,1504)*ramp01(z,1564,1552)*ramp01(-y,35,45)
        temple=ramp01(u,43,48)*ramp01(u,61,56)*ramp01(z,1528,1534)*ramp01(z,1560,1554)*ramp01(-y,35,45)
        base+=((.087*pores+.87*temple)*micro)[:,None]
        a.mask[k,1]=scale(255*hair)
        a.mask[k,2]=scale(255*beard)
        a.add(k,base,scale(199-31*strength),np.where(relax>.6,.08,np.where(nape>.1,.06,.42+.31*strength)))
    # Keep the original mouth, lids, irises and socket modelling.
    for label in ('Lip','Eye','Iris','Limbus','Pupil','Lash'):
        k=a.select(label)
        l=a.y[k]
        x,y,z=a.xyz[k].T
        base=a.paint[k].astype('f')-[5,3,2]
        if label=='Lip':
            tuft=(z<1469)&(abs(x)<11)
            lipedge=(z>1478)&(abs(x)>3)
            dye=ramp01(l,112,62)*(tuft|lipedge)
            a.mask[k,2]=scale(255*dye)
            base=mix(base,(skin/(skin@LUMA))*126,dye)
        if label in ('Eye','Lash'):
            base=mix(base,np.array([141,118,104]),ramp01(l,108,177)*.69)
        elif label in ('Iris','Pupil'):
            catch=band(x-np.sign(x)*28.3,-1.23,.52)*band(z,1540.15,.45)
            base=mix(base,np.array([145,119,97]),catch*.7)
        a.add(k,base,194 if label=='Lip' else 181,.12)

    x,y,z=a.xyz.transpose(2,0,1)
    k=(z>1400)&(z<1503)&(abs(x)>41)&(y>-25)&(y<24)
    a.rgb[k],a.mask[k]=under_ear(a.xyz[k],ear[k],a.rgb[k],a.mask[k],a.high[k])
    match_ears(a.rgb,a.select('Ear'))

def match_ears(rgb,k):
    # Match the helix and the inner ear to the skin after the lobe shadow.
    rgb[k]=scale(rgb[k].astype('f')+[4,5,4])

if __name__=='__main__':
    (work/'s4c').mkdir(exist_ok=True)
    a=Paint('head')
    head(a)
    a.finish()
