"""High skin, inset nails, overlapping scales and surface relief for later baking."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from sculpt import *
skin=dict(np.load(P/'work/fine.npz'))
q=skin['f']
skin['f']=np.vstack([q[:,[0,1,2]],q[:,[2,3,0]]])
skin['mat']=np.repeat('Skin',len(skin['f']))
assert len(skin['v'])>=50000
rng=np.random.default_rng(440)
def strand(key,mat,a,b,width,w,normal):
    mid=(a+b)*.5+normal*width*.77
    tube(key,mat,[a,mid,b],[width*.55,width,width*.38],w,5)
refit(skin,B,True)
edges,ns=vest(skin,-1)
breech(skin)
badges(skin)
for (a,b),directions in zip(edges,ns):
    n=norm(directions.sum(0))
    if np.linalg.norm(a-b)>4:strand('Stitch','Bone',a+n,b*.7+a*.3+n,1.7,trunk,n)
for k,material,v,f,wt in pieces.copy():
    if k.endswith(' pelt'):
        rings=v.reshape(-1,18,3)
        for j in range(18):
            for i in range(7):
                t=(i+rng.random())/7
                col=rings[:,j]*(1-t)+rings[:,(j+1)%18]*t
                n=norm(col[2]-rings[2].mean(0))
                u=norm(np.cross(n,Y))
                shift=rng.normal()*6
                points=[p+n*q+u*shift*h for p,q,h in zip(col,[0,3,6,7],[0,.3,.81,1])]
                points.append(points[-1]+n*rng.uniform(3,14)-Y*rng.uniform(7,28)+u*shift)
                tube('Tuft',material,points,[2,4.4,4,2.4,.25],wt[0],5,u)
    if k in ('Greave','Cuff'):
        rings=v.reshape(-1,14,3)
        for i in (0,-1):
            tube('Rolled rim','Steel',rings[i,:7],[4.5]*7,wt[0],8)
        for j in (0,6):
            tube('Rolled rim','Steel',rings[:,j],[4.2]*7,wt[0],8)
        for _ in range(14):
            j=rng.integers(1,6)
            a=rings[rng.integers(1,5),j]
            n=norm(a[:]-rings[3,3]+Z*121)
            strand('Gouge','Iron',a-X*6-Y*8,a+X*6+Y*7,1.2,wt[0],n)
    if k=='Club':
        rings=v.reshape(-1,18,3)
        for j in range(18):
            for i in range(3):
                t=i/3
                col=rings[:,j]*(1-t)+rings[:,(j+1)%18]*t
                points=col[4:].copy()
                points[:,0]+=rng.normal(0,1.6,len(points))
                tube('Grain','Oak',points,[.1,2,2.8,1.5,2,3,2,.1],None,5)
for j in range(6):
    for i in range(38):
        t=(i+.5*(j%2)+.25)/38
        rings=[]
        for df,width,lift in [(0,.46,1),(.083,.54,4),(.125,.42,7),(.164,.13,9)]:
            f=.025+j*.144+df
            rings.append([mail(t+width*cos(a)/38,f,lift+3*sin(a)) for a in angles(10)])
        loft('Scale','Iron',rings,skirt)
for x in [-.94,.94]:
    a=[apron(x,f) for f in np.linspace(.03,1,18)]
    for p,r in zip(a,a[1:]):strand('Seam','Green',p,p*.39+r*.61,1.7,'Front',Z)
for s,side in [(-1,'R'),(1,'L')]:
    hand='B_'+side+'_Hand'
    for k in range(5):
        d=skin['v'][skin['parts']=='Digit'+side+str(k)]
        # The back of the distal phalanx faces away from the closed palm.
        if s<0:axis=X if k else (X-Y)*.707
        else:axis=-Y if k else -X
        pt=d[np.argsort(d@axis)[-14:]].mean(0)-axis*4.3
        across=Z if k else norm(np.cross(axis,Z))
        along=norm(np.cross(across,axis))
        rings=[]
        for length,width in [(-11,6),(-7,10),(4,10),(10,8)]:
            rings.append([pt+along*length+across*width*cos(a)+axis*(2+5*sin(a)-cos(a)**2*2) for a in angles(9)])
        loft('Fingernail','Tooth',rings,hand if s<0 or k==0 else 'B_L_Finger'+str(k)+'2')
for label,prop in [('Detailed',False),('Oak',True)]:
    geo=geometry([p for p in pieces if (p[4][0] is None)==prop])
    if not prop:
        geo=join([skin,geo])
        # Store the review mesh in the same arm spread as the GLB bind.
        for s,side in [(-1,'R'),(1,'L')]:
            pivot=B['B_'+side+'_UpperArm'][1]
            a=s*pi/5
            R=A([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
            idx=[k for k,name in enumerate(B) if name.startswith('B_'+side+'_') and
                 any(token in name for token in ('Arm','Forearm','Hand','Finger'))]
            u=(np.isin(geo['j'],idx)*geo['w']).sum(1)
            geo['v']+=u[:,None]*((geo['v']-pivot)@(R-np.eye(3)).T)
    print(label,len(geo['v']),len(geo['f']))
    obj(label,geo,not prop).hide_set(prop)
    np.savez(P/f'work/{label}.npz',**geo)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/detailed.blend'),compress=True)
