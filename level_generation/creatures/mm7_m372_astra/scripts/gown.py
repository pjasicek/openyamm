from mesh import *

def torso(neck):
    prev=neck
    for d,w,f,b in [(226,44,55,50),(255,48,53,55),(263,62,55,61)]:
        def throat(a):
            cord=2.6*exp(-((abs(sin(a))-.52-(d-250)*.005)/.16)**2)*max(0,cos(a))
            return (w*sin(a),(b-f)/2-(.5*(b+f)+cord)*cos(a),H-d-7*cos(a))
        r=ring(24 if d==263 else 17,throat)
        join(prev,r,'Neck',True)
        prev=r
    start,first=len(V),len(F)
    # Round collar follows the clavicles. The outer rail opens into the sleeve.
    half=prev[:13]
    other=prev[:1]+prev[:12:-1]+[prev[12]]
    collar=[(0,-105,359),(18,-104,357),(36,-99,352),(54,-93,343),(66,-84,330),
            (74,-73,314),(80,-55,294),(84,-27,278),(86,1,270),(84,29,272),
            (77,56,280),(66,73,297),(47,81,309),(25,86,318),(0,88,319)]
    # Scoop along the upper chest. The clasp and bodice rails keep their original positions.
    collar=[(x,y-9*t,d+17*t) for (x,y,d) in collar for t in [max(0,-y/105)**2]]
    r=[pt(*p) for p in collar]
    join(half,r,'Skin')
    outer=[(0,-127,390),(30,-131,388),(62,-123,380),(89,-105,358),(111,-77,332),
          (124,-63,308),(132,-46,294),(136,-22,282),(137,5,276),(135,29,281),
          (132,52,301),(126,70,315),(117,82,342),(97,90,365),(69,97,377),(36,101,383),(0,103,384)]
    strap=[pt(*p) for p in outer]
    join(r,strap,'Bodice')
    chest=[pt(*p) for p in [(0,-130,429),(36,-135,429),(69,-127,429),(99,-104,429),(117,-79,429),
        (125,-45,429),(128,-4,429),(126,38,429),(116,72,429),(94,90,429),(65,98,429),
        (32,102,429),(0,103,429)]]
    join(strap[:5],chest[:5],'Bodice')
    join(strap[-5:],chest[-5:],'Bodice')
    hole=strap[8:13]+chest[8:3:-1]+strap[4:8]
    # The armhole is a loop centred under the deltoid.
    prev=chest
    seams=[strap[2],chest[2]]
    for d,w,f,b in [(453,121,126,97),(488,111,113,91),(531,103,105,87),(562,101,102,86)]:
        prev2=[pt(w*sin(a),(b-f)/2-(b+f)/2*cos(a)-4*exp(-((i-2)/1.3)**2)*max(0,(490-d)/35),d)
               for i,a in enumerate(np.linspace(0,pi,13))]
        join(prev,prev2,'Bodice')
        seams.append(prev2[2])
        prev=prev2
    for k in seams:V[k].y+=1.75
    ids=mirror(start,first,dict(zip(half,other)))
    sections['seam_paths']=[seams,[ids[k] for k in seams]]
    waist=prev+[ids[i] for i in prev[-2:0:-1]]
    sections['waist']=waist
    # Collar beads run from front to behind the veil. The upper return is hidden.
    halfpath=[Vector((x,y,H-d)) for x,y,d in collar[:10]]
    points=[]
    for a,b in zip(halfpath,halfpath[1:]):points.extend([a,(a+b)*.5])
    path=[Vector((-v.x,v.y,v.z)) for v in points[::-1]]+points[1:]
    path=[halfpath[-1].reflect(Vector((1,0,0)))]+path+[halfpath[-1]]
    delta=np.cumsum([0]+[(a-b).length for a,b in zip(path,path[1:])])
    path=[Vector(r) for r in np.array([np.interp(np.linspace(0,delta[-1],29),delta,q) for q in np.array(path).T]).T]
    sections["collar_wire"]=tube(path[::2],2.65,n=3)
    for c in path:pearl(c,8.35,"Necklace")
    sections["collar_gems"]=sections["jewels"][-len(path):]
    return hole,[ids[i] for i in hole],waist

