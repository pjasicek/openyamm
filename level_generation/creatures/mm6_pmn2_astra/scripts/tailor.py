"""Final changes to the accepted bind, in millimetres. Keep all animation targets."""
import numpy as np
from pathlib import Path
import shutil
P=Path(__file__).resolve().parents[1]
src=P/'work'
dst=src/'s3a'

def rail(a,b):
    # Stitch the hidden lining, allowing the two rows to differ in resolution.
    i=j=0
    while i<len(a) or j<len(b):
        u,v=a[i%len(a)],b[j%len(b)]
        if (i+.5)*len(b)<(j+.5)*len(a):
            i+=1
            yield u,v,a[i%len(a)]
        else:
            j+=1
            yield u,v,b[j%len(b)]

def hole(side):
    return [3100+(side*i)%24 for i in [6,7,8,9]]+[3124+(side*i)%24 for i in range(9,2,-1)]+[
            3100+(side*i)%24 for i in [3,4,5]]

def cut():
    # Join the throat to the turned cloth lip. Connect the underside to the yoke,
    # reducing the innermost lining loop from 48 to 20 to pay for two leather rolls.
    old=np.load(src/'bind.npz')
    t,tags=old['tri'],old['tags']
    keep=~((t>=2716)&(t<2764)).any(1)
    t,tags=t[keep],tags[keep]
    join=(tags=='Neck')&(t>=2460).any(1)
    t[join]+=32*(t[join]>=2460)
    tags[join]='Collar'
    new=list(rail(range(2668,2716),range(2716,2736)))+list(rail(range(2716,2736),range(2460,2492)))
    cloth=['Lining']*len(new)
    for s,base in [(1,2736),(-1,2750)]:
        row=hole(s)
        edge=list(range(base,base+14))
        for a,b in zip(row,edge):
            t[(t==a)&(tags[:,None]=='Arm')]=b
        strip=np.array(list(rail(row,edge)))
        new.extend(strip[:,::s])
        cloth.extend(['Welt']*len(strip))
    tri=np.vstack([t,new])
    assert len(tri)<=12000 and len(np.unique(tri))==6006
    edges=np.vstack([tri[:,[i,(i+1)%3]] for i in range(3)])
    assert len(set(map(tuple,edges)))==len(edges)
    assert set(map(tuple,edges))==set(map(tuple,edges[:,::-1]))
    np.savez(dst/'bind.npz',tri=tri,tags=np.r_[tags,cloth])

