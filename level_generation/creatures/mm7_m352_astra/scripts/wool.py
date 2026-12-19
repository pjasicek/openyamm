"""Remove stray transfers onto cloth and leather, preserve weave, stitch garment edges in mm."""
from grade import *

def seam(dist,along):
    thread=ramp01(np.cos(1.34*along),-.75,-.18)
    return (-28*band(dist,0,1.52)+8*band(dist,1.85,1.3)
            +band(dist,4.4,1.15)*(thread*27-12)-7*band(dist,5.55,.95))

def wool(a):
    # Sample actual clean yarn to mend areas painted with hair, extra buttons or green cuff spill.
    cloth=ids[a.face]==1
    r,g,b=a.paint.transpose(2,0,1).astype('f')
    good=cloth&(g-r>16)&(g-b>15)&(g<132)&a.valid
    centre=nd.maximum_position(nd.distance_transform_edt(good))
    j,i=centre
    patch=a.high[j-64:j+64,i-64:i+64]
    assert good[j-64:j+64,i-64:i+64].all()
    # Coarser yarn mixed with the original detail to survive the first mip.
    rng=np.random.default_rng(353)
    grain=rng.normal(size=(1024,1024)).astype('f')
    grain=np.array(Image.fromarray(grain).resize((4096,4096),Image.Resampling.BICUBIC))
    for label,other in [('Tunic','Collar Sleeve'),('Sleeve','Tunic Binding'),('Collar','Tunic Binding'),
                        ('Cuff','Binding'),('Skirt','Binding'),('Binding',''),('Lining','')]:
        k=a.select(label)&cloth
        x,y,z=a.xyz[k].T
        u=abs(x)
        row,col=np.where(k)
        repaired=patch[row%128,col%128]
        fine=np.where(good[k],a.high[k],repaired)
        form=np.where(good[k],a.y[k]-fine-71,0)
        # Keep the seam and the rim, but reject colour drift on unobserved sleeve interiors.
        light=130+.46*form.clip(-12,10)-14*(1-a.ao[k])
        theta=np.arctan2(x,-y)
        if label=='Tunic':
            fold=9*theta+z*.035
            light+=ramp01(z,1200,1036)*1.24*(11*np.sin(fold)-8*band(np.sin(fold),-.94,.18))
            light+=seam(abs(y+2),z)*ramp01(z,1210,1140)
        if label=='Skirt':
            fold=7*theta+.0024*z+.31*np.cos(3*theta)
            light+=ramp01(z,747,952)*1.24*(9*np.sin(fold)-6*band(np.sin(fold),-.89,.2))
            light+=seam(abs(y+2),z)*ramp01(z,748,770)
        if label=='Sleeve':
            light+=seam(abs(y-21),z)*ramp01(u,245,189)*ramp01(z,1300,1230)
        if label in ('Binding','Lining'):light-=9 if label=='Binding' else 17
        if label=='Collar':light-=8
        if other:
            dist=edge(label,other).query(a.xyz[k],distance_upper_bound=12)[0]
            along=theta*np.hypot(x,y) if label in ('Collar','Skirt') else .7*x+.85*z+.57*y
            light+=seam(dist,along)
        # The value limits apply to the folds. Grain sits over the wool.
        light=light.clip(92,152)+.89*fine.clip(-23,23)+12*grain[k]
        a.add(k,light[:,None]*[1.024,1.002,.91],222,.72)
    a.mask[cloth,0]=255
    assert np.array_equal(a.done,cloth)

