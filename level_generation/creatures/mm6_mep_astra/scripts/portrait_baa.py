"""Half-face grid from the peasant/mage, resculpted to the four Mep portraits. Millimetres."""
from mesh import *
from head import face_grid,soften,sculpt,ear

def beard(rows):
    # Grow a full beard out of the jaw. Return from the tip into the throat, leaving the lip aperture.
    for j in range(len(F)):
        if parts[j]!='Face':continue
        x,y,z=sum((V[k] for k in F[j]),Vector())/len(F[j])
        d=1800-z
        if d>198 or (d>174 and x>27) or (x>56 and d>121):
            parts[j]='Beard'
    for r in range(14,20):
        for k in rows[r]:
            if k is None:continue
            v=V[k]
            if v.x>30:v.y-=5*exp(-((v.x-45)/17)**2)
    m=marks['seam']
    for i,f in enumerate(F):
        if parts[i] in ('Lip','Face') and any(m<=k<m+86 for k in f):
            x,y,z=sum((V[k] for k in f),Vector())/len(f)
            if z>V[m].z+4.4 or x>23:parts[i]='Moustache'
            if all(m+29<=k<=m+38 or m+48<=k<=m+57 for k in f):parts[i]='Moustache'
    for k in range(m,m+86):
        v=V[k]
        if k<m+10:v.y+=.75*exp(-(v.x/17)**2)
        if k>=m+10:
            band,i=divmod(k-m-10,19)
            if i>9:
                v.z+=max(0,band-1)*1.5*exp(-(v.x/16)**4)
            if i<=9:
                v.y-=[0,1.4,6.0,4][band]*exp(-((v.x-11)/19)**2)
                v.z-=(v.x/25)**3*.5
    for i,k in enumerate(rows[16][:8]):
        V[k].y-=3.9*exp(-((V[k].x-12)/16)**2)
    # Hood the gaze by drawing the upper margin down over the top of the iris.
    centre=V[marks['eye']]
    for k in range(marks['inner'],marks['eye']+217):
        v=V[k]
        v.z-=1.1*exp(-((v.x-centre.x)/13)**4-((v.z-centre.z-4.1)/3.7)**2)
    # Thicker inner brows with a soft outside taper and a hooded upper eyelid.
    for k in {i for f,tag in zip(F,parts) if tag=='Brow' for i in f}:
        v=V[k]
        v.y-=1.4
        v.z+=np.clip((v.z-1683)*.33,-.8,1.8)
    # Extrude only the lower front of the jaw. Keep the angle by the ears undisturbed.
    a,b=rows[22],rows[23]
    remove=[i for i,f in enumerate(F) if set(f)<=set(a[:11]+b[:11]) and set(f)&set(a) and set(f)&set(b)]
    for i in reversed(remove):del F[i],parts[i]
    for j,(row,w,y,d,e) in enumerate([(rows[20],66,106,202,191),(rows[21],66,114,213,195),
            (a,64,122,225,199),(b,61,72,225,204),(rows[24],55,62,222,210),(rows[25],52,56,219,214)]):
        for i,k in enumerate(row):
            t=i*pi/28
            x=w*sin(t)
            if j==0 and i<8:
                x=[0,5,10,15,20,25,30,34][i]
                V[k]=Vector((x,-108+.015*x*x,1800-(202-.004*x*x)))
                continue
            if j==0:t=(i-7)*pi/21+pi/6;x=w*sin(t)
            V[k]=Vector((x,-16-(y-16)*cos(t),1800-e-(d-e)*cos(t)**1.4))
            if j in (2,3) and i<=10:
                t=i*pi/20
                V[k]=Vector(((56 if j==2 else 54)*sin(t),-81-(41 if j==2 else -18)*cos(t)+(j-2)*7*sin(t),
                             1800-222+7*sin(t)**2))
            if j in (2,3) and i>10:
                u=(i-10)/4
                V[k]=Vector((56-2*(j-2)+10*sin(u*pi/2),-81+7*(j-2)+(65-7*(j-2))*u,1585+16*u-5*(j-2)))
    prev=a[:11]+b[10::-1]
    for j,(depth,drop,width,r) in enumerate([(96,242,53,30),(99,272,48,28),(104,301,39,23),
                                              (109,326,26,15),(112,343,12,8),(113,348,6,4)]):
        row=[]
        for i in range(15):
            t=pi*i/14
            f=sin(t)
            q=(2.7*sin(1.7*i+.5*cos(.03*drop))*cos(t)**2)*min(1,r/15)
            row.append(pt(width*f,-depth-(r+q)*cos(t),drop-(8-1.3*j)*f**2+1.6*cos(i*1.71+j*.34)))
        join(prev,row,'Beard')
        prev=row
    tip=pt(0,-113,350)
    for k,l in zip(row,row[1:]):face('Beard',k,l,tip)
    marks['beardTip']=tip
    fair([i for r in rows[17:25] for i in r[8:14]],.42,3)
    marks['goatee']=rows[20][0]

