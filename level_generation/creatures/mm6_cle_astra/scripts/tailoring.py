"""Spatial grain, raised seams and wear, sampled in the construction frame."""
import numpy as np
from numpy import exp,sin,cos
from scipy.spatial import cKDTree
from texels import boundary,cloth,P
from portrait import skin,grit,sat

def stitch_lines(a):
    lines={tag:boundary(a,tag,other) for tag,other in [('Skirt','Binding'),('Cloak','Piping'),
        ('Cuff','Sleeve Arm'),('Sleeve','Tunic'),('Shoe','Sole')]}
    joints=np.load(P/'work/motion.npz')
    lines['Hand']=cKDTree(1000*joints['h'][[k[-1] in '123' and
        any(i in k for i in ('Thumb','Index','Middle','Ring','Pinky')) for k in joints['names']]])
    return lines

def gold(x,y,z,recess,rim):
    patina=grit(x,y,z,.095)
    grain=grit(x,y,z,.78)
    scratch=exp(-((sin(.84*z+.31*x+.25*y+.05*grain))/.16)**2)*sat(.6+patina)
    tone=.93+.067*patina+.052*grain+.047*sin(.20*z+.17*y)+.115*rim-.31*recess+.077*scratch
    return tone[:,None]*[224,171,83]+(rim*18-recess*12)[:,None]*[0,.4,1],.17*tone

def surface(tag,x,y,z,lum,detail,lines):
    xyz=np.stack([x,y,z],1)
    def dist(name,width=14):
        return np.minimum(width,lines[name].query(xyz,distance_upper_bound=width)[0])
    x,y,z=xyz.T*(1750/1578)
    a=abs(x)
    def seam(d,p,offset=5):
        cut=exp(-(d/1.26)**2)
        ridge=exp(-((d-2.3)/1.44)**2)
        dash=sat(.48+1.4*cos(.97*p+.09*sin(p*.17)))
        thread=exp(-((d-offset)/.85)**2)*dash
        return -.11*cut+.08*ridge+.33*thread-.05*exp(-((d-offset-1)/.92)**2)
    f=detail.clip(-21,21)
    grain=grit(x,y,z,1.1)
    worn=grit(x,y,z,.185)
    s=np.arctan2(x,-y+9)
    if tag in cloth:
        heavy=tag in ('Cloak','Inner','Collar')
        u=.89*x+.61*y-.19*z
        v=z+.16*x-.13*y
        freq=1.96 if heavy else 2.45
        weave=sin(u*freq)*cos(v*(freq+.23))
        tone=1+.031*grain+.0195*weave+.013*worn
        # The return can project an extra shoulder seam on the cloak. Use its fibre detail only.
        if heavy:
            tone+=.00086*f
            if tag=='Inner':tone*=.69
        elif tag in ('Binding','Ankh','Piping'):
            tone=1.04+.018*worn+.018*grain
            if tag=='Piping':tone+=.071*exp(-((dist('Cloak')-3.5)/1.6)**2)
        else:
            # The multiview draw repeats the bib and ankh on cloth beneath the cloak.
            source=sat((1210-z)/82) if tag in ('Tunic','Sleeve') else 1
            tone+=source*(.0013*(lum-102).clip(-22,26)+.0022*f)
            if tag in ('Skirt','Lining'):
                d=dist('Skirt',22)
                tone+=seam(abs(d-6),np.where(z>420,z,x+.39*y))
                if tag=='Lining':tone*=.89
            if tag=='Tunic':
                phase=.083*x+.038*z+.84*sin(.047*z+.021*y)
                tone+=exp(-((z-1130)/67)**2)*(.073*cos(phase)+.048*sin(phase*1.72-.11*z))
            if tag=='Sleeve':
                around=61*np.arctan2(y+10,a-300)
                d=dist('Cuff',65)
                tone+=.093*sin(.23*around+.06*z+.32*worn)*exp(-((d-22)/31)**2)
                tone+=seam(d,around)+seam(dist('Sleeve'),z+.43*y)
        return tone[:,None]*[154,154,154],.45*(tone-1)
    if tag in ('Trousers','Shoe','Sole'):
        tone=1+.001*(lum-110).clip(-32,32)+.002*f+.035*grain
        if tag=='Trousers':
            tone+=.024*sin(2.26*x+.79*y)*cos(2.38*z+.38*y)
            tone-=.08*exp(-((z-493)/80)**2)*(.5-.5*cos(.097*z+.05*x))**2
        if tag=='Shoe':
            tone+=seam(dist('Shoe'),x+.6*y)+.046*worn+.046*sin(.18*z+.06*y)*exp(-((z-113)/46)**2)
            tone*=.865
        return tone[:,None]*([41,30,24] if tag=='Sole' else [161]*3),.4*(tone-1)
    if tag in ('Belt','Tongue'):
        if tag=='Belt':
            d=28.5-abs(z-1039.5)
            p=143*s
            r=np.hypot((a-61)%24-12,z-1039.5)
            holes=(a>62)&(y<-58)&(x<0)
        else:
            d=19-abs(x-32-.052*(1007-z))
            p=z
            r=np.hypot(x-32-.052*(1007-z),(z-880)%24-12)
            holes=(z<990)
        wear=exp(-(d/3.2)**2)
        tone=.96+.003*f+.071*grain+.067*worn+.17*wear+seam(d,p)
        tone+=holes*(.22*exp(-((r-3.7)/1.13)**2)-.69*sat(3.2-r))
        return tone[:,None]*[133,83,50]+wear[:,None]*[12,17,14],.37*(tone-1)
    if tag=='Cuff':
        d=dist('Cuff',32)
        return gold(x,y,z,exp(-((d-9)/1.7)**2),exp(-((d-5)/3.3)**2))
    if tag=='Brass':
        d=np.minimum(32-abs(x+26),30-abs(z-1040))
        return gold(x,y,z,exp(-((d-6)/1.3)**2),exp(-((d-2)/2.4)**2))
    if tag=='Nail':
        return [209,159,137]+(grain*5+worn*3)[:,None],grain*.012
    assert tag in ('Hand','Arm','Neck')
    joint=exp(-(dist('Hand',22)/12)**2)
    tone=.15*(lum-140).clip(-35,35)+f*.34+grain*5+worn*3
    return skin+tone[:,None]+joint[:,None]*[8,-4,-4],grain*.012
