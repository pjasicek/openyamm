"""Small anatomical corrections and continuous corner normals."""
from mesh import *

def sculpt():
    byPart={}
    for part,f in zip(parts,F):
        byPart.setdefault(part,set()).update(f)
    # Round off the deltoid and take the tension out of the armpit.
    fair([i for i in byPart['Arm'] if V[i].z>1260],.28,2)
    fair([i for i in byPart['Trousers'] if 450<V[i].z<625],.24)
    fair([i for i in byPart['Face'] if 1538<V[i].z<1608 and 32<abs(V[i].x) and V[i].y<34],.38,4)
    eyes={sign:V[marks['eye' if sign==1 else 'eye_R']].copy() for sign in (-1,1)}
    pupil={}
    for s,k in ((1,'eye'),(-1,'eye_R')):
        ring=sorted(i for i in byPart['Pupil'] if V[i].x*s>0 and i!=marks[k])
        assert len(ring)==24
        pupil.update({i:tau*j/len(ring) for j,i in enumerate(ring)})
    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        s=1 if x>0 else -1
        if z>1500 and y<-30:
            v.y+=3.1*exp(-((y+44)/13)**2-((z-1533)/14)**2-(a/27)**2)
            v.z+=1.6*exp(-((y+44)/13)**2-((z-1533)/14)**2-(a/27)**2)
            # Rounded, slightly forward chin with a distinct underside. Lift the corners of the eyes.
            v.y-=6.9*exp(-((y+61)/13)**2-((z-1536)/8)**2-(a/26)**2)
            v.z-=4.2*exp(-((y+67)/22)**2-((z-1536)/8)**2-(a/25)**2)
            v.z+=1.85*exp(-((z-1628)/10)**2-((a-45)/8)**2)
            v.x-=s*1.9*exp(-((z-1628)/11)**2-((a-45)/9)**2)
            v.y-=3*exp(-((z-1628)/11)**2-((a-45)/8)**2)
            v.y+=2.9*exp(-((z-1627)/10)**2-(a/7)**2)
            v.y-=2*exp(-((a-24)/11)**2-((z-1569)/8)**2)
            v.z+=2.1*exp(-((a-43)/12)**2-((z-1605)/8)**2)
            v.x*=1-.087*exp(-((a-14)/9)**2-((z-1594)/7)**2)
            # Round the iris and bring the upper lid down over it.
            w=exp(-((a-30)/12)**4-((z-1632)/5)**2)
            v.z-=.8*w
            if i in byPart['Pupil']:
                center=eyes[s]
                v.z=center.z-.42
                if i in pupil:
                    v.z+=2.15*sin(pupil[i])
                    v.x=center.x-s*2.15*cos(pupil[i])
            elif i in byPart['Limbus']:
                v.z+=.34+.1*min(1,max(0,(z-1627)/4))
                v.y+=.36*min(1,max(0,(z-1629)/3))
                v.x-=.058*(x-eyes[s].x)
            if i in byPart['Brow']:
                pivot=1639.4+8.8*exp(-((a-37.5)/13)**2)
                v.z+=(pivot-z)*.27
            if i in byPart['Lash']:
                v.y-=.19*exp(-((a-30)/9)**2)
        if i in byPart['Ear']:
            amp=exp(-((z-1589)/9)**2-((y-16)/10)**2)
            v.x-=s*2.7*amp
            v.z+=1.9*amp
            v.x-=s*2.1*exp(-((z-1619)/10)**2-((y-40)/16)**2)
        if i in byPart['Hair']:
            v.x-=s*4.8*exp(-((y-53)/35)**2-((z-1664)/18)**2-((a-78)/12)**2)
            v.x*=1+.038*exp(-((z-1575)/34)**2)
            v.y+=exp(-((z-1545)/118)**2)*min(1,max(0,(y-19)/43))*(6+16*exp(-((a-78)/40)**2))
            v.y-=10*exp(-((z-1673)/41)**2-((y-100)/41)**2)
            # Bring forward the side of the fall, leaving the central surface clear of the nape.
            v.y-=14*exp(-((z-1494)/52)**2-((y-106)/32)**2-((a-76)/32)**2)
        if i in byPart['Vest'] and i in byPart['Skin'] and a<65 and y<-110:
            v.x-=s*4.8*exp(-((z-1329)/20)**2)
        if 1250<z<1500 and i not in byPart['Hair']:
            v.z+=10*exp(-((z-1461)/55)**2-((a-110)/85)**2)
        if 1160<z<1400 and y<0 and a<133:
            v.y-=22*exp(-((z-1280)/68)**2-((a-68)/43)**2-((y+136)/52)**2)
            v.y-=10*exp(-((z-1380)/48)**2-((a-19)/43)**2-((y+65)/52)**2)
        if z<760 and a<270:
            v.y-=8*exp(-((z-565)/62)**2-((y-51)/35)**2)
            v.y-=5.8*exp(-((z-551)/19)**2-((y+61)/30)**2)
            v.y-=6.9*exp(-((z-478)/33)**2-((y-76)/35)**2)
            # Break up the folds under the kneecap and above the ankle.
            f=exp(-((z-560)/71)**2)+.55*exp(-((z-203)/35)**2)
            v.y+=f*2.7*sin(.115*z+.048*a*s)*min(1,abs(y)/48)
            v.z+=f*6.8*sin(.045*a+.014*z+s)*min(1,abs(y)/40)
        if 155<z<978 and 120<a<270:
            # Tension the outer seam over the calf and thigh. Keep the raised crossovers shallow.
            outer=np.interp(z,[155,204,245,285,340,376,410,440,473,508,542,580,620,676,738,815,887,937,978],
                              [234,230,229,231,233,232,228,221,210,197,186,179,174,174,175,172,168,162,156])
            blend=min(1,max(0,(a-outer+18)/11))
            v.x-=s*blend*1.95
            if i in byPart['Cord'] and i not in byPart['Trousers']:
                v.x-=s*blend*1.05
        if 408<z<640 and 73<a<245:
            # Round the silhouette without erasing the compression folds behind the knee.
            front=np.interp(z,[408,465,505,548,580,640],[-33,-39,-46,-62,-71,-81])
            rear=np.interp(z,[408,440,473,515,548,586,640],[114,109,91,65,52,54,67])
            v.y-=.58*(min(0,y-front)+max(0,y-rear))
            if y<-45:
                v.y+=(4*exp(-((z-568)/17)**2)-3.7*exp(-((z-545)/15)**2))*min(1,(-y-45)/16)
        if 1000<z<1350 and a>210:
            v.y-=16*exp(-((z-1214)/105)**2)*min(1,(a-210)/36)
    fair([i for i in byPart['Skin'] if 1330<V[i].z<1475 and V[i].y<0],.26,2)
    fair([i for i in byPart['Hair'] if 1568<V[i].z<1608 and V[i].y>55 and abs(V[i].x)>64],.29,1)
    # Let the upper eyelets follow the chest while the underarm seam stays below the arm.
    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        if 1020<z<1490 and y<0 and a<170:
            weight=min(1.,-y/103.)*exp(-(a/123)**4)
            lift=np.interp(z,[1020,1085,1140,1200,1260,1310,1390,1490],[0,2,21,36,51,38,10,0])
            v.z+=weight*lift
            v.y+=weight*(6*exp(-((z-1140)/50)**2)+10*exp(-((z-1260)/43)**2))
            v.x*=1+.20*weight*exp(-((z-1260)/85)**2)
    # Blend the sides of the boot into a short upright toe box.
    for i in byPart['Boot']|byPart['Sole']:
        v=V[i]
        v.y-=min(1,max(0,(-v.y-85)/44))*np.interp(v.z,[0,7,13,28,40,58],[0,0,7,19,10,0])
        if v.z>1 and v.y<-90:
            v.z+=min(1,(-v.y-90)/50)*np.interp(v.z,[0,7,13,28,49],[0,2,6,6,0])
    for i in byPart['Trousers']|byPart['Cord']|byPart['Seam']:
        v=V[i]
        x,y,z=v
        if 160<z<580:
            front=np.interp(z,[160,187,209,241,305,369,430,480,510,540,580],[-20,-20,-18,-17,-21,-29,-35,-42,-51,-61,-67])
            back=np.interp(z,[160,187,209,241,305,369,430,480,510,540,580],[79,80,84,91,103,114,106,82,65,52,47])
            w=min(1,(z-160)/21,(580-z)/33)
            v.y-=w*(max(0,y-back+6)*.52+min(0,y-front-6)*.53)
    for i in byPart['Skin']&byPart['Vest']:
        v=V[i]
        if v.y<-100 and abs(v.x)<60:
            v.x+=np.sign(v.x)*np.interp(v.z,[1310,1316,1335,1364,1375],[0,-3,3.8,2,0])
    # The two pieces of the brow ridge melt into the glabella.
    fair([i for i in byPart['Face'] if 1637<V[i].z<1672 and abs(V[i].x)<45],.31,2)
    for i in byPart['Face']|byPart['Brow']:
        v=V[i]
        x,y,z=v
        a=abs(x)
        if y>-48: continue
        if i in byPart['Brow']:
            v.z+=(1641-z)*.64*exp(-((a-13)/8)**2)
            v.x-=np.sign(x)*1.03*exp(-((a-13)/5)**2)
        v.y+=.86*(-89.8+.010*a*a-y)*exp(-((z-1646)/11)**2-(a/23)**4)
    fair([i for i in byPart['Face'] if 1597<V[i].z<1623 and 25<abs(V[i].x)<56 and V[i].y<-30],.35,2)
    # Ease the ledge where the hair passes behind the rim of the ear.
    for i in byPart['Hair']:
        v=V[i]
        x,y,z=v
        if 1548<z<1692 and abs(x)>50:
            w=min(1,(abs(x)-50)/15)
            v.x+=np.sign(x)*w*(5.2*exp(-((y-69)/24)**2-((z-1618)/34)**2)
                -4.8*exp(-((y-64)/16)**2-((z-1586)/10)**2)
                -3.1*exp(-((y-6)/34)**2-((z-1664)/13)**2))
    for i in byPart['Hair']:
        v=V[i]
        if 1563<v.z<1576 and 72<abs(v.x)<76 and 52<v.y<58:
            v.x-=np.sign(v.x)*2.1
            v.y-=.8
    fair([i for i in byPart['Hair'] if 1570<V[i].z<1604 and V[i].y>55 and abs(V[i].x)>65],.36,2)

