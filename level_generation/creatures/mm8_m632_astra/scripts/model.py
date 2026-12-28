"""Parametric sections in mm, x screen right, y forward, z up. Closed pieces, with named deform groups."""
import numpy as np
from scipy.spatial.transform import Rotation
from math import sin,cos,pi
from pathlib import Path
P=Path(__file__).resolve().parents[1]
I=np.eye(3)
a=np.asarray
def rx(t):return Rotation.from_euler('x',t,degrees=True).as_matrix()
def ry(t):return Rotation.from_euler('y',t,degrees=True).as_matrix()
def rz(t):return Rotation.from_euler('z',t,degrees=True).as_matrix()
def norm(x):return np.linalg.norm(x)
def unit(x):return x/norm(x)
def align(x,y):
    u,v=unit(x),unit(y)
    return Rotation.from_quat([*np.cross(u,v),1+np.dot(u,v)]).as_matrix()
def tr(p,r=I):
    m=np.eye(4);m[:3,:3]=r;m[:3,3]=p
    return m
def at(m,p):return m[:3,:3]@p+m[:3,3]
skin='ad6245'; ruddy='c6774c'; lip='854138'; dark='352532'; silver='bdc2c0'
hair=white='f1eee3'; grey='bcbcc0'; brass='c89853'; gold='e8b86a'
iron='514a4a'; mail='82705b'; edge='a48b6a'; horn='c49f71'; leather='503734'
violet='534064'; linen='e5dfcb'; hide='6c5548'; fur='493b39'; wood='d9a570'
pieces=[]
def hair_normals(points,names,n):
    # The locks share one elliptical envelope. Carry the main fall's tangent
    # down to each finer tip, including where the lower beard swings free.
    def normalized(v):
        return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-10)
    for name in ('Beard','Hair'):
        ids=np.flatnonzero(names==name)
        if name=='Hair':ids=ids[40:]  # skip the chin
        core=points[ids[:84 if name=='Beard' else 60]].reshape(-1,12,3)
        center=core.mean(axis=1)
        left=normalized(core[:,3]-center)
        front=normalized(core[:,0]-center)
        length=np.linalg.norm(np.diff(center,axis=0),axis=1)
        d=points[ids,None,:]-center[:-1]
        along=normalized(np.diff(center,axis=0))
        u=np.clip(np.sum(d*along,axis=2)/length,0,1)
        side=d-along*(u*length)[:,:,None]
        j=np.sum(side**2,axis=2).argmin(axis=1)
        q=np.arange(len(j))
        def interp(axes):
            return normalized(axes[j]+(axes[j+1]-axes[j])*u[q,j,None])
        x,y=interp(left),interp(front)
        dx,dy=(np.sum(side[q,j]*axis,axis=1) for axis in (x,y))
        grad=x*dx[:,None]+y*dy[:,None]*(3 if name=='Beard' else 1.3)
        n[ids]=normalized(.84*normalized(grad)+.16*n[ids])
    return n

