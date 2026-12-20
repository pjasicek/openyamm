from mesh import *

def skirt(waist):
    prev=waist
    slit=None
    seams=[]
    # One continuous lining. The two turned slit edges meet the exposed petticoat.
    for z,rx,ry,c,amp,half,n in [(998,152,134,0,9,7,28),(934,186,149,1,24,11,48),
        (813,213,156,5,25,17,48),(667,240,171,9,27,32,48),(517,275,206,16,32,61,60),
        (375,319,250,26,38,92,60),(234,362,294,34,42,124,60)]:
        row=[]
        t=(1040-z)/800
        def contour(u):
            a=np.arcsin(half/rx)
            angle=a+(tau-2*a)*u
            phase=12*tau*u+.42*sin(3*angle+2*t)+.47*sin(5*angle-1.6*t)+.58*(1-t)*cos(angle)
            groove=amp*(.5-.5*cos(phase))*sin(min(1,u*22,(1-u)*22)*pi/2)**2*(1+.055*sin(5*angle+1))
            lift=t**2*(10*sin(3*angle)+8*sin(5*angle+1)+4*cos(phase)+30*max(0,cos(angle))**6)
            if u in (0,1):groove=0
            return ((rx-groove)*sin(angle),c-(ry-groove)*cos(angle),
                    z+lift-.19*rx*sin(angle)*(1-t)**9)
        if z==234:
            # Spend extra corners only along the visible scalloped edge. Parameterise by
            # both accumulated length and curvature to keep the flanks and peaks smooth.
            u=np.linspace(0,1,3601)
            p=np.array([contour(q) for q in u])
            tangent=np.gradient(p,axis=0)
            step=np.linalg.norm(tangent,axis=1)
            bend=np.linalg.norm(np.gradient(tangent/step[:,None],axis=0),axis=1)
            cost=np.cumsum(np.maximum(step/22,bend/.286))
            samples=np.interp(np.linspace(cost[0],cost[-1],int(np.ceil(cost[-1]))+1),cost,u)
            row=[xyz(contour(q)) for q in samples]
            def hem_strip(rail,tag):
                i=0
                for j,q in enumerate(samples[1:]):
                    k=round(q*(len(rail)-1))
                    if i==k:face(tag,rail[i],row[j],row[j+1])
                    else:join(rail[i:k+1],row[j:j+2],tag)
                    i=k
        else:
            row=[xyz(contour(i/n)) for i in range(n+1)]
        returns=[xyz(V[k]+Vector((0,11,0))) for k in (row[-1],row[0])]
        count=2 if z>=667 else 6
        panel=[returns[0]]
        for k in range(1,count):
            v=V[returns[0]].lerp(V[returns[1]],k/count)
            v.y-=t*(7.5*sin(k*pi/count)+3*sin(3*k))
            panel.append(xyz(v))
        panel.append(returns[1])
        if slit is None:
            join(prev+[prev[0]],row,'Skirt')
            arc=row[-1:]+panel+row[:1]
            for a,b in zip(arc,arc[1:]):face('Return',prev[0],a,b)
        else:
            if z==234:hem_strip(prev,'Skirt')
            else:join(prev,row,'Skirt')
            for k in (0,-1):
                join([prev[k],slit[-1-k]],[row[k],panel[-1-k]],'Return')
                sharp([prev[k],row[k]])
                sharp([slit[-1-k],panel[-1-k]])
            join(slit,panel,'Petticoat')
        prev=row
        slit=panel
        seams.append(row)
    sharp(prev)
    inner=[slit[-1]]+[xyz((x*.951,y*.948,h+4)) for x,y,h in
            (contour(i/60) for i in range(1,60))]+[slit[0]]
    hem_strip(inner,'Return')
    prev=inner+slit[1:-1]
    sharp(prev,True)
    sections['folds']=seams
    for z,rx,ry,mid,amp,n,tag in [(192,319,264,34,19,60,'Petticoat'),
        (134,343,281,34,25,72,'Ruffle'),(136,302,249,33,6,16,'Lining'),
        (358,258,206,27,3,12,'Lining'),(568,188,153,12,0,12,'Lining'),(782,163,116,7,0,14,'Lining'),
        (890,161,111,6,0,16,'Lining')]:
        row=[]
        for i in range(n):
            a=tau*(i/n+.055*(z<=192))
            wave=.5+.5*cos(12*a+.43*sin(4*a))
            dz=amp*(.42*sin(4*a)+.22*wave+.39*cos(3*a)+1.4*max(0,cos(a))**4)-24
            row.append(xyz(((rx-amp*wave)*sin(a),mid-(ry-amp*wave)*cos(a),z+dz)))
        if z in (136,358):sharp(prev,True)
        join(prev,row,tag,True)
        prev=row
    bridge=[xyz((0,y,827)) for y in (44,0,-44)]
    return prev[:9]+bridge,[prev[-i] for i in range(9)]+bridge

