"""Local corrections on the original 4K paint in bind coordinates, mm."""
from swatches import *
from texels import sample
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import ImageFilter
skin=np.array([205,146,114],dtype='f')
# Warm the shared skin pigment after lighting tests. Keep the high frequencies.
def complexion(rgb):
    return rgb if studio else rgb+[25,15,-5]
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
        iy,ix=nd.distance_transform_edt(~self.valid,return_distances=False,return_indices=True)
        if self.part=='head':
            Image.fromarray(self.rgb).save(work/'graded4k.png',compress_level=1)
        rgb=reduce(self.rgb[iy,ix],n)
        mask=np.stack([np.asarray(Image.fromarray(c[iy,ix]).resize((n,n),Image.Resampling.BOX))
                       for c in self.mask.transpose(2,0,1)],-1)
        if self.part=='body':
            # Do not let subpixel vent tips tint the interior of a white facing.
            face,_,valid=sample(self.part,n)
            cloth=ids[np.load(work/'body_uv.npz')['which'][face]]==1
            roll=np.isin(np.load(work/'body_uv.npz')['tags'],['Roll','Stripe'])[face]
            mask[nd.binary_erosion(valid&~cloth&~roll),0]=0
        normal=raw(self.part,'normal').astype('f')-127.5
        normal[:,:,:2]*=self.relief[...,None]*np.array([1,-1],'f')
        normal[:,:,2]=np.sqrt((127.5**2-(normal[:,:,:2]**2).sum(2)).clip(1))
        norm=reduce(scale(normal[iy,ix]+127.5))
        rough=raw(self.part,'roughness')[:,:,0].astype('f')
        rough=scale(reduce(self.rough[iy,ix])+.25*(reduce(scale(rough)).astype('f')-reduce(scale(blur(rough,6)))))
        orm=np.stack((reduce(scale(255*self.ao[iy,ix])),rough,np.zeros((1024,1024),'u1')),-1)
        if not studio:
            stash=work/'s4/primer'
            stash.mkdir(parents=True,exist_ok=True)
            Image.fromarray(rgb).save(stash/f'{self.part}_basecolor.png')
        save(self.part,dict(basecolor=rgb,normal=norm,orm=orm,mask=mask))
        print('Graded',self.part,flush=True)