def shape_face(points,front):
    for k,v in enumerate(points):
        x,y,z=v
        d=1800-z
        if k in front[:11]:
            d=84-2*(x/51)**2
            y=-107+.010*x*x
        # Broader rounded alae, prominent cheekbone and a hollow under it.
        v.x*=.88+.05*exp(-((d-149)/19)**2)+.18*exp(-((d-157)/15)**2-(x/21)**4)
        v.y=y*.897-11-1.6*exp(-((d-157)/11)**2-(x/11)**2)
        v.y+=3*exp(-((d-168)/15)**2-((x-46)/12)**2)
        v.y-=2.2*exp(-((d-112)/7)**2-(x/42)**2)
        v.y-=2*exp(-((d-148)/11)**2-((x-47)/16)**2)
        v.z=1800-np.interp(d,[0,88,102,115,126,159,186,202,225,348],
                           [0,87,102,114,124,159,186,202,224,351])
        if y>-16 and d<190:v.z+=2
        if d<202 and y<-65:
            v.z-=2.2*exp(-((d-157)/11)**2-(x/13)**4)
            v.y-=1.1*exp(-((d-161)/9)**2-((x-8)/7)**2)
        if y>-16 and d<178:v.x*=1.013

def head(work):
    rows=face_grid()
    soften(rows)
    front=sculpt(rows)
    start=len(F)
    back,neck=ear(rows)
    for i in range(start,len(F)):
        if parts[i]=='Hair':parts[i]='Ear'
    for k in range(back[2]+10, marks['concha']+1):
        v=V[k]
        v.z-=8*exp(-((v.z-1686)/20)**2)
    # Retain the exposed cheek and covered jaw before opening the loops for the beard.
    skin=[v.copy() for v in V]
    shape_face(skin,front)
    tri=[(f[0],f[j],f[j+1]) for f,tag in zip(F,parts) if tag in ('Face','Lip') for j in range(1,len(f)-1)]
    np.savez(work/'skin.npz',v=np.array(skin),tri=tri)
    beard(rows)
    shape_face(V,front)
    # A shallow, level lip seam. The lower border turns up only near the corners.
    m=marks['seam']
    for i in range(10):
        x=V[m+i].x
        w=max(0,1-(x/20)**3)
        V[m+i].y-=2.2*w
        for j in range(4):
            k=m+10+j*19
            V[k+i].z-=w*[.34,1.14,.44,0][j]
            if i<9:
                v=V[k+i+10]
                v.z+=(1614.5-[.9,3.25,5.75,9.7][j]-v.z)*w
                v.y-=[1.05,.48,0,0][j]*w
    eye=marks['eye']
    for k in range(eye+1,eye+73):
        V[k].x=V[eye].x+1.16*(V[k].x-V[eye].x)
    for k in {i for f,tag in zip(F,parts) if tag=='Brow' for i in f}:
        v=V[k]
        v.z+=2.7*exp(-((v.x-14)/15)**2)-1.4*exp(-((v.x-40)/9)**2)
    V[marks['brow_start']].z+=1.55
    V[marks['brow_inner']].z+=.56
    fair([k for k in range(len(V)) if 32<V[k].x<60 and V[k].y<-19 and V[k].z<1658],.31,2)
    fair(front[6:]+back[:9],.35,2)
    # Close from the temple over the occiput. A short lower curtain covers the nape.
    rim=front+back
    for k in rim[10:]:
        v=V[k]
        if v.y>-30:v.z-=3
    lower=back[-7:]
    for i,k in enumerate(lower):
        a=(i+1)*pi/14
        V[k]=Vector((80*cos(a),17+48*sin(a),1800-218-22*sin(a)))
    # Keep a fall of silver hair behind the ears.
    for i,k in enumerate(lower):
        V[k].x+=7.7*sin((i+1)*pi/7)
    # Stitch a continuous cap directly onto the perimeter of the face and ears.
    ids=mirror(0,0)
    for key,k in list(marks.items()):
        if ids[k]!=k:marks[key+'_R']=ids[k]
    fair([i for i,v in enumerate(V) if abs(v.x)<5 and v.y<-90 and v.z<1591],.2,2)
    shape=rim+[ids[k] for k in rim[-2:0:-1]]
    hat(shape,front,back,ids)
    return neck+[ids[k] for k in neck[-2:0:-1]]

