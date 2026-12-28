"""Independently sample the final Sprint floor, breath and depth of the mane in profile."""
from check import *

def profile(x,mask,x0,y0):
    a,b,c=x[F[mask[F].all(1)]].transpose(1,0,2)
    d,e=b-a,c-a
    u,v=x0-a[:,0],y0-a[:,1]
    det=d[:,0]*e[:,1]-d[:,1]*e[:,0]
    with np.errstate(divide='ignore',invalid='ignore'):
        p=(u*e[:,1]-v*e[:,0])/det
        q=(v*d[:,0]-u*d[:,1])/det
    pick=(p>=0)&(q>=0)&(p+q<=1)
    return (a[pick,2]+d[pick,2]*p[pick]+e[pick,2]*q[pick])

_,w=g.world('Standing')
x=skin(w,0)*1000
with (OUT/'profile.tsv').open('w') as stream:
    print('x_mm height_mm back_z_mm front_of_mane_z_mm clearance_mm',file=stream)
    for x0 in (-20,0,20):
        for y in range(1295,1426,5):
            back=profile(x,select('Chest','Skull','Suit','Lacing','Bib'),x0,y)
            locks=profile(x,mane,x0,y)
            if len(locks) and len(back):
                print(x0,y,*np.round([min(back),max(locks),min(back)-max(locks)],3),file=stream)
with (OUT/'settle.txt').open('w') as stream:
    p=w['B_Spine2'][:,:3,3]+w['B_Spine2'][:,:3,2]*.10
    print('Standing sternum range xyz mm',np.ptp(p,axis=0)*1000,file=stream)
    _,w=g.world('Death')
    print('Rest head turn deg',np.degrees(np.arcsin(w['B_Head'][-1,0,2])),file=stream)
    _,dead=g.world('Dead')
    print('Death to Dead max vertex error mm',norm(skin(w,-1)-skin(dead,0),axis=1).max()*1000,file=stream)
    t,w=g.world('Sprint')
    count=(len(t)-1)*8+1
    w=channels(g,'Sprint',np.linspace(0,1,count),linear=True)
    heights=A([skin(w,i)[:,1].min()*1000 for i in range(count)])
    print('Sprint 960 Hz',count,'samples, min and max mm',heights.min(),heights.max(),
          'below -0.02 mm',np.sum(heights<-.02),file=stream)
    assert np.isfinite(heights).all()