def fit(v,w,t,tag):
    a=np.arange(20)*48/20
    i=a.astype(int)
    for q in (v,w):
        q[2716:2736]=q[i+2716]+(a-i)[:,None]*(q[(i+1)%48+2716]-q[i+2716])
    theta=np.arange(32)*np.pi/16
    drop=10*np.sin(theta)**2+2.6*np.sin(theta*3+.4)+1.4*np.sin(theta*5)
    for start,amount in [(2492,1),(2556,.95),(2524,.85),(2588,.48)]:
        v[start:start+32,2]-=drop*amount
    # Lower the cloth contact line below the roll and keep it close to the skin.
    v[2492:2524,2]-=4
    v[2492:2524,0]-=np.sin(theta)*3
    v[2492:2524,1]+=np.cos(theta)*2
    for s,base,cap in [(1,2736,3204),(-1,2750,3218)]:
        row=hole(s)
        # One arc into the axilla on the chest and a fuller rear return.
        for j,(x,y,z) in enumerate([(180,4,1378),(177,67,1366),(169,94,1342),(160,103,1320),
                          (162,91,1303),(169,61,1287),(173,23,1268),(176,-13,1261),
                          (174,-46,1260),(167,-74,1267),(156,-93,1282),(150,-110,1306),
                          (153,-106,1335),(169,-61,1365)]):
            v[row[j]]=[s*x,y,z]
        edge=np.arange(base,base+14)
        radial=np.arange(14)*2*np.pi/14
        v[edge]=v[row]+np.column_stack([np.full(14,4.8*s),2.6*np.sin(radial),2.6*np.cos(radial)])
        w[edge]=w[row]
        v[cap+3]+=[s*10,3,-4]
        v[cap+4]+=[s*13,1,-11]
        v[cap+5]+=[s*7,6,-3]
    # Lift the mouth corners without changing the nose or lower beard.
    x,y,z=v[:2364].T
    lift=np.interp(abs(x),[0,6.43,9.67,12.94,16.83,20.76,24.23,26.58,34,48],
                   [0,0,.8,1.67,3.05,5.25,6.3,6.64,4,0])
    z+=lift*np.exp(-((z-1612)/16)**4)*np.clip((-y-111)/17,0,1)
    # Notches at the returns of the five locks, sweeping over the crown.
    ids=np.unique(t[tag=='Hair'])
    x,y,z=v[ids].T
    u=abs(x)
    wavy=np.interp(u,[0,14,30,51,72,93],[2,14,-4,18,3,0])
    wavy+=np.interp(x,[-84,-72,-47,-30,0,31,53,72,90],[0,-4,1,-1,0,3,-2,2,0])
    # Preserve the longer centre lock with roughly 11 mm steps to either side.
    wavy+=np.interp(x,[-94,-78,-62,-46,-26,-13,0,14,30,47,54,72,93],
                     [0,10,9,5,1.3,1,-6.8,0,-1.7,4,5,4.6,0])
    v[ids,2]+=wavy*np.clip((y-28)/21,0,1)*np.clip((1590-z)/38,0,1)
    f=np.clip((z-1660)/85,0,1)*np.clip((y+20)/64,0,1)
    wave=3.8*np.cos((x+.05*(z-1700))*.173)*f
    v[ids,1]+=np.minimum(0,wave)+np.maximum(0,wave)*np.clip((z-1721)/24,0,1)
    v[ids,2]+=wave*np.clip((z-1720)/65,0,1)
    v[ids,2]=np.minimum(v[ids,2],1800.)
    # Lead 3b. Round the end of the central lock and ease its two returns.
    for j,dx,dy,dz in [(812,0,0,6.5),(876,4.4,0,7.1),(908,-5.1,1,4.6),(940,0,0,5.7),
                       (875,0,2,-5.8),(907,0,2,-4.4),(2038,0,-.3,-3.2),(2068,0,1.4,-3.2),
                       (939,0,2,0),(2098,0,1.5,0)]:
        v[j]+=[dx,dy,dz]
    # Blend the shoulder rows into the collar root without lifting the hem.
    for j in [2764,2812,2860]:
        row=v[j:j+48]
        for _ in range(2):row[:]=.5*row+.25*(np.roll(row,1,0)+np.roll(row,-1,0))

def polish(normals,corners,labels,tri):
    """Soften the interpolated cloth and deltoid normals inside each material."""
    for name,blend in [('Mantle',.64),('Arm',.49),('Collar',.24)]:
        pick=labels==name if name!='Arm' else ((labels=='Face')&(tri.max(1)>=3100)&(tri.min(1)<3240))
        c=corners[pick]
        if name=='Mantle':c=c[tri[pick].max(1)<2956]
        i,j=c.ravel(),np.roll(c,1,axis=1).ravel()
        ids=np.unique(i)
        if name=='Arm':
            ids=np.unique(c[tri[pick]<3240])
        for step in range(2):
            acc=np.zeros_like(normals)
            np.add.at(acc,i,normals[j])
            np.add.at(acc,j,normals[i])
            mix=(1-blend)*normals[ids]+blend*acc[ids]/np.maximum(np.linalg.norm(acc[ids],axis=1)[:,None],1e-8)
            normals[ids]=mix/np.maximum(np.linalg.norm(mix,axis=1)[:,None],1e-8)

if __name__=='__main__':
    dst.mkdir(exist_ok=True)
    (P/'review/s3a').mkdir(exist_ok=True)
    for name in ('surface.npz','carry.npz','lift.npz','pole.npz','sections.json','rings.json',
                 'matte_09_head_back.png','clay_values.npy','clay.so','pmn2_astra.blend'):
        shutil.copyfile(src/name,dst/name)
    cut()
