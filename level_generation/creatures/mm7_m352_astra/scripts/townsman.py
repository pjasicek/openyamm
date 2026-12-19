"""Townsman head. The mage's face grid supplies the loops, the three portraits set their planes."""
from mesh import *

def shape(rows,ids,front,back,low):
    # Re-space the facial stations from brow to rounded beard. Preserve lid thickness.
    levels=[0,32,58,66,85,105,120,140,155,164,176,183,192,201,218,234,248,264,273]
    depth=[0,27,48,54,75,99,111,132,144,153,167,174,181,187,196,205,216,222,224]
    hair={i for f,t in zip(F,parts) if t=='Hair' for i in f}
    for k,v in enumerate(V):
        x,y,z=v
        d=1800-z
        f=np.clip((-y-38)/65,0,1)
        v.x*=.88+.053*exp(-((d-152)/39)**2)+.04*np.clip((y+52)/56,0,1)
        v.y=(y+11)*.859+3
        v.z=1650-np.interp(d,levels,depth)
        if k not in hair:
            v.x+=x*.042*exp(-((d-190)/32)**2)*f
            v.z+=1.95*exp(-((d-184)/6)**2-((abs(x)-26)/10)**2)
            v.y-=f*np.interp(d,[0,60,106,119,155,165,176,183,191,209,234,265],
                              [0,1,0,0,3,-2,1,-4,-1,-8,-8,-4])*exp(-(x/35)**4)
        if y>-30:
            v.z+=6*exp(-((d-175)/32)**2)
        if k in hair and d<115:
            v.y-=9*exp(-((d-42)/21)**2-((y+124)/21)**2)
    # The upper lid occludes a circular limbus. Build the visible chords after fitting the socket.
    for side in [1,-1]:
        idx=lambda i:i if side==1 else ids[i]
        eye=marks['eye']
        center=V[idx(eye)]
        center.z=1539
        for j,r in enumerate([2.35,4.87,5.25]):
            for i in range(24):
                a=pi*i/12
                u,h=-cos(a)*r,sin(a)*r
                if j and i<=12:
                    cut=2.39+.135*j
                    alpha=np.arcsin(cut/r)
                    if i<3 or i>9:
                        a=i*alpha/3 if i<3 else pi-(12-i)*alpha/3
                        u,h=-r*cos(a),r*sin(a)
                    else:
                        u,h=sqrt(r*r-cut*cut)*(i-6)/3,cut+.07*(1-((i-6)/3)**2)
                V[idx(eye+1+24*j+i)]=center+Vector((side*u,.12*u+.062*(u*u+h*h),h))
        for i in range(24):
            t=sin(i*pi/12)
            for j in range(7):
                k=eye-24+i if j==0 else eye+73+24*(j-1)+i
                v=V[idx(k)]
                v.z+=t*(1.04 if t>0 else -.28)*min(1,(7-j)/3)
                v.y-=abs(t)**3*(1.4 if j<3 else .65)
        # The tips sit lower than the arches. Keep the inner ends level, above a relaxed glabella.
        for k in {i for f,t in zip(F,parts) if t=='Brow' for i in f if V[i].x*side>0}:
            v=V[k]
            v.z+=1.1*exp(-((abs(v.x)-18)/13)**2)
    # Attachment behind the ear, then four throat rows concealed by the hanging hair.
    def pair(k,x,y,d):
        V[k]=Vector((x,y,1650-d))
        V[ids[k]]=Vector((-x,y,1650-d))
    for j,k in enumerate(back[-7:]):
        a=(j+1)*pi/14
        pair(k,64*cos(a),9+51*sin(a),174+7*sin(a))
    for j,start in enumerate(low):
        for i in range(8):
            a=i*pi/14
            pair(start+i,(60-j)*cos(a),-2+57*sin(a),181+j*7+6*sin(a))
    for k in rows[25]:
        v=V[k]
        pair(k,v.x,v.y,1650-v.z-6)
    # Extrude a continuous band of the crown into the shoulder-length fall.
    # A swept semicircle in plan lets the side locks fall forward on the shoulders.
    start=low[-1]+8
    for j in range(7):
        for k in range(14,32):
            i=start+32*j+k
            v=V[i]
            d=1650-v.z
            w=np.clip((k-14)/5,0,1)
            rx=np.interp(d,[25,55,90,120,160,200],[65,82,92,98,98,105])
            if k<=20:
                pair(i,v.x+(rx-v.x)*w*.78,v.y,d)
            else:
                u=(k-21)/10
                a=u*pi/2
                level=[163,186,172,151,131,112,97][j]
                rear=[66,122,116,110,104,97,88][j]
                y0=[11,17,17,19,20,20,23][j]
                x=[77,98,97,96,94,91,86][j]
                pair(i,x*cos(a),y0+(rear-y0)*sin(a),level-(1-u)**2*(23-2*j))
    fall_start=len(V)
    # Both ends of the strip fold back onto the same edge at the ear.
    for side in (1,-1):
        get=lambda k:k if side==1 else ids[k]
        a=[get(start+k) for k in range(21,32)]
        b=[get(start+32+k) for k in range(21,32)]
        for i in range(10):
            j=next(j for j,f in enumerate(F) if set(f)=={a[i],a[i+1],b[i],b[i+1]})
            F.pop(j)
            parts.pop(j)
    # Smooth the occiput into the length without disturbing the upper ear.
    fair([get(start+32*j+k) for get in (lambda i:i,ids.get) for j in range(7) for k in range(17,32)],.38,4)
    # Narrow the squared-off beard towards the chin and carry the jaw forward under the cheeks.
    for i,v in enumerate(V[:fall_start]):
        x,y,z=v
        d=1650-z
        if d>155 and y<5:
            fade=np.clip((d-157)/56,0,1)*np.clip((-y+9)/24,0,1)
            v.x*=1-.235*fade
            v.z+=fade*(15*min(1,(abs(x)/55)**2)-4)
        if 150<d<193 and y<-65:
            v.y-=exp(-((d-159)/5.5)**2)*exp(-(x/28)**4)*4.8
            v.y+=exp(-((d-171)/4.6)**2)*exp(-(x/21)**4)*4.2
        if 99<d<127 and y<-62 and abs(x)>12:
            v.x-=np.sign(x)*1.5*exp(-((abs(x)-32)/23)**4)
        if abs(x)>53 and 109<d<178 and -16<y<27:
            v.z+=min(1,(abs(x)-53)/10)*np.clip((d-136)/26,0,1)*6
            v.y-=2*min(1,(abs(x)-53)/10)
    # Soften the cheek line from sideburn to moustache, keeping the natural lip break.
    for j,(f,t) in enumerate(zip(F,parts)):
        x,y,z=sum((V[k] for k in f),Vector())/len(f)
        d=1650-z
        x=abs(x)
        if t in ('Beard','Face') and d>123 and y<-12:
            edge=np.interp(x,[0,8,18,24,32,38,53,60,65],[154,154,157,160,169,170,151,140,124])
            patch=178<d<186 and x<9-.65*(d-178)
            parts[j]='Face' if d<edge or patch else 'Beard'
        if t in ('Beard','Face') and d>173 and -14<y<8 and x<65:
            parts[j]='Neck'
        if t=='Ear' and d<126+max(y,0)*.78:parts[j]='Forelock'
        if t in ('Beard','Face','Neck') and -28<y<-10 and 130<d<175 and x>50:
            parts[j]='Beard' if d>139 else 'Forelock'
        if t in ('Neck','Beard','Face') and 166<d<206 and x<66 and -37<y<6:
            parts[j]='Beard' if y<-16-(d-173)*.52 else 'Neck'
    for _ in range(3):
        adj={}
        seen={}
        for f,t in zip(F,parts):
            for a,b in zip(f,f[1:]+f[:1]):
                key=tuple(sorted((a,b)))
                if set((seen.get(key),t))=={'Face','Beard'}:
                    adj.setdefault(a,[]).append(b)
                    adj.setdefault(b,[]).append(a)
                seen[key]=t
        changes={k:V[k].lerp((V[a[0]]+V[a[1]])/2,.44) for k,a in adj.items() if len(a)==2 and V[k].y<-20}
        for k,pos in changes.items():V[k]=pos

    # Round the lower third towards the throat rather than leaving a projecting shelf.
    for k in range(fall_start):
        v=V[k]
        x,y,z=v
        d=1650-z
        if d>170 and y<-5:
            v.z+=min(1,(d-170)/36)*min(1,(y+125)/70)*max(0,6-(abs(x)/23)**2)
            v.y+=np.interp(d,[171,178,201,211,219,224],[0,0,-.8,1,6,10])*exp(-(x/39)**4)
            v.x*=1-.063*exp(-((d-212)/15)**2)
        if y<-74:
            v.y-=2.2*exp(-((d-120)/18)**2-(x/13)**4)
            v.z-=2.3*exp(-((d-55)/15)**2-(x/28)**2)
            v.x*=1-.043*exp(-((d-99)/11)**2-((abs(x)-44)/11)**2)
    for k in (marks['ear_bottom'],marks['ear_bottom_R']):
        V[k].x*=1.011
        V[k].z-=1.1
    fair([k for k in range(fall_start) if 1434<V[k].z<1471 and V[k].y<-12 and
          (abs(V[k].x)>32 or V[k].z<1457)],.32,2)
    # Blend the skin across short diagonals at the lip corners.
    fair([k for k in range(fall_start) if 9<abs(V[k].x)<24 and 1461<V[k].z<1471
          and V[k].y<-85],.35,3)
    for k in range(fall_start):
        x,y,z=V[k]
        d=1650-z
        if d>209 and y<-65:
            V[k].z-=3.4*exp(-((y+83)/21)**2-(x/32)**2)
        if 160<d<182 and y<-93:
            V[k].y-=1.15*exp(-((d-172)/2.8)**2)
        if 178<d<190 and y<-92:
            V[k].y+=1.4*exp(-((d-182)/2.8)**2)
        if y<-63 and 32<abs(x)<54 and 39<d<77:
            V[k].x+=np.sign(x)*2.7*exp(-((d-51)/15)**2)*sin(pi*(abs(x)-32)/22)
    # A heavier sweep on his right follows the asymmetric rear contour in 06 and 07.
    for k in {i for f,t in zip(F,parts) if t=='Hair' for i in f}:
        v=V[k]
        x,y,z=v
        d=1650-z
        f=np.clip((y-10)/44,0,1)*np.clip(d/29,0,1)
        v.y+=f*(12.8*exp(-((d-86)/56)**4)-3*exp(-((d-210)/50)**2))
        v.x-=f*np.clip(-x/42,0,1)*8.6*exp(-((d-107)/105)**4)
        v.x+=np.sign(x)*np.clip((abs(x)-54)/28,0,1)*np.clip((18-y)/42,0,1)*4.2*exp(-((d-70)/40)**4)
    for k in range(fall_start):
        v=V[k]
        x,y,z=v
        if 110<1650-z<158 and -15<y<27 and abs(x)>55:
            f=min(1,(abs(x)-55)/12)*sin(pi*(1650-z-110)/48)**2
            v.z-=2.3*f
            v.y-=1.3*f
        if y<-50 and 1538<z<1570:
            v.x-=np.sign(x)*1.6*exp(-((abs(x)-50)/6)**2-((z-1549)/9)**2)
    for k in (marks['ear_bottom'],marks['ear_bottom_R']):V[k].x*=.986
    for k in (marks['tragus'],marks['tragus_R']):V[k].z+=.9
    # The upper iris chord fans directly into the lid margin.
    for i in range(1,12):
        for k in [eye-24+i,ids[eye-24+i]]:
            v=V[k]
            v.z+=.44*sin(i*pi/12)**2
    # Carry the malar volume forward towards the lip. The beard rounds over the mandibular angle.
    for k in range(fall_start):
        x,y,z=V[k]
        if 1420<z<1533 and y<5:
            w=np.clip((abs(x)-12)/27,0,1)*np.clip((-y+2)/20,0,1)
            cheek=5.8*exp(-((z-1485)/19)**2-((y+64)/32)**4)
            jaw=8*exp(-((z-1450)/8.6)**2-((y+63)/37)**4)
            V[k].x+=np.sign(x)*w*(cheek+jaw)
            V[k].z-=w*3.9*exp(-((z-1461)/13)**2)
    fair([i for i in range(fall_start) if abs(V[i].x)>31 and 1432<V[i].z<1485 and -83<V[i].y<-12],.27,3)
    # Blend the tip into the wings and round out the columella in profile.
    for v in V[:fall_start]:
        x,y,z=v
        if y<-75 and 1490<z<1521:
            w=exp(-((abs(x)-19)/5)**2-((z-1504)/6)**2)
            v.x-=np.sign(x)*.84*w
            v.z-=w*1.1
            v.y-=1.4*exp(-(x/9)**2-((z-1499)/4)**2)
    refine(fall_start)
    # Redirect the boundary loop up the cheek. Redistribute the vertices along the arc.
    for _ in range(7):
        neighbours={}
        lines={}
        for f,t in zip(F,parts):
            if t not in ('Face','Beard'):continue
            for i,k in zip(f,f[1:]+f[:1]):
                e=tuple(sorted((i,k)))
                if e in lines and t!=lines[e]:
                    neighbours.setdefault(i,[]).append(k)
                    neighbours.setdefault(k,[]).append(i)
                lines[e]=t
        fitted={}
        for k,r in neighbours.items():
            v=V[k]
            if len(r)==2 and abs(v.x)>28 and -96<v.y<-35 and v.z<1522:
                fitted[k]=v.lerp((V[r[0]]+V[r[1]])*.5,.41)
        for k,v in fitted.items():V[k]=v
    # Dissolve redundant parallel contours before handing off the throat.
    collapse={}
    for src,dst,count in [(start+3*32,start+2*32,32),(start+5*32,start+4*32,32),
                          ]:
        for i in range(count):
            collapse[src+i]=dst+i
            collapse[ids[src+i]]=ids[dst+i]
    kept=[i for i in range(len(V)) if i not in collapse]
    remap={k:i for i,k in enumerate(kept)}
    remap.update({i:remap[j] for i,j in collapse.items()})
    old=list(zip(F,parts))
    V[:]=[V[k] for k in kept]
    F.clear()
    parts.clear()
    for f,t in old:face(t,*(remap[i] for i in f))
    edges=list(creases)
    creases.clear()
    for a,b in edges:
        if remap[a]!=remap[b]:sharp([remap[a],remap[b]])
    from locks import drape
    drape(start,ids,remap)
    for name,i in marks.items():marks[name]=remap[i]
    return remap

