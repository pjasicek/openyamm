"""Direct surface painting in anatomical and local material coordinates, then fill UV gutters."""
from bake import W,P,ss,un
from anatomy import bow
from scipy.ndimage import distance_transform_edt,map_coordinates
import numpy as np
from PIL import Image
import sys
T=W/'maps'
T.mkdir(exist_ok=True)
noise=np.random.default_rng(815).standard_normal((73,77,79),dtype='f4')
def grain(p,mm):
    return map_coordinates(noise,(p/mm).T,order=1,mode='grid-wrap')
def sq(x):return np.exp(-x*x)
def coat(c,t,w):
    return c+(np.array(t)-c)*np.asarray(w)[:,None]
def portrait(u,v):
    # Both samples come from the painted head design. Only use the curl field
    # inside the rear silhouette, so there is no white fringe or printed-on hairline.
    original=Image.open(P.parent/'mm6_natf_codex/references_hd/head_design.png').convert('RGB')
    assert original.size==(1983,793)
    return np.column_stack([map_coordinates(ch,[v,u],order=1,mode='nearest',output='f4')
                            for ch in np.asarray(original).transpose(2,0,1)])
def curls(p):
    # Project from three axes with a broad continuous transition round the crown.
    q=un(p-[0,-18,1517])
    blend=q**6
    blend/=blend.sum(1,keepdims=True)
    colors=np.zeros_like(p)
    for i,(a,b) in enumerate([(1,2),(0,2),(0,1)]):
        u=q[:,a]*np.sign(q[:,i])
        v=q[:,b]
        t=[.36,-.23,-1.05][i]+(q[:,i]<0)*.82
        colors+=portrait(1732+193*(u*np.cos(t)-v*np.sin(t)),308-182*(u*np.sin(t)+v*np.cos(t)))*blend[:,i,None]
    assert np.max(colors)<232
    return colors