def hat(shape,front,back,ids):
    # The hair starts at the ear, the face above the brow, each with its own sampling rate.
    f=front[:11]
    r=front[10:]+back
    prev=[r[0]]+[pt(73*sin(t),-12-86*cos(t)-7*max(0,-cos(t))**3,87+27*(1-cos(t))/2+18*max(0,-cos(t))**2)
                for t in np.linspace(.80,pi,15)[1:]]
    for i,k in enumerate(r[1:8]):
        V[k].z=1800-[95,99,104,108,113,116,117][i]
        V[ids[k]].z=V[k].z
    mid=[]
    for i,k in enumerate(r):
        if i==0:mid.append(k);continue
        v=V[k].lerp(V[prev[round(i*14/(len(r)-1))]],.48)
        v.x+=3*sin(i*pi/(len(r)-1))
        v.y+=2*sin(i*pi/(len(r)-1))+5*max(0,(v.y-26)/36)
        mid.append(xyz(v))
    join(r,mid,'Hair')
    join(mid,prev,'Hair')
    other=[ids[r[0]]]+[pt(-V[k].x,V[k].y,1800-V[k].z) for k in prev[1:-1]]+[prev[-1]]
    second=[ids[r[0]]]+[pt(-V[k].x,V[k].y,1800-V[k].z) for k in mid[1:-1]]+[mid[-1]]
    join([ids[k] for k in r],second,'Hair')
    join(second,other,'Hair')
    half=f[:-1]+prev
    rim=half+other[-2:0:-1]+[ids[k] for k in f[-1:0:-1]]
    base=[]
    for i in range(28):
        a=i*tau/28
        base.append(pt(78*sin(a),-15-100*cos(a),105-13*cos(a)+3*sin(2*a+.25)))
    for s,edge in [(1,half),(-1,[ids[k] for k in f[:-1]]+other)]:
        join(edge[:11],[base[s*k] for k in range(5)],'Face')
        join(edge[10:],[base[s*k] for k in range(4,15)],'Hair')
    sharp(base,True)
    prev=base
    # A single winding surface. Alternating slopes let one turn disappear under the next.
    for j,(w,b,d,pitch,ang) in enumerate([
        (83,104,109,12,3),(86,105,102,11,3),(85,103,94,10,3),
        (89,106,92,10,3),(91,107,83,9,1),(89,104,75,8,-2),
        (93,107,72,8,-2),(94,106,63,7,-4),(90,102,54,6,-3),
        (91,101,50,6,-3),(87,96,39,5,1),(80,88,32,3,4),
        (81,87,29,3,4),(74,80,24,2,2),(61,66,21,0,-2),
        (60,64,17,0,-3),(50,53,14,0,-3),(32,34,13,0,1),
        (28,29,11,0,1),(24,25,5,0,0),(15,15,2,0,0)]):
        row=[]
        n=28 if j<15 else 20 if j<18 else 14
        for i in range(n):
            t=tau*i/n
            q=(1.15*sin(3*t+.47*j)+.66*cos(6*t+.29*j)) if j<16 else 1.65*sin(6*t-.63*j)
            z=d-pitch*cos(t)+ang*sin(2*t+.25)+q*.63+5*exp(-((d-28)/22)**2)
            taper=1-.113*exp(-((z-37)/26)**2)
            row.append(pt((w+q)*taper*sin(t),-13-(b+q)*taper*cos(t)-9*max(0,-cos(t))**2*min(1,j/12),z))
        if j==0:
            join(prev[15:]+prev[:14],row[15:]+row[:14],'Wrap')
            tether=[row[15],row[14],row[13],prev[13],prev[14],prev[15]]
        else:join(prev,row,'Wrap',True)
        if j in (0,2,5,8,11,14,17,18):sharp(row,True)
        if j in (0,4,7,10,13,16,19):
            for i,k in enumerate(row):marks[f'wrap{j}_{i}']=k
        prev=row
    peak=pt(0,-16,0)
    for i,k in enumerate(prev):face('Wrap',k,prev[i-1],peak)
    marks['peak']=peak
    # Two nape panels share a turned edge and fall onto the back of the collar.
    prev=tether
    for j,(z,w,y) in enumerate([(132,23,88),(151,29,87),(182,35,86),(209,41,89),(225,44,97),(240,45,122),
                               (251,46,146),(266,47,146),(290,47,140)]):
        row=[]
        for i in range(20):
            a=tau*i/20-pi*.5+pi/20
            u=sin(a)
            lip=1 if i in (3,16) else -1 if i in (4,15) else 0
            row.append(pt(w*u-1.6*j/4+lip*(j>=2)*3,y+(5+1.6*sin(10*u+j*.4))*cos(a)+3*cos(4*u)
                          -lip*min(4,j)*1.25-6*u*u*np.clip((j-4)*.5,0,1),z+max(0,j-7)*(-10*u+3*cos(a)+(-12 if u<-.35 else 10))))
        if j>=2:
            for i in [3,4,15,16]:sharp([prev[i],row[i]])
        join(prev,row,'Tail',True)
        prev=row
    sharp(prev,True)
    cap(prev,'Tail')
    marks.update(tailL=prev[10],tailR=prev[19],tailTip=prev[4])

