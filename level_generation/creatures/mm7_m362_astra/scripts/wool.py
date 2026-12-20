"""Remove stray transfers onto cloth and leather, preserve weave, stitch garment edges in mm."""
from grade import *

def seam(dist,along):
    thread=ramp01(np.cos(1.34*along),-.75,-.18)
    return (-28*band(dist,0,1.52)+8*band(dist,1.85,1.3)
            +band(dist,4.4,1.15)*(thread*27-12)-7*band(dist,5.55,.95))

def rolls(a,grain):
    # Arc length on the five cross sections of the roll. Use the same three
    # stations on its front and back, following the padded segments over the arm.
    sections=json.loads((work/'sections.json').read_text())
    rows=np.array(sections['sleeve'][:5])
    v=data['v']*1000
    coordinate=np.full(len(v),np.nan)
    for mirror in (0,(len(v)-sections['arms'])//2):
        for row in rows+mirror:
            for side in (-1,1):
                arc=row[side*np.arange(9)]
                d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v[arc],axis=0),axis=1))]
                coordinate[arc]=d/d[-1]
    k=a.select('Roll Stripe')
    corners=tri[a.face[k]]
    t=v[corners]
    ab=np.einsum('ijk,ik->ij',np.linalg.pinv((t[:,1:]-t[:,:1]).transpose(0,2,1)),a.xyz[k]-t[:,0])
    arc=(coordinate[corners]*np.c_[1-ab.sum(1),ab]).sum(1)
    assert np.isfinite(arc).all()
    dist=abs(arc[:,None]-[.215,.532,.849])
    alpha=ramp01(dist.min(1),.048,.029)
    assert all((dist<.028).sum(0)>1000)
    detail=a.high[k].clip(-7,7)
    white=np.array([234,228,218])+(detail*.57+grain[k]*3-24*(1-a.ao[k]))[:,None]
    dye=(130+detail*.77+grain[k]*9-16*(1-a.ao[k]))[:,None]*[1.024,1.002,.91]
    a.add(k,mix(white,dye,ramp01(alpha,0,.53)),215,.3)
    a.mask[k,0]=scale(255*alpha)

def wool(a):
    # Sample actual clean yarn to mend areas painted with hair, extra buttons or green cuff spill.
    cloth=ids[a.face]==1
    r,g,b=a.paint.transpose(2,0,1).astype('f')
    good=cloth&(b-r>31)&(b-g>56)&(r>30)&(b<170)&a.valid
    j,i=nd.maximum_position(nd.distance_transform_edt(good))
    patch=a.high[j-48:j+48,i-48:i+48]
    assert good[j-48:j+48,i-48:i+48].all()
    rng=np.random.default_rng(363)
    grain=rng.normal(size=(1024,1024)).astype('f')
    grain=np.array(Image.fromarray(grain).resize((4096,4096),Image.Resampling.BICUBIC))
    for label,other in [('Tunic','Facing'),('Skirt','Binding Facing'),('Binding',''),('Lining','')]:
        k=a.select(label)&cloth
        x,y,z=a.xyz[k].T
        row,col=np.where(k)
        repaired=patch[row%96,col%96]
        fine=np.where(good[k],a.high[k],repaired)
        form=np.where(good[k],a.y[k]-fine-30,0)
        light=130+1.86*form.clip(-7,7)-16*(1-a.ao[k])
        theta=np.arctan2(x,-y)
        if label=='Tunic':
            fold=9*theta+z*.035
            light+=ramp01(z,1290,1120)*(11*np.sin(fold)-8*band(np.sin(fold),-.94,.18))
            light+=seam(abs(y+2),z)*ramp01(z,1270,1210)
        if label=='Skirt':
            fold=7*theta+.0024*z+.31*np.cos(3*theta)
            light+=ramp01(z,864,960)*(9*np.sin(fold)-7*band(np.sin(fold),-.89,.2))
            light+=seam(abs(y+2),z)*ramp01(z,870,885)
        if label in ('Binding','Lining'):light-=9 if label=='Binding' else 17
        if other:
            dist=edge(label,other).query(a.xyz[k],distance_upper_bound=12)[0]
            light+=seam(dist,theta*np.hypot(x,y) if label=='Skirt' else .7*x+.85*z+.57*y)
        fibre,weave=(2.4,15.9) if studio else (2.1,13.8)
        light=light.clip(95,150)+fibre*fine.clip(-7,7)+weave*grain[k]
        a.add(k,light[:,None]*[1.024,1.002,.91],222,.57)
    a.mask[a.done,0]=255
    rolls(a,grain)
    assert np.array_equal(a.done,cloth|a.select('Roll'))

