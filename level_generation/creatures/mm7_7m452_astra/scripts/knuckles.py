"""Re-topologise the MPFB left hand in grip space, with shared interdigital webs.
Measurements are millimetres. Mirror through the fold plane for the other hand."""
import json
from pathlib import Path
import numpy as np
from functools import lru_cache

@lru_cache(None)
def outline():
    P=Path(__file__).resolve().parents[1]
    J=json.loads((P/'work/joints.json').read_text())
    root=lambda n:np.array(J[n+'.L'][0])
    unit=lambda x:x/np.linalg.norm(x)
    w=root('wrist')
    y=unit((root('finger3-1')+root('finger4-1'))*.5-w)
    z=unit(np.cross(root('finger2-1')-root('finger5-1'),y))
    basis=np.stack([np.cross(y,z),y,-z],1)
    src=np.load(P/'work/hand_base.npz')
    q=(src['v']-w)@basis*1000
    q=q[(abs(q[:,0])<76)&(abs(q[:,2])<45)]
    # Set knuckle widths and offsets from the metacarpal heads and the wrist
    # outline from two transverse sections. Pull in the outer edge under the cuff.
    heads=np.array([root('finger%d-1'%i)-w for i in [5,4,3,2]])@basis*1000
    heads[:,0]-=heads[:,0].mean()
    heads[:,0]*=70/np.ptp(heads[:,0])
    cuts=[]
    for y0 in [-24,1,39,68,92]:
        s=q[abs(q[:,1]-y0)<13]
        cuts.append([np.ptp(s[:,0]),np.ptp(s[:,2])])
    print('MPFB transverse sections',np.round(cuts,1),'knuckles',heads.round(1))
    return np.array(cuts),heads

def surface(joints,base,twist,side):
    cuts,heads=outline()
    v=[];f=[];wt=[]
    def add(p,b=base):
        wt.append(b)
        v.append(np.array(p))
        return len(v)-1
    def band(a,b,skip=()):
        for j in range(len(a)):
            if j in skip:continue
            u=(j+1)%len(a)
            x,y,z,t=a[j],a[u],b[u],b[j]
            if np.linalg.norm(v[x]-v[z])<np.linalg.norm(v[y]-v[t]):f.extend([(x,y,z),(x,z,t)])
            else:f.extend([(x,y,t),(y,z,t)])
    def cap(loop,p):
        for i,k in enumerate(loop):f.append((loop[i-1],k,p))
    def blend(a,b,t):return {a:1-t,b:t}
    sections=[]
    for j,(y,r,h,o) in enumerate([(-38,32,28,0),(-10,32,28,0),(14,34,25,0),(40,43,20,-7),(68,49,17,-6),(85,48,13,-1)]):
        row=[]
        if j<5:
            r+=np.clip(.22*(cuts[j,0]*.5-r),-1.6,1.6)
            h+=np.clip(.21*(cuts[j,1]*.5-h),-1.3,1.3)
        w=blend(twist,base,[0,.39,.95,1,1,1][j])
        for i in range(20):
            b=(i if i<10 else 18-i)
            a=(b-4)*.25
            x=r*a
            t=1 if i>9 else -1
            g=np.sqrt(max(0,1-.80*a*a))
            z=h*g*t+o
            if i in (9,19):x=r*1.065*(1 if i==9 else -1);z=o
            if j<5:
                # The thenar and hypothenar eminences flank a shallow hollow.
                z+=(3 if t==1 else -1.6)*np.exp(-((abs(a)-.61)/.27)**2)*np.sin(j*.72)
                if i in (11,12,13):z+=[0,3,8,7,1][j]
                if i in (9,19):x*=.96
                row.append(add([x,y,z],w))
            else:
                q=int(np.clip(b//2,0,3))
                y0=96+.40*(heads[q,1]-heads[:,1].mean())-3*(q==0)
                if i in (9,19):z=1;x=np.sign(x)*47
                else:
                    z=(-10-6*(b%2)) if t<0 else (10.9+1*(b%2))
                    if t<0:y0+=3*(b%2)
                row.append(add([x,y0,z],blend(base,joints[4-q][1],.32 if b%2 else .16)))
        if j:band(sections[-1],row,[10,11] if j in [3,4] else ())
        sections.append(row)
    cap(sections[0][::-1],add([0,-38,0],twist))
    end=sections[-1]
    webs=[end[19]]+[add([x,96,1]) for x in [-24,0,24]]+[end[9]]
    for i in range(4):
        js=joints[4-i]
        a=2*i
        row=[end[a],end[a+1],end[a+2],webs[i+1],end[16-a],end[17-a],end[18-a],webs[i]]
        x=[-35,-12,11.8,35][i]+np.clip(.15*(heads[i,0]-[-35,-12,11.8,35][i]),-.4,.4)
        scale=[.89,.986,1.04,1][i]
        rad=[10.2,11.0,11.5,11.0][i]
        ws=[js[1],blend(js[1],js[2],.54),js[2],blend(js[2],js[3],.48),js[3],js[3]]
        def curve(a):return np.array([x,77+46.8*np.sin(a),48-46.8*np.cos(a)])
        for k,d in enumerate([60,92,124,156,186,202]):
            a=np.radians(d*scale)
            radius=rad*[1,1.0,.94,.95,.94,.78][k]
            N=np.array([0,np.sin(a),-np.cos(a)])
            ring=[add(curve(a)+radius*(np.array([np.sin(t),0,0])+np.cos(t)*N),ws[k])
                  for t in (np.arange(8)-1)*np.pi/4]
            band(row,ring);row=ring
        cap(row,add(curve(np.radians(208*scale)),js[3]))
    # Eight edges cut into the palm become the thumb root.
    loop=[sections[j][i] for j,i in [(2,10),(2,11),(2,12),(3,12),(4,12),(4,11),(4,10),(3,10)]]
    js=joints[0]
    ws=[blend(base,js[1],.77),blend(js[1],js[2],.54),js[2],blend(js[2],js[3],.48),js[3],js[3],js[3]]
    path=np.array([[42,30,26],[51,27,42],[55,30,62],[54,38,86],[48,47,102],[42,54,109],[35,59,114],[30,62,116]])
    row=loop
    for i,(p,r) in enumerate(zip(path,[13,13,13,13,12,11,8])):
        axis=path[i+1]-path[max(i-1,0)];axis=axis/np.linalg.norm(axis)
        y=np.cross(axis,[1,0,0]);y/=np.linalg.norm(y)
        x=np.cross(y,axis)
        pts=[p+r*(np.cos(t)*x+np.sin(t)*y) for t in np.arange(8)*np.pi/4]
        if i==0:
            candidates=[np.roll(pts[::sgn],j,axis=0) for sgn in (-1,1) for j in range(8)]
            best=np.argmin([np.linalg.norm(np.array(v)[row]-b) for b in candidates])
            sg=(-1,1)[best//8];rot=best%8
        ring=[add(q,ws[i]) for q in np.roll(pts[::sg],rot,axis=0)]
        band(row,ring);row=ring
    cap(row,add(path[-1],js[-1]))
    f=np.array(f)
    # Order across the thumb root follows the circumferential palm loop.
    e=np.vstack([f[:,[i,(i+1)%3]] for i in range(3)])
    assert set(map(tuple,e))==set(map(tuple,e[:,::-1])) and len(np.unique(e,axis=0))==len(e)
    u,inv=np.unique(f,return_inverse=True)
    assert len(u)-len(e)//2+len(f)==2
    return np.array(v)[u]*[.001,.001,-side*.001],inv.reshape(-1,3),[wt[i] for i in u]

