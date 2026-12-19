"""One garment and figure surface. The turned hem returns into the trouser fork."""
from mesh import *

throat=[]
def band(a,b,name,positions=(),radius=8):
    for i in range(len(a)):
        j=(i+1)%len(a)
        panel=[a[i],a[j],b[j],b[i]]
        if i not in positions:
            face(name,*panel)
            continue
        p,q,r,s=[V[k] for k in panel]
        center=(p+q+r+s)/4
        u=(q-p+r-s).normalized()
        n=u.cross(s-p+r-q).normalized()
        if n.dot(center-(sum((V[k] for k in a+b),Vector())/(2*len(a))))<0:n=-n
        w=(s-p+r-q)
        w=(w-u*u.dot(w)).normalized()
        rim=[xyz(center+radius*(u*cos(t)+w*sin(t))) for t in (tau*i/6-2*pi/3 for i in range(6))]
        join(panel,rim,name,True)
        sharp(rim,True)
        top=[xyz(center+n*radius*.63+radius*.62*(u*cos(t)+w*sin(t))) for t in (tau*i/4-3*pi/4 for i in range(4))]
        join(rim,top,'Brass',True)
        face('Brass',*top)

def oval(n,w,front,back,z,p=1,offset=0):
    def point(a):
        u,c=sin(a+offset),cos(a+offset)
        return w*np.sign(u)*abs(u)**p,(back-front)/2-(back+front)/2*np.sign(c)*abs(c)**p,z
    return ring(n,point)

def torso(neck):
    prev=neck
    for j in range(1,4):
        row=[]
        for i in range(32):
            a=tau*i/32
            s,c=sin(a),cos(a)
            d=240+13*c+20*max(0,c)**2
            v=Vector(((55+4*(j/3)**2)*s,-5-57*c,1650-d))
            v.y-=max(0,c)*(3*exp(-((d-248)/12)**2)+10*max(0,c)**2)
            v.y+=3*exp(-((abs(s)-.6)/.19)**2)*max(0,c)
            v=V[neck[round(i*44/32)]].lerp(v,j/3)
            v.x+=np.sign(v.x)*2.1*sin(pi*j/3)*s*s
            row.append(xyz(v))
        throat.append(row)
        join(prev,row,'Neck',True)
        prev=row
    fair(throat[0]+throat[1],.28,2)
    sharp(prev,True)
    inner=ring(28,lambda a:(68*sin(a),-6-77*cos(a),1414-12*cos(a)-22*max(0,cos(a))**2))
    outer=ring(28,lambda a:(103*sin(a),-5-95*cos(a),1405-20*cos(a)-32*max(0,cos(a))**2))
    join(prev,inner,'Binding',True)
    sharp(inner,True)
    band(inner,outer,'Collar',range(0,28,2),7.8)
    sharp(outer,True)
    start,first=len(V),len(F)
    prev=outer[:15]
    yoke=[xyz((x,y,z)) for x,y,z in [(0,-130,1210),(44,-130,1210),(87,-121,1210),
        (126,-100,1210),(150,-71,1210),(159,-65,1274),(171,-47,1323),(178,-21,1354),
        (181,11,1366),(178,45,1352),(171,77,1324),(159,98,1272),(150,104,1210),
        (126,116,1210),(87,124,1210),(44,130,1210),(0,132,1210)]]
    rim=[V[outer[round(i*14/16)]] for i in range(17)]
    for t in (.35,.69):
        row=[]
        for i,k in enumerate(yoke):
            v=rim[i].lerp(V[k],t)
            v.y-=cos(i*pi/16)*sin(pi*t)*11
            v.z+=sin(t*pi)*(5+4*sin(i*pi/16))
            row.append(xyz(v))
        join(prev,row,'Tunic')
        prev=row
    join(prev,yoke,'Tunic')
    fair(row[1:-1],.38,2)
    chest=oval(32,162,136,127,1160,.94)[:17]
    del V[-15:]
    for i,k in enumerate(chest[4:13]):
        V[k].z+=46*sin(pi*i/8)
        V[k].x-=13*sin(pi*i/8)
    join(yoke[:5],chest[:5],'Tunic')
    join(yoke[-5:],chest[-5:],'Tunic')
    hole=yoke[8:13]+chest[12:3:-1]+yoke[4:8]
    fair(yoke[1:-1]+chest[1:-1],.18)
    ids=mirror(start,first,{k:outer[-i] for i,k in enumerate(outer)})
    prev=chest+[ids[k] for k in chest[-2:0:-1]]
    for z,x,f,b in [(1114,150,136,110),(1071,148,132,106),(1047,151,131,109),(1029,137,123,100),
                    (1028,142,128,105),(989,142,128,105),(987,137,123,100)]:
        row=oval(20 if z in (1029,987) else 32,x,f,b,z,.94)
        if z>1030:
            for i,k in enumerate(row):
                a=tau*i/32
                q=sin(9*a+z*.035)*(7 if z<1100 else 3)+3*cos(12*a-z*.027)
                V[k]+=Vector((sin(a)*q,-cos(a)*q,3*sin(a*7)))
        if z==989:
            band(prev,row,'Belt',[4,7,9,12,15,17,20,23,25,28],8.3)
            buckle(prev,row)
        else:
            join(prev,row,'Belt' if z<=1028 else 'Tunic',True)
        if z<=1029:sharp(row,True)
        prev=row
    # The collar rests low over the sternum. Ease the cloth in above the chest.
    for v in V[throat[0][0]:]:
        x,y,z=v
        if y<-14 and z>1100:
            w=np.clip((-y-14)/60,0,1)*exp(-(x/94)**4)
            v.y+=w*14*exp(-((z-1287)/95)**2)
            v.z-=w*11*exp(-((z-1368)/39)**2)
    return hole,[ids[i] for i in hole],prev