def condition(ids):
    # Choose the better diagonal in narrow quads. Keep the broad quads editable.
    def quality(f):
        a,b,c,d=(V[i] for i in f)
        n=(b-a).cross(c-a)
        m=(c-a).cross(d-a)
        if n.dot(m)<=0: return 0
        return min(n.length/max((b-a).length_squared,(c-a).length_squared,(c-b).length_squared),
                   m.length/max((d-a).length_squared,(c-a).length_squared,(c-d).length_squared))
    triples=[]
    faces=[]
    names=[]
    for f,mat in zip(F,parts):
        if len(f)==4:
            g=f[1:]+f[:1]
            u,w=quality(f),quality(g)
            if w>u: f=g
            a,b,c,d=f
            tri=[(a,b,c),(a,c,d)]
            keep=min(u,w)>.128 and mat!='Hair'
            faces.extend([f] if keep else tri)
            names.extend([mat] if keep else [mat,mat])
            triples.extend(tri)
        else:
            triples.append(f)
            faces.append(f)
            names.append(mat)
    F[:],parts[:]=faces,names
    # Push apart the closest vertex/edge pairs with symmetric displacements.
    mirror=np.arange(len(V))
    for a,b in ids.items(): mirror[a],mirror[b]=b,a
    q=np.array(V,dtype=float)
    fixed=q[:,2]<.1
    t=np.array(triples)
    for it in range(50):
        p=q[t]
        side=np.roll(p,-1,axis=1)-p
        k=(side*side).sum(2).argmax(1)
        a,b,c=t[np.arange(len(t))[:,None],(k[:,None]+np.arange(3))%3].T
        u=q[b]-q[a]
        l=np.linalg.norm(u,axis=1,keepdims=True)
        w=q[c]-q[a]
        r=(w*u).sum(1,keepdims=True)/(l*l)
        h=w-u*r
        step=h*np.clip(l/(10.8*np.linalg.norm(h,axis=1,keepdims=True))-1,0.,1.)*.32
        move=np.zeros_like(q)
        for j,d in ((c,step),(a,step*(r-1)),(b,-step*r)):
            np.add.at(move,j,d)
        move[fixed,2]=0
        q+=.5*(move+move[mirror]*[-1,1,1])
        if it==1: t=t[np.any(np.linalg.norm(move[t],axis=2)>.00001,axis=1)]
    V[:]=[Vector(v) for v in q]
    return mirror

