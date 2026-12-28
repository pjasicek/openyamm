"""Head beside the sprite at one scale and with the model's outline on the sprite, plus the profile against a vertical line at the brow.
headview.py <out.png> [grid mm] [fine]   columns: front, three-quarter, side, back. Yellow = outline of the model without hair."""
import sys;from skull import *
from PIL import Image
out=sys.argv[1];h=float(sys.argv[2]) if len(sys.argv)>2 else 1.8;v,f,lab,s=make(h,len(sys.argv)>3 and sys.argv[3]=='fine',1470.);fl=label(v[f].mean(1),s[f].mean(1));T=Tree(v,f);N=620;S=287.5
sp=Image.open(P/'review/lead_native/head.png').convert('RGB');W_=Image.new('RGB',(4*N,3*N));DIRS=[q/np.linalg.norm(q) for q in np.random.default_rng(1).normal(size=(60,3)) if q[2]>-.4*np.linalg.norm(q)];dark=np.isin(fl,['Socket','Nose','Mouth'])
AZ=float(sys.argv[4]) if len(sys.argv)>4 else -45
SH=(-5,0,0,0)      # mm, the sprite's face stands a little beside the middle of its picture
for k,(az,x0,cy) in enumerate(((0,268,0),(AZ,1055,-55),(-90,1735,-60),(180,3172,-40))):
    a=np.radians(az);d=A([np.sin(a),-np.cos(a),0]);r=A([np.cos(a),np.sin(a),0]);X,Y=np.meshgrid((np.arange(N)+.5)/N-.5,.5-(np.arange(N)+.5)/N);c=A([0,cy+BK,1633.]);o=c+(X.ravel()*S+SH[k])[:,None]*r+Y.ravel()[:,None]*S*A([0,0,1.])+400*d
    t,i,_=T.ray(o,-d,900.);hit=i>=0;q=o-d*np.nan_to_num(t)[:,None];n=np.zeros_like(q);n[hit]=T.near(q[hit],3.)[4];n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;L=(.5*r+.7*A([0,0,1.])+.7*d);L/=np.linalg.norm(L);sh=.16+.84*np.clip(n@L,0,1);occ=np.zeros(len(o))
    for g in DIRS:occ[hit]+=(T.ray(q[hit]+n[hit]*1.,A(g,float),40.)[1]<0)/len(DIRS)
    sh=sh*(.35+.65*occ)*np.where(dark[np.clip(i,0,None)],.12,1);im=np.where(hit,sh*235,110).clip(0,255).reshape(N,N).astype('u1');W_.paste(Image.fromarray(im).convert('RGB'),(k*N,N));pic=sp.crop((x0,0,x0+240,240)).resize((N,N),Image.LANCZOS);W_.paste(pic,(k*N,0))
    H=hit.reshape(N,N);dk=(dark[np.clip(i,0,None)]&hit).reshape(N,N);e=np.zeros((N,N),bool)
    for m in (H,dk):e[1:-1,1:-1]|=m[1:-1,1:-1]&~(m[:-2,1:-1]&m[2:,1:-1]&m[1:-1,:-2]&m[1:-1,2:])
    p_=np.asarray(pic).copy();p_[e]=(255,230,40);W_.paste(Image.fromarray(p_),(k*N,2*N))
    if k==0:print('half width mm at z',{z:round(float((np.ptp(np.flatnonzero(H[int((.5-(z-1633)/S)*N)])) if H[int((.5-(z-1633)/S)*N)].any() else 0)*S/N/2),1) for z in (1740,1700,1660,1620,1600,1580,1560,1540,1520,1505)})
    if k==2:
        q_=np.asarray(pic).astype(int);g_=np.abs(q_-q_[8,-8]).sum(2)>70
        sr={n_:cy-(np.flatnonzero(g_[int((.5-(z-1633)/S)*N)]).max()/N-.5)*S for n_,z in (('forehead',1730),('brow',1688),('bridge',1660),('nose',1625),('upper lip',1574),('lower lip',1547),('chin',1518),('chin low',1505))};print('sprite          ',{n_:round(float(sr['brow']-x),1) for n_,x in sr.items()},'brow at',round(float(sr['brow']),1))
        rows={n_:H[int((.5-(z-1633)/S)*N)] for n_,z in (('forehead',1730),('brow',1688),('bridge',1660),('nose',1625),('upper lip',1574),('lower lip',1547),('chin',1518),('chin low',1505))};pr={n_:cy-(np.flatnonzero(m).max()/N-.5)*S for n_,m in rows.items()};print('mm before the brow',{n_:round(float(pr['brow']-x),1) for n_,x in pr.items()},'brow at',round(float(pr['brow']),1))
W_.save(out);print(len(f),{str(k):int((fl==k).sum()) for k in np.unique(fl)})
