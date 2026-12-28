"""Direct bind-space brush fields, evaluated at 4096 and integrated once."""
from bake import *
from portrait import overlay,skin,base,mix,noise,bell
from shape import S
from numpy import sin,cos,abs,arctan2
import os

def paint(label,p,n):
    X,y,z=p.T
    x=abs(X)
    a=arctan2(X,-y)
    mask=np.zeros_like(p)
    metal=0
    cls=8
    if label=='Skin' or label.startswith('Palm'):
        c=skin(p,n,label!='Skin')
        rough=207+10*noise(X/6,y/6,z/7)
        cls=1
        if label!='Skin':
            from shape import B,R
            hand='B_'+label[-1]+'_Hand'
            u,v,h=((p-B[hand]*1000)@R[hand]).T
            if label[-1]=='L':h=-h
            for i,(l,k) in enumerate([(35,1),(12,1.04),(-12,.986),(-35,.89)]):
                angle=arctan2(77-v,h-48)
                d=(angle-np.radians(196*k-180))*46.8
                nail=(u-l)**2/43+d*d/61
                top=S(51,55,np.hypot(v-77,h-48))*S(77,85,h)
                c=mix(c,[91,83,48],top*S(1.7,.98,nail))
                c=mix(c,[182,176,112],top*S(1.18,.72,nail))
                c+=14*(top*bell(nail,.67))[:,None]
                c-=19*bell(angle-np.radians(156*k-180),.055)[:,None]*bell(u-l,9)[:,None]
    elif label in ['Eye','Iris','Pupil']:
        c=base({'Eye':[173,147,90],'Iris':[172,85,24],'Pupil':[15,9,6]}[label],p)
        c+=bell(X-32*np.sign(X),.81)[:,None]*bell(z-1597,.85)[:,None]*177
        rough=90
        cls=6
    elif label=='Lock':
        # Unroll the arch through the crown into the trailing three tips.
        h=arctan2(y-66,z-1711)
        u=np.interp(h,[-1.37,-.85,-.40,-.055,.34,1.08,2,2.52,2.71,2.88],
                    [0,37,70,96,125,164,207,260,314,336])
        c=overlay('locks',X+28,u)[:,:3]
        mask[:,2]=255
        rough=187-.15*(c[:,0]-128)
        cls=2
    elif label in ('Doublet','Panels'):
        # Interlaced ogees over an offset chain stitch, changing scale
        # through the fitted waist. A narrow, dark bound neckline.
        u=abs(a)*180
        q=z-22*bell(u-94,82)*bell(z-1250,92)
        u+=16*sin(.018*u)*sin(.013*z)
        t=.312*q+sin(.028*u)+.62*cos(.051*q+.035*u)
        b=.414*u+.39*sin(.022*q)+.35*sin(.038*u+.023*q)
        line=abs((b+pi)%(2*pi)-pi)/.414
        chain=bell(line-2.6-1.7*cos(t),1)
        phi=.064*q-1.12*cos(u*.071)+.26*sin(.03*z)
        arc=(19*abs(a)+.39*sin(phi)+.23*sin(.032*q))
        loop=abs((arc+pi)%(2*pi)-pi)
        thread=loop-1.49-.97*sin(phi)
        edge=bell(thread,.37)+.64*bell(loop-.63-.36*cos(phi),.2)*S(.12,.75,sin(phi))
        yarn=sin(.91*z+.17*u)*cos(.78*u-.27*q)
        tone=162-58*edge+22*bell(thread-.39,.29)+19*chain+13*yarn+13*noise(.36*u,.39*q,.062*y)
        tone+=12*noise(X*.034,y*.04,z*.059)+6*noise(X*.17,y*.3,z*.14)
        if label=='Doublet':
            neck=1340+30*S(-70,80,y)-82*S(121,191,x)
            d=neck-z
            rim=101+19*bell(d-4,2)+9*noise(X/3,y/4,z/3)+38*bell(d-16,1.7)*S(-.45,.16,sin(.82*u))
            tone=tone+(rim-tone)*S(24,18,d)
            tone+=S(-45,-130,y)*(16*bell(z-1270,53)*bell(x-82,71)-14*bell(x,10)-21*bell(z-1201,13))
            tone-=27*S(1028,989,z)
        else:
            tone-=26*S(907,939,z)+23*S(828,811,z)
        c=np.repeat(tone[:,None],3,1)
        rough=213+10*yarn
        mask[:,0]=255
    elif label=='Hose':
        a=arctan2(x-99-(920-z)*.08,-y-5)
        r=18*a+.25*sin(z*.061+3*a)
        yarn=sin(.93*z+2.6*abs((r+pi)%(2*pi)-pi))
        rib=cos(r)+.31*cos(2*r)
        tone=149+24*rib+10*yarn+6*cos(4*r)+10*noise(x/3,y/5,z/6)
        tone+=13*bell(z-501,32)-28*S(725,811,z)-28*S(461,371,z)
        c=np.repeat(tone[:,None],3,1)
        rough=221-7*rib
        mask[:,1]=255
    elif label in ('Fleece','Hem'):
        # Warm curled roots, pale tapered flyaway ends.
        u=X+.31*y+2.8*sin(z*.28+.033*y)
        v=y+.24*z+1.8*cos(.43*X+.18*z)
        t=z+.2*X
        curl=noise(u/6,v/5,t/11)+.54*noise(u/2.2,v/2.5,t/6)
        pale=noise(u/1.6,v/2,t/4.2)
        c=base([193,183,166],p)+(21*curl+12*pale)[:,None]
        c=mix(c,[134,103,71],.38*S(-.3,-1.2,curl))
        cls=2
        rough=232
    elif label in ('Boot','Instep'):
        a=arctan2(x-160+.065*(z-84),-y)
        if label=='Boot':u,h=78*a,z
        else:u,h=x-160+.13*y,-y+z
        u=u+1.8*sin(.04*h+.053*u)+.9*noise(.1*u,.071*h,.08*X)
        root=noise(.104*u,.059*h,.032*y)
        fibres=noise(.48*u,.104*h,.12*X)+.68*noise(.84*u,.14*h,.1*y)
        c=base([116,77,43],p)+(24*root+22*fibres+8*noise(.27*y,.4*X,.15*z))[:,None]
        c-=16*bell(z-143-12*cos(a*3+z*.028),6)[:,None]+14*bell(z-184+10*sin(3*a),6)[:,None]
        c+=21*bell(z-354-56*bell(a,.59),3)[:,None]
        c-=20*S(46,8,z)[:,None]
        cls=2
        rough=222-9*fibres
    elif label=='Sole':
        c=base([177,122,53],p)+15*noise(x*.31,y*.32,z*.3)[:,None]-44*S(3,-2,z)[:,None]
        rough=188
    elif label in ['Belt','Tie'] or label.startswith('Cuff'):
        belt=label=='Belt'
        w=abs(z-964) if belt else abs((545-x)*.564+.82*(z-898)-83)
        end=33 if belt else 64
        grain=noise(X*.39,y*.36,z*.52)
        scuff=noise(X/13,y/11,z/8)
        rolled=S(end-7,end+2,w+1.4*grain)
        stitch=bell(w-end+8,1.34)*S(-.4,.15,sin((a*152 if belt else .78*(x-y))+.4*scuff))
        c=base([155,103,34] if belt else [119,75,47],p)
        c+=(14*grain+12*scuff+38*rolled+46*stitch-26*bell(w-end+11,1.6))[:,None]
        rough=174+14*scuff-33*rolled
    elif label=='Haft':
        phase=arctan2(y,z)
        along=noise(X*.009,y*.32,z*.34)
        fibre=cos(54*phase+2.4*sin(.018*X+phase)+along)
        c=base([166,116,69],p)+(14*along+10*fibre+10*noise(X*.043,y*.42,z*.4))[:,None]
        c-=24*(bell(X,67)+bell(X-313,58)+bell(X-562,42)+bell(X-770,48))[:,None]
        cls=10
        rough=174
    else:
        pit=noise(X*.76,y*.86,z*.6)
        scar=noise(X/6,y/5,z/4)
        scale=np.clip(-pit-.58,0,1)
        c=base([197,148,63] if label=='Buckle' else [204,202,183] if label.startswith('Stud') else [126,122,115] if label=='Bands' else [145,143,138],p)
        edge=0
        if label=='Hook':
            edge=S(6.4,.75,abs(z)+.39*pit)
            c+=(edge*104-22*bell(abs(z)-5,1))[:,None]
        if label=='Bands':
            edge=bell(abs(X-501)-34,5)+bell(abs(X-776)-30,5)
            c+=48*edge[:,None]
        c+=(16*scar+11*pit-55*scale)[:,None]
        rough=137-56*edge+55*scale+11*scar
        metal=(146+29*edge if label=='Hook' else 164+46*edge)-42*scale
        cls=9
    return np.column_stack((c,mask,np.broadcast_to(rough,len(p)),np.broadcast_to(metal,len(p)),np.full(len(p),cls)))