def legs(holes):
    start,first=len(V),len(F)
    prev=None
    for z,x,c,w,f,b,part in [
        (812,70,7,59,72,65,'Stocking'),(686,86,7,57,65,58,'Stocking'),
        (495,104,-6,42,49,45,'Stocking'),(347,117,18,47,48,53,'Stocking'),
        (174,129,15,32,36,37,'Stocking'),(86,132,9,28,33,33,'Stocking'),
        (87,132,9,34,37,37,'Shoe'),(111,132,10,38,44,43,'Shoe'),
        (108,132,10,41,46,46,'Shoe'),(75,133,7,39,73,49,'Shoe'),
        (51,133,3,44,146,55,'Shoe'),(34,133,3,46,167,57,'Shoe'),
        (11,133,3,47,172,58,'Shoe'),(9,133,3,49,174,60,'Sole'),(0,133,3,48,173,59,'Sole')]:
        row=[]
        n=10 if z>=75 else 16
        for i in range(n):
            a=tau*i/n
            u=cos(a)
            if z<=51:
                # Broad ball of the foot and a curved toe box, followed by a narrow waist.
                x0,y0=[(0,-171),(28,-163),(44,-136),(49,-90),(42,-48),(36,-10),
                       (39,27),(29,54),(0,62)][min(i,n-i)]
                y=c+(y0-3)*(f/174 if y0<3 else b/59)
                xx=x+np.sign(sin(a))*x0*w/49
                zz=z+max(0,1-z/68)*18*np.clip((y+83)/83,0,1)
                if z<=11:zz=z+18*np.clip((y+83)/83,0,1)+6*max(0,(-y-141)/30)
                if z==51:zz+=9*exp(-((y+65)/58)**2)-6*sin(a)**2-7*max(0,(-y-108)/39)
            else:
                y=c-u*(f if u>0 else b)
                xx=x+w*sin(a)
                zz=z-(14 if z in (108,111) else 0)*max(u,0)**2
            row.append(xyz((xx-(y-11)*.155,y,zz)))
        if prev is None:top=row
        else:
            if z in (87,111,108,75,9,0):sharp(prev,True)
            join(prev,row,part,True)
        prev=row
        if z in (111,108,9,0):sections['shoe'+str(z)]=row
    sharp(prev,True)
    # The heel replaces the rear of the sole. Its underside shares the forefoot's floor.
    base=prev[5:12]
    cap(prev[11:]+prev[:6],'Sole')
    heel=[xyz((V[k].x*.94+8,V[k].y*.94,0)) for k in base]
    join(base,heel,'Sole',True)
    sharp(heel,True)
    sharp([base[0],base[-1]])
    cap(heel,'Sole')
    sections['heel']=heel
    ids=mirror(start,first)
    for hole,rim in zip(holes,(top,[ids[i] for i in top])):
        join(hole,rim[-1:]+rim[:-1],'Stocking',True)
    sections['legs']=[start,len(V)]