def shell(name,col,bone,rows,weights=None):
    rows=a(rows);m,n=rows.shape[:2]; f=[]
    for j in range(m-1):
        for i in range(n):
            l=j*n+i;r=j*n+(i+1)%n
            f.extend([[l,r,r+n],[l,r+n,l+n]])
    if name in ('Apron','Scales','Mantle'):
        for i in range(n//2-1):
            o=(m-1)*n
            for tri in ([i,i+1,n-1-i],[i+1,n-2-i,n-1-i]):
                f.extend([tri[::-1],[o+l for l in tri]])
    else:
        for i in range(1,n-1):f.extend([[0,i+1,i],[(m-1)*n,(m-1)*n+i,(m-1)*n+i+1]])
    v=rows.reshape(-1,3);f=a(f)
    if np.linalg.det(v[f]-v.mean(0)).sum()<0:f=f[:,::-1]
    if weights is None:weights=[{bone:1}]*len(v)
    elif callable(weights):weights=[weights(*p) for p in v]
    else:weights=[w for w in weights for _ in range(n)]
    pieces.append((name,col,bone,v,f,weights))
def stack(name,col,bone,sections,n=12,weight=None,warp=None):
    rows=[]
    for z,x,y,w,d in sections:
        row=[]
        for t in np.arange(n)*2*pi/n:
            p=[x+w*sin(t),y+d*cos(t),z]
            row.append(warp(p,t) if warp else p)
        rows.append(row)
    shell(name,col,bone,rows,weight)
def cord(name,col,bone,path,n=8,weight=None,side=None):
    p=a([q[:3] for q in path],float);rows=[]
    for j,q in enumerate(path):
        z=unit(p[min(len(p)-1,j+1)]-p[max(0,j-1)])
        if side is None:side=I[np.argmin(abs(z))]
        side=unit(side-np.dot(side,z)*z);y=np.cross(z,side)
        rows.append([p[j]+side*q[3]*cos(t)+y*q[-1]*sin(t) for t in np.arange(n)*2*pi/n])
    shell(name,col,bone,rows,weight)
def ball(name,col,bone,p,r,n=8,m=4):
    if name in ('Boss','BeltStud','StudR','StudL','Spark','Nock','Nostril','Pupil','Iris','Ear'):
        n=6 if name in ('Boss','BeltStud') else 5 if name.startswith('Stud') else n
        v=a([[cos(t),0,sin(t)] for t in np.arange(n)*2*pi/n]+[[0,1,0],[0,-1,0]])*r+p
        f=a([[i,n,(i+1)%n] for i in range(n)]+[[i,(i+1)%n,n+1] for i in range(n)])
        pieces.append((name,col,bone,v,f,[{bone:1}]*len(v)))
        return
    x,y,z=p;w,d,h=r
    stack(name,col,bone,[(z+h*sin(t),x,y,w*cos(t),d*cos(t)) for t in np.linspace(-1.32,1.32,m)],n)
def blend(first,last,k):
    k=float(np.clip(k,0,1))
    return {first:1-k,last:k} if 0<k<1 else {first:1} if k==0 else {last:1}
H='B_Head';C='B_Spine2';B='B_Pelvis'
def head():
    # Orbital shelf, inset sockets, rounded malars and jaw.
    def face(p,t):
        x,y,z=p
        if y<30:
            x*=.90+.10*max(0,y/30)
        if y>28:
            y+=np.exp(-((abs(x)-58)/28)**2)*(10*np.exp(-((z+15)/21)**2)-9*np.exp(-((z-25)/14)**2))
        return x,y,z
    stack('Face',ruddy,H,[(-109,0,50,45,43),(-92,0,34,72,70),(-69,0,18,89,87),
        (-40,0,10,99,97),(-14,0,8,105,100),(5,0,7,106,98),(23,0,3,106,94),
        (39,0,3,108,102),(58,0,0,110,110),(96,0,0,101,103)],16,warp=face)
    stack('Nose',ruddy,H,[(-29,0,119,10,11),(-23,0,121,22,18),(-14,0,124,27,25),
        (-5,0,121,24,29),(6,0,113,18,29),(28,0,100,15,22),(55,0,89,22,19)],12)
    for s in (-1,1):
        def path(q):return [(s*x,y,z,*r) for x,y,z,*r in q]
        ball('Nose',ruddy,H,(s*22,120,-16),(14,16,11))
        ball('Nostril',dark,H,(s*20,134,-21),(7,3,4),7,3)
        # Eye whites terminate under the upper and lower lid rims.
        ball('Eye','e6d3ad',H,(s*47,90,20),(26,16,13),9,4)
        ball('Iris','63543b',H,(s*45,105,21),(9,2.4,10),10)
        ball('Pupil','251a1a',H,(s*45,107,21),(5.5,1.6,6),10)
        ball('Spark',white,H,(s*45-2,108.6,24),(1.6,1,1.7),6,3)
        cord('Lid',skin,H,path([(20,102,19,3),(30,104,23,5),(45,104,28,5),(58,101,30,6),(72,86,24,6),(83,71,16,3)]),6)
        cord('Lid',ruddy,H,path([(21,102,16,3),(34,103,12,4),(48,103,11,5),(62,96,12,6),(76,85,20,3)]),6)
        cord('Cheek',skin,H,path([(27,101,6,2),(43,97,2,5),(62,92,3,5),(79,81,10,2)]),5)
        cord('Brow',hair,H,path([(13,107,35,5),(27,109,35,11),(45,104,41,12),(69,93,45,11),(85,75,42,7),(99,64,32,1)]),8)
        cord('Brow',white,H,path([(25,111,40,4),(46,111,45,7),(75,96,51,5),(94,84,53,1)]),5)
        cord('Moustache',white,H,path([(0,122,-33,8),(19,131,-32,14),(40,138,-40,17),(58,143,-54,18),(59,157,-75,13),(65,165,-94,3)]),9,None)
        cord('Moustache',hair,H,path([(17,141,-34,6),(38,150,-36,8),(60,153,-52,8),(73,149,-66,2)]),6,None)
        cord('Temple',hair,H,path([(93,27,67,35),(98,21,21,35),(99,18,-18,34),(93,39,-46,32),(83,71,-77,14)]),7,
             lambda x,y,z:blend(H,'Lock1',(-z-15)/102))
    cord('Mouth',dark,H,[(-41,110,-56,3),(-16,117,-49,5),(0,132,-48,6),(16,117,-49,5),(41,110,-56,3)],6)
    cord('Lip',lip,H,[(-41,111,-59,3),(-19,119,-56,7),(0,135,-57,8),(19,119,-56,7),(41,111,-59,3)],7)
    ball('Hair',hair,H,(0,87,-78),(75,45,29),10,4)

    stack('Helm',iron,H,[(53,0,-6,139,145),(88,0,-7,137,143),(127,0,-8,128,134),
        (167,0,-7,109,116),(201,0,-4,78,87),(223,0,-2,44,55),(232,0,0,16,20)],16)
    stack('Rim','433f42',H,[(53,0,-3,140,146),(57,0,-3,151,154),(62,0,-3,152,155),(88,0,-3,151,154),(96,0,-3,141,148)],16)
    cord('Comb','625957',H,[(0,143,80,19,11),(0,138,117,20,13),(0,120,165,21,14),
         (0,84,207,21,14),(0,39,232,21,14),(0,-18,238,21,14),(0,-77,215,21,13),(0,-123,170,20,10),(0,-149,88,18,9)],8,side=I[0])
    stack('Guard',iron,H,[(-12,0,151,6,6),(5,0,147,15,12),(44,0,137,18,17),(63,0,141,25,18),(97,0,140,22,14)],8)
    for t in np.arange(12)*pi/6:
        ball('Boss',brass,H,(152*sin(t),156*cos(t)-3,74),(11,11,11),6,3)
    for s in (-1,1):
        cord('Socket','403736',H,path([(104,3,126,56),(132,4,135,58),(145,6,141,52)]),10)
        cord('Horn',horn,H,path([(117,2,130,48),(153,6,144,46),(184,10,162,39),
            (202,8,186,32),(210,2,215,24),(215,-10,240,18),(228,-29,258,13),(248,-60,268,8),(268,-94,266,1.5)]),10)
def locks():
    # Coordinates on the chest. Anchors under the jaw and at the occiput.
    def weights(x,y,z):
        if z>18:return blend('Lock1',H,(z+12)/92 if x<-55 else (z-18)/104)
        if z>-75:return blend('Lock1','Lock2',(53-z)/128)
        return blend('Lock2','Lock3',(-75-z)/150)
    stack('Beard',hair,'Lock1',[(-244,0,218,11,8),(-166,0,221,79,48),(-95,0,230,104,42),
        (-26,0,216,108,45),(41,0,189,113,42),(93,0,152,102,38),(135,0,124,94,26)],12,weights,
        warp=lambda p,t:(p[0],p[1]-max(0,-cos(t))**(2 if p[2] in (-166,-95) else 8)*{-244:4,-166:7,-95:26.5}.get(p[2],0),p[2]))
    for s in (-1,1):
        # Broad sideburn under the cheek. The tips settle against the tiller at full draw.
        k='Whisker'+('R' if s<0 else 'L')
        def sideburn(x,y,z):
            w=blend('Lock1',H,(z-37)/94)
            # Let the outer pad flatten against the butt without pulling the tip through the lip.
            pressure=max(0,min(.74,(z-28)/87,(185-z)/58)) if s<0 else 0
            return {**{b:t*(1-pressure) for b,t in w.items()},k:pressure} if pressure else w
        cord('Beard',hair,k,[(s*96,90,183,17),(s*97,124,145,22),(s*90,148,106,18),(s*83,175,49,6)],6,
             sideburn,I[0])
        for i,(x,w,l) in enumerate([(19,30,-265),(56,26,-218),(85,22,-189),(92,14,-141)]):
            l+=s*(7+5*i)*(-1)**i
            q=[(s*(x*.81),150-i*16,99+i*21,w*.64,w*.70),(s*x,205-i*14,40,w*1.12,w),
               (s*x,235-i*11,-11,w*1.18,w*1.12),(s*(x+3*s),248-i*12,-81,w*1.14,w*1.12),
               (s*(x*.76+i*7),248-i*9,l+62,w*.84,w*.78),(s*(x*.24+i*26+6*s),213-i*4,l,1,1.3)]
            cord('Beard',hair,'Lock1',q,7 if i<2 else 5,weights,I[0])
        cord('Beard',hair,'Lock1',[(s*38,178,65,9),(s*49,238,8,13),(s*48,263,-72,12),(s*34,266,-149,11),(s*17,241,-221+s*21,2)],6,weights)
        cord('Beard',hair,'Lock1',[(s*77,119,131,12),(s*94,172,42,14),(s*99,204,-41,16),(s*85,226,-117,11),(s*74,190,-198+s*17,1)],5,weights)
    def back(x,y,z):
        if z>45:return blend('Braid1',H,(z-45)/94)
        return blend('Braid1','Braid2',(45-z)/275)
    stack('Hair',hair,'Braid1',[(47,0,-94,42,26),(82,0,-67,78,50),(125,0,-18,111,94),
        (176,0,-5,121,94),(235,0,2,113,88)],12,back)
    for s in (-1,1):
        for i in range(3):
            cord('Hair',hair,'Braid1',[(s*(111-29*i),9-38*i,225,21),(s*(103-24*i),-11-34*i,144,22),
                 (s*(76-17*i),-69-20*i,85,16),(s*(41-10*i),-105-12*i,57,12),(s*23,-123,28,1)],5,back)
    for i in range(3):
        q=[]
        for j in range(16):
            t=j*1.23+i*2*pi/3
            f=1-.025*j
            q.append((sin(t)*26*f,-(80+min(1,j/6)*105)+cos(2*t+.45)*12*f,154-32*j,28*f,23*f))
        cord('Plait',hair,'Braid1',q,5,back,I[0])
    stack('Tie',brass,'Braid2',[(-339,0,-194,37,32),(-310,0,-194,37,32)],10)
    cord('Tail',hair,'Braid2',[(0,-194,-327,26),(-2,-199,-365,34),(3,-205,-412,19),(10,-212,-440,2)],8)
panels=[(('Front' if cos(t)>=-.01 else 'Skirt')+str(i),sin(t),cos(t))
        for i,t in enumerate(np.arange(32)*pi/16)]
# Front of the skirt, per panel from the middle outwards (native frame, standing): lower edge of the cloth and edge of the mail; between them the light lining lies folded out.
HEM={1:[346,362,378,392,404,416,430,516,546],-1:[346,362,392,436,480,514,536,548,550]}
MAIL={1:[346,382,430,466,480,480,474,532,554],-1:[346,370,440,506,530,544,553,556,558]}      # both sheets meet in the point: there the mail hides the lining, which comes out left and right of it as two folded corners
MAIL={k:[min(z,518) for z in q] for k,q in MAIL.items()}      # a band of mail shows under the belt all round, also over the hips
def front_point(x,y,z,r):
    """on the front of the skirt: height z, r mm outside its middle sheet"""
    s=(580-z)/232
    return ((211-s*14+r)*x,6+(154+s*38+r)*y,z),s
def closed(name,col,v,f,w):
    v=a(v);f=a(f)
    if np.linalg.det(v[f]-v.mean(0)).sum()<0:f=f[:,::-1]
    edges={(i,j) for face in f for i,j in zip(face,np.roll(face,-1))}
    assert len(edges)==3*len(f) and all((j,i) in edges for i,j in edges)
    pieces.append((name,col,B,v,f,w))
def under_belt(z,u,d=90):
    """the mail moves with the thigh only from the belt's lower edge down; above it lies still under the belt; in front the band d is short, or a raised thigh comes through the top of the apron"""
    q=np.clip((556-z)/d,0,1);return max(q*q*(3-2*q),u**6)
def inside_belt(x,y,z):
    """what rises above the belt's lower edge (540) lies behind the belt, not on it"""
    e=np.hypot(x/200,(y-6)/160);k=np.clip((z-534)/12,0,1)
    if e>.93:q=1+k*((.93+.10*(e-.93))/e-1);x*=q;y=6+(y-6)*q
    return x,y,z
def skirt():
    # A wide fall of mail in front, from hip to hip on his left and drawn up over the right thigh, and a long unbroken back.
    for name,col,indices in [('Scales',mail,list(range(32))),('Apron',linen,list(range(-8,9))),('Mantle',violet,list(range(8,25)))]:
        loop=name=='Scales'
        levels=[(0,0),(.48,8),(1,0),(1,-10),(.48,-7),(0,-10)] if loop else [0]*5 if name=='Apron' else [(.5,-17),(1,-17),(1,-21),(.5,-21)]
        n=len(indices);v=[];w=[];f=[];rows=len(levels)
        for j in range(rows):
            for h,i in enumerate(indices):
                k,x,y=panels[i]
                if y>=-.01:
                    sector=min(abs(i),32-abs(i));side=1 if x>=0 else -1
                    if name=='Apron':
                        # out over the edge of the mail, down, round the hem and up again behind it
                        up=MAIL[side][sector];low=min(HEM[side][sector],up-5)
                        z,r=[(up+24,-1),(up+15,9),(low+4,5),(low,-13),(580+.5*(low-580),-15)][j]
                        if not sector:z,r=[(up+15,-7),(up+13,-5),(up+9,-3),(up+8,-9),(580+.5*(low-580),-15)][j]      # inside the mail in the point, so that each corner runs out narrow
                        p,s=front_point(x,y,z,r)
                    else:
                        u,thick=levels[j];hem=MAIL[side][sector]-(18 if name=='Mantle' else 0)
                        p,s=front_point(x,y,580+u*(hem-580),thick)
                        if j<rows//2:p=(p[0],p[1],p[2]+7)
                        if loop and not u:p=(p[0]*.82,6+(p[1]-6)*.84,p[2]-16)      # the top stays under the belt when he bends
                    v.append(p);skinning=blend(B,k,s*under_belt(p[2],s,42))
                else:
                    u,thick=levels[j];hem=356+104*abs(x)**2
                    if not loop:hem-=38+13*sin(1.15*i+.6)+8*sin(2.7*i)
                    else:hem+=(-1)**i*6
                    r=thick+4*u*sin(i*4)
                    # Thicken along the slope so lining and face keep their order over a raised knee.
                    v.append(((211+56*u+r)*np.sign(x)*abs(x)**(1-.48*u),
                              6+(154+6*u+r)*np.sign(y)*abs(y)**(1-.48*u),580+u*(hem-580)+(j<rows//2)*(7 if loop else 5)-16*(loop and not u)))
                    if loop and not u:v[-1]=(v[-1][0]*.82,6+(v[-1][1]-6)*.84,v[-1][2])
                    skinning=blend(B,k,u*under_belt(v[-1][2],u))
                v[-1]=inside_belt(*v[-1]);w.append(skinning)
                l=j*n+h;right=j*n+(h+1)%n
                if h<n-1 or loop:
                    br=(right+n)%(rows*n);bl=(l+n)%(rows*n)
                    # Use matching diagonals on both sides of each thin, twisting panel.
                    if rows//2<=j<rows-1:f.extend([[l,right,bl],[right,br,bl]])
                    else:f.extend([[l,right,br],[l,br,bl]])
        if not loop:
            for i in [0,n-1]:
                cap=a([[i,i+n*q,i+n*(q+1)] for q in range(1,rows-1)])
                f.extend(cap[:,::-1] if i else cap)
        closed(name,col,v,f,w)
def body():
    def torso(x,y,z):return blend(B,C,(z-585)/235)
    first=len(pieces)
    def volume(p,t):
        x,y,z=p
        if z>765:
            y+=np.sign(cos(t))*np.exp(-((abs(x)-119)/78)**2-((z-891)/73)**2)*(24 if y>45 else 27)
            z-=13*abs(sin(t)) if z>935 else 0
        return x,y,z
    stack('Hauberk',mail,B,[(542,0,0,197,143),(646,0,8,212,159),(666,0,19,233,178),
        (717,0,23,241,185),(782,0,14,231,163),(821,0,23,214,152),(866,0,29,168,154),
        (898,0,30,166,127),(926,0,39,186,95),(949,0,39,105,66)],20,torso,volume)
    stack('Neck',leather,C,[(21,0,0,106,98),(96,0,12,100,92),(165,0,36,83,77)],10)
    # Pelt saddle over the trapezius. The inner edge rises into the hair.
    stack('Yoke',hide,C,[(-18,0,4,227,154),(20,0,3,276,150),(47,0,5,228,127),(68,0,10,119,79)],16,
        lambda x,y,z:blend(C,'Plate'+('L' if x>0 else 'R'),(abs(x)-194)/90),
        warp=lambda p,t:(p[0],p[1]+(32 if cos(t)>0 else -35)*sin(2*t)**2*max(0,1-p[2]/55),p[2]+30*max(0,(abs(p[0])-150)/125)-abs(cos(t))**2*53+5*sin(6*t)))
    stack('Belt',leather,B,[(539,0,7,216,163),(546,0,7,223,171),(670,0,24,243,193),(677,0,25,237,187)],20,torso,
          warp=lambda p,t:(p[0],p[1]-6*max(0,-cos(t))**2,p[2]-max(0,-cos(t))**12*max(0,p[2]-550)*.12))
    for t in np.arange(1,14)*pi/7:
        ball('BeltStud',edge,B,(230*sin(t),17+180*cos(t)+23*max(0,-cos(t))**18,610-17*max(0,-cos(t))**12),(10,10,10),6,3)
    stack('Buckle','3a2a27',B,[(549,0,184,55,9),(609,0,195,74,9),(666,0,206,52,9)],10)
    rows=[]
    for t in np.linspace(0,2*pi,17):
        rows.append([((75+11*cos(k))*sin(t),202+11*sin(k)+15*cos(t),(68+11*cos(k))*cos(t)+609) for k in np.arange(6)*pi/3])
    shell('Ring',edge,B,rows)
    name,col,b,v,f,w=pieces.pop()
    pieces.append((name,col,b,v[:-6],f[:-8]%len(v[:-6]),w[:-6]))
    # Reuse the prong island for the retaining loop at the side of the bronze ring.
    cord('Pin',leather,B,[(-79,185,587,9),(-79,195,609,10),(-79,194,631,9)],6)
    hang=torso(0,0,609)                                  # ring, buckle and pin ride on the belt as one piece
    for i,(name,col,b,v,f,w) in enumerate(pieces):
        if name in ('Buckle','Ring','Pin'):pieces[i]=(name,col,b,v,f,[hang]*len(v))
        if name=='Belt':pieces[i]=(name,col,b,v,f,[hang if p[1]>0 and abs(p[0])<105 else q for p,q in zip(v,w)])      # nor does the belt fold through them
    narrow(first)
    skirt()
def waist(z):
    """how much narrower mail and belt are than the first model, by height: measured with claude/overlay.py on the sprite (420 mm at the belt, first model 490)"""
    return np.interp(z,[530,560,610,670,717,782,821],[.96,.90,.865,.865,.88,.94,1.])
def narrow(first):
    for i,(name,col,b,v,f,w) in enumerate(pieces):
        if i<first or name not in ('Hauberk','Belt'):continue
        v=v.copy()
        v[:,0]*=waist(v[:,2])
        pieces[i]=(name,col,b,v,f,w)
def plate(s,k):
    # Three courses of beaten hide, each with a broken, overhanging lip.
    for j in range(3):
        rows=[]
        for u,w in [(0,.70),(.10,1),(.72,.93),(1,.72)]:
            row=[]
            for t in np.arange(12)*pi/6:
                x=s*(244+8*j+(126-8*j)*w*sin(t))
                y=(174-11*j)*w*cos(t)
                z=-11+j*38+u*57-abs(cos(t))**2*56-13*sin(t)+12*sin(4*t+j)+6*cos(6*t-j)
                z-=max(0,242-abs(x))*(.48+.29*u)
                row.append((x,y,z))
            rows.append(row)
        shell('Bark',[leather,hide,'806858'][j],k,rows)
    for x,y,z,dx,dy,dz,r in [(300,5,101,67,7,109,26),(302,98,78,79,53,64,23),(302,-95,76,32,-48,77,23),(346,-18,43,66,-23,17,17)]:
        cord('Spike',horn,k,[(s*x,y,z-4,r*.54),(s*(x+.31*dx),y+.31*dy,z+.31*dz,r*.36),(s*(x+dx),y+dy,z+dz,1.0)],7)

def limb(s,side):
    pre='B_'+side+'_'
    U,F,T,L,A,E=[pre+k for k in ('UpperArm','Forearm','ForearmTwist','Thigh','Calf','Foot')]
    def arm(x,y,z):
        if z>-209:return {U:1}
        if z>-302:return blend(U,F,(-209-z)/93)
        return blend(F,T,(-302-z)/124)
    def muscle(p,t):
        x,y,z=p
        if -225<z<-68:
            b=np.exp(-((z+151)/48)**2)
            y+=b*(15*max(0,cos(t+.34*s))**4-10*max(0,-cos(t))**3)
            x+=s*7*sin(t*2)*b
        return x,y,z
    stack('Biceps'+side,skin,U,[(20,0,0,49,47),(-76,s*4,0,68,70),
        (-110,0,4,71,75),(-154,-s*3,11,75,82),(-192,-s*8,6,64,66),(-223,0,-1,55,54),
        (-256,0,-12,60,61),(-279,s*2,1,66,64),(-312,s*1,2,58,57),(-427,0,0,30,30)],10,arm,muscle)
    stack('Sleeve',violet,U,[(9,0,0,51,55),(-54,0,0,81,83),(-74,0,1,86,88),(-106,0,5,86,95),(-110,0,5,76,83)],10,
        warp=lambda p,t:(p[0],p[1],p[2]+26*max(0,s*sin(t))**2*max(0,(-p[2]-70)/40)))
    stack('Bracer'+side,'388453',T,[(-46,0,0,66,66),(-105,0,0,57,58),(-199,0,0,39,39)],10)
    for z,r in [(-46,73),(-199,44)]:
        stack('Rim'+side,silver,T,[(z+6,0,0,r-3,r-3),(z+4,0,0,r,r),(z-4,0,0,r,r),(z-6,0,0,r-3,r-3)],8,
              warp=lambda p,t:rz(-22.5 if p[2]>=z+6 else 0 if p[2]>z else 22.5 if p[2]==z-4 else 45)@p)
    for t in (0,2.1,4.2):
        for z,r in [(-71,61),(-176,42)]:
            ball('Stud'+side,iron,T,(sin(t)*r,cos(t)*r,z),(7,7,7),5,3)
    stack('Leg'+side,skin,L,[(24,0,0,52,48),(-55,s*2,2,61,57),(-111,-s*5,7,76,74),
        (-157,-s*7,7,81,81),(-191,-s*6,7,76,80),(-219,0,5,65,68),(-250,0,6,71,79),
        (-273,0,4,66,72),(-315,0,-5,64,61),(-355,0,0,50,45)],10,
        lambda x,y,z:blend(L,A,(-200-z)/107) if z<-181 else blend(L,B,(z+184)/216),
        lambda p,t:(p[0],p[1]+13*max(0,cos(t-.55*s))**5*np.exp(-((p[2]+162)/47)**2),p[2]))
    stack('Shaft'+side,fur,A,[(-39,0,0,78,79),(-83,0,-5,83,83),(-127,0,-4,82,83),(-154,0,3,74,74),
        (-176,0,0,82,84),(-192,0,1,73,76),(-248,0,12,59,61)],12,lambda x,y,z:blend(A,E,(-178-z)/66),
        lambda p,t:(p[0]*(1+.059*cos(t*6+.6*s)),p[1]*(1+.059*cos(t*6+.6*s)),p[2]+15*cos(6*t) if p[2] in (-192,-154) else p[2]))
    stack('MailCuff',mail,A,[(-36,0,0,82,85),(-45,0,0,98,97),(-104,0,-4,104,105),(-109,0,-4,87,91)],16,
        warp=lambda p,t:(p[0],p[1],p[2]+6*sin(t*3)+8*cos(t)+(14*cos(8*t) if p[2]<-70 else 0)))
    stack('Boot'+side,fur,E,[(-87,0,73,86,158),(-81,0,73,92,165),(-60,0,70,95,160),(-45,0,73,94,159),(-27,0,63,94,143),(-5,0,43,87,117),
        (16,0,19,80,95),(54,0,0,73,73)],16,
        warp=lambda p,t:(p[0]*(1+.08*cos(t)+.027*cos(t*8)+.042*sin(t*5+s)),
            p[1]+(3*cos(t*8)-3+4*sin(5*t))*cos(t) if p[2]>-81 else p[1],
            p[2]+((7*cos(8*t)+5*sin(3*t+s)) if p[2] in (-60,-27) else 0)-max(0,cos(t))**3*(18 if p[2] in (-27,-5) else 0)))
def hand(s,side):
    # Shared palm loops. The four outer web edges and the opening in the thenar pad
    # are the five roots. Each finger grows from its six edges without an internal cap.
    h='B_'+side+'_Hand'
    v=[];f=[];weights=[]
    def add(p,weight):
        v.append(p);weights.append(weight)
        return len(v)-1
    def strip(first,last,skip=()):
        for j in range(len(first)):
            if j in skip:continue
            u=(j+1)%len(first)
            f.extend([[first[j],first[u],last[u]],[first[j],last[u],last[j]]])
    def cap(ring):
        center=add(a([v[i] for i in ring]).mean(0),weights[ring[0]])
        f.extend([[i,j,center] for i,j in zip(ring,ring[1:]+ring[:1])])
    rows=[]
    for y,c,d,w,z in [(-144,38,38,38,0),(-108,38,32,31,0),(-83,38,29,30,0),(-60,37,32,36,1),(-23,35,27,45,2),(-9,36,20,47,1),(4,36,14,44,0)]:
        row=[]
        for i in range(18):
            m=i if i<9 else 17-i
            t=1-m/4
            x=c+(1 if i>=9 else -1)*d*(1-.49*t**4)
            if i<4 and y in (-60,-23):x=13+(t-.45)**2*17
            if y==4:x+=max(-t,0)*5-1.6*t*t
            yy=y+((2 if m%2 else -1)-3*t*t if y==4 else 0)
            weight=blend(h,h.replace('Hand','Wrist'),(-y-73)/34)
            if s<0 and y>=-60:weight=blend('B_R_Grip',h,(-y-24)/54)
            row.append(add([x,yy,z+w*t],weight))
        if rows:strip(row,rows[-1],(0,1) if y==-23 else ())
        else:cap(row)
        rows.append(row)
    for i in range(5):
        d=h.replace('Hand','Finger')+str(i)
        if i:
            u=2*(i-1)
            prev=[row[k] for k in (17-u,16-u,15-u,u+2,u+1,u)]
        else:
            prev=[rows[r][j] for r,j in ((3,0),(4,0),(4,1),(4,2),(3,2),(3,1))]
        path=a(finger(1,i),float)
        for j in range(1,8):
            x,y,z,r=path[j]
            if not i and j==1:x,y,z,r=3,-40,31,16
            if not i and j==2:x,y,z,r=-10,-36,33,16
            if i and i<4 and j>1:r=min(11.9,r)
            tangent=path[min(j+1,7),:3]-path[j-1,:3]
            sidevec=unit([tangent[1],-tangent[0],0])
            phase=pi/6 if i else -pi/6
            # Rounded knuckles and pads. The thumb lies transversely around the wood.
            q=unit(np.cross(sidevec,tangent))
            if not i and j<3:q=I[2]
            w={d+str((0,0,0,1,1,2,2,2)[j]):1}
            if not i and j==2:w=blend(d+'0',d+'1',.46)
            ring=[add(a([x,y,z])+r*(q*cos(t)+sidevec*sin(t)),w) for t in phase+np.arange(6)*pi/3]
            strip(prev,ring)
            prev=ring
        cap(prev)
    v=a(v)*[s,1,1];f=a(f)
    if s<0:f=f[:,::-1]
    directed={(i,j) for face in f for i,j in zip(face,np.roll(face,-1))}
    assert len(directed)==len(f)*3 and all((j,i) in directed for i,j in directed)
    assert len(v)-len(directed)//2+len(f)==2 and np.linalg.det(v[f]-v.mean(0)).sum()>0
    pieces.append(('Palm'+side,skin,h,v,f,weights))
def finger(s,i):
    if i==0:
        q=[(35,-42,27,16),(18,-39,33,19),(-1,-36,34,17),(-21,-32,36,16),(-28,-28,32,14),(-32,-23,28,14),(-33,-17,26,12),(-33,-12,25,6)]
    else:
        z=33-(i-1)*22
        q=[(36,3,z,12),(32,15,z,12),(22,25,z,12),(10,31,z,11),(0,32,z,11),
           (-12,29,z,10),(-19,25,z,9),(-23,21,z,5)]
        if i==4:q=[(x+max(0,14-j)*.45,y,z+1,r*.88) for j,(x,y,z,r) in enumerate(q)]
    return [(s*x,y,z,r) for x,y,z,r in q]
def bow():
    k='Bow'
    # A narrow, flat-ended tiller. Two shallow waists in the underside receive the hands.
    rows=[]
    for y,w,low in [(-202,11,-8),(-130,15,-14),(-56,20,-20),(52,20,-20),(92,21,-44),
                    (118,20,-33),(135,20,-20),(239,20,-20),(306,22,-38),(371,21,-21),(411,13,-5)]:
        rows.append([(w*sin(t),y,(low if cos(t)<0 else 20)*abs(cos(t))) for t in np.arange(12)*pi/6])
    shell('Stock',wood,k,rows)
    cord('Butt',edge,k,[(0,-213,6,8,10),(0,-208,6,14,18),(0,-197,6,15,19),(0,-189,6,13.5,16.5),(0,-184,5.5,8,10)],8,side=I[0])      # its last ring ends inside the stock
    for s in (-1,1):
        path=[]
        for u in np.linspace(0,1,23):
            y=358-156*(u*u*(3-2*u)-.062*sin(2*pi*u)*sin(pi*u))
            path.append((s*281*u,y,3+31*u,15-9*u,9-5*u))
        cord('Limb',gold,k,path,6,side=I[2])
        ball('Nock',brass,k,(281*s,202,34),(9,9,10))
        cord('Rail',brass,k,[(s*4,63,18,3,4),(s*4,76,23,3,7),(s*4,396,23,3,7),(s*4,411,21,3,6)],6,side=I[0])
        cord('String',dark,'Crossbow',[(s*281,202,36,2.4),(s*1,64,36,2.4)],5,[{'Crossbow':1},{'String':1}])
    for y in (95,348):
        stack('Ferrule',brass,k,[(-32,0,y,16,10),(-13,0,y,24,17),(14,0,y,22,17),(21,0,y,11,13)],8)
    cord('Quarrel',leather,'Bolt',[(0,0,0,6),(0,406,0,6)],8)
    cord('Point','77777a','Bolt',[(0,400,0,8),(0,412,0,15),(0,454,0,1)],5)
    for s in (-1,1):cord('Flight',linen,'Bolt',[(0,10,4,2,2),(s*7,20,10,3,10),(s*5,90,6,2,6)],5)
def build():
    import sys;sys.path.insert(0,str(P/'scripts/claude'))
    import gear
    pieces.clear()
    head();locks();body();bow()
    for s,side in [(-1,'R'),(1,'L')]:
        plate(s,'Plate'+side);limb(s,side);hand(s,side)
    # Claude round: skin, hair, hide, metal edges, boots and helmet come from scripts/claude/ (gear.py, head.py, flesh.py) in bind space.
    pieces[:]=[q for q in pieces if q[0] not in gear.NEW]
    pieces.extend((n,c,B,v,f,w) for n,c,v,f,w,_,_ in gear.parts())
    return pieces
if __name__=='__main__':
    from collections import Counter
    counts=Counter()
    for name,col,b,v,f,w in build():counts[name]+=len(f)
    print(sum(counts.values()),counts)