def surface(label,p,n,high,oc,elev,quill):
    name=label.split('.')[-1] if label.startswith(('shield.','blade.')) else label.split('.')[0]
    x,y,z=p.T
    a=abs(x)
    color=lambda rgb:np.tile(np.array(rgb,float),(len(p),1))
    rough=201
    metal=0
    dye=0
    strength=.68
    if name in ('Head','Skin'):
        head=name=='Head'
        target=np.array([113,64,37] if head else [112,63,36])
        # Warm convex planes. Keep the whole underside of the jaw in the same skin range.
        pores=grain(p,.48 if head else 1.05)
        l=high[:,2]
        value=((10.3 if head else 24.5)*l+2.6*grain(p,17)+2.5*grain(p,4.6)+4.8*pores
               +5.8*np.tanh(elev*.95)-34*oc)
        c=color(target)+value[:,None]*[1.15,.88,.66]
        c+=np.maximum(0,-l[:,None])*[-2,1,6]
        rough=186+pores*12-l*9
        strength=.87
        if head:
            z=z+23.5
            m=ss(-70,-123,y)
            def blush(cx,cz,rx,rz):
                return m*sq((a-cx)/rx)*sq((z-cz)/rz)
            c+=blush(44,1554,22,14)[:,None]*[20,6,6]
            c+=blush(0,1554,9,21)[:,None]*[25,21,15]
            c+=blush(0,1489,22,12)[:,None]*[12,9,8]
            c+=blush(33,1582,22,9)[:,None]*[-19,-10,-2]
            c+=blush(12,1540,4,2)[:,None]*[-40,-29,-12]
            # Two tapering arcs, slight asymmetry, brows feather into temples.
            t=(a-11)/45
            arc=1590+7.0*np.sin(np.pi*t*.94)+.46*np.sign(x)+.24*grain(p,3)
            width=2.84-1.53*ss(.37,1,t)
            brow=ss(-.01,.155,t)*ss(1.02,.77,t)*ss(width+1.56,width-1.5,abs(z-arc)-.24*pores)
            c=coat(c,[30,15,12],brow*ss(-74,-105,y)*.98)
            # Eyelid and lash roots, tapered at the tear duct.
            t=(a-33)/16
            lid=1575.9+5.25*(1-t*t)+1.2*t
            eye=ss(1.13,.77,abs(t))*m
            c=coat(c,[31,12,10],.94*eye*sq((z-lid)/1.8))
            c=coat(c,[64,26,17],.5*eye*sq((z-lid-4)/1.5))
            c+=((eye*sq((z-1570-4*t*t)/1.6))[:,None]*[18,12,9])
            # Shape both lips around the actual intersection of the perimeter loops.
            dz=z-bow(a)
            taper=ss(26,16,a)
            lip=m*ss(26,19,a)*ss(2+7*taper,1+3*taper,abs(dz))
            c=coat(c,[94,35,27],lip)
            c=coat(c,[148,74,55],lip*ss(.5,-3,dz))
            c=coat(c,[54,20,16],sq(dz/1.26)*m*ss(26,18,a))
            c+=lip[:,None]*(sq((dz+3.8)/1.6)*sq(x/12)*30+pores*4)[:,None]
            rough-=lip*39
            # Register the frontal portrait to brow arch, eyes, alae, mouth and chin.
            u=271+x*np.interp(z,[1480,1516,1542,1576,1596],[1.49,1.81,1.60,1.62,1.58])
            v=np.interp(z,[1476,1506,1516,1525,1540,1554,1576,1596,1605],[514,463,441,419,392,365,328,290,266])
            study=portrait(u,v)
            # Eyeballs and lash roots are independent surfaces. Keep the two dark arcs.
            coverage=m*ss(63,49,a)*ss(1480,1497,z)*ss(1606,1601,z)
            coverage*=1-ss(12,5,abs(z-1576))*ss(19,13,abs(a-33))
            light=study*[.71,.56,.45]+[-7,-3,-5]
            coverage*=1-.88*sq((a-20)/7)*sq((z-1545)/12)
            c=coat(c,light,coverage*.51*(1-.66*brow))
            c+=blush(28,1553,37,29)[:,None]*[12,9,5]
            c+=blush(0,1601,55,7)[:,None]*[28,17,10]
            c+=blush(0,1587,10,9)[:,None]*[12,8,5]
            c=coat(c,[28,13,10],.51*brow*m)
        else:
            # Follow the outer thigh, shin, deltoid and paired abdominal planes.
            front=ss(0,-95,y)
            planes=(sq((z-630)/171)*sq((a-117)/57)*19+sq((z-308)/120)*sq((a-164)/31)*12+
                    sq((z-1291)/85)*sq((a-235)/60)*22+
                    sq((z-1094)/74)*(sq((a-49)/40)*18-sq(x/14)*9))
            c+=((planes*front+9*np.tanh(elev*.8)+3*grain(p,2)-27*oc)[:,None]*[1,.76,.55])
            c+=(ss(405,460,a)*ss(1,0,high[:,1]))[:,None]*[23,19,12]
            c+=ss(40,5,z)[:,None]*[8,7,5]
            c+=(ss(320,155,a)*sq((z-630)/146)*sq((a-104)/52)*ss(0,-95,y))[:,None]*[17,13,8]
            c+=ss(320,135,a)[:,None]*sq((z-470)/58)[:,None]*[-9,-5,1]
        c+=target-np.median(c,axis=0)
        n[:,:2]+=np.c_[pores,grain(p+.35,.61 if head else 1.13)]*.037
    elif name in ('Eye','Iris','Pupil'):
        dx=x-33*np.sign(x)
        dz=z+23.5-1575.9
        r=np.hypot(dx,dz)
        if name=='Eye':
            c=color([137,120,105])-ss(-1,6,dz)[:,None]*[52,48,41]-ss(9,17,r)[:,None]*[32,32,28]
        elif name=='Iris':
            fibers=grain(p,.54)+np.sin(np.arctan2(dx,dz)*37)
            c=color([89,43,17])+(fibers*7-22*ss(0,5,dz))[:,None]
            c=coat(c,[24,14,11],ss(5.1,7.2,r))
        else:c=color([15,10,9])
        c=coat(c,[235,210,171],sq((dx+2.55)/1.15)*sq((dz-2.25)/1.05))
        rough=110
    elif name=='Hair':
        # Curls and individual highlights from the painting, depth from the sculpt.
        ridge=np.tanh(.67*(elev-1.68))
        c=curls(p)*[.47,.40,.39]+[22,12,10]
        c+=(ridge*13-20*oc+high[:,2]*4)[:,None]*[1,.76,.58]
        c+=(ss(2.4,5,elev)*(1-oc))[:,None]*[14,7,3]
        c=np.maximum(c,[22,10,8])
        rough=192-18*ridge
        strength=.91
    elif name in ('HipFur','Cap','Cuff'):
        u,t,j=quill.T
        u=u*1000
        t=t*1000
        rachis=ss(2.4,.48,abs(u))
        wave=1.22*(t-.79*abs(u)-.00265*u*u)+1.4*np.sin(t*.112)+.3*j
        fibers=12*np.sin(wave+grain(p,2.9))+8*np.sin(.47*wave)+6*np.sin(wave*2.7+.2*np.sin(t*.24))
        breaks=ss(.78,1,np.sin(wave*.29+.43*j))*ss(2,17,abs(u))
        fade=ss(-62,32,t)
        c=color([159,149,138])+(fibers*1.52+9*grain(p,1.3)+19*np.sin(7.5*j)+64*(fade-.52)-47*breaks+6*elev)[:,None]
        c+=ss(7,1,abs(u))[:,None]*[-20,-21,-24]
        c=coat(c,[223,209,183],rachis*(.9-.3*breaks))
        if 'Down' in label or 'Under' in label:c*=.86
        c-=oc[:,None]*[88,96,98]
        c-=ss(10,32,abs(u))[:,None]*[29,25,19]
        rough=217
        strength=.91
    elif name=='Collar':
        u=np.hypot(x,(y+20)*1.13)
        rim=sq((u-122)/2)+sq((u-75)/2)
        wear=grain(p,2.1)*7+grain(p,12)*10+grain(p,[.8,14,3])*4
        c=color([199,149,58])+(wear+rim*27+high[:,2]*9)[:,None]*[1,.9,.57]
        rough=142+wear*.8-rim*18
        metal=210+np.minimum(0,wear)*1.6
    elif name in ('Green','Tan','Hide','Grip','Tab','Stitch','Hook','Mount','Rib'):
        dye=255 if name=='Green' else 0
        base=dict(Green=[119,127,59],Tan=[152,116,54],Hide=[64,41,26],Grip=[77,40,22],
                  Tab=[110,62,32],Stitch=[199,167,108],Hook=[75,38,21],Mount=[197,139,49],Rib=[177,122,57])
        ridge=abs(x-108+49*(y+213)/735)
        grainy=grain(p,2.5)
        d=grain(p,[15,42,16])*9+grain(p,8.0)*6+grainy*9+grain(p,1.1)*6
        scars=ss(.13,.01,abs(grain(p,[21,63,30])))*ss(-.3,.65,grain(p,29))
        d+=24*scars+10*np.tanh(elev)-28*ss(35,0,ridge)+14*ss(89,159,ridge)
        c=color(base[name])+(d-42*oc)[:,None]*[1,.86,.61]
        n[:,:2]+=np.c_[grainy,grain(p+1.47,2.1)]*.14
        rough=179+d*.44
    elif name in ('Necklace','Ivory','Pommel','Ring'):
        t=(207-y)/684
        w=1+24*(1-np.clip(t,0,1)**1.74)
        stria=grain(np.c_[x*22/w,y,z],[.85,92,42])
        root=ss(.49,.04,t) if name=='Ivory' else .5 if name=='Pommel' else .21
        c=color([211,199,169])+(-28*root+6*stria+grain(p,5)*4+grain(p,1.1)*2.8-44*oc)[:,None]*[.56,.84,1.]
        if name=='Necklace':c+=(48*high[:,2]+37*high[:,0]-11)[:,None]
        if name=='Ivory':c+=ss(.77,1.13,-x/w)[:,None]*[19,22,29]
        rough=153+20*root+5*stria
    elif name=='Lining':
        c=color([59,38,24])+grain(p,4)[:,None]*8
    else:
        dye=255
        base=dict(Band=132,Plate=99,Rim=135,Armour=94,Back=75,Edging=164,Legging=135,
                  HipCord=115,Waist=114,Loin=90,LoinInside=64,Panel=120)
        value=base[name]
        if name in ('Loin','LoinInside','Panel'):
            u=y if name=='Panel' else x
            warp=2.24*u+.4*grain(p,9)+z*.15
            weft=2.46*z+.4*grain(p,8)-u*.17
            yarn=8*np.sin(warp)*np.sin(weft)+6*np.sin(warp)+4*np.cos(weft)
            worn=ss(46,68,abs(x)) if name!='Panel' else ss(660,620,z)
            value+=yarn+8*grain(p,2.1)+grain(p,14)*8+9*np.sin(.087*u+.011*z)+14*worn+6*np.tanh(elev)
            value+=18*np.tanh((y+142)/9)
            rough=217+yarn*.55
        elif name in ('Waist','HipCord','Legging','Edging','Rim'):
            value+=10*np.sin(.44*x+.488*y+.298*z)+grain(p,4)*10+grain(p,1.4)*9+27*high[:,2]
            rough=162
        else:
            if name=='Band':
                h=z+23.5+7*(x/73)**2-1604
                edge=np.minimum(h,32-h)
                value+=ss(7,1,edge)*31-ss(2.4,0,abs(edge-3.1))*32+15*sq((x+15)/21)
            if name=='Plate':
                if label.endswith('Back'):value-=38
                else:value+=64*sq((a-86)/39)*sq((z-1232)/27)-38*sq(x/13)+21*high[:,2]
            pebble=grain(p,1.95)
            value+=grain(p,14)*8+pebble*10+grain(p,4)*6+10*high[:,2]
            rough=154-9*pebble
            n[:,:2]+=np.c_[pebble,grain(p+1.7,1.95)]*.113
        c=color([0,5,-58])+np.asarray(value-43*oc)[:,None]
    orm=np.column_stack(np.broadcast_arrays(255*(1-oc),rough,metal))
    assert np.isfinite(c).all() and np.isfinite(orm).all()
    n[:,:2]*=strength
    return c,un(n),orm,dye
