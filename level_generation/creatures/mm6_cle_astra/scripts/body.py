from mesh import *
throat=[]
def throat_to_collar(neck):
    prev=neck
    for z,w,f,b,y in [(1500,61,60,60,-14),(1483,63,61,60,-11),(1460,64,63,61,-10),(1430,76,71,72,-6)]:
        row=ring(24,lambda a:(w*sin(a),y-(f if cos(a)>0 else b)*cos(a),z-4*cos(a)))
        join(prev,row,'Neck',True)
        throat.append(row)
        prev=row
    return prev

def torso(neck):
    prev=throat_to_collar(neck)
    chest=[]
    for j,(z,x,b,f) in enumerate([(1381,174,86,87),(1336,188,105,110),(1282,181,116,132),
                              (1216,169,114,162),(1148,151,107,152),(1112,159,115,154),
                              (1085,153,104,127),(1069,143,114,125),(1034,146,115,128),(987,148,106,119),
                              (907,170,114,111),(829,175,112,98)]):
        row=[]
        for i in range(20):
            if j in (1,2) and i%10 in (4,5,6):
                row.append(None)
                continue
            a=i*pi/10
            p=sin(a)
            c=cos(a)
            q=sin(7*a+.021*z)*np.interp(j,[0,3,5,6,7,9,11],[0,2,6,5,0,0,0])
            row.append(xyz(((x+q)*p,-((f if c>0 else b)+q)*c,z+(0 if j>=7 else 5)*sin(3*a)*sin(j*.8)**2
                            -abs(p)**4*23*(j==3))))
        if j in (1,2,3):
            for m in (0,10):
                arc=[(m+k)%20 for k in range(-3,4)]
                join([prev[k] for k in arc],[row[k] for k in arc],'Tunic')
        else:
            join(prev,row,'Tunic' if j<9 else 'Trousers',True)
        chest.append(row)
        prev=row
    a,b,c,d=chest[:4]
    left=a[5:8]+[b[7],c[7]]+d[7:2:-1]+[c[3],b[3]]+a[3:5]
    right=a[15:12:-1]+[b[13],c[13]]+d[13:18]+[c[17],b[17]]+a[17:15:-1]
    return left,right,prev

leg=[]
def legs(waist):
    start,first=len(V),len(F)
    crotch=[xyz((0,y,788+abs(y)*.15)) for y in [79,33,-20,-76]]
    prev=waist[:11]+crotch
    for z,x,w,f,b in [(760,96,81,94,102),(612,119,71,88,82),(552,130,65,84,76),
                      (511,136,58,79,67),(482,140,55,72,70),(452,144,60,56,89),
                      (420,150,65,56,104),(363,157,68,42,118),(280,166,55,23,100),
                      (225,171,47,19,92),(202,173,52,24,92),(180,175,46,16,87),(169,176,46,16,89)]:
        row=[]
        for i in range(12):
            a=tau*i/12
            k=cos(a)
            u=sin(a)
            crease=0 if z==171 else exp(-((z-485)/58)**2)+exp(-((z-207)/34)**2)
            q=crease*(10*cos(.118*z+2.28*u)+2*cos(3*a+.051*z))
            row.append(xyz((x+(w+q)*u,(b-f)/2-((f+b)/2+q)*k,z+(12*u-6*k)*crease)))
        if z==760:
            join(prev[:6],row[:4],'Trousers')
            join(prev[5:11],row[3:7],'Trousers')
            join(prev[10:]+prev[:1],row[6:]+row[:1],'Trousers')
        else: join(prev,row,'Trousers',True)
        leg.append(row)
        prev=row
    sharp(prev,True)
    shoe(prev)
    for v in V[start:]:
        v.y-=28*min(1,max(0,(560-v.z)/355))
    ids=mirror(start,first,{i:waist[-k] for k,i in enumerate(waist)})
    for k,j in ids.items():
        x,y,z=V[j]
        if 160<z<580:
            V[j].y+=exp(-((z-490)/52)**2)*7*sin(z*.102+x*.038)
            V[j].z+=exp(-((z-202)/32)**2)*5*sin(x*.05)

def shoe(prev):
    for z,w,f,b,tag in [(159,47,19,93,'Binding'),(138,48,22,93,'Shoe'),(116,43,26,92,'Shoe'),
                        (95,49,51,105,'Shoe'),(66,51,82,109,'Shoe'),(48,55,141,109,'Shoe'),(37,56,163,109,'Shoe'),
                        (19,58,170,109,'Shoe'),(14,60,174,111,'Sole'),(5,60,174,111,'Sole')]:
        row=[]
        n=12 if z>80 else 16
        for i in range(n):
            a=tau*i/n
            u,k=sin(a),cos(a)
            y=(b-f)/2-((b+f)/2)*np.sign(k)*abs(k)**.8
            x=176-(y-38)*.176+w*u*(1+.59*k*k+.09*k)-13*u*exp(-((y-1)/49)**2)
            h=z
            if 90<=z<160:h+=8*u-6*k+3*sin(.17*z+2*a)
            if z==66:h-=9*max(0,k)
            if z==48:h-=4*max(0,k)
            if z<=19:
                h+=5*max(k,0)**10
                h-=5*min(1,max(0,-y/68))
                h+=12*min(1,max(0,(y+31)/72))
            row.append(xyz((x,y,h)))
        if z in (137,14,5):sharp(prev,True)
        join(prev,row,tag,True)
        prev=row
    sharp(prev,True)
    fore=prev[-5:]+prev[:6]
    rear=prev[5:-4]
    def sole(r):
        center=xyz(sum((V[k] for k in r),Vector())/len(r))
        for i,k in enumerate(r):face('Sole',r[i-1],k,center)
    sole(fore)
    heel=[xyz((*V[i][:2],0)) for i in rear]
    join(rear,heel,'Sole',True)
    sharp(heel,True)
    sharp([rear[0],rear[-1]])
    sole(heel)
