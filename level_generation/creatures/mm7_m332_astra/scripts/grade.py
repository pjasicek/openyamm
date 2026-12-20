"""Local corrections on the original 4K paint in bind coordinates, mm."""
from ramps import *
from scipy.ndimage import distance_transform_edt
from texels import sample
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import ImageFilter
skin=np.array([199,147,122],dtype='f')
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
        Image.fromarray(self.rgb).save(work/(self.part+'_graded4k.png'),compress_level=1)
        rgb=reduce(self.rgb[iy,ix],n)
        mask=np.stack([np.asarray(Image.fromarray(c[iy,ix]).resize((n,n),Image.Resampling.BOX))
                       for c in self.mask.transpose(2,0,1)],-1)
        normal=raw(self.part,'normal').astype('f')-127.5
        normal[:,:,:2]*=self.relief[...,None]*np.array([1,-1],'f')
        if self.part=='body':
            # Add the stitched edge relief only on material interiors.
            dv,du=np.gradient(self.seams)
            normal[:,:,0]-=du*4
            normal[:,:,1]+=dv*4
        normal[:,:,2]=np.sqrt((127.5**2-(normal[:,:,:2]**2).sum(2)).clip(1))
        norm=reduce(scale(normal[iy,ix]+127.5))
        rough=raw(self.part,'roughness')[:,:,0].astype('f')
        rough=scale(reduce(self.rough[iy,ix])+(.45/255)*reduce(scale(255*self.relief))*(reduce(scale(rough)).astype('f')-reduce(scale(blur(rough,6)))))
        orm=np.stack((reduce(scale(255*self.ao[iy,ix])),rough,np.zeros((1024,1024),'u1')),-1)
        save(self.part,dict(basecolor=rgb,normal=norm,orm=orm,mask=mask))
        print('Graded',self.part,flush=True)

def throat(x,y,z):
    # Sampling the same small-scale texture in model space keeps grain continuous
    # across the two atlases, even when the neck bends.
    grain=nd.map_coordinates(np.random.default_rng(332).normal(0,4,(64,64,64)).astype('f'),
                             [x*1.35,y*1.35,z*1.35],order=1,mode='grid-wrap')
    return skin+(grain-6*band(z,1516,27)*ramp01(y,5,-55))[:,None]

def tail_strands(a,k,shade):
    # Reuse the outer chart's long locks where the inner chart picked up the vest.
    i,j=np.where(k)
    back=(i>1100)&a.valid[k]
    front=(i<1100)&a.valid[k]
    def width(t,s):
        u,inv=np.unique(t,return_inverse=True)
        low,high=np.full(u.size,4096),np.zeros(u.size)
        np.minimum.at(low,inv,s)
        np.maximum.at(high,inv,s)
        return u,low,high
    u,low,high=width(j[front],i[front])
    v,lo,hi=width(i[back],j[back])
    q=j[front]
    across=(i[front]-np.interp(q,u,low))/np.maximum(np.interp(q,u,high-low),1)
    row=np.interp(q,u[[0,-1]],v[[0,-1]])
    col=np.interp(row,v,hi)-across*np.interp(row,v,hi-lo)
    src=nd.map_coordinates(a.y,[row,col],order=1)
    highpass=nd.map_coordinates(a.high,[row,col],order=1)
    shade[front]=130+.52*(src-162)+.66*highpass
    return (i>1100)*.68