def finish(me):
    """Comb broad clumps into split normals, retaining the modeled borders and smooth joins."""
    normals=[n.vector.copy() for n in me.corner_normals]
    adj=[[] for v in V]
    for e in me.edges:
        i,j=e.vertices
        adj[i].append(j)
        adj[j].append(i)
    soft=[v.normal.copy() for v in me.vertices]
    for _ in range(3):
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized() if V[k].z>1300 else n
              for k,(links,n) in enumerate(zip(adj,soft))]
    blend={}
    for f,tag in zip(me.polygons,parts):
        for j,k in zip(f.loop_indices,f.vertices):
            x,y,z=V[k]
            d=1697-z
            n=normals[j]
            if tag in ('Face','Hair','Beard','Moustache','Neck'):
                blend.setdefault(k,[]).append((tag,j))
            if tag=='Beard':
                phase=.238*x*(1+.0029*(d-195))+.62*sin(.063*d+.026*x)+.13*sin(.14*d)
                delta=Vector((.47,0,.084*cos(phase)))*(sin(phase)+.29*sin(2*phase))
                n=n.lerp(soft[k],.85 if d<202 else .54)
            elif tag=='Moustache':
                delta=Vector((.17*np.sign(x),0,.28))*sin(.59*d+.43*abs(x))
                n=n.lerp(soft[k],.33)
            elif tag=='Hair':
                phase=.235*x-.129*y+.52*sin(.067*d)
                delta=Vector((.16,-.13,.04))*sin(phase)
                n=n.lerp(soft[k],.8)
                # Round the occiput into the locks behind the ears.
                radius=Vector((x,y+13,min(0,z-1526))).normalized()
                n=n.lerp(radius,.82*np.clip((y+6)/27,0,1)).normalized()
            elif tag in ('Face','Brow'):
                if abs(x)>34 or d<117 or (d>135 and abs(x)>22):
                    normals[j]=n.lerp(soft[k],.92 if tag=='Face' else .62).normalized()
                continue
            elif tag=='Trousers':
                phase=.11*z-.035*abs(x)+.024*y
                delta=Vector((0,0,.25*sin(phase)*(exp(-((z-526)/80)**2)+exp(-((z-338)/52)**2))))
            elif tag=='Tail':
                delta=Vector((.32*sin(.194*x+.031*z),0,0))
            elif tag=='Coat' and z<1170:
                delta=Vector((.115*sin(.069*abs(x)+.019*z),0,.09*cos(.042*z+.027*x)))
            elif tag=='Wrap':
                delta=Vector((0,0,.10*cos(.083*z+.092*x+.064*y)))
            else:continue
            normals[j]=(n+delta-n.dot(delta)*n).normalized()
    for loops in blend.values():
        if len(set(tag for tag,j in loops))<2:continue
        n=sum((normals[j] for _,j in loops),Vector()).normalized()
        for _,j in loops:normals[j]=n
    me.normals_split_custom_set(normals)
    me.update()
