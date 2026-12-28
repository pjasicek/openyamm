"""Grade the aligned paint, carry the material through occluded regions, and bake into the frozen layout."""
from bake import *
from bvh import ss
from scipy.ndimage import map_coordinates
tex=P/'textures'
tex.mkdir(exist_ok=True)
def write(name,suffix,size,y,x,values,pad):
    assert np.isfinite(values).all()
    full=np.zeros((size,size)+values.shape[1:],'u1')
    full[y,x]=np.clip(values+.5,0,255)
    Image.fromarray(full[pad]).save(tex/f'{name}_{suffix}.png',compress_level=3)
def grade(name):
    size,y,x,p,N,col,label,uv,f,idx=pixels(name)
    sel=lambda names:np.isin(label,names.split())
    lo=np.load(W/(name+'_bake.npz'))
    ao=lo['ao'];normal=lo['normal'].astype(float)
    ref=np.load(W/'s4'/(name+'_samples.npz'))
    art=ref['color'];valid=ss(.001,.12,ref['confidence'])
    X,Y,Z=p.T
    rng=np.random.default_rng(430)
    cloud=rng.normal(size=(84,84,84)).astype('f')
    def noise(freq):return map_coordinates(cloud,(p*freq).T,order=1,mode='grid-wrap')
    macro=noise(9);mottle=noise(47);grain=noise(243)
    # Microtexture in bind space. Mirror a painted patch over regions missed by all cameras.
    def patch(sheet,rect,period):
        a,b,c,d=rect
        data=np.asarray(Image.open(W/'s4'/(sheet+'_paint.png')).convert('RGB'),'f')
        h=data.shape[0]
        u=(X+.72*Y)/period;v=(Z+.32*Y)/period
        return map_coordinates(data.mean(2),[h*(b+(d-b)*np.abs((v%2)-1)),h*(a+(c-a)*np.abs((u%2)-1))],order=1)
    cloth=sel('Skirt Wrap LCuff RCuff LTails RTails LSleeve RSleeve LInside RInside Lining')
    skin=sel('Skull Ear Ribs Throat Tendon Lips LDigit RDigit LPalm RPalm LWrist RWrist')
    hair=sel('Hair Temple Underhair')
    steel=sel('Blade Blood')
    painted=art@[.30,.58,.12]
    rgb=col.copy()
    def fill(k,value):rgb[k]=value[k]
    def scalar(g):return g[:,None]
    rough=np.full(len(p),226.)
    spec=np.full(len(p),37.)
    metal=np.zeros(len(p))
    if cloth.any():
        light=-4+9*macro+6*mottle
        nap=map_coordinates(cloud,(p*[266,236,132]).T,order=1,mode='grid-wrap')
        # The top folds tuck into the cord. Bring out a worn crest and a darker return.
        fold=map_coordinates(cloud,(p*[46,56,7]).T,order=1,mode='grid-wrap')
        rib=(1-np.abs((p[:,:2]*N[:,:2]).sum(1))/np.maximum(np.linalg.norm(p[:,:2],axis=1),.01)).clip(0,1)
        light+=8*fold+10*(1-rib)-12*ss(.97,1.04,Z)*ss(1.13,1.05,Z)
        streak=map_coordinates(cloud,(p*[172,172,10]).T,order=1,mode='grid-wrap')
        dark=ss(.2,.015,Z+.062*macro+.018*mottle)*ss(-.8,1,streak)
        tip=ss(.043,.013,Z+.015*mottle)
        fray=ss(.08,.02,Z+.03*grain)+sel('LTails RTails')*ss(.76,.55,Z)
        body=107+light
        # Ignore the painted hem and the front projection of the two loose cord ends and false fold.
        front=ss(-.07,-.12,Y)*ss(.128,.058,abs(X-.01))
        clear=front*ss(.72,.80,Z)*ss(1.34,1.22,Z)*sel('Wrap Skirt')
        weight=.85*valid*ss(.15,.295,Z+.028*macro)*(1-clear)
        body+=weight*(np.clip(painted,32,189)-body)
        body+=(6+fray*11)*grain+5*nap+4*mottle-17*ss(.71,1.25,macro+.38*mottle)
        body*=1-.115*dark-.35*tip
        body+=ss(.285,.14,Z+.025*macro)*(-13+6*streak+7*grain)
        body*=np.where(sel('Lining'),.27,np.where(sel('LInside RInside'),.50,1))
        fill(cloth,scalar(body)*[1.074,.985,.861])
        rough[cloth]=248-10*dark[cloth];spec[cloth]=8
        cord=sel('Belt Ends Knot')
        braid=np.sin(1360*(X+Y+Z)+grain)
        fill(cord,scalar(68+16*braid+9*macro+6*grain)*[1.24,.88,.61])
    if skin.any():
        mottled=patch('portrait',(.187,.053,.294,.13),.055)
        grey=155+11*macro+8*mottle+5*grain+.39*(mottled-146)
        # Occlusion under the cheek, charcoal around orbital rims and the nasal cavity.
        front=ss(-.07,-.147,Y)
        u=(abs(X)-.031)/.019
        v=(Z-1.656)/.018+.12*u
        eye=(u**2+v**2+.33*np.maximum(0,v)**4)**.5
        rim=ss(1.84,.89,eye)*front
        nose=ss(.022,.007,np.hypot(X,(Z-1.605)*.60))*front
        cheek=ss(.028,.009,np.hypot(abs(X)-.047,Z-1.602))*front
        wrist=sel('RWrist LWrist RPalm LPalm')*ss(-.30,-.24,Y)
        grip=sel('RDigit RNail')
        w=.85*valid*(1-wrist)*(1-.64*grip)
        ao=ao+wrist*(.91-ao)
        # The old temple locks cast two shadows into the bind-pose occlusion and paint.
        temple=sel('Skull')*ss(.046,.068,abs(X))*ss(-.143,-.115,Y)*ss(-.046,-.074,Y)*ss(1.724,1.688,Z)
        w*=1-temple
        ao+=temple*(.88-ao)
        grey+=temple*(6*noise(92)-.39*(mottled-146))
        raw=scalar(grey)*[.954,1.023,.88]
        color=art*[.962,1.097,1.009]+[4,9,7]
        color=raw+scalar(w)*(color-raw)
        color+=scalar(7*mottle+5*grain-24*cheek)
        color*=scalar((1-rim*(.21+.46*ss(-.9,.26,v)))*(1-.49*nose))
        # Keep some of the original warm mottling on desaturated bone.
        luma=scalar(color@[.299,.587,.114])
        color=luma*[.998,1.008,.972]+.35*(color-luma)
        side=ss(.038,.076,abs(X))*ss(1.47,1.54,Z)
        color+=scalar(side*(29+14*ss(1.68,1.55,Z))-8*(1-side)*ss(1.47,1.55,Z))
        fill(skin,color)
        fill(sel('Lips'),scalar(80+11*mottle+7*grain)*[1,.76,.72])
        fill(sel('LNail'),scalar(50+8*mottle+7*grain)*[1,.91,.85])
        if grip.any():
            nails=bind[tri[labels=='RNail']].mean(1)
            dist=cKDTree(nails).query(p[grip])[0]
            stain=scalar(ss(.009,.001,dist))
            rgb[grip]=color[grip]*(1-stain)+stain*[83,75,67]
        rgb[sel('Nose Mouth')]=[10,7,9]
        bounce=ss(-.128,-.167,Y)*ss(.17,-1,v)
        fill(sel('Socket'),scalar(13+11*ss(-.122,-.167,Y)+42*bounce+2*mottle)*[1,.96,.91])
        rough[skin]=207;spec[skin]=51
        lum=180+11*mottle+7*grain+17*np.sin(1640*X+46*Z+3*macro)
        lum+=.67*valid*(np.clip(painted+25,52,233)-lum)
        lum*=1-.48*ss(1.646,1.733,Z)
        outer=ss(.008,.066,Y)
        under=sel('Underhair')
        silver=190-57*ss(1.65,1.73,Z)+9*mottle+10*np.sin(982*X+28*Z+2*macro)
        lum[under]=(silver*(.41+.59*outer))[under]
        # Light on the outside of the locks, charcoal inside the curtain beside the jaw.
        inside=ss(.072,.01,Y)*ss(.2,-.6,N[:,1])*ss(1.385,1.51,Z)
        lum[sel('Hair')]*=(1-.67*inside)[sel('Hair')]
        lum[sel('Temple')]*=(.41+.38*ss(.005,.041,Y))[sel('Temple')]
        ao[under]=np.maximum(ao[under],.88*outer[under])
        fill(hair,scalar(lum)*[1.02,1.00,.978])
        rough[hair]=193
    if steel.any():
        scratches=np.sin(1770*(X-.14*Z)+2*mottle)
        sharp=ss(.013,.029,abs(X))
        blade=scalar(136+9*grain+4*scratches+47*sharp+10*macro)*[.93,.978,1.014]
        stain=-Z-.303+.045*np.cos(243*X+7*Y)+.04*np.sin(740*X)+.013*mottle
        red=ss(-.012,.003,stain)
        red=np.maximum(red,ss(16,54,art[:,0]-art[:,1])*valid)
        # Dry meniscus at the edges of the stain and the blade. Keep the scanned splash silhouette.
        wet=ss(.006,.078,stain+.01*mottle)*(1-ss(.009,.024,abs(X)))
        wet*=ss(-1.3,.32,macro+.45*mottle)
        blood=[119,10,9]+scalar(wet)*[48,10,6]+scalar(7*mottle+5*grain)*[1,.17,.1]
        blade+=scalar(.55*valid)*(art-blade)
        dagger=blade+scalar(red)*(blood-blade)
        fill(steel,dagger)
        rough[steel]=(113+red*(49-103*wet))[steel]
        spec[steel]=(172+red*(110*wet-56))[steel]
        grip=~steel
        fill(grip,scalar(42+8*grain+9*macro+7*np.sin(998*Z)) *[1.04,1,.97]+scalar(valid*.56)*(art-38))
        rough[grip]=172;spec[grip]=72
    rgb*=scalar(.49+.55*ao)
    normal[:,:2]*=np.where(skin,.83,.76)[:,None]
    normal[:,0]+=.052*grain+.027*mottle
    normal[:,1]+=.040*noise(410)
    normal=unit(normal)
    pad=gutter(size,y,x)
    write(name,'BaseColor',size,y,x,rgb,pad)
    write(name,'Normal',size,y,x,(.5+.5*normal)*255,pad)
    write(name,'ORM',size,y,x,np.c_[spec,rough+grain*5,metal],pad)
    if name!='Arm':write(name,'Mask',size,y,x,cloth*255.,pad)
    for code,k in [('cloth',cloth),('skin',skin),('hair',hair),('blade',steel)]:
        if not k.any():continue
        L=rgb[k]@[.299,.587,.114]
        print(name,code,len(L),'project %',round(100*(valid[k]>.05).mean(),2),'mean',rgb[k].mean(0).round(1),'sd',round(L.std(),2),'p5/95',np.percentile(L,[5,95]).round(1),'rough',round(rough[k].mean(),2),'spec',spec[k].mean(),flush=True)
if __name__=='__main__':
    for name in sys.argv[1:] or ['Head','Body','Arm']:grade(name)
