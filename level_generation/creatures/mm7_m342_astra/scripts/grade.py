"""Local corrections on the original 4K paint in bind coordinates, mm."""
from swatches import *
from ramps import LUMA,save
from texels import sample
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import ImageFilter
skin=np.array([201,141,106],dtype='f')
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
        rgb=reduce(self.rgb[iy,ix],n)
        mask=np.stack([np.asarray(Image.fromarray(c[iy,ix]).resize((n,n),Image.Resampling.BOX))
                       for c in self.mask.transpose(2,0,1)],-1)
        normal=raw(self.part,'normal').astype('f')-127.5
        normal[:,:,:2]*=self.relief[...,None]*np.array([1,-1],'f')
        normal[:,:,2]=np.sqrt((127.5**2-(normal[:,:,:2]**2).sum(2)).clip(1))
        norm=reduce(scale(normal[iy,ix]+127.5))
        rough=raw(self.part,'roughness')[:,:,0].astype('f')
        rough=scale(reduce(self.rough[iy,ix])+.25*(reduce(scale(rough)).astype('f')-reduce(scale(blur(rough,6)))))
        orm=np.stack((reduce(scale(255*self.ao[iy,ix])),rough,np.zeros((1024,1024),'u1')),-1)
        save(self.part,dict(basecolor=rgb,normal=norm,orm=orm,mask=mask))
        print('Graded',self.part,flush=True)

def head(a):
    for name in ['Hair','Brow','Face','Neck','Ear','Pupil Eye Iris Lash','Lip','Hoop']:
        k=a.select(name)
        x,y,z=a.xyz[k].T
        u=abs(x)
        l=a.y[k]
        ao=a.ao[k]
        rgb=a.paint[k].astype('f')
        if name=='Hair':
            # Compress the bright skin projection behind the hoops, retaining the actual fibres.
            diffuse=blur(a.y,12)[k]
            val=130+(diffuse-74).clip(-42,29)*1.13+(l-diffuse).clip(-59,61)*1.08
            val*=.72+.28*ao
            rgb=val[:,None]*[1.055,.987,.87]
            a.mask[k,1]=255
        elif name=='Brow':
            rgb=(128+(l-48).clip(-26,22)*.6)[:,None]*[1.05,.99,.9]
            feather=blur(k.astype('u1')*255,3.8)[k]
            a.mask[k,2]=scale(feather)
            rgb=mix(skin,rgb,feather/255)
        elif name=='Hoop':
            rgb=(.78+.22*ao)[:,None]*[246,183,68]+(l-225)[:,None]
        elif name=='Pupil Eye Iris Lash':
            # The iris pigment is cool grey in the job. Keep its pupil, reflections and limbal ring.
            iris=a.select('Iris')[k]|((abs(z-1573)<5)&(abs(u-31)<7)&(rgb[:,1]>rgb[:,0]))
            rgb=mix(rgb,(l[:,None]*[1.36,.88,.53]),iris*ramp01(l,6,36)*ramp01(l,172,118))
        elif name=='Lip':
            rgb=mix(rgb+[8,13,-1],skin,np.full(len(x),.11))
        else:
            rgb+=[10,11,-4]
            if name=='Face':
                # Clear the old edge of the painted brow outside the sculpted arc.
                brow=(z>1581)&(z<1603)&(u<58)&(u>7)&(y<-52)
                rgb=mix(rgb,skin+np.clip(a.high[k],-5,5)[:,None],brow*ramp01(l,146,101))
                temple=(z>1598)|((u>56)&(z>1555))|((y>-30)&(z<1540))
                rgb=mix(rgb,skin+np.clip(a.high[k],-6,6)[:,None],temple*ramp01(l,141,85))
                malar=band(z,1528,38)*band(u,35,23)*ramp01(-y,35,65)
                rgb-=(malar*(10+9*ramp01(l,120,165)))[:,None]
                mid=band(z,1519,28)*band(x,0,20)*ramp01(-y,55,78)
                rgb+=mid[:,None]*[12,15,7]
            if name=='Ear':
                rgb=skin+(rgb-skin).clip(-48,13)*.75
            if name=='Neck':
                rgb=skin+(rgb-skin).clip(-16,11)*ramp01(z,1430,1468)[:,None]
            rgb*=1-(.10*(1-ao)*ramp01(z,1430,1468))[:,None]
        a.add(k,rgb,178 if name=='Hoop' else 204,.48 if name=='Hair' else .14)