def shade(me):
    # Relax normals inside each smooth region. Never interpolate across the lid or lip creases.
    neighbors=[set() for _ in V]
    for f in F:
        for i,j in zip(f,f[1:]+f[:1]):
            neighbors[i].add(j)
            neighbors[j].add(i)
    fixed={i for e in creases for i in e}
    hair={i for f,n in zip(F,parts) if n=='Hair' for i in f}
    soft={i for f,n in zip(F,parts) if n in ('Hair','Face','Brow','Neck','Arm','Skin','Trousers','Vest') for i in f}
    soft=soft-fixed
    normals=[c.vector.copy() for c in me.corner_normals]
    lookup={l.vertex_index:n for l,n in zip(me.loops,normals)}
    for _ in range(3):
        q=lookup.copy()
        for i in soft:
            x,y,z=V[i]
            w=.73 if i in hair or (1500<z and (abs(x)>33 or 1637<z<1672)) else .34
            ring=[lookup[k] for k in neighbors[i] if k in soft and lookup[k].dot(lookup[i])>.4]
            if ring:
                q[i]=lookup[i].lerp(sum(ring,Vector())/len(ring),w).normalized()
        lookup=q
    for i in hair:
        if i not in soft: continue
        x,y,z=V[i]
        n=lookup[i]
        # Comb normals continuously from the part around the ears, then down along the hair.
        a=abs(x)
        d=1750-z
        f=min(1,max(0,(d-87)/65))
        if y>65: f=min(1,max(0,(d-22)/79))
        phase=.105*(y-.007*x*x-.54*d)
        t=Vector((-.014*x,1,.54))
        h=t*.28*sin(phase)*(1-f)*min(1,a/12)
        h.x-=.22*exp(-(a/12)**2)*min(1,a/4)*(1-f)*(1 if x>0 else -1)
        h.x+=f*(.235*sin(.181*x+.7*sin(.026*d))+.083*sin(.104*x-.01*d))
        lookup[i]=(n+h-n*n.dot(h)).normalized()
    # Vary tension on either leg. Follow the sewn diagonal fold crests.
    cloth={i for f,n in zip(F,parts) if n=='Trousers' for i in f}
    for i in cloth & soft:
        x,y,z=V[i]
        n=lookup[i]
        w=.31*exp(-((z-553)/67)**2)+.18*exp(-((z-871)/66)**2)+.27*exp(-((z-202)/33)**2)
        a=.49 if x>0 else -.42
        h=Vector((a,0,1))*w*sin(.116*(z+a*x)+.016*y)
        lookup[i]=(n+h-n*n.dot(h)).normalized()
    for loop,n in zip(me.loops,normals):
        i=loop.vertex_index
        if i in soft: n[:]=lookup[i]
        v=V[i]
        if v.x==0 and v.z>1360:
            n.x=0
            n.normalize()
    me.normals_split_custom_set(normals)
    me.update()
