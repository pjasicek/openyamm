"""Paint in millimetres on the Loop surface, continuous across chart boundaries."""
import numpy as np
from scipy.ndimage import map_coordinates
from numpy import exp,sin,cos,pi,abs
from scipy.spatial import cKDTree
def ga(x,w):return exp(-(x/w)**2)
def sat(x):return np.clip(x,0,1)
def mix(a,b,x):return a+(np.asarray(b,'f')-a)*sat(x)[:,None]
def pigment(g):
    rand=np.random.default_rng(214).standard_normal((73,71,79)).astype('f')
    edge=g['v'][np.unique(g['f'][g['mats'][g['mat']]=='Edge'])]*1000
    binding=g['v'][g['f'][g['mats'][g['mat']]=='Edge']]*1000
    piping=cKDTree(np.concatenate([((1-t)*binding+t*np.roll(binding,1,1)).reshape(-1,3) for t in np.arange(0,1,.08)]))
    def paint(src,data):
        n=len(src)
        rgb=np.empty((n,3),'f')
        rough=np.empty(n,'f')
        cls=np.zeros(n,'u1')
        bump=np.zeros(n,'f')
        mask=np.zeros((n,3),'f')
        ids=g['mat'][src]
        mats=g['mats'].tolist()
        def region(*names):
            nonlocal k,x,X,y,z,fine,mid,cloud,shade,ao,cv,t
            k=np.isin(ids,[mats.index(name) for name in names])
            a=data[k]
            X,y,z=a[:,:3].T
            x=abs(X)
            ao=sat(a[:,6])
            cv=np.tanh(a[:,7]*11)
            cloud,mid,fine=[map_coordinates(rand,a[:,:3].T/s,order=1,mode='grid-wrap') for s in (21,4.2,1.05)]
            shade=.54+.46*ao+.111*cv
            t=ids[k]
        def here(m):return t==mats.index(m)
        def put(color,base,material,r,relief):
            rgb[k]=np.asarray(color,'f')*(base*shade)[:,None]
            rough[k]=r+.035*mid
            cls[k]=material
            bump[k]=relief
        k=x=X=y=z=fine=mid=cloud=shade=ao=cv=t=None
        region('Face','Ear','Arm','Skin','Neck','Foot','Lip')
        face=here('Face')
        h=face|here('Lip')|here('Ear')
        x=np.where(h,x/1.08,x)
        y=np.where(h,(y+6)/1.08-6,y)
        z=np.where(h,(z-1610)/1.08+1610,z)
        front=sat((-y-35)/23)*face
        cheek=ga(z-1588,17)*ga(x-39,19)*front
        warm=.088*cheek+.32*ga(z-1187,50)*sat((x-184)/35)+.28*sat((x-55)/15)*sat((z-1560)/23)*sat((1645-z)/35)+.24*here('Foot')
        warm+=.3*ga(z-1576,8)*ga(x,12)*front+.21*sat((x-350)/30)+.026*mid
        cold=.21*ga(z-1600,9)*front+.05*ga(z-1530,18)+.1*ga(z-1350,55)
        color=mix(np.array([224,164,147],'f'),[224,130,124],warm)
        color=mix(color,[159,143,169],cold)
        pore=map_coordinates(rand,data[k,:3].T/.47,order=1,mode='grid-wrap')
        freckles=sat((fine+.25*mid-1.11)*2.6)*(.035+.017*cheek+.08*ga(z-1410,60))
        # The jaw and throat retain one third of the original baked shade.
        jaw=sat((z-1420)/48)*sat((1586-z)/30)
        bib=sat((85-x)/36)*sat((z-1100)/42)*sat((1330-z)/86)*sat((-y-35)/35)
        shade=1-(.31*(1-ao)-.098*cv)*(1-.667*jaw-.81*bib)
        light=1+.016*cloud+.014*mid+.029*fine+.033*pore-freckles
        light-=.3*sat((13-z)/12)*here('Foot')
        put(color,light,1,.84,.019*pore+.010*fine)
        # Albedo and ramp membership on the head come from the painted views.
        region('Lash','Eye','Pupil','Iris','Limbus')
        put([142,120,105],np.ones(len(x)),6,.27,0)
        region('Hair')
        put([170,170,170],np.ones(len(x)),2,.73,0)
        mask[k,1]=1
        region('Vest','Trousers','Pocket','Flap','Collar','Edge','String','Cord')
        # Warp and weft turn round the body in two directions. Binding has a short nap.
        u=X+.81*y+1.4*sin(.065*z)+.45*mid
        v=z+.19*y+.82*sin(.12*X)
        weave=sin(u*2.7)*cos(.19*v)+.71*sin(v*2.43)+.49*cos(v*3.1+u*1.52)
        rolled=here('Edge')|here('String')|here('Collar')
        cord=here('Cord')
        jacket=here('Vest')&(x<186)
        cuff=here('Vest')&~jacket
        cloth=~(rolled|cord|cuff)
        dist=piping.query(data[k,:3])[0]
        wear=ga(dist-12,7)+ga(z-814,6)*here('Flap')+ga(z-665,8)*here('Pocket')
        dirt=sat((333-z+15*cloud+8*mid)/88)
        seams=ga(y-10-.06*(z-650),2.3)*sat((x-122)/40)*here('Trousers')+ga(z-818-.002*y*y,2.4)*here('Flap')+ga(dist-20,2.5)*jacket
        rub=ga(z-551,49)*sat((-y-38)/34)
        base=1+.054*cloud+.042*mid+.065*fine+.037*weave+.145*wear+.088*rub-.21*dirt
        base-=seams*(.31-.16*sin(.85*z+.77*X))
        # Tension and compression follow the high relief across both legs.
        off=np.sign(X)*5.5
        a=x-(130-.15*(z-546))
        inner=sat((18-a)/77)*sat((934-z)/90)
        crease=z-871+.72*(x-49)-.0027*(x-49)**2+off
        knee=z-593+.23*a-.003*a*a-off*2
        folds=(.14*ga(crease,11)-.32*ga(crease-16,9))*ga(x-54,52)
        folds+=(.12*ga(knee,12)-.27*ga(knee-16,10))*ga(a-9,43)
        folds-=.19*ga(z-512-.38*a+off,7)*ga(a+15,45)
        base+=here('Trousers')*(1.20*folds-.56*inner-.108*ga(z-835,37)+.15*ga(z-254-.14*a,10))
        base+=jacket*(.066*ga(z-1307,56)-.16*ga(z-1197+.29*(x-43)-10,6))
        underarm=ga(x-136,26)*ga(z-1267,82)
        bodice=ga(z-1192+.16*(x-50),32)*sat((-y-22)/68)
        base-=jacket*(.173+.27*underarm+.26*bodice+.07*ga(z-1136,26))
        base+=cloth*.091*wear
        base[rolled]=1+.038*fine[rolled]+.022*mid[rolled]+.016*sin((.84*v+1.49*u+2.6*mid)[rolled])
        color=np.tile([129,119,96],(len(x),1)).astype('f')
        color[rolled]=[232,226,213]
        color[cord|cuff]=[96,62,38]
        put(color,base,8,.91,np.where(rolled,.014*fine,.034*weave+.037*fine))
        mask[k,0]=cloth*(1-.21*dirt)
        region('Wrap','Guard','Tab','Pouch','wrap')
        belt=here('Wrap')|here('wrap')
        d=(x-247)*.43-(z-1187)*.903
        a=(X+154)*.542-(z-1513)*.84
        w=(X+154)*.84+(z-1513)*.542
        case=here('Pouch')&(z>1040)
        seam=ga(w+24+mid,2)*case+ga(d-134+.18*y,2.6)*here('Guard')
        edge=case*(ga(a-423,6)+ga(a-12,5))+belt*.45
        crack=ga(sin(w*.085+.17*mid+.12*cloud+.019*z),.09)*ga(cloud-.3,.42)
        light=.99+.137*cloud+.113*mid+.113*fine-.25*crack+.18*edge-.26*seam+.22*seam*sin(1.11*z)
        color=np.tile([120,77,49],(len(x),1)).astype('f')
        color[belt]=[76,47,29]
        color[here("wrap")]=[189,156,111]
        put(color,light,8,.75,.115*mid+.127*fine-.11*crack)
        region('Pin','bronze','copper')
        color=np.tile([178,177,170],(len(x),1)).astype('f')
        color[~here('Pin')]=[149,112,68]
        color[here("bronze")]=[217,190,144]
        put(color,1+.12*mid+.12*fine+.15*data[k,5],9,.56,.05*fine)
        region('Tooth','horn','nock')
        color=np.tile([225,212,177],(len(x),1)).astype('f')
        color[~here('Tooth')]=[105,75,47]
        put(color,1+.048*fine+.069*cloud,5,.64,.04*fine)
        cls[k]=np.where(here('Tooth'),5,4)
        region('riser','wood','shaft','Shaft')
        local=(data[k,:3]-1000*g['pos'][list(g['names']).index('Bow')])@g['R'][list(g['names']).index('Bow')]
        # Bow coordinates follow the recurve. Keep grain parallel to its centre line.
        u,v,w=local.T
        v=v-np.interp(abs(w),[0,60,130,220,340,460,550],[0,1,6,19,64,139,175])
        grain=map_coordinates(rand,[.45*u,.38*v,w/128],order=1,mode='grid-wrap')
        wood=here('wood')|here('riser')
        color=np.tile([94,66,46],(len(x),1)).astype('f')
        color[wood]=[70,43,29]
        put(color,1+.23*grain+.065*fine+.13*cloud-.23*here('riser')-.31*ga(abs(w)-488,50)*wood,10,.73,.027*grain)
        region('Feather','Fletch','fletch')
        q=g['pos'][5]*1000
        axis=q-[129,134,1074]
        axis/=np.linalg.norm(axis)
        across=np.cross([0,1,0],axis)
        across/=np.linalg.norm(across)
        d=data[k,:3]-q
        u=d@across
        length=d@axis
        tail=here('Feather')
        # Each vane has its own shaft. Identify the eight closed arrow vanes by their source triangles.
        start=np.flatnonzero(g['parts'][g['part']]=='Fletching')[0]
        vane=(g['f'][src[k],0]-start)//16
        u-=np.array([-28,-8,8,28,-10,10,-10,10])[vane.clip(0,7)]*here('Fletch')
        u[tail]=X[tail]-q[0]+33*across[0]-axis[0]*np.array([-87,-202,-317])[np.clip(np.round((-length[tail]-169)/115).astype(int),0,2)]-1.6
        length[tail]=-z[tail]
        live=here('fletch')
        j=list(g['names']).index('Arrow')
        p=(data[k,:3][live]-1000*g['pos'][j])@g['R'][j]
        u[live]=np.hypot(*p[:,:2].T)-6
        length[live]=-p[:,2]
        assert (live|tail|here('Fletch')).all()
        barbs=sin(1.33*(length-1.6*abs(u))+.53*mid+.32*fine)
        stem=ga(u,1.7)
        color=np.tile([143,137,156],(len(x),1)).astype('f')
        color[tail]=[219,217,211]
        gap=sat((abs(u)-7)/5)*(~tail)
        put(color,1+.32*stem-.4*gap+.05*cloud+.042*fine+.076*barbs,2,.85,.042*barbs+.13*stem)
        assert cls.min()>0 and np.isfinite(rgb).all()
        return np.c_[rgb,rough*255,cls,bump,mask*255]
    return paint