def save(mask,pixels,path):
    img=np.zeros((*mask.shape,3),'u1')
    img[mask]=np.rint(np.clip(pixels,0,255)).astype('u1')
    img[~mask]=img[tuple(nearest[:,~mask])]
    out=Image.fromarray(img)
    if 'basecolor' not in path.name and out.width>1024:out=out.resize((1024,1024),Image.Resampling.LANCZOS)
    out.save(path,compress_level=3)
def paint(which):
    global nearest
    g=dict(np.load(W/f'bake_{which}.npz'))
    m=g['mask']
    nearest=distance_transform_edt(~m,return_distances=False,return_indices=True)
    pixels=np.empty((m.sum(),4,3),'f4')
    for j,label in enumerate(g['names']):
        k=g['part']==j
        if not k.any():continue
        c,n,orm,dye=surface(label,g['pos'][k]*1000,*[g[s][k] for s in ('normal','high','occ','elev','quill')])
        print(label,len(c),np.median(c,axis=0).round(1),flush=True)
        pixels[k,0]=c
        pixels[k,1]=n*127.5+127.5
        pixels[k,2]=orm
        pixels[k,3]=[dye,0,0]
    for j,name in enumerate(('basecolor','normal','orm','mask')):
        save(m,pixels[:,j],T/f'natf_{which.lower()}_{name}.png')
for group in sys.argv[1:]:paint(group)
