"""Final modelling pass on the welded head. Dimensions in mm."""
from mesh import *

def sculpt_locks(rows,ids,front,back,low):
    hair={i for name,f in zip(parts,F) if name=='Hair' for i in f}
    beard={i for name,f in zip(parts,F) if name=='Beard' for i in f}
    skin={i for name,f in zip(parts,F) if name=='Face' for i in f}
    # The upper helix disappears under a swept side lock. Carry it into the sideburn.
    for j,(f,t) in enumerate(zip(F,parts)):
        pos=sum((V[k] for k in f),Vector())/len(f)
        x,y,z=pos
        d=1800-z
        if t=='Face' and abs(x)>64 and d>123 and y>-61:parts[j]='Hair' if d<140 else 'Beard'
        if t=='Face' and y<-88 and d>162 and abs(x)<36:parts[j]='Beard'
        if t=='Lip' and abs(x)>24:parts[j]='Beard'
        if t=='Beard' and y<-117 and d<161.8 and abs(x)<18:parts[j]='Face'
    # Helix surrounds a recessed scapha, antihelix and a broad bowl. Round the lobe.
    for j in range(6):
        for i in range(16):
            k=marks['concha']-96+16*j+i
            for u in [k,ids[k]]:
                v=V[u]
                a=np.sign(v.x)
                v.x+=a*([0,0.6,1,-1.1,2.1,-.8][j]+(1.4 if i in (0,1,2,3) and j==4 else 0))
                v.y+=(v.y+14)*.035+1.6
                v.z-=1.1*max(0,(142-(1800-v.z))/23)
                v.z-=(1.5 if i in (5,6,7) else 0)
    for k in (marks['concha'],ids[marks['concha']]):
        V[k].x*=.93
        V[k].y+=3
    # Flatten the roll just behind the hairline, bring the temple forward.
    for k in hair|skin:
        v=V[k]
        x,y,z=v
        d=1800-z
        if y>-22 or d>144:continue
        w=exp(-((d-94)/36)**4)*np.clip((abs(x)-54)/19,0,1)*np.clip((-y-20)/15,0,1)
        limit=76-0.0076*(y+36)**2+1.5*np.clip((110-d)/20,0,1)
        v.x+=np.sign(x)*(limit-abs(x))*.88*w
        if d<82 and y<-100:v.y+=.75*exp(-((d-63)/8)**2-(x/23)**2)
    fair([k for k in hair if 52<abs(V[k].x) and V[k].y<-34 and 1668<V[k].z<1745],.33,3)
    # Follow the locks through the crown and curl the ends in towards the nape.
    for k in hair:
        v=V[k]
        x,y,z=v
        d=1800-z
        t=np.clip((y-1)/49,0,1)*np.clip((d-176)/58,0,1)
        # Longer central lengths with nine unequal tips. The neck loop stays inside the hair.
        fade=np.clip((y-33)/31,0,1)
        v.z-=t*(10+5.3*cos(.236*x+.51*sin(.06*x))+2*sin(.16*x))*fade
        v.x*=1-.14*t*np.clip((d-201)/53,0,1)
        v.y+=1*t
        if k in skin:continue
        w=flow(x,y+8,d)[0]
        n=Vector((x,y+20,max(-10,99-d))).normalized()
        v+=n*w*np.clip((abs(d-139)+abs(y)-27)/40,0,1)*(2.45*np.clip((d-5)/26,0,1)*np.clip((y+108)/62,0,1))
    # Place the cheek boundary along one smooth curve continuing from the sideburn.
    for _ in range(3):
        tags={}
        for f,t in zip(F,parts):
            for i,j in zip(f,f[1:]+f[:1]):
                tags.setdefault(tuple(sorted((i,j))),set()).add(t)
        line={}
        for (i,j),tags in tags.items():
            if tags=={'Face','Beard'}:
                line.setdefault(i,[]).append(j)
                line.setdefault(j,[]).append(i)
        new={}
        for i,adj in line.items():
            x,y,z=V[i]
            if len(adj)==2 and 23<abs(x)<73 and 1600<z<1660:
                new[i]=V[i].lerp((V[adj[0]]+V[adj[1]])*.5,.41)
        for i,v in new.items():V[i]=v
    # Give the lower beard lateral depth as well as length. Round the return underneath.
    for k in beard:
        v=V[k]
        x,y,z=v
        d=1800-z
        f=exp(-((d-224)/45)**2)
        v.x*=1+.041*f
        v.y-=f*7*exp(-((abs(x)-44)/23)**2)*np.clip((-y-40)/40,0,1)
        v.z-=f*4.3*(abs(x)/68)**2
        w=cos(.247*x*(1+.0018*(d-195))+.42*sin(.096*d+.032*x))
        v+=Vector((x,y+12,200-d)).normalized()*1.8*w*exp(-((d-216)/36)**2)
    for row,depth,d in [(rows[22],151.8,234),(rows[23],149.8,248),(rows[24],138,264.5),
                         (list(range(marks['chin'],marks['chin']+15)),120,273)]:
        for i in row:
            for k in {i,ids[i]}:
                v=V[k]
                g=exp(-(v.x/40)**4)
                v.y+=( -depth+.0098*v.x*v.x-v.y)*g
                v.z+=(1800-d+.006*v.x*v.x-v.z)*g
    # Full nose tip with a distinct rounded wing and a short columella.
    for k in range(len(V)):
        v=V[k]
        x,y,z=v
        d=1800-z
        if y>-102:continue
        if 110<d<165:
            v.y+=1.38*exp(-((d-155)/7.6)**2-(x/5.4)**2)
            v.y+=1.7*exp(-((d-113)/4)**2-(x/6)**2)
            v.y-=2.2*exp(-((d-149)/8)**2-((abs(x)-7)/3.3)**2)
            v.y-=1*exp(-((d-154)/6)**2-((abs(x)-18)/5.5)**2)
            v.z+=1.65*exp(-((d-160)/5)**2-((abs(x)-12)/6)**2)
        if 165<d<211:
            v.y-=np.interp(d,[165,171,177,181,183,187,192,198,210],[0,1,.2,5.3,4,1.3,4,4.2,0])*exp(-(x/22)**4)
            v.y-=2.8*exp(-((d-178)/9)**2-((abs(x)-20)/11)**2)
            v.z-=1.4*exp(-((d-175)/5)**2-(x/20)**4)

    # Pin the inward turn of the nape under the swept locks.
    for j,k in enumerate(back[-3:]):
        for i in {k,ids[k]}:
            V[i].y-=10
            V[i].z+=2
    for i in [marks['alar'],marks['alar_R'],marks['wing'],marks['wing_R']]:
        V[i].y+=1.3
    for v in V:
        x,y,z=v
        d=1800-z
        if y<-100 and 164<d<218:
            v.y+=1.45*exp(-((d-175)/5)**2)+1.4*exp(-((d-201)/12)**2)
        v.x*=1+.03*exp(-((d-92)/72)**2)*np.clip((y+64)/56,0,1)

    for i in rows[25][:5]:
        for k in {i,ids[i]}:
            V[k].y-=2.2
    for v in V:
        x,y,z=v
        v.x*=1-.016*exp(-((z-1565)/49)**2)*np.clip((y-10)/40,0,1)
    for k in (marks['helix'],marks['helix_R']):V[k].z-=.9

    for i in hair:
        v=V[i]
        x,y,z=v
        v.x*=1+.067*exp(-((z-1620)/66)**4)*np.clip((y-1)/35,0,1)-.036*exp(-((z-1753)/25)**2)
    for k in (marks['helix'],marks['helix_R']):
        V[k].x*=.991
    for v in V:
        if v.y<-120:
            v.y-=.53*exp(-((v.z-1619)/3)**2)
            v.y-=.7*exp(-((v.z-1637)/2)**2)

    for i in [marks['corner'],marks['corner_R']]:
        V[i].z-=1.3
        V[i].y+=.74

    # Separate the short return rings at the centre of the nape.
    for j,k in enumerate(low):
        v=V[k+7]
        v.y=55-3*j
        v.z=1557-4*j
    for v in V:
        x,y,z=v
        t=exp(-(x/33)**4-((y-65)/24)**4-((z-1535)/34)**4)
        v.z+=4*t
        v.y-=5*t