def evaluate(g,idx,w):
    f=g['f']
    v=g['v']
    norm=fast.vnormals(v,f).astype('f4')
    labels=g['mat'][idx]
    values=np.empty((len(idx),9),'f4')
    for num,name in enumerate(g['mats']):
        ids=np.flatnonzero(labels==num)
        if not len(ids):continue
        for ii in np.array_split(ids,len(ids)//220000+1):
            t=f[idx[ii]]
            p=interp(v[t],w[ii])*1000
            n=unit(interp(norm[t],w[ii]))
            values[ii]=paint(name,p.astype('f4'),n)
    return values

def write_maps(part,h,y,x,values,ss,ao):
    out,valid=reduce(y,x,values,h,ss)
    assert np.isfinite(out).all()
    color=out[:,:,:3]*(.58+.42*ao[:,:,None])
    pack=lambda a:np.rint(a.clip(0,255)).astype('u1')
    store(part,'basecolor',pack(color),valid)
    store(part,'orm',pack(np.dstack((ao*255,out[:,:,6:8]))),valid)
    if not part.startswith('bill'):
        store(part,'region_mask',pack(out[:,:,3:6]),valid)
        print(part,'coverage',np.count_nonzero(np.array(Image.open(T/f'{part}_region_mask.png')),axis=(0,1)))
    if 'LOD' not in part:
        # Keep classes discrete at chart borders.
        classes=np.zeros((h,h),'u1')
        classes[y//ss,x//ss]=values[:,8].astype('u1')
        Image.fromarray(classes).save(T/f'{part}_material_classes.png')
def compose(part):
    a=np.load(W/f'{part}_uv.npz')
    uv=a['uv'].astype('f4')
    uv[:,:,1]=1-uv[:,:,1]
    h=int(a['size'])
    g=dict(np.load(W/('bill.npz' if part=='bill' else 'rig.npz')))
    y,x,face,w=samples(uv,h*4)
    values=evaluate(g,a['which'][face],w)
    d=np.load(W/f'{part}_bake.npz')
    ao=d['maps'][:,:,3]
    near=distance_transform_edt(~d['valid'],return_distances=False,return_indices=True)
    write_maps(part,h,y,x,values,4,ao[tuple(near)])
    print(part,len(w),'direct samples, weak 0',flush=True)
if __name__=='__main__':
    for part in os.getenv('PARTS','head body bill').split():compose(part)