def body(a):
    r,g,b=a.paint.transpose(2,0,1).astype('f')
    x,y,z=a.xyz.transpose(2,0,1)
    clean=(r>156)&(r-g>32)&(g-b>8)
    arm=np.median(a.paint[clean&a.select('Arm')&a.valid],axis=0)
    cap=np.median(a.paint[clean&a.select('Skin')&(abs(x)>136)&a.valid],axis=0)
    print('Skin samples',arm,cap,flush=True)
    source=(arm+cap)*.5
    assert np.isfinite(source).all()
    smooth=blur(a.y,14)
    for name in ['Skin','Arm Hand Nail']:
        k=a.select(name)
        rgb=a.paint[k].astype('f')
        value=skin+(rgb-source).clip(-16,17)*.72
        shade=(smooth[k]-106).clip(-25,25)*.21
        if name=='Skin':
            shade-=8*band(z[k],1358,21)*band(x[k],0,18)
        repair=source+[15,10,0]+shade[:,None]+a.high[k].clip(-5,5)[:,None]*.32
        blend=blur(clean.astype('u1')*255,15)[k]/255
        rgb=mix(repair,value,blend*(.35 if name=='Skin' else .94))
        if name=='Skin':rgb=mix(rgb,skin,ramp01(z[k],1382,1410))
        rgb*=1-(.14*(1-a.ao[k])*ramp01(z[k],1410,1375))[:,None]
        a.add(k,rgb,207,.08 if name=='Skin' else .25)
    # The white insert has one straight edge at each side behind the back cords.
    backing=a.select('Inset Bodice')
    panel=backing&np.where(y>0,(abs(x)<21.5)&(z>1085)&(z<1286),a.select('Inset'))
    linen=panel|a.select('Frill Sleeve Cuff Petticoat Ruffle')
    ll=a.y[linen]
    tone=np.where(ll>168,(ll-222).clip(-34,24),a.high[linen].clip(-9,9))
    light=(218+tone)*(.78+.22*a.ao[linen])
    a.add(linen,light[:,None]*[1.01,1.,1.02],213,.61)
    dress=a.select('Band Skirt Return Lining')|(backing&~panel)
    good=(g-r>23)&(g-b>20)&(g<122)
    rng=np.random.default_rng(342)
    grain=rng.normal(size=(1024,1024)).astype('f')
    grain=np.asarray(Image.fromarray(grain).resize((4096,4096),Image.Resampling.BICUBIC))
    # Keep clean dyed wool and sample its fine weave where gold or white bled over the edge.
    yarn=a.high[dress&good&a.valid]
    for name in ['Band','Skirt','Bodice Inset','Return Lining']:
        k=dress&a.select(name)
        fine=np.where(good[k],a.high[k],rng.choice(yarn,k.sum()))
        form=np.where(good[k],a.y[k]-fine-62,0).clip(-13,10)
        value=130+form*1.6+fine.clip(-12,12)*1.48+grain[k]*14
        if name=='Return Lining':value-=11
        value*=.77+.23*a.ao[k]
        a.add(k,value[:,None]*[.962,1.02,.939],221,.53)
    a.mask[dress,0]=255
    for name in ['Brass Grommet','Cord Bore','Belt Grip Sheath Shoe Sole Stocking']:
        k=a.select(name)
        light=a.y[k]
        if name=='Brass Grommet':
            rgb=np.array([240,185,83])+(light-211).clip(-28,15)[:,None]*.67
        elif name=='Cord Bore':
            rgb=np.array([39,51,30])+(light-50).clip(-27,16)[:,None]*.63
        else:
            rgb=a.paint[k].astype('f')
            rgb=np.where((light>84)[:,None],np.array([21,17,14])+a.high[k].clip(-6,6)[:,None],rgb)
            rgb+=7
        rgb*=.64+.36*a.ao[k,None]
        a.add(k,rgb,158 if name=='Brass Grommet' else 188,.55)
if __name__=='__main__':
    for part in sys.argv[1:] or ['head','body']:
        a=Paint(part)
        (head if part=='head' else body)(a)
        a.finish()
        del a