def head(a):
    # Reuse the cheek pigment and fine texture in the shaved zones.
    for label in ('Face Brow','Neck','Ear','Lip'):
        k=a.select(label)
        x,y,z=a.xyz[k].T
        u=abs(x)
        l=a.y[k]
        micro=a.high[k]
        p=a.paint[k].astype('f')
        shade=(l-133).clip(-38,24)
        if label=='Face Brow':
            base=p+[6,17,14]
            # Do not let the grey upper lip and stippled jaw survive as facial hair.
            shaved=np.maximum(ramp01(z,1541,1519),ramp01(u,12,24)*ramp01(z,1556,1530))
            shaved=np.maximum(shaved,ramp01(z,1549,1542)*ramp01(z,1528,1533)*ramp01(u,34,24))
            query=(z>1552)&(z<1568)&(u>21)&(u<44)&(l>121)&(l<152)
            pores=micro[query]
            assert len(pores)>1000
            borrowed=np.resize(pores,len(z))
            chin=skin+((l-126).clip(-19,15)*.47+borrowed*1.04)[:,None]
            chin-=band(z,1516,3.8)[:,None]*band(u,0,17)[:,None]*[10,12,9]
            chin+=band(z,1507,8)[:,None]*band(u,0,22)[:,None]*[5,4,3]
            base=mix(base,chin,shaved)
            # Forehead wrinkles, glabella and the two thin projected stray locks.
            forehead=np.maximum(ramp01(z,1600,1607),ramp01(z,1593,1599)*ramp01(u,14,9))
            forehead*=ramp01(z,1644,1633)
            forehead*=ramp01(u,62,47)
            smooth=blur(a.paint,34)[k]+[6,17,14]
            clear=skin+(smooth-skin).clip(-12,10)*.65+borrowed[:,None]*1.12
            base=mix(base,clear,forehead*.94)
            # Lift the inner hairs onto the level brow, keep the hair shape at its tip.
            brow=(z>1592.6)&(z<1608)&(u>7)&(u<52)&(y<-75)
            bx,bz=u[brow],z[brow]
            plane=np.column_stack([x[brow],bz])
            shift=2.7*band(bx,14,12)+.6
            idx=cKDTree(plane).query(plane-np.c_[shift*0,shift])[1]
            strand=l[brow][idx]
            alpha=ramp01(strand,125,69)*ramp01(bz,1596.1,1598.1)*ramp01(bx,11,17)*ramp01(bx,51,46)
            restore=skin+borrowed[brow,None]-[8,9,7]
            pigment=mix(base[brow],restore,ramp01(l[brow],126,80))
            xb=130+.56*(strand-79).clip(-43,30)+.38*micro[brow][idx]
            base[brow]=mix(pigment,skin/(skin@LUMA)*xb[:,None],alpha)
            weights=np.zeros_like(l)
            weights[brow]=alpha
            a.mask[k,2]=scale(255*weights)
            # Remove the second iris and isolated eyelashes projected onto the lids.
            socket=band(u,27.6,15)*band(z,1587,6.1)
            base=mix(base,skin+micro.clip(-8,8)[:,None]-[10,17,14],sat(socket*1.35)*.80)
            # Match the cheek pores at the original UV resolution.
            base+=(.06*micro*ramp01(z,1535,1553)*ramp01(z,1584,1570))[:,None]
            fade=ramp01(u,52,61)*ramp01(z,1592,1560)
            base=mix(base,skin+(shade*.65)[:,None],fade)
            relief=np.where((shaved>.1)|(forehead>.1),.065,.36)
        elif label=='Lip':
            base=p+[14,23,17]
            base=mix(base,skin+micro.clip(-7,7)[:,None],ramp01(l,99,134))
            base-=band(z,1528,1)[:,None]*[15,16,13]
            relief=.18
        elif label=='Ear':
            base=skin+np.clip(p-[194,122,91],-56,26)*.82
            base-=band(y,-35,7)[:,None]*band(z,1553,14)[:,None]*[8,18,14]
            relief=.2
        else:
            base=skin+np.clip(p-[191,127,95],-18,15)*.79
            base-=(1-a.ao[k,None])*[10,9,6]
            relief=.19
        base=complexion(base)
        if not studio and label=='Face Brow':
            # Retain soft depth around the sockets and temples in sunlight.
            shadow=band(z,1579,22)*ramp01(u,9,24)*ramp01(u,70,53)
            base-=(29*shadow)[:,None]
        a.add(k,base,197,relief)
    for label in ('Eye','Lash','Limbus','Iris','Pupil'):
        k=a.select(label)
        x,y,z=a.xyz[k].T
        u=abs(x)
        l=a.y[k]
        dx=x-np.sign(x)*27.46
        dz=z-1588.22
        catch=band(dx,-1.34,.66)*band(dz,.92,.61)
        if label=='Eye':
            light=.78+.22*band(u,27,10)-.16*ramp01(z,1588,1591)
            base=light[:,None]*[191,175,164]+(.19*(l-130).clip(-40,53))[:,None]
        elif label=='Lash':
            base=[65,40,30]+(.33*(l-90).clip(-36,50))[:,None]
        elif label=='Limbus':
            base=[31,41,46]+(.10*(l-115))[:,None]
        elif label=='Iris':
            detail=.43*(l-96).clip(-52,33)+.45*a.high[k].clip(-15,15)
            detail+=18*band(z,1585,1.9)-21*ramp01(z,1588,1591)
            base=[68,93,106]+detail[:,None]
        else:
            base=[12,13,16]+(.1*l.clip(0,70))[:,None]
        a.add(k,mix(base,np.array([244,242,219]),catch),132,.025)

    # Keep the 4K strands, comb broad highlights along the lock ridges and nape.
    k=a.select('Hair')
    x,y,z=a.xyz[k].T
    u=abs(x)
    micro=a.high[k]
    l=a.y[k]
    flow=u-.102*(y+118)-3.4*np.sign(x)-2.6*np.sin((y+96)/33)
    cap=ramp01(z,1586,1652)
    sheen=band(z+.3*u,1671,11)*ramp01(-y,49,121)
    comb=np.cos(flow*.189)*cap+np.sin(.27*y-.083*z)*(1-cap)
    rear=ramp01(y,5,45)*ramp01(z,1553,1502)
    stroke=x+2*np.sin(.081*z+.021*x)
    valley=band(np.cos(.268*stroke),-1,.35)
    light=130+.42*(l-177)+.29*micro+7*comb+17*sheen
    light-=rear*(valley*21+8)-.13*(a.ao[k]-1)*130
    light+=9*band(z+.25*u,1584,13)
    a.add(k,skin/(skin@LUMA)*light.clip(48,193)[:,None],177,.55)
    a.mask[k,1]=255
    # Follow the painted wisps on either side of the UV seam. Local mean chroma
    # separates dark hair grooves from skin even on the white and black variants.
    x,y,z=a.xyz.transpose(2,0,1)
    roots=a.select('Face Hair Ear Neck')&(((z>1591)&(z<1662)&(y<-58))|
          ((abs(x)>53)&(y>-105)&(z>1514)&(z<1645))|((y>-47)&(z<1543)))
    roots&=a.select('Hair')|(abs(x)>50)|(z>1605)|(y>-47)
    r,g,b=a.paint.astype('f').transpose(2,0,1)
    chroma=ramp01(g-.729*r,-8,6)
    weight=(.42*chroma+.58*blur(chroma*255,9)/255)
    w=weight[roots]
    hair=a.select('Hair')[roots]
    l=a.y[roots]
    alpha=ramp01(w,.17,.64)
    # Close false pinholes inside the mane and reject the collar transfer below it.
    solid=ramp01(abs(x[roots]),62,70)*ramp01(z[roots],1534,1570)
    solid=np.maximum(solid,ramp01(z[roots],1627,1640))
    solid=np.maximum(solid,ramp01(y[roots],-7,18)*ramp01(z[roots],1490,1520))
    solid=np.maximum(solid,ramp01(abs(x[roots]),55,65)*ramp01(z[roots],1591,1616))
    alpha=np.maximum(alpha,solid*hair)
    alpha*=ramp01(z[roots],1469,1483)
    # Keep both boundaries of the low locks in the same colour field.
    alpha*=np.maximum(ramp01(y[roots],-44,-29),ramp01(z[roots],1523,1541))
    # Give projected loose hairs skin underneath, including on the temples.
    clean=complexion(skin)+(l-135).clip(-20,17)[:,None]*.37
    base=mix(a.rgb[roots].astype('f'),clean,np.where(hair,1.,ramp01(w,.08,.54)))
    strands=skin/(skin@LUMA)*(117+.49*(l-163)+a.high[roots]*.16).clip(56,182)[:,None]
    carrier=np.where(hair[:,None],a.rgb[roots],strands)
    a.rgb[roots]=scale(mix(base,carrier,ramp01(alpha,.44,.98)))
    a.mask[roots,1]=scale(255*alpha)
    a.mask[roots,2]=0
    # Return the fine variations in the original skin after socket and temple grading.
    k=a.select('Face')
    u=abs(x[k])
    zone=ramp01(z[k],1538,1552)*ramp01(z[k],1598,1592)
    detail=.08+.27*ramp01(u,42,49)+.27*band(z[k],1580,7)
    # A gentle unsharp pass on remaining corrected skin, before the single reduction.
    luma=a.rgb@LUMA.astype('f')
    sharpen=luma[k]-nd.gaussian_filter(luma,2.2)[k]
    a.rgb[k]=scale(a.rgb[k].astype('f')+(detail*zone*a.high[k]+.17*sharpen)[:,None])

if __name__=='__main__':
    a=Paint('head')
    head(a)
    a.finish()