def head(a):
    for name in ['Face Brow','Neck','Ear','Hair','Tie','Tail End','Lip','Eye Lash Limbus Pupil Iris']:
        k=a.select(name)
        x,y,z=a.xyz[k].T
        u=abs(x)
        p=a.paint[k].astype('f')
        l=a.y[k]
        ao=a.ao[k]
        micro=a.high[k]
        r,g,b=p.T
        # The blond hairs are much yellower than the surrounding skin. The threshold
        # also catches the individual wisps crossing the geometric hairline.
        blond=ramp01(g-b-(r-g)*.66,-3,26)
        if name=='Tie':
            value=33+np.clip(l-32,-12,14)*.76
            a.add(k,value[:,None]*[1,.76,.61],190,.25)
            continue
        if name=='Neck':
            # Fade out the projected collar at the common throat loop.
            fade=ramp01(z,1480,1524)*ramp01(z,1560,1543)*ramp01(l,91,117)
            value=.26*np.clip(l-127,-13,15)+micro.clip(-7,7)*.48
            a.add(k,throat(x,y,z)+(value*fade)[:,None],196,.15*fade)
            continue
        if name=='Ear':
            shade=(l-127).clip(-45,29)*.94+micro*.26-13*(1-ao)
            base=skin+[4,3,3]+shade[:,None]
            base=mix(base,skin+micro.clip(-6,6)[:,None],ramp01(z,1586,1568)*ramp01(u,78,61))
            root=edge('Ear','Face Hair').query(a.xyz[k],distance_upper_bound=12)[0]
            base=mix(base,throat(x,y,z),ramp01(root,6,0))
            a.add(k,base,194,.39)
            continue
        if name=='Lip':
            base=skin+[0,-13,-10]+((p-[170,99,89])*.71).clip(-76,24)+micro[:,None]*.32
            a.add(k,base,167,.26)
            continue
        if name=='Eye Lash Limbus Pupil Iris':
            # Preserve the small catchlights and grey-green irises.
            base=p*1.08+[16,14,10]
            iris=a.select('Iris Pupil Limbus')[k]
            base[iris]=p[iris]*1.07+[4,6,6]
            lash=a.select('Lash')[k]
            base[lash]=mix(base[lash],skin,.27*np.ones(lash.sum()))
            a.add(k,base,145,.08)
            continue
        if name=='Face Brow':
            forehead=ramp01(z,1644,1654)*ramp01(-y,75,93)*ramp01(u,55,42)
            centre=ramp01(u,14,6)*ramp01(z,1631,1638)*ramp01(-y,88,102)
            relax=np.maximum(centre,forehead)
            # Retain the source complexion and pores. Soften the shadow under the eyes.
            mid=p+[21,22,17]
            cheek=band(u,34,32)*band(z,1596,29)*ramp01(-y,49,82)
            mid-=cheek[:,None]*[13,6,6]
            shadow=band(z,1616,12)*band(u,30,18)*ramp01(-y,70,94)
            mid+=np.clip(161-l,0,85)[:,None]*shadow[:,None]*.62
            lid=ramp01(z,1629,1635)*ramp01(z,1649,1643)*ramp01(u,54,41)*ramp01(-y,75,92)
            mid+=np.clip(161-l,0,85)[:,None]*lid[:,None]*.54
            restore=band(z,1620,8)*ramp01(u,10,16)*ramp01(u,50,43)
            mid+=micro[:,None]*(.23+.44*restore[:,None])
            glabella=skin+micro.clip(-7,7)[:,None]+3
            base=mix(mid,glabella,relax*.85)
            lock=np.maximum(ramp01(z,1647,1667),ramp01(u,47,58)*ramp01(z,1583,1597))
            hair=blond*lock
            # Reproject the painted brow in the front plane. Keep its fine hairs
            # and taper, level the inner end and clear the old dark slant.
            brow=(u>7)&(u<56)&(z>1632.6)&(z<1655)&(y<-71)
            bu,bz=u[brow],z[brow]
            plane=np.column_stack([x[brow],bz])
            shift=np.interp(bu,[9,15,25,34,41,52],[6.3,6.1,3.8,1.8,-.4,-2.8])
            target=np.column_stack([x[brow],bz-shift])
            dist,hit=cKDTree(plane).query(target)
            ink=ramp01((r-g)[brow][hit],49,28)*ramp01(l[brow][hit],165,117)
            arch=1643+.92*band(bu,36,9)-2.4*ramp01(bu,40,52)
            ink*=ramp01(abs(bz-arch),4.3,2.4)*ramp01(dist,.65,.15)*ramp01(bu,8,14)*ramp01(bu,53,47)
            ink*=.89*ramp01(bu,10,18)*ramp01(bu,52,41)*ramp01(abs(bz-arch),3.7,1.9)
            intensity=np.clip(76+.39*(l[brow][hit]-110),60,89)
            clean=ramp01(bz,1632.7,1636)*ramp01(bz,1653,1648)*ramp01(bu,55,50)*ramp01(bu,7,13)
            pore=np.roll(micro[brow],57).clip(-6,6)
            corrected=skin+(pore-4*band(bz,1636,3))[:,None]
            clean*=.64+.36*ramp01((r-g)[brow],48,32)
            base[brow]=mix(base[brow],corrected,clean)
            hair[brow]=np.maximum(hair[brow],ink)
            shade=130+.46*(l-163)+.53*micro
            shade[brow]=intensity
            relief=.41*(1-relax)*(~brow)
        else:
            hair=np.ones_like(l)
            if name=='Hair':
                temple=ramp01(u,45,51)*ramp01(z,1665,1684)
                hair=np.maximum(blond,np.maximum(ramp01(z,1690,1702),temple))
                hair=np.maximum(hair,ramp01(y,12,24)*ramp01(z,1558,1582))
            base=skin+micro.clip(-5,5)[:,None]
            shade=131+.50*(l-(166 if name=='Hair' else 159))+.55*micro
            relief=.78
            if name=='Tail End':
                relief=tail_strands(a,k,shade)
                shade-=15*ramp01(z,1345,1286)
        # Linear-light tint lookup uses carrier luminance. Bias the partial texels
        # toward skin chroma so the unmasked portion never exposes pale blond paint.
        shade-=15*(1-ao)
        carrier=skin/(skin@LUMA)
        if name=='Face Brow':
            base=mix(base,glabella,ramp01(hair,.03,.44)*~brow)
        nape=ramp01(z,1586,1568)*ramp01(u,49,60)*ramp01(y,-42,-23)
        base=mix(base,skin+micro.clip(-6,6)[:,None],nape)
        if name in ('Face Brow','Hair'):
            near=((z<1580)&(y>-92))|((u>56)&(z<1623)&(y>-53))
            d=edge('Neck Ear','Hair Face').query(a.xyz[k][near],distance_upper_bound=21)[0]
            blend=ramp01(d,17,0)
            base[near]=mix(base[near],throat(x[near],y[near],z[near]),blend)
            hair[near]*=ramp01(d,.25,3)
        base=mix(base,carrier*shade.clip(53,187)[:,None],ramp01(hair,.10,.91))
        a.mask[k,1]=scale(255*hair)
        a.add(k,base,scale(195-30*hair),relief)

if __name__=='__main__':
    a=Paint('head')
    head(a)
    a.finish()
