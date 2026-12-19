"""Lay seams on the actual garment edges, with continuous weave and skin in bind millimetres."""
import numpy as np
from numpy import exp,sin,cos
from scipy.spatial import cKDTree
from texels import boundary,cloth,P
from portrait import skin,grit,sat

def stitch_lines(a):
    lines={tag:boundary(a,tag,other) for tag,other in [('Skirt','Binding'),('Collar','Tunic Seam'),
        ('Return','Sleeve Collar'),('Cuff','Return Arm'),('Sleeve','Tunic'),('Shoe','Sole')]}
    joints=np.load(P/'work/motion.npz')
    lines['Hand']=cKDTree(1000*joints['h'][[k.startswith('B_L_') and k[-1] in '123' and
        any(i in k for i in ('Thumb','Index','Middle','Ring','Pinky')) for k in joints['names']]])
    return lines

def surface(tag,x,y,z,lum,detail,lines):
    a=abs(x)
    xyz=np.stack([x,y,z],1)
    def dist(name,width=14):
        return np.minimum(width,lines[name].query(xyz,distance_upper_bound=width)[0])
    def seam(d,p,offset=5):
        cut=exp(-(d/1.26)**2)
        ridge=exp(-((d-2.3)/1.44)**2)
        dash=sat(.48+1.4*cos(.97*p+.09*sin(p*.17)))
        thread=exp(-((d-offset)/.81)**2)*dash
        return -.21*cut+.115*ridge+.39*thread-.053*exp(-((d-offset-1)/.92)**2)
    f=detail.clip(-24,24)
    grain=grit(x,y,z,1.1)
    worn=grit(x,y,z,.185)
    s=np.arctan2(x,-y+9)
    if tag in cloth:
        # Fine interleaved fibres. Aperiodic warp and the prefilter limit contrast at distance.
        u=.89*x+.61*y-.19*z
        v=z+.16*x-.13*y
        weave=sin(u*2.39+.31*worn)*cos(v*2.57+.26*grain)
        tone=.995+.0014*(lum-88).clip(-23,23)+.0015*f+.036*grain+.042*weave+.013*worn
        hem=0
        if tag in ('Tunic','Seam','Skirt'):
            # Centre seam, light soft folds over the belt and below it.
            tone+=seam(a,z)*(.66+.30*(y<0))*sat((1382-z)/17+(y>0))
            phase=.083*x+.038*z+.84*sin(.047*z+.021*y)
            tone+=exp(-((z-1160)/76)**2)*(.095*cos(phase)+.058*sin(phase*1.72-.11*z))
            tone+=exp(-((z-1001)/68)**2)*.037*cos(s*16-.025*z)
            if tag=='Skirt':
                d=dist('Skirt',22)
                slit=sat((z-803)/18)
                p=np.where(slit>.4,z,x+.39*y)
                tone+=seam(d,p,6)
                hem=sat((12-d)/12)
                tone+=hem*(.068+.08*worn+.056*grain)
            else:
                tone+=seam(dist('Collar'),s*98)
                tone+=seam(dist('Sleeve'),z+.43*y)
                # Raglan line continuing out from the collar.
                line=z-1469+.53*a+.0021*(a-80)**2
                tone+=seam(abs(line),x,4)*sat((a-47)/17)*sat((170-a)/22)*sat((abs(y)-20)/37)*.77
        if tag=='Sleeve':
            around=59*np.arctan2(y-33,(a-262)*.83+(z-1276)*.56)
            d=dist('Return',34)
            tone+=seam(dist('Sleeve'),z+.43*y)+seam(d,around)+seam(abs(d-18),around)*.54
            tone+=exp(-((d-9)/8)**4)*.06
        if tag=='Collar':
            tone+=seam(dist('Return'),s*80)+seam(dist('Collar'),s*98)
            tone+=.052
        if tag=='Binding':tone*=.80+.07*grain
        if tag=='Return':tone*=.78
        return tone[:,None]*[81,98,63],.77*(tone-1)
    if tag in ('Trousers','Wool'):
        # Soft knee and break at the instep. The bind mesh carries the large compression folds.
        cy=np.interp(z,[100,210,368,465,516,607,724,805],[64,66,62,29,22,17,14,9])
        cx=np.interp(z,[100,249,465,607,724,805],[156,151,137,119,103,92])
        u=(a-cx)/68
        rear=sat((y-cy+46)/104)
        knee=z-445+1.5*sin(.075*x)
        ankle=z-161-24*u+6-12*rear+(x<0)*4*sin(x*.05)
        tone=.99+.001*(lum-207).clip(-25,25)+.001*f+.023*grain
        tone+=.029*sin(2.26*x+.79*y)*cos(2.38*z+.38*y)
        # Recesses only. Follow the compression direction on the two leg lofts.
        tone-=(.052+.123*rear)*exp(-(knee/80)**2)*(.5-.5*cos(.097*knee))**2
        tone-=.145*exp(-(ankle/58)**2)*(.5-.5*cos(.117*ankle+.117*161))**2
        d=y-cy-1.6*sin(.049*z)
        tone-=sat((u-.35)*3)*(.126*exp(-(d/2.6)**2)+.052*exp(-((d-4)/1.6)**2))
        tone-=.08*sat((z-717)/77)
        if tag=='Wool':tone*=.94
        return tone[:,None]*[214,195,162],.36*(tone-1)
    if tag in ('Cuff','Belt','Shoe'):
        tone=1+.002*(lum-80).clip(-30,32)+.004*f+.079*grain+.049*worn
        if tag=='Cuff':
            d=dist('Cuff',23)-5
            p=51*np.arctan2(y-35,.82*(a-300)+.57*(z-1233))
            tone+=.062*sin(.18*z-.092*a+.05*y+.8*sin(.044*y))
            base=[78,37,24]
        elif tag=='Belt':
            d=30-abs(z-1078)
            p=136*s
            base=[100,55,31]
            r=np.hypot((a-65)%28-14,z-1078)
            holes=(a>66)*(y<-60)*(x<0)
            tone+=holes*(.33*exp(-((r-3.85)/1.08)**2)-.76*sat(3.1-r))
        else:
            d=dist('Shoe',17)
            mid=a-160+(y-48)*.24
            p=75*np.arctan2(mid,(-y+6)*.43)
            toe=exp(-((z-42+.005*mid**2)/14)**2-(mid/43)**2)*sat((-y-98)/36)
            tone+=.26*toe
            joint=y+43+.52*(z-42)-.14*mid
            tone+=seam(abs(joint),z)
            for j in range(3):
                flex=y+88-9*j+.005*mid**2+1.9*sin(.083*mid+2*j)
                bend=sat((z-36)/22)*exp(-((mid+16*cos(j))/47)**4)
                tone+=bend*(.125*exp(-((flex+2)/1.55)**2)-.19*exp(-(flex/1.42)**2))
            base=[94,53,30]
        edge=sat((4.8-d)/4.8)
        tone+=seam(d-1.6,p)*1.31+edge*(.23+.085*worn)
        return tone[:,None]*base+edge[:,None]*[11,10,5],.53*(tone-1)
    if tag=='Brass':
        age=sat(.5-worn*.59-.25*grain)
        tone=1+.002*(lum-155).clip(-46,50)+.003*f+.065*grain
        return tone[:,None]*[216,163,83]-age[:,None]*[47,29,18],.27*(tone-1)
    if tag=='Sole':return (.75+.35*sat(z/14)+.053*grain)[:,None]*[45,26,17],0
    if tag=='Nail':return np.array([190,136,107])+.21*f[:,None],0
    if tag in ('Arm','Hand','Neck'):
        base=skin+((lum-178).clip(-39,38)*.065+.28*f+7.5*grain+3.0*worn)[:,None]
        if tag!='Neck':base-=np.array([6,3,2])
        if tag=='Neck':
            base-=(sat(a/50)*3)[:,None]
        else:
            palm=np.stack([a-470,y+73,z-1021],1)
            along=palm@[.42,-.34,-.84]
            back=palm@[.86,-.20,.50]
            across=palm@[.34,.9,-.21]
            veins=exp(-((across-9*sin(along*.033)-.048*along)/1.42)**2)
            veins+=exp(-((across-14+4*sin(along*.063)+.11*along)/1.26)**2)
            veins*=sat(back/14+.10)*sat((along+215)/100)*sat((76-along)/48)
            base+=veins[:,None]*[-17,-5,2]
            for offset in [-32,-10,11,32]:
                d=across-offset*(.43+.005*along)
                line=exp(-(d/3.5)**2)-.78*exp(-((d-4)/3.2)**2)
                base+=(line*sat(back/14+.10)*exp(-((along-43)/68)**2)*13)[:,None]
            if tag=='Hand':
                xyz[:,0]=a
                d=lines['Hand'].query(xyz)[0]
                heat=exp(-(d/13)**2)
                fold=exp(-((d-11)/1.7)**2)
                base+=heat[:,None]*[7,-11,-10]-fold[:,None]*[15,16,15]
        return base,0
    raise ValueError(tag)