def skirt(waist):
    prev=waist
    layers=[]
    for z,w,f,b,depth,n in [(1070,132,113,110,4,30),(974,158,132,140,9,36),
                  (857,179,144,147,10,40),(560,236,190,199,16,48),(300,294,235,247,23,48),(31,365,287,305,29,48)]:
        def hem(a):
            q=8*a+.52+.1*sin(3*a+.62)+.15*sin(2*a+.41)+z*.00024
            fold=depth*(cos(q)-.035*cos(2*q))*(1-.055*cos(a)+.024*sin(4*a+.8))
            lift=max(0,(170-z)/139)*(8*exp(-((abs(sin(a))-.43)/.23)**2)*max(0,cos(a))-10*cos(q))
            return ((w+fold)*sin(a),(b-f)/2-((b+f)/2+fold)*cos(a),z+lift)
        rail=ring(n,hem)
        join(prev,rail,'Skirt',True)
        layers.append(rail)
        prev=rail
    sharp(prev,True)
    inner=row([(V[k].x*.969,V[k].y*.969,V[k].z+.5) for k in prev])
    sharp(inner,True)
    join(prev,inner,'Hem',True)
    lining=[inner]
    for z,w,f,b,n in [(310,247,187,190,15),(560,196,155,162,14),(835,150,118,124,20),(957,139,112,119,20)]:
        lining.append(ring(n,lambda a:(w*sin(a),(b-f)/2-(b+f)/2*cos(a),z)))
    sweep(lining,'Underskirt')
    sections.update(skirt=layers,lining=lining)
    r=lining[-1]
    crotch=[pt(0,y,H-926) for y in (57,0,-55)]
    return r[:11]+crotch,[r[0]]+r[-1:9:-1]+crotch

def legs(left,right):
    start,first=len(V),len(F)
    rails=[left]
    for x,y,z,w,d in [(69,0,878,50,67),(90,1,732,53,62),(110,-10,550,43,49),(137,1,121,25,32)]:
        r=ring(12,lambda a:(x+w*sin(a),y-d*cos(a),z))
        r=r[-3:]+r[:-3]
        rails.append(r)
    sweep(rails,'Stocking')
    prev=rails[-1]
    for z,w,f,b in [(100,34,52,44),(75,42,89,51),(57,48,159,54),(16,47,193,54),
                    (9,46,192,53),(0,45,190,52)]:
        def shoe(a):
            u=cos(a)
            x=138+w*sin(a)*(1+.20*u)+max(0,u)*13
            y=(b-f)/2-(b+f)/2*u
            lift=max(0,1-abs(y+57)/54)*min(12,16-z) if z<16 else 0
            return (x,y,z+lift)
        r=ring(12,shoe)
        r=r[-3:]+r[:-3]
        if z in (9,0):sharp(r,True)
        if z==9:sharp(prev,True)
        join(prev,r,'Shoe' if z>=16 else 'Sole',True)
        prev=r
    cap(prev,'Sole')
    limb=list(range(start,len(V)))
    ids=mirror(start,first,dict(zip(left,right)))
    sections['legs']=[limb,[ids[k] for k in limb]]

def belt():
    # The alternating ridges of the waist cord follow the fitted waist, with two unequal drops.
    path=[Vector((108*sin(a),-8-101*cos(a),1136+2*sin(2*a))) for a in np.linspace(0,tau,14,endpoint=False)]
    rails=tube(path,7.3,'Cord',3,True,tau*2/14)
    for j,rail in enumerate(rails):
        for i,k in enumerate(rail):V[k]+=1.2*cos(2*tau*i/3+j*1.3)*(V[k]-path[j]).normalized()
    hub=Vector((-99,-64,1140))
    u=Vector((.57,-.82,0))
    z=Vector((0,0,1))
    w=u.cross(z)
    setting=[]
    for depth,r in [(-5,18),(2,23),(6,17),(11,12)]:
        setting.append(ring(9,lambda a:hub+w*depth+r*(u*cos(a)+z*sin(a))))
    sweep(setting[:3],'Gold')
    sweep(setting[2:],'Stone')
    cap(setting[0],'Gold')
    cap(setting[-1],'Stone')
    sections['drops']=[]
    for x,y,h in [(-153,-78,1005),(-130,-109,949)]:
        tip=Vector((x,y,h))
        s=len(V)
        path=[hub.lerp(tip,t)+Vector((-4*sin(t*pi),-7*sin(t*pi),0)) for t in np.linspace(.09,.95,4)]
        tube(path,4.7,'Cord',3,False,.55)
        bead(tip,10,'Gold',n=5)
        sections['drops'].append(list(range(s,len(V))))