def grow_beard():
    # Build the flesh plane and short growth as two terms on the same loops.
    # Retain the offset for measuring the clean-shaven surface after final fairing.
    hair={i for f,t in zip(F,parts) if t=='Beard' for i in f}
    delta=np.zeros((len(V),3))
    for k in hair:
        x,y,z=V[k]
        edge=np.clip((1510-z)/24,0,1)*np.clip((-y-8)/28,0,1)
        chin=np.clip((1466-z)/23,0,1)*np.clip((-y-45)/36,0,1)
        stache=exp(-((z-1486)/6.7)**2-(x/23)**4)
        # Recess the upper lip under the moustache. Leave the lips themselves exposed.
        V[k].y+=9.3*stache+7*chin
        V[k].z+=4*chin
        V[k].x*=1-.027*edge
        delta[k]=[.032*x*edge,-9.3*stache-7.5*chin-.35*edge,-4.5*chin]
        # On the cheek the shaven plane follows the jaw rather than the beard outline.
        if abs(x)>29 and y<0 and z<1510:
            w=np.clip((abs(x)-29)/12,0,1)*np.clip((1510-z)/18,0,1)
            depth=np.array([.78*np.sign(x),-.57,-.25])*4.05
            shift=w*(depth-delta[k])
            V[k]-=Vector(shift)
            delta[k]+=shift
    for k in hair:V[k]+=Vector(delta[k])
    return delta