def skin_leather(a):
    a.leather=np.zeros_like(a.y)
    rng=np.random.default_rng(352)
    irregular=nd.gaussian_filter(rng.normal(size=a.y.shape).astype('f'),.78)
    smooth=blur(a.y,6)
    for name in ['Arm','Hand','Nail','Trousers','Belt','Strap','Hole','Shoe','Sole','Turn','Lining','Brass','Steel']:
        k=a.select(name)&~a.done
        x,y,z=a.xyz[k].T
        u=abs(x)
        rgb=a.paint[k].astype('f')
        l=a.y[k]
        ao=a.ao[k]
        high=a.high[k]
        if name in ('Arm','Hand','Nail'):
            clean=(rgb[:,0]-rgb[:,1]>41)&(rgb[:,0]>158)
            tint=(rgb-[223,146,109]).clip(-24,21)*.68
            value=skin+np.where(clean[:,None],tint,0)
            value*= (.81+.19*ao)[:,None]
            if name=='Nail':value+=[10,4,8]
            if name=='Hand':
                knuckle=band(z+.3*(u-365),822,9)*np.cos(.2*y+.14*x)
                value+=9*knuckle[:,None]
            a.add(k,value,203,.58)
        elif name=='Trousers':
            # Suppress the repeating diagonal in the original yarn.
            tone=.46*(smooth[k]-148).clip(-23,22)+.16*high.clip(-20,20)+9*irregular[k]
            fold=band(z,462,94)*np.sin(.12*z-.035*x+.017*y)
            ankle=band(z,198,45)*np.sin(.148*z+.021*x)
            value=([151,140,121]+(tone+13*fold+9*ankle)[:,None])*(.84+.16*ao)[:,None]
            a.add(k,value,217,.21)
        elif name in ('Shoe','Turn','Sole','Lining'):
            # Follow the angled foot across the instep. Draw the welt below the turned top.
            dx=u-143+.19*(y-52)
            phase=np.arctan2(dx,52-y)
            cuff=z+8*np.cos(phase)
            stitch=band(cuff,125,1.05)*ramp01(np.cos(41*phase),-.65,-.08)
            instep=(y+52)+.26*dx+.004*dx*dx
            flex=np.zeros_like(z)
            for offset in (-19.,1.,16.):
                dist=instep-offset+2*np.sin(dx*.091+offset)
                flex+=(-15*band(dist,0,2.4)+7*band(dist,4,3.8))*ramp01(z,29,55)
            relief=flex+24*stitch-8*band(cuff,125,2.8)
            a.leather[k]=relief
            tint={'Shoe':[103,66,42],'Turn':[126,82,49],'Sole':[57,39,30],'Lining':[55,36,26]}[name]
            gain=.45*(smooth[k]-61).clip(-22,22)+relief+3*irregular[k]
            value=(tint+gain[:,None])*(.78+.22*ao)[:,None]
            a.add(k,value,171,.025)
        elif name=='Brass':
            # A painted bright cap and a bronze foot on each of the 44 connected studs.
            groups=tri[tags=='Brass'].reshape(-1,36)
            v=data['v']*1000
            centre=np.array([v[np.unique(g)].mean(0) for g in groups])
            delta=a.xyz[k]-centre[cKDTree(centre).query(a.xyz[k])[1]]
            dist=np.linalg.norm(delta,axis=1)
            light=1-.28*ramp01(dist,4.2,8.2)+.18*band(dist,3,1.8)+.22*band(delta[:,2],1.7,1.9)
            light+=.09*np.clip(high/25,-1,1)
            a.add(k,light[:,None]*[195,131,41],153,.12)
        elif name=='Steel':
            shine=.8+.30*band(z,1022,3)+.26*band(u,22,1.35)+.12*band(z,997,2)
            a.add(k,shine[:,None]*[193,193,188]+high.clip(-9,9)[:,None],109,.17)
        else:
            tint={'Hole':[35,20,14],'Belt':[126,74,40],'Strap':[130,77,43]}[name]
            gain=(l-(71 if name in ('Belt','Strap') else 61)).clip(-24,23)*.45+.53*high.clip(-20,20)
            if name=='Belt':
                gain=np.where((l>110)|(abs(high)>19),3*np.sin(1.7*z+.5*x),gain)
                gain+=10*band(abs(z-1008.5),17,1.8)-14*band(abs(z-1008.5),14,1.3)
                for pos in (-74,-47,43,65,87):
                    gain-=61*ramp01(np.hypot(x-pos,z-1008.5),4.4,2.1)*sat(-y/60)
            if name=='Strap':
                dx=abs(.77*(x-101-.215*(1009-z))+.64*(y+100+.051*(1009-z)))
                gain+=12*band(dx,12.4,1.28)-11*band(dx,10,1)
                for pos in [939.5,918.5,897.5,876.5]:
                    gain-=39*band(np.hypot(dx,z-pos),3.3,1.45)
            value=(tint+gain[:,None])*(.79+.21*ao)[:,None]
            a.add(k,value,185,.59)
if __name__=='__main__':
    a=Paint('body')
    wool(a)
    skin_leather(a)
    a.finish()
