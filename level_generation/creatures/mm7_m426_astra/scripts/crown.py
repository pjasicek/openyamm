"""Warlock portrait fit. A continuous sweep from the hairline through the nape into the long fall."""
from mesh import *

def finish(rows,ext,base,neck,ids):
    # Preserve the continuous skin return under the jaw. Broaden the cheek forward of the angle.
    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        d=1649.7-z
        f=np.interp(d,[130,146,166,185,196,207,217,228,234],[0,2,4.4,6.6,8,7.6,6.5,3,0])
        v.x+=np.sign(x)*f*np.interp(y,[-109,-91,-67,-41,-13,1],[0,.65,1,.75,.22,0])*np.clip((a-17)/13,0,1)
        if y<-50:
            v.x*=1+.074*exp(-((d-126)/19)**2-(a/54)**4)+.11*exp(-((d-190)/16)**2-(a/30)**4)
            v.y-=2.2*exp(-((a-33)/19)**2-((d-151)/14)**2)
            v.y-=2.5*exp(-((a-19)/16)**2-((d-192)/11)**2)
            v.z-=2.1*exp(-((d-116)/18)**2-(a/61)**4)
            v.y+=4.5*exp(-((a-34)/21)**4-((d-126)/11)**4)
            v.y+=6*exp(-((a-24)/10)**2-((d-190)/12)**2)
            v.z-=2.0*exp(-((d-161)/11)**2-(a/20)**4)
            v.z-=1.9*exp(-((d-192)/15)**2)
        if 123<d<190 and a>60 and -16<y<27:
            v.z+=8*exp(-((d-139)/15)**2)
            v.y+=.32*(y-4)*exp(-((d-151)/23)**2)
            v.x+=np.sign(v.x)*3.2*exp(-((d-152)/31)**2)
            v.z-=np.clip((d-137)/38,0,1)*4
    # The temple continues up to a slightly dipped centre part above the forehead.
    def pair(k,x,y,d):
        V[k]=Vector((x,y,1649.7-d))
        V[ids[k]]=Vector((-x,y,1649.7-d))
    for j,k in enumerate(base[:15]):
        x=[0,5,10,15,20,25,32,41,48,54,60,69,79,88,94][j]
        y=[-96,-96,-95,-94,-92,-90,-88,-84,-81,-78,-72,-66,-55,-40,-18][j]
        pair(k,x,y,73+25*(j/14)**4-4.8*exp(-((j-5)/3.6)**2))
    first,offset=len(V),len(F)
    prev=base
    for j,(n,d,w,f,b) in enumerate([(24,56,95,99,113),(24,43,92,101,108),(24,31,85,96,98),
          (21,20,71,84,86),(14,11,54,67,70),(11,4,36,47,51),(7,1,17,26,27)]):
        row=[]
        for i in range(n+1):
            a=pi*i/n
            if j<2:
                a+=np.interp(a,[0,1.25,2,pi],[0,-.17,-.1,0])*(1-j*.5)
            x=w*sin(a)
            y=(b-f)/2-(b+f)/2*cos(a)
            depth=d+(13-12*j/6)*(1-cos(a))+3*exp(-(x/9)**2)*max(0,cos(a))
            u=cos(.095*y-.079*x+.04*d)*sin(a)**.5
            if j==0 and i in (1,2,3):depth+=[0,-1,-1,1.5][i]
            if j>1:depth+=1.9*u
            row.append(pt(x,y,depth))
        start=len(F)
        if j==0:
            join(prev[:6],row[:4],'Hair')
            join(prev[5:],row[3:],'Hair')
        else:join(prev,row,'Hair')
        if j==0:
            marks.update(part=base[0],temple_line=base[7])
        prev=row
    cap(row,'Hair')
    mirror(first,offset,ids)
    # Open the back hair patch between the final scalp rows for the full-width fall.
    outer,inner=ext[-2],ext[-1]
    patch=set(outer[4:]+inner[4:])
    patch.update(ids[i] for i in tuple(patch))
    for k in reversed(range(len(F))):
        if set(F[k])<=patch:
            del F[k],parts[k]
    for j in range(7,13):
        for i,k in enumerate(ext[j][4:],4):
            a=(i-4)*pi/12
            pair(k,(85+2*cos(j))*cos(a),49+(74+3*(j-7))*sin(a),[165,173,181,189,198,211][j-7]+4*sin(a))
    for j,(x,y) in enumerate([(50,34),(45,42),(38,49),(29,54),(20,58),(10,60),(0,61)],4):
        pair(inner[j],x,y,222)
    half=outer[4:][::-1]+inner[4:]
    prev=half+[ids[k] for k in half[-2:0:-1]]
    from body import sections
    sections['fall']=[]
    sections['nape']=[inner[1:8],[ids[i] for i in inner[1:8]]]
    sections['lobe']=[[ext[9][1],ext[10][2]],[ids[ext[9][1]],ids[ext[10][2]]]]
    # Front rests against the nape, the rolled collar, then the back panel.
    for j,(n,z,w,front,back) in enumerate([(30,1516,84,49,126),(36,1497,87,37,130),
            (40,1478,91,32,135),(42,1458,94,34,136),(42,1440,96,48,133),
            (42,1418,98,67,158),(42,1396,99,93,181),(42,1358,99,126,201),
            (40,1314,94,126,202),(36,1275,79,128,194),(30,1248,57,127,181),
            (22,1227,32,126,163),(14,1214,15,126,148),(8,1210,7,126,140)]):
        row=[]
        for i in range(n):
            t=tau*i/n
            a=t-np.interp(j,[0,1,3],[ -.22,.02,.29])*sin(t)
            c=cos(a)
            x=w*sin(a)
            y=(front+back)/2+(back-front)*.5*c
            # Curve around the nape where the lock leaves the head.
            y-=max(0,-c)*sin(a)**2*np.interp(z,[1400,1450,1480,1520],[0,0,14,55])
            q=lock_phase(x,y,z)
            amp=min(1,(z-1208)/55)*max(0,min(1,1+1.6*c))
            r=3.1*cos(q)*amp
            row.append(pt(x+r*sin(a),y+22+r*c,(1770-z)/1.055))
        join(prev,row,'Hair',True)
        sections['fall'].append(row)
        prev=row
    cap(prev,'Hair')
    fair([i for r in ext[5:13] for i in r[3:]]+[ids[i] for r in ext[5:13] for i in r[3:]],.32,2)
    # Keep the hair/skin division on a single curve behind the ear.
    for j,f in enumerate(F):
        x,y,z=sum((V[k] for k in f),Vector())/len(f)
        d=1649.7-z
        if parts[j] in ('Face','Neck') and y>8 and abs(x)>46 and d>157 and not set(f).intersection(rows[21]) and not set(f).intersection(ids[k] for k in rows[21]):parts[j]='Hair'
    hair={k for t,f in zip(parts,F) if t=='Hair' for k in f}
    for k in hair:
        v=V[k]
        d=1649.7-v.z
        if d<224:
            v.y+=10*exp(-((d-152)/21)**2)*max(0,min(1,(v.y-60)/33))
            z=1770-d*1.055
            q=lock_phase(v.x,v.y-22,z)
            r=2.2*cos(q)*min(1,max(0,(d-3)/26),max(0,(v.y+94)/24),max(0,(v.y+abs(v.x)-18)/27))
            v+=Vector((v.x,v.y,v.z-1545)).normalized()*r
    fair([i for i in hair if abs(V[i].x)>72 and V[i].z>1460],.25,2)
    for k,v in enumerate(V):
        d=1649.7-v.z
        if 207<d<234 and v.y<-19:
            w=exp(-((d-223)/9)**2)
            v.z+=w*1.6*exp(-(v.x/15)**2)
            v.x*=1+.04*w
    # Turn the jaw up towards the lobes without narrowing its forward planes.
    for j in range(20,26):
        for k in rows[j]:
            if k is None:continue
            v=V[k]
            w=min(1,(j-19)/5)
            v.z+=w*5.2*np.clip((v.x-14)/33,0,1)**1.65
            v.x*=1-w*.046*np.clip((v.x-21)/16,0,1)
            if j==24 and v.x<17:
                v.z=1416.65+.011*v.x*v.x
            if j==23 and v.x<23:
                v.z=1420.55+.012*v.x*v.x
            V[ids[k]]=Vector((-v.x,v.y,v.z))
    for k in [i for r in rows[20:24] for i in r[2:-1] if i is not None]:
        V[k].y-=1.5*exp(-((V[k].x-23)/16)**2)
        V[ids[k]].y=V[k].y
    # Place the completed bust into the body frame.
    for v in V:
        v.z=1770-1.055*(1649.7-v.z)
        v.y-=22

    # Round the alar wings, lift the tip and open the lids around the iris.
    for v in V:
        x,y,z=v
        a=abs(x)
        if y<-76:
            m=exp(-((a-32.5)/22)**6-((z-1634)/12)**4)
            v.x+=np.sign(x)*(a-32.5)*.11*m
            v.z+=(z-1634)*.16*m
            v.y-=m*(2.3+1.45*exp(-((a-32)/11)**2))
            v.z+=exp(-((z-1654)/6)**2)*(-3*exp(-((a-16)/15)**2)+1.4*exp(-((a-47)/11)**2))
            v.y-=3*exp(-((z-1646)/6)**2-((a-17)/10)**2)
            m=exp(-((z-1600)/11)**2-(a/10)**2)
            v.y+=3*m-2.2*exp(-((z-1596)/4)**2-((a-13)/4.3)**2)
            v.z+=2.4*m
            v.x*=1-.14*exp(-((z-1620)/16)**2-(a/12)**2)
        if -40<y<10 and a>64:
            v.x-=np.sign(x)*1.6*exp(-((z-1601)/29)**2)
    # Let the leading edge envelop the neck below the ear.
    for v in V:
        x,y,z=v
        if 1425<z<1575 and y>-6:
            u=max(0,min(1,(y+6)/38,(119-y)/62))
            v.y-=u*exp(-((z-1494)/42)**2)*(19+28*exp(-((abs(x)-58)/27)**2))
    for row in sections['fall'][:5]:
        for k in row:
            v=V[k]
            # Round the inside of the side locks down behind the ear.
            v.y-=6*exp(-((v.z-1495)/37)**2-((abs(v.x)-67)/20)**2)*np.clip((81-v.y)/30,0,1)
    for i,k in enumerate(base[:10]):
        pair_z=1697+5*sin(pi*i/9)-6*(i/9)**3
        V[k].z=V[ids[k]].z=pair_z
    for v in V:
        x,y,z=v
        v.x*=1-.044*exp(-((z-1733)/23)**2)+.037*exp(-((z-1610)/16)**2)*min(1,max(0,(abs(x)-58)/20))
        if y<-75:v.y+=1.55*exp(-((abs(x)-49)/7)**2-((z-1635)/9)**2)
    jaw=[k for r in rows[19:26] for k in r[2:14] if k is not None]
    fair(jaw+[ids[k] for k in jaw],.39,3)