def refine(n):
    # Fit the glabella, lid to brow distance and curved moustache to the relaxed portrait.
    brow={i for f,t in zip(F,parts) if t=='Brow' for i in f}
    for k in brow:
        v=V[k]
        x=abs(v.x)
        v.x+=np.sign(v.x)*(-.52*exp(-((x-48)/5)**2)-.7*exp(-((x-12)/3)**2))
        v.z+=np.interp(x,[12,20,32,40,49],[-.65,-.6,-.65,-1.05,-1.65])
    ears={i for f,t in zip(F,parts) if t in ("Ear","Forelock","Hair") for i in f}
    for k,v in enumerate(V[:n]):
        x,y,z=v
        a=abs(x)
        if y<-63 and 1450<z<1492:
            fade=exp(-((z-1476)/10)**2)
            v.z-=2.2*fade*np.clip((a-5)/18,0,1)*np.clip((35-a)/8,0,1)
            v.y+=1.3*exp(-((a-25)/5)**2-((z-1476)/5)**2)
            v.y-=1.41*exp(-((z-1471)/4.3)**2-(a/20)**4)
            v.z-=1.4*exp(-((z-1468)/4.8)**2-(a/18)**4)
            v.y+=1.55*exp(-(a/3)**2-((z-1485)/5)**2)
            v.y-=2.3*exp(-((a-16)/8)**2-((z-1485)/7)**2)
        if y<-92 and 1494<z<1524:
            # Spherical cap, tangent into the straight dorsum and level under the alae.
            r=(z-1506.2)**2+.87*a*a
            if r<105 and y<-112 and z>1499.9:
                target=-114.35-sqrt(max(.5,86-r))
                v.y+=(target-y)*np.clip((110-r)/32,0,1)
            v.y-=.86*exp(-((a-14)/3)**2-((z-1506)/4)**2)
            v.y+=.75*exp(-((a-10)/3)**2-((z-1504)/4)**2)
            v.z-=1.2*exp(-((a-14)/5)**2-((z-1504)/4)**2)
            v.x*=1-.063*exp(-((a-18)/6)**2-((z-1504)/5)**2)
        if 1570<z and y<-56:
            v.z-=2.2*exp(-((a-20)/18)**2-((z-1599)/12)**2)
            v.y+=5.2*exp(-(a/39)**4-((z-1608)/11)**2)
            v.z+=1.65*exp(-((a-20)/12)**2-((z-1635)/20)**2)
        if k not in ears and 1434<z<1534 and y<-8 and a>21:
            # In transverse section blend the zygoma into one convex jaw arc.
            fade=np.clip((a-21)/12,0,1)*np.clip((-y-8)/17,0,1)*np.clip((1533-z)/17,0,1)*np.clip((z-1434)/19,0,1)
            width=np.interp(z,[1430,1440,1450,1460,1482,1516,1534],[39,54,60,64,67,68,65])
            r=sqrt((x/width)**2+((y+20)/82)**2)
            v.x+=x*(1/r-1)*fade*.91
            v.y+=(y+20)*(1/r-1)*fade*.91
        if z<1438 and y<-82:
            v.y+=1.35*exp(-((z-1431)/5)**2)
            v.z+=.51*exp(-((z-1431)/5)**2)
    for j,(f,t) in enumerate(zip(F,parts)):
        x,y,z=sum((V[i] for i in f),Vector())/len(f)
        if t in ('Face','Neck') and abs(x)>45 and 1454<z<1503 and -26<y<8:
            parts[j]='Beard'
    fair([i for i in range(n) if i not in ears and 1438<V[i].z<1526 and abs(V[i].x)>29 and -87<V[i].y<-12],.29,3)