def cloth_and_leather(a):
    # Copy a clean weave sample for the back collar, false studs and missing roll panels.
    linen=a.select('Sleeve')&a.valid&(a.y>136)&(a.y<210)
    j,i=nd.maximum_position(nd.distance_transform_edt(linen))
    patch=a.high[j-32:j+32,i-32:i+32]
    assert linen[j-32:j+32,i-32:i+32].all()
    smooth=blur(a.y,6)
    for name in ['Hand','Nail','Trousers','Belt','Hanger','Leather','Lace','Boot','Shoe','Sole','Turn','Brass','Steel',
                 'Sleeve','Shirt','Binding','Collar','Cuff','Facing']:
        k=a.select(name)&~a.done
        x,y,z=a.xyz[k].T
        u=abs(x)
        p=a.paint[k].astype('f')
        l=a.y[k]
        ao=a.ao[k]
        high=a.high[k]
        if name in ('Hand','Nail'):
            tone=(p-[205,129,104]).clip(-25,20)
            rgb=(skin+tone*.89-.48*high.clip(-16,16)[:,None])*(.89+.11*ao)[:,None]
            if name=='Nail':rgb+=[11,6,9]
            a.add(k,complexion(rgb),201,.42)
        elif name=='Trousers':
            tone=.91*(smooth[k]-64).clip(-13,10)+.67*high.clip(-8,8)
            fold=band(z,639,94)*np.sin(.12*z-.035*x+.017*y)
            rgb=([80,72,65]+(tone+9*fold)[:,None])*(.80+.20*ao)[:,None]
            a.add(k,rgb,218,.36)
        elif name in ('Shoe','Boot','Turn','Sole','Belt','Leather','Lace','Hanger'):
            if name=='Lace':
                a.add(k,[103,59,32]+(.64*(l-67).clip(-23,27))[:,None],180,.28)
                continue
            gain=.97*(l-29).clip(-14,17)+.51*high.clip(-9,9)
            if name=='Belt':
                stud_zone=ramp01(z,1027,1037)*ramp01(z,1127,1118)
                grain_sample=np.where((l>15)&(l<44),.36*high.clip(-5,5),0.)
                gain=(1-stud_zone)*gain+stud_zone*grain_sample
                gain+=11*band(z,1127,2.4)+7*band(z,1054,1.5)
            if name in ('Hanger','Leather'):
                gain=.55*gain+4
            if name=='Shoe':
                flex=y+40+.29*(u-193)
                gain-=9*band(flex,1,3)+8*band(flex,17,3)
                gain+=8*band(flex,7,3)
            if name in ('Boot','Turn','Shoe'):
                gain+=24*band(u+.09*z,203,14)*ramp01(y,9,-38)
                gain+=25*band(z,474,4)+18*band(z,541,4)
            if name=='Leather':gain+=4*np.sin(.9*z)*ramp01(z,994,1024)
            tone=[42,39,39] if name in ('Belt','Hanger','Turn') else [35,34,35]
            if name=='Sole':tone=[25,23,24]
            a.add(k,(tone+gain[:,None])*(.76+.24*ao)[:,None],162,.30)
        elif name in ('Brass','Steel'):
            # Follow the modelled domes and the swept hilt with painted highlights.
            sel=np.flatnonzero(tags==name)
            centers=data['v'][tri[sel]]*1000
            normals=unit(np.cross(centers[:,1]-centers[:,0],centers[:,2]-centers[:,0]))
            n=normals[np.searchsorted(sel,a.face[k])]
            shine=n@unit(np.array([-.31,-.42,.84]))
            gleam=(.86+.25*shine+.21*band(shine,.66,.17)+.15*band(shine,-.74,.19))
            gleam+=.14*((l-175)/80).clip(-1,1)
            if name=='Brass':
                rgb=gleam[:,None]*[213,156,76]
            else:
                rgb=gleam[:,None]*np.where((z<710)[:,None],[168,176,183],[215,183,123])
            a.add(k,rgb,126,.19)
        else:
            boot=(z<600)
            clean=(l>129)&(l<211)&(p[:,0]-p[:,2]<38)
            row,col=np.where(k)
            grain=patch[row%64,col%64]
            form=(smooth[k]-174).clip(-23,20)
            yarn=np.where(clean,.61*high.clip(-19,19)+.80*form,grain*.7)
            white=name in ('Facing','Roll')
            if white:yarn=.46*grain+.36*(l-237).clip(-19,12)
            if name=='Sleeve':
                yarn+=6*np.sin(.11*y+.022*z)*band(z,1117,90)
            if name=='Facing':
                d=edge(name,'Tunic Skirt').query(a.xyz[k],distance_upper_bound=10)[0]
                yarn+=seam(d,.73*x+.71*z+y)
            rgb=([234,228,218] if white else [211,201,187])+yarn[:,None]
            if name=='Binding':
                rgb[boot]=[67,59,51]+high[boot,None].clip(-8,9)
            rgb*=(.73+.27*ao)[:,None]
            if name in ('Shirt','Collar','Binding'):
                # Carry the opening through the turned collar up to the neck border.
                radius=np.interp(z,[1300,1350,1390,1440],[0,8,15,19])
                gap=ramp01(radius-u,-1,1)*ramp01(z,1299,1310)*ramp01(-y,43,65)
                rgb=mix(rgb,complexion(skin)+(high.clip(-7,7)*.48)[:,None],gap)
            a.add(k,rgb,214,.37)

if __name__=='__main__':
    a=Paint('body')
    wool(a)
    cloth_and_leather(a)
    a.finish()
