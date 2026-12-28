"""Layer bind-space stains and fibre detail over the calibrated projections and high-poly bake."""
from bake import *
from scipy.ndimage import map_coordinates
from bvh import ss
TEX=P/'textures'
TEX.mkdir(exist_ok=True)
def mix(a,b,x):return a+(b-a)*x[:,None]
def grade(name):
    size,y,x,p,N,col,label,uv,f,idx=pixels(name)
    bake=np.load(W/(name+'_bake.npz'))
    ao=bake['ao']
    samples=np.load(W/'s4'/(name+'_samples.npz'))
    src=samples['color']
    conf=ss(.0001,.075,samples['confidence'])
    ispart=lambda s:np.isin(label,s.split('|'))
    rag=ispart('Seat|L trouser|R trouser|Band')
    cord=ispart('Knot|Rope')
    ivory=ispart('Ribs|Teeth|Shins|Stump splinters|Elbow splinters')
    eye=label=='Eye'
    rng=np.random.default_rng(438)
    grid=rng.standard_normal((113,113,113)).astype('f')
    def noise(freq):return map_coordinates(grid,(p*freq).T,mode='grid-wrap',order=1)
    stain,spore,dirt,fine=[noise(k) for k in (21,72,225,617)]
    grain=rng.normal(size=len(p))
    r,g,b=col.T
    # Work in bind-space millimetres. Patterns cross UV seams and follow the limb axes.
    X,Y,Z=(p*1000).T
    U=abs(X)
    def bell(d,w):return np.exp(-np.square(d/w))
    def spot(d,h,r,s):return bell(d,r)*bell(h,s)
    def smoke(v):return ss(-.36,1.08,v+.22*stain+.09*spore)
    def project(a,b,t):return mix(a,b,np.clip(t,0,1))
    def smooth_luma(a,sigma):
        l=np.zeros((size,size),'f')
        l[y,x]=a
        return gaussian_filter(l[pad],sigma)[y,x]
    pad=gutter(size,y,x)
    grey=np.array([.27,.63,.1])
    raw=src@grey
    old=np.load(W/(name+'_samples.npz'))['color']@grey
    # Keep short creases under the jaw, at the joints and over tendons only.
    head=label=='Skull'
    trunk=label=='Torso'
    fingers=ispart('Thumb|Palm|Digit1|Digit2|Digit3|Digit4|Loose digits')
    feet=ispart('L foot|R foot|L heel|R heel|L toes|R toes')
    shin=ispart('Knee|Shreds|Ankle')
    end=ispart('Elbow|Stump')
    limbs=ispart('L arm|R arm')
    flesh=~(ivory|cord|eye|rag|end|shin)
    fore=ss(1240,1040,Z)*limbs
    neck=bell(Z-1500,50)*ss(140,72,U)
    joint=np.maximum.reduce([neck,bell(Z-1140,48)*limbs,ss(133,176,U)*bell(Z-1310,46),
                            fingers*.95,feet*.6,fore*.5])
    if name=='Arm':joint=np.maximum(joint,.6*bell(Y,76))
    cloud=noise(7.5)
    ochre=noise(12)
    purple=smoke(-cloud-.22)
    low=ss(1280,1040,Z)*trunk*ss(-35,58,Y)
    if name=='Arm':low=bell(Y+75,95)
    livor=np.clip(.75*low+.55*feet+.48*fore+.26*fingers,0,1)
    dome=ss(1678,1740,Z)*head
    light=np.maximum(dome,(trunk|limbs)*np.maximum(spot(U-80,Z-1364,76,57)*ss(-18,-87,Y),
                                                   spot(U-164,Z-1464,82,48)))
    tint=src*[.79,.876,.86]+[0,3,-1]
    color=mix(np.broadcast_to([92.,93.,89.],src.shape),tint,conf*.87)
    color+=light[:,None]*[12,14,9]
    color-=livor[:,None]*[7,22,10]+purple[:,None]*[17,23,11]
    color-=smoke(ochre-.31)[:,None]*[4,14,21]
    color-=((trunk*bell(Z-1280,44)*ss(8,90,U)+limbs*bell(Z-1300,78))*smoke(cloud+.35))[:,None]*[18,17,10]
    scratch=np.clip(old-smooth_luma(old,3),-50,38)
    color+=(joint*scratch*.45+stain*7+spore*5+dirt*3+fine*3.1+grain*1.25)[:,None]
    # Blotches from capillary pooling are broad enough to survive a mip change.
    bruise=noise(45)*.7+noise(93)*.56+noise(139)*.52
    # Retain low-frequency variation even in the shaded side of the upper arm.
    pigment=np.tanh(bruise*1.38)
    if name=='Body':
        scale=1+ss(.91,.42,ao)*.53
        pigment*=scale
        color+=2.6
        color-=((spot(U-80,Z-1288,67,13)*ss(-27,-80,Y)+bell(X,10)*ss(123,89,U)*ss(8,81,Y))*trunk)[:,None]*[10,12,10]
    color+=pigment[:,None]*([11,12,10] if name=='Arm' else [16,17,15])
    color-=ss(1.05,1.68,dirt+.37*stain+.36*spore)[:,None]*[17,23,20]
    color-=(ss(29,0,Z)*feet+fingers*.42)[:,None]*[15,16,19]

    # Branches are drawn on a few patches only. Taper both the width and opacity.
    veins=np.zeros(len(y))
    def fork(u,v,length,width,zone):
        ids=np.flatnonzero(zone&(abs(u)<width*16)&(abs(v)<length))
        t=v[ids]/length
        a=u[ids]/width+.95*np.sin(6*t)+.64*np.sin(11*t)+.4*spore[ids]+.13*dirt[ids]
        flow=bell(a,1.25-.36*t)
        for start,slope in [(-.56,12),(.02,-14)]:
            h=t-start
            flow=np.maximum(flow,bell(a-h*slope-.7*np.sin(13*h),.7)*ss(-.06,.04,h)*ss(.72,.25,h))
        veins[ids]=np.maximum(veins[ids],flow*ss(1,.54,abs(t)))
    if name=='Arm':
        fork(X+.07*Y+7,Y+91,103,1.65,Z>7)
    else:
        fork(Y+28-.13*(Z-1632),Z-1636,34,1.,head&(X>48))
        fork(Y+6+.32*(Z-1648),Z-1645,30,.86,head&(X< -54))
        fork(Y+19+.11*(Z-1189),Z-1190,115,1.92,trunk&(X>85))
        fork(X-400+.58*(Z-1045),Z-1045,103,1.8,limbs&(Y<0))
        fork(X+303-.59*(Z-1190),Z-1190,65,1.55,limbs&(Y<0))
        fork(U-87+.16*(Y+100),Y+108,63,1.36,feet&(Z>25))
    color-=veins[:,None]*[31,39,9]
    broken=4.8*spore+2*dirt+1.3*fine
    crust=ss(.53,1.3,-spore+.38*dirt+.55*stain)
    stain_red=np.zeros(len(y))
    if name=='Body':
        # The four dents in the mesh are shallow. The paint extends past them asymmetrically.
        for cx,cz,slope,w,h,side in [(-101,1404,.49,71,20,-1),(86,1315,-.05,17,14,-1),
                                    (87,1390,.97,37,22,1),(-106,1361,-.38,17,10,1)]:
            d=X-cx
            dist=np.hypot(d/w,(Z-cz-slope*d)/h)+.21*spore+.1*dirt+.1*fine
            zone=trunk*ss(32,74,Y*side)
            stain_red=np.maximum(stain_red,zone*(.57*ss(1.64,.52,dist)+.43*ss(.95,.49,dist)))
        flank=trunk&(X< -21)&(Z<1304)
        stain_red=np.maximum(stain_red,flank*ss(10,48,r-g+broken))
        wick=noise([151,138,27])
        thread=ss(.12,1.16,wick+.44*spore+.22*dirt)
        wrist=ss(1122,952,Z-58*thread-16*stain)*ss(908,956,Z+12*spore)
        cut=ss(1195,1064,Z-67*thread-9*stain)
        stain_red=np.maximum(stain_red,limbs*np.where(X>0,wrist,cut)*(.26+.70*thread+.27*crust))
        stain_red=np.maximum(stain_red,fingers*.72*ss(.83,1.65,stain+.6*spore+.5*dirt+.42*fine))
        stain_red=np.maximum(stain_red,feet*(X<0)*ss(42,82,Z+broken+6*stain))
    if name=='Arm':
        wick=noise([139,27,135])
        thread=ss(-.1,1.15,wick+.31*spore+.21*dirt)
        stain_red=ss(-134,-224,Y-71*thread-13*stain)*(.32+.68*thread+.26*crust)
        stain_red+=ss(74,141,Y+12*stain)*ss(.43,1.18,stain+.49*spore+.46*thread)*.83
    if name=='Head':
        exposed=np.zeros(len(y))
        stain_red=head*ss(19,60,r-g+broken)*ss(30,18,U)*ss(1550,1580,Z)
        color=mix(color,col*.63,head*ss(66,30,g))
        # Tattered parchment at the recessed skull, small areas of shadow under lifted edges.
        for cx,cy,cz,rx,ry,rz in [(-52,-91,1600,17,25,15),(-57,-64,1698,32,45,33)]:
            d=np.linalg.norm((p*1000-[cx,cy,cz])/[rx,ry,rz],axis=1)
            d+=.086*spore+.065*dirt+.095*fine+.10*np.sin(.11*Y+.09*Z)+.055*np.cos(.27*X-.26*Z)
            peel=ss(1.05,.87,d)*head
            exposed=np.maximum(exposed,ss(1.52,1.30,d)*head)
            patch=src*.41*conf[:,None]+(1-.41*conf[:,None])*[186,160,119]
            fracture=bell(Y-cy-.45*(Z-cz)-3.4*stain-1.6*spore-.45*dirt,.75)*bell(Z-cz-5,11)
            patch+=(10*stain+6*spore+6*fine-58*fracture-32*crust)[:,None]
            color=mix(color,patch,peel)
            color+=((43*bell(d-1.15,.067)-19*bell(d-1.04,.05))*head*smoke(ochre+.6))[:,None]*[1,.76,.53]
    blood=np.array([79,24,21])+(14*stain+11*spore+7*dirt+6*fine-28*crust)[:,None]*[1,.48,.42]
    blood-=(18*ss(.3,1.21,bruise-.3*spore)+10*ss(.5,1.4,fine+.4*dirt))[:,None]*[1,.46,.39]
    blood+=((raw-78)*conf)[:,None]*[.28,.13,.14]
    # Dark fibres on the shin interspersed with lighter, long irregular tendons.
    if name=='Body':
        phi=np.arctan2(Y,X+88)
        strand=np.sin(32*phi+.023*Z+.63*stain+.48*spore+.34*dirt)
        tendons=ss(.48,1.17,noise([131,138,22])+.21*strand+.33*spore+.18*dirt+.18*stain)*ss(.1,.77,ao)
        blood[shin]+=(strand*13+10*ochre+9*spore)[shin,None]*[1,.54,.39]
        blood[shin]+=tendons[shin,None]*[85,93,61]
    if end.any():
        blood[end]+=ss(.36,1.28,stain+.65*dirt+.68*spore+.37*fine)[end,None]*[69,65,46]
        blood[end]+=((fine*9+bruise*17)[end,None]*[1,.62,.56])
        blood[end]-=ss(.65,1.1,-ochre)[end,None]*[21,13,8]
    wet=np.clip(stain_red+end+shin,0,1)
    color=project(color,blood,wet)
    if ivory.any():
        # Roots, marrow and narrow fissures running from the broken tips.
        ribs=label=='Ribs'
        root=ribs*ss(23,51,abs(Y)+broken)
        root+=(label=='Shins')*np.maximum(ss(199,133,Z+broken),ss(202,286,Z+broken))
        root+=(label=='Stump splinters')*ss(995,1062,Z+broken)
        root+=(label=='Elbow splinters')*ss(-297,-246,Y+broken)
        pits=ss(.76,.38,ao)
        crack=bell(spore+.32*stain+.12*dirt,.09)*ss(-.1,.65,ochre+.21*dirt)
        # A few much longer cracks following the shafts, with fractured edges.
        line=X+.19*Y if name=='Arm' else np.where(ribs,Y+.23*(Z-1190),X+.1*Z)
        crack+=bell(np.sin(line*.119+.8*cloud+.51*stain+.23*spore+.13*dirt),.154)*ss(-.43,.57,cloud+.27*spore)
        edge=ss(.33,1.13,stain+.57*spore+.38*dirt+.69*root)
        patina=11*cloud+13*spore+9*dirt+7*fine-79*crack-26*crust+13*bruise
        bone=np.array([171.,150.,110.])+patina[:,None]+ochre[:,None]*[11,7,-4]
        bone-=root[:,None]*[49,62,47]+edge[:,None]*[30,50,45]+pits[:,None]*[30,35,27]
        bone=project(bone,src,.15*conf)
        teeth=label=='Teeth'
        bone[teeth]=col[teeth]*[.93,.89,.76]+patina[teeth,None]*.45
        color[ivory]=bone[ivory]
    color[eye]=[235,231,201]
    # Cloth keeps its folds, with a much narrower value range between yarns.
    cloth=rag*(1-ss(32,59,r-g))
    worn=np.maximum(spot(U-95,Z-525,80,74)*ss(0,-50,Y),ss(239,128,Z))
    mask=cloth*(1-.18*ss(.7,1.3,stain+.42*spore))
    fabric=78+(.57*conf*(raw-68)+4.3*stain+3*spore+1.8*dirt+2.3*fine+grain*1.4)
    fabric+=worn*(23+4*ochre)+5*cloud-12*ss(.3,1.29,-ochre+.23*stain)
    fabric+=1.9*np.sin(Z*2.7+.3*spore)+1.5*np.sin((X+Y)*2.1+.4*stain)
    fabric+=.28*np.clip(scratch,-36,38)+3*bruise-14*ss(.52,1.28,stain+.56*ochre)
    fabric-=17*ss(10,31,r-g+broken)
    fabric-=ss(.21,1.26,spore+stain*.37)*ss(.69,.46,ao)*18
    color[rag]=(fabric[rag,None]*[1.12,.96,.72])
    color=project(color,blood,rag*(1-cloth))
    if cord.any():
        twist=np.arctan2(X/159,-Y/118)
        braid=np.cos(57*twist-(Z-1020)*.24+stain*.43)
        braid=np.where(label=='Knot',np.cos(Z*.47-X*.19+stain),braid)
        tone=3*stain+4*spore+4*dirt+3*grain-28*ss(-.42,-.98,braid)+.33*conf*(raw-102)
        color[cord]=[149,139,112]+tone[cord,None]
    color*=np.where(eye,1,.62+.42*ao)[:,None]
    if name=='Body':
        # The folded armpit in bind pose opens in Attack. Carry one skin field across
        # the arm and torso instead of projecting the two sides of the crease separately.
        fold=ss(92,144,U)*ss(266,206,U)*ss(1210,1300,Z)*ss(1460,1370,Z)
        collar=ss(48,109,U)*ss(263,169,U)*ss(-3,-47,Y)*bell(Z-1410,65)
        continuity=np.maximum(fold,.77*collar)*(limbs|trunk)*(1-wet)
        hue=np.array([86.,87.,84.])+light[:,None]*[20,21,15]
        hue-=purple[:,None]*[14,21,10]+smoke(ochre-.31)[:,None]*[4,12,18]
        hue+=(8*stain+6*spore+3*dirt+3*fine+grain+16*np.tanh(bruise*1.38))[:,None]
        hue-=veins[:,None]*[31,39,9]
        color=project(color,hue,continuity)
        ao=ao+continuity*(1-ao)*.67
    # Blend more of the soft violet mottling where the occluded skin lost its variation.
    vis=flesh&(wet<.25)&(ao>.42)
    xyz=p[vis]
    tree=cKDTree(xyz)
    centers=xyz[np.unique(np.round(xyz/.012),axis=0,return_index=True)[1]]
    def palms(luma):
        vals=luma[vis]
        for group in np.array_split(centers,100):
            for point,ids in zip(group,tree.query_ball_point(group,.04)):
                if len(ids)>500:yield point,vals[ids].std()
    if name=='Body':
        dull=[point for point,sd in palms(color@grey) if sd<8.5]
        if dull:
            local=ss(.077,.037,cKDTree(dull).query(p)[0])*flesh*(1-wet)
            color+=(local*pigment)[:,None]*[9,12,8]
            print('Local pigment at',len(dull),'palm samples, bounds in mm',
                  np.round([np.min(dull,0)*1000,np.max(dull,0)*1000]))
    normal=bake['normal']
    # Tighten cavities and add small relief from painted grooves, preserving the baked tangent frame.
    luma=color@[.27,.63,.1]
    def image(a):
        u=np.zeros((size,size)+a.shape[1:],a.dtype)
        u[y,x]=a
        return u[pad]
    height=gaussian_filter(image(luma),.72)
    dy,dx=np.gradient(height)
    normal[:,:2]-=.008*np.c_[dx[y,x],dy[y,x]]
    normal=unit(normal)
    cavity=(luma-gaussian_filter(height,3)[y,x]).clip(-46,36)
    color+=cavity[:,None]*.12
    if '--skin-samples' in sys.argv:
        # Keep the accepted colours and exact blood and exposed bone masks for the S5 grade.
        out=W/'tmp/grade5'
        out.mkdir(exist_ok=True)
        allowed=flesh & (wet==0)
        if name=='Head':allowed &= exposed==0
        if name=='Body':
            allowed &= ~((abs(U-175)<40)&(abs(Z-1338)<33)&(abs(Y)<68))
        assert not (allowed & ((wet>0)|ivory|cord|eye|shin|rag|end)).any()
        np.savez(out/(name+'.npz'),rgb=image(color.clip(0,255).astype('u1')),
                 y=y[allowed],x=x[allowed],pos=p[allowed]*1000,
                 crease=scratch[allowed],pore=grain[allowed],clay=col[allowed],
                 vein=veins[allowed],ao=ao[allowed])
        print(name,len(y),'covered,',int(allowed.sum()),'unwounded skin samples')
        return
    rough=215+8*stain+6*grain+12*cloth-wet*(9+73*ss(.70,.40,ao))-eye*69.
    orm=np.c_[255*ao,rough,np.zeros(len(y))]
    def save(key,vals):
        out=Image.fromarray(image(np.clip(vals,0,255).astype('u1')))
        if size>1024 and key!='Base':out=out.resize((1024,1024),Image.Resampling.BOX)
        out.save(TEX/(name+'_'+key+'.png'),compress_level=3)
    save('Base',color)
    save('Normal',normal*127.5+127.5)
    save('ORM',orm)
    if name!='Arm':save('Mask',mask*255)
    print(name,len(y),'texels',round(mask.mean(),3),'mask mean, AO',round(ao.mean(),3),flush=True)
    # Probe 8 cm neighbourhoods every ~1 cm in bind space, restricted to skin.
    prior=W/'s4/before'/(name+'_Base.png')
    before=np.asarray(Image.open(prior))[y,x] if prior.exists() else None
    for group in [vis,rag,ivory,cord,shin,end]:
        if not group.any():continue
        print('  ',np.unique(label[group]),'mean RGB, Y, fine detail MAD (STOP B then B2 if paired)')
        for rgb in (before,np.clip(color,0,255)):
            if rgb is None:continue
            vals=rgb@grey
            print(rgb[group].mean(0).round(1),round(vals[group].mean(),2),round(abs(vals-smooth_luma(vals,2))[group].mean(),2))
    sd=[value for point,value in palms(luma)]
    print(name,'8 cm probes',len(sd),'min / median luma SD',np.round([min(sd),np.median(sd)],2),'SD < 8',sum(t<8 for t in sd),flush=True)
if __name__=='__main__':
    for name in ['Head','Body','Arm']:grade(name)
