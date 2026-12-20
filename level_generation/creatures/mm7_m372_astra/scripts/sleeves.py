from mesh import *

def unit(v):
    return v/np.linalg.norm(v)

def hands():
    # The druidess retained pfem's hand and staggered the phalanx loops for rounded sections.
    src=P.parent/'mm6_dru1_astra/work'
    donor=np.load(src/'surface.npz')
    t,g=donor['tri'],donor['tag']
    v=donor['v']*1000
    use=np.isin(g,['Hand','Nail'])&(v[t[:,0],0]>0)
    def frame(axis,span):
        h=unit(axis)
        n=unit(np.cross(h,span))
        return np.array([np.cross(n,h),n,h])
    old=frame([.394,-.22,-.90],[.33,.92,.06])
    axes=frame([.069,-.32,-.945],[.35,.93,-.06])
    base=np.array([325,-48,982])
    ids={}
    for i in np.unique(t[use]):
        x,y,z=(v[i]-[346,7,947])@old.T
        ids[i]=xyz(base+np.array([.94*x,.95*y,.97*z])@axes)
    for tri,label in zip(t[use],g[use]):face(str(label),*(ids[k] for k in tri))
    paths=[[[ids[i] for i in rail] for rail in path] for path in json.loads((src/'rings.json').read_text())[:5]]
    sections.update(axes=axes.tolist(),base=base.tolist(),paths=paths)
    return [ids[i] for i in range(2120,2136)]

def sleeves(left,right):
    start,first=len(V),len(F)
    upper=[left]
    for x,y,d,w,h,b in [(151,5,346,15,79,71),(173,6,352,32,70,69),(194,7,373,47,51,63),
        (211,9,404,50,31,57),(234,10,461,48,21,52),(247,9,496,50,22,57),(260,8,530,57,24,64)]:
        upper.append(ring(14,lambda a:(x+w*cos(a),y+b*sin(a),H-d+h*cos(a))))
    sweep(upper,'Sleeve')
    fair(sum(upper[1:4],[]),.35,2)
    # The bell is cut on the bias. Its long point falls behind the fingers.
    bell=[upper[-1]]
    def lip(a,scale,shift):
        b=sin(a)
        q=cos(a)*(1-.16*b)
        return (316+79*q*scale-9*b+shift*.52,0+55*q*scale+91*b-shift*.82,H-879-283*b*scale-shift*.20)
    for t in (.33,.69,1):
        def flare(a):
            p=Vector(lip(a,1,0))
            base=Vector((260+57*cos(a),8+64*sin(a),H-530+24*cos(a)))
            return base.lerp(p,t)+sin(t*pi)*Vector((5+10*cos(a),-5+11*sin(a),0))
        bell.append(ring(20,flare))
    sweep(bell,'Sleeve')
    for radius,shift in [(.985,10),(.936,17),(.882,12),(.855,2)]:
        r=ring(20,lambda a:lip(a,radius,shift))
        join(bell[-1],r,'Lining',True)
        bell.append(r)
    for t in [.49,1]:
        def inside(a):
            base=Vector((263+46*cos(a),6+50*sin(a),H-538+18*cos(a)))
            return Vector(lip(a,.85,5)).lerp(base,t)+sin(t*pi)*Vector((6+6*cos(a),-5+8*sin(a),0))
        r=ring(16,inside)
        join(bell[-1],r,'Lining',True)
        bell.append(r)
    wrist_start=len(V)
    arm=[]
    for x,y,d,w,b in [(268,1,550,31,34),(282,-8,591,29,30),(302,-21,650,25,29),(321,-43,702,20,26)]:
        arm.append(ring(14,lambda a:(x+w*cos(a),y+b*sin(a),H-d+9*cos(a)-10*sin(a))))
    join(bell[-1],arm[0],'Lining',True)
    sharp(arm[0],True)
    sweep(arm,'Arm')
    handstart=len(V)
    wrist=hands()
    join(arm[-1],wrist,'Arm',True)
    limb=list(range(start,len(V)))
    for k in limb:
        x,y,z=V[k]
        d=H-z
        V[k].x-=np.clip((x-123)/58,0,1)*np.interp(d,[275,310,370,415,480,555,640,750,960,1120],[6,14,28,34,32,21,13,6,8,2])
        V[k].y+=np.interp(d,[330,530,680,820,1030],[0,13,13,24,0])
        if k<wrist_start and d>880:
            V[k].x-=.21*(x-300)*min(1,(d-880)/126)
    ids=mirror(start,first,dict(zip(left,right)))
    paths=sections['paths']
    sections['paths']=paths+[[[ids[k] for k in rail] for rail in path] for path in paths]
    sections.update(arm=limb,mirror=[ids[k] for k in limb],armholes=[left,right],upper=upper,bell=bell,
                    palm=handstart,forearm=wrist_start)