def buckle(top,bot):
    # The frame stands proud of the leather, with an inset under the tongue.
    for j in reversed(range(len(F))):
        if parts[j]=='Belt' and set(F[j])<={*top[-1:],*top[:2],*bot[-1:],*bot[:2]}:
            F.pop(j)
            parts.pop(j)
    prev=[top[-1],top[0],top[1],bot[1],bot[0],bot[-1]]
    for w,h,y in [(23,18,-129),(23,18,-135),(18,13,-135),(18,13,-129)]:
        row=[xyz((w*x,y,1008.5+h*z)) for x,z in [(-1,1),(0,1),(1,1),(1,-1),(0,-1),(-1,-1)]]
        join(prev,row,'Belt' if prev[0]==top[-1] else 'Steel',True)
        sharp(row,True)
        prev=row
    # Tongue set into the inner left edge of the frame.
    a=[xyz((x,-129,1008.5+z)) for x,z in [(-16,3),(-4,3),(-4,-3),(-16,-3)]]
    face('Belt',row[0],row[1],a[1],a[0])
    face('Belt',row[5],row[4],a[2],a[3])
    face('Belt',row[1],row[4],a[2],a[1])
    face('Belt',row[1],row[2],row[3],row[4])
    b=[xyz((x,-136,1008.5+z)) for x,z in [(-16,2),(-5,2),(-5,-2),(-16,-2)]]
    join(a,b,'Steel',True)
    face('Steel',*b)
    face('Steel',row[5],row[0],a[0],a[3])
    # A folded strap on the wearer's left, with through holes.
    def p(x,y,z):
        return xyz((101+.77*x+.64*y+.215*(1009-z),-100+.64*x-.77*y-.051*(1009-z),z))
    prev=None
    for j,z in enumerate([1021,1033,1033,1021,991,971,950,929,908,887,866,845,810,794]):
        if j==5:continue
        thick=[4,10,19,23,20,16,16,16,17,18,20,24,31,34][j]
        w=[13,14,15,16,15,14,14,14,14,14,14,14,14,2][j]
        row=[p(x*w,thick+(-t if j==0 else -.55*t if j==1 else .55*t if j==2 else t),z+(1 if j in (1,2) else 0)*t)
             for x,t in [(-1,0),(1,0),(1,4),(-1,4)]]
        if prev is None:face('Strap',*row)
        elif 7<=j<=10:
            rings=[]
            for a,b,t in [(0,1,0),(3,2,4)]:
                rim=[p(3.2*cos(u),thick+t-.5*(thick-last),z+10.5+3.2*sin(u))
                     for u in (5*pi/6-i*pi/3 for i in range(6))]
                join([prev[a],prev[b],row[b],row[a]],rim,'Strap',True)
                sharp(rim,True)
                rings.append(rim)
            join(*rings,'Hole',True)
            for a,b in [(0,3),(1,2)]:face('Strap',prev[a],prev[b],row[b],row[a])
        else:join(prev,row,'Strap',True)
        for k in range(4):
            if prev:sharp([prev[k],row[k]])
        prev=row
        last=thick
    face('Strap',*prev)

