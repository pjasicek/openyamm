"""Calibrate the frozen colours to the New Sorpigal morning capture."""
from paint3 import mask,save,smooth,work,out,srgb_to_linear,linear_to_srgb,LUMA
import numpy as np
from PIL import Image
import json

base=work/'pre4b/textures'
skin=np.array([1.093,.970,.842])
hair=np.array([1.119,.947,.663])
gold=np.array([1.045,.90,.145])
cuff=np.array([.973,.894,.155])
wood=np.array([1.048,.944,.566])

def adjust(tag,rgb):
    if tag in ('Face','Hair'):
        # Carry colour through fine beard wisps and brows without flattening the strand contrast.
        f=smooth((rgb[:,0]-78)/62)[:,None]
        return rgb*(hair+(skin-hair)*f)
    if tag=='Hand':return rgb*skin
    if tag=='Brocade':
        leaf=smooth((rgb[:,1]-41)/48)[:,None]
        return rgb*(1+leaf*(gold+[0,.015,.125]-1))
    if tag in ('Gold','Cuff','Buckle'):
        light=smooth((rgb[:,0]-180)/65)[:,None]
        return rgb*((cuff if tag=='Cuff' else gold)+(light-.34)*[.03,.065,.09])
    if tag in ('Belt','Shoe'):return rgb*[1.055,.99,.885]
    if tag=='Staff':return rgb*wood
    return rgb

def necklace_specular(orm,points):
    # The engraved strip catches the white sky head-on during the turn.
    spec=orm[:,0].copy()
    strip=(np.abs(points[:,0])<65)&(points[:,2]>1330)
    spec[strip]=np.rint(spec[strip]*.40)
    return spec

def pole(p):
    # A broad reflection on the convex face and a fine rolled edge on each prong.
    x,y,z=p.T
    a=np.arctan2(y,x)%(np.pi/2)-np.pi/4
    width=np.interp(z,[539,586,626,635,651,667,681],[10,15,16,15,13,10,7])
    lane=np.sin(a)*np.hypot(x,y)/width
    def glow(t,w):return np.exp(-(t/w)**2)
    rim=glow(abs(lane)-.73,.14)
    v=1+.13*glow(lane+.26,.33)+.22*rim-.45*smooth((abs(lane)-.8)/.23)
    v+=.09*glow(z-611,22)+.15*glow(z-677,3)-.19*glow(z-665,8)
    v-=.35*glow(z-580,2.4)-.2*glow(z-585,2.5)
    v-=.25*glow(z-519,2)+.18*glow(z-540,2)
    v+=.12*glow(z-524,3)
    return v[:,None]*[211,141,10]+np.maximum(v-1.11,0)[:,None]*[45,63,85]

def paint(part,n):
    p,inside,tag,dyed=mask(part,n)
    rgb=np.array(Image.open(base/f'sor1_{part}_basecolor.png'),dtype='f')
    def apply(name,m):
        m=m&~dyed&inside
        rgb[m]=adjust(name,rgb[m])
    if part=='body':
        for name in ('Cuff','Gold','Belt','Shoe','Brocade'):apply(name,tag(name))
        apply('Hand',tag('Wrist','Hand','Nail','Robe'))
        trim=tag('Gold')&inside&~dyed&(p[:,:,2]>1200)
        rgb[trim,1]*=1.023
        q,hit,kind,wool=mask(part,1024)
        hardware=kind('Gold')&hit&~wool
        orm=np.array(Image.open(base/'sor1_body_orm.png'))
        orm[hardware,0]=necklace_specular(orm[hardware],q[hardware])
        save('body','orm',orm,hit)
    if part=='head':
        apply('Face',tag('Face','Brow','Neck','Hair','Beard','Ear'))
        brow=tag('Brow')&(rgb[:,:,0]<104)
        rgb[brow]*=.82
    if part=='staff':
        apply('Staff',tag('Staff'))
        apply('Gold',tag('Gold'))
        metal=tag('Claw','Gold')&(p[:,:,2]>500)
        rgb[metal]=pole(p[metal])
        normals=np.array(Image.open(base/'sor1_staff_normal.png'),dtype='f')
        normals[metal]=[128,128,255]
        save('staff','normal',normals,inside)
    save(part,'basecolor',rgb,inside)

def ramps():
    doc=json.loads((base/'sor1_ramps.json').read_text())
    for part in doc['materials'][:2]:
        ramp=part['ramps']['sor1_c'][0]
        linear=np.array(ramp['colors'])
        rgb=linear_to_srgb(linear)
        rgb[:,0]+=(rgb[:,2]-rgb[:,1])*4.3/60
        revised=srgb_to_linear(rgb)
        revised*=((linear@LUMA)/(revised@LUMA))[:,None]
        ramp['colors']=revised.round(7).tolist()
    (out/'sor1_ramps.json').write_text(json.dumps(doc,indent=2))
if __name__=='__main__':
    for name,n in [('staff',512),('head',1024),('body',2048)]:paint(name,n)
    ramps()