def legs(waist):
    prev=waist
    for z,w,f,b in [(944,153,129,114),(843,178,134,131),(740,194,142,137)]:
        row=oval(32,w,f,b,z,.94,pi/60 if z==740 else 0)
        for i,k in enumerate(row):
            a=tau*i/32
            q={944:11,843:8,740:1.6}[z]*(sin(7*a+.0024*z+.31*cos(3*a))+.26*cos(4*a-.008*z))
            q*=1-.8*exp(-((a-.83)/.31)**2)
            V[k]+=Vector((sin(a)*q,-cos(a)*q,3.8*cos(6*a+.4)))
            if z==740:V[k].z+=5*sin(3*a+.51)
        join(prev,row,'Skirt',True)
        prev=row
    inner=[xyz((V[k].x*.974,V[k].y*.965,V[k].z+.5)) for k in prev]
    sharp(prev,True)
    sharp(inner,True)
    for i in range(0,32,2):
        j=i+1
        face('Binding',prev[j],prev[(j+1)%32],inner[(j+1)%32],inner[j])
        root=[prev[i],prev[j],inner[j],inner[i]]
        drop=65+3*sin(i*.61)+1.8*cos(i*1.56)
        end=[xyz((V[k].x*1.047,V[k].y*1.039,V[k].z-drop)) for k in root]
        # The two centre tabs sit either side of the fork, each resting on its own thigh.
        for k in end:
            v=V[k]
            d=abs(v.x)
            v.x+=np.sign(v.x)*max(0,32-d)+np.sign(v.x)*7*np.clip(1-abs(d-59)/28,0,1)
            v.y-=np.sign(v.y)*np.interp(d,[0,24,65,112],[25,23,14,2])
        for k in range(4):sharp([root[k],end[k]])
        sharp(end,True)
        face('Skirt',root[0],root[1],end[1],end[0])
        join(root[1:]+root[:1],end[1:]+end[:1],'Binding')
        face('Binding',*end)
    # A recessed fork, closed all the way to the inner hem.
    seam=[xyz((0,y,784+9*cos(.018*y))) for y in (95,52,10,-32,-78,-104)]
    sharp([inner[16],*seam,inner[0]])
    for side in [1,-1]:
        prev=[inner[side*i] for i in range(17)]+seam
        for z,x,w,cy,ry in [(715,90,81,1,100),(655,95,79,0,90),(583,101,69,2,74),
                              (542,105,63,2,69),(516,108,61,5,68),(489,111,59,10,65),
                              (465,115,58,17,62),(430,119,60,29,60),(366,126,64,43,66),
                              (301,132,57,51,62),(222,139,43,54,53),(193,141,42,52,51),
                              (172,142,43,51,50),(144,143,40,51,49)]:
            row=[]
            for i in range(14):
                a=tau*i/14
                u,c=sin(a),cos(a)
                dz=4*sin(3*a+.02*z+side)
                q=1.6*sin(5*a+.014*z)+1.3*cos(3*a+.031*z)
                if z>640:
                    q+=3.8*sin(3*a+.028*z+side)*max(0,c)
                    dz+=17*u
                if 410<z<580:
                    dz+=u*(15+4*side)-6*c*side
                    q+=(1.2+9*max(0,-c)**1.25)*cos((z-445)*.112-1.42*u+side*.91)
                if z<=225:
                    dz+=(9+side*5)*u-6*c
                    q+=6.5*cos(2.1*u-.135*z+side*1.1)+1.6*cos(3*a+.035*z)
                if z<=157:dz=-8*c;q*=.12
                y=cy-(ry+q)*c
                if z==655:y-=10*c*np.clip(-u*2,0,1)
                row.append(xyz((side*(x+(w+q)*u-(y-51)*.17*max(0,(225-z)/90)),y,z+dz)))
            if z==715:
                join(prev[:9],row[:5],'Lining')
                join(prev[8:17],row[4:8],'Lining')
                join(prev[16:]+prev[:1],row[7:]+row[:1],'Lining')
            else:join(prev,row,'Trousers',True)
            prev=row
        sharp(prev,True)
        shoe(prev,side)

def shoe(prev,side):
    for z,w,f,b,tag in [(140,49,6,109,'Lining'),(121,48,8,109,'Shoe'),
                        (91,47,38,116,'Shoe'),(60,51,118,116,'Shoe'),(37,54,157,117,'Shoe'),
                        (16,55,168,117,'Shoe'),(14,56,169,118,'Sole'),(6,56,169,118,'Sole')]:
        row=[]
        for i in range(16 if z>71 else 20):
            a=tau*i/(16 if z>71 else 20)
            u=sin(a)
            k=cos(a)
            y=(b-f)/2-((b+f)/2)*np.sign(k)*abs(k)**.75
            if y<-112:y+=14*((-y-112)/63)**1.6
            x=143-(y-52)*.19+w*u*(1+.32*abs(k)**2+.06*k+.32*max(0,k)**6)
            h=z
            if z>70:h-=8*k
            x-=(14 if z<=91 else 0)*u*exp(-((y-26)/55)**2)
            if z==91:h-=13*max(0,k)
            if z==60:h-=10*max(0,k)
            if z<=37:
                h+=3*max(k,0)**10
                h-=6*min(1,max(0,-y/70))
                h+=9*min(1,max(0,(y+35)/83))
            row.append(xyz((side*x,y,h)))
        if z in (121,91,14,6):sharp(prev,True)
        join(prev,row,"Turn" if z==121 else tag,True)
        prev=row
    sharp(prev,True)
    # The heel shares the rear half of the outsole. Only the heel and forefoot bear weight.
    fore=prev[-6:]+prev[:7]
    rear=prev[6:-5]
    cap(fore,'Sole')
    heel=[xyz((*V[i][:2],0)) for i in rear]
    join(rear,heel,'Sole',True)
    sharp(heel,True)
    sharp([rear[0],rear[-1]])
    cap(heel,'Sole')
