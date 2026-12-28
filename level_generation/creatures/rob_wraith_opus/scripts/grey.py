"""grey.py <out.png> [views az,el,cx,cy,cz,size ...]: grey picture of the three wraiths from near.npz + extra.npz (before paint)"""
import sys
from draw import *;from parts import W,vdist
from PIL import Image
q=np.load(W/'mesh0.npz');N=np.load(W/'near.npz');X=np.load(W/'extra.npz');v,n,f,m=N['v'],N['n'],q['f'],q['m'].astype(str);xm=X['m'].astype(str)
COL=dict(ChestC=(.75,.72,.7),Chest=(.75,.5,.4),CollarA=(.5,.35,.3),CollarB=(.45,.45,.8),StandB=(.45,.45,.8),CollarC=(.35,.35,.35),Crown=(.55,.58,.62),Stud=(.8,.8,.8),Eyes=(1,1,1))
WEAR=dict(a=('Chest','CollarA'),b=('Chest','CollarB','StandB','Eyes'),c=('ChestC','CollarC','Crown','Stud','Eyes'))
def body(t,vv=v,xv=X['v'],robe=dict(a=(.45,.65,.5),b=(.5,.5,.75),c=(.6,.58,.55))):
    k=N['keep'].copy()
    if t=='b':k&=~np.isin(m,['Hair','Underhair'])
    o=[];cloth=np.isin(m,['Wrap','Skirt','LSleeve','RSleeve','LCuff','RCuff','LTails','RTails','LFray','RFray','Under','Lining','LInside','RInside']);hair=np.isin(m,['Hair','Underhair']);vee=N['vee']
    for kk,c in ((k&cloth&~vee,robe[t]),(k&hair,(.85,.85,.85)),(k&~cloth&~hair&(m!='Socket'),(.72,.66,.6)),(k&(m=='Socket'),(.1,.1,.1))):o.append(dict(v=vv,f=f[kk],n=n[f[kk]],uv=np.zeros((kk.sum(),3,2)),tex=WHITE,tint=c))
    # the V as alpha: subdivide the touched faces finely instead of a texture
    T=vv[f[k&vee]];R=v[f[k&vee]];NN=n[f[k&vee]];S=12;tri=[(np.array([i,j,S-i-j]),np.array([i+1,j,S-i-j-1]),np.array([i,j+1,S-i-j-1])) for i in range(S) for j in range(S-i)]+[(np.array([i+1,j,S-i-j-1]),np.array([i+1,j+1,S-i-j-2]),np.array([i,j+1,S-i-j-1])) for i in range(S-1) for j in range(S-1-i)];B=np.array(tri)/S
    t3=np.einsum('tck,fkj->ftcj',B,T).reshape(-1,3,3);r3=np.einsum('tck,fkj->ftcj',B,R).reshape(-1,3,3);n3=np.einsum('tck,fkj->ftcj',B,NN).reshape(-1,3,3);g=vdist(r3.mean(1))<0;t3,n3=t3[g],n3[g];o.append(dict(v=t3.reshape(-1,3),f=np.arange(len(t3)*3).reshape(-1,3),n=n3,uv=np.zeros((len(t3),3,2)),tex=WHITE,tint=robe[t]))
    for l in WEAR[t]:kk=xm==l;o.append(dict(v=xv,f=X['f'][kk],n=X['n'][X['f'][kk]],uv=np.zeros((kk.sum(),3,2)),tex=WHITE,tint=COL[l]))
    return soup(o)
if __name__=='__main__':
    VW=[tuple(map(float,a.split(','))) for a in sys.argv[2:]] or [(0,0,0,0,1.45,.8),(40,0,0,0,1.45,.8),(90,0,0,0,1.45,.8),(180,0,0,0,1.45,.8)]
    rows=[np.hstack([shoot(S,a,e,(x,y,z),s,560,occ=12) for a,e,x,y,z,s in VW]) for S in (body('a'),body('b'),body('c'))];Image.fromarray(np.vstack(rows)).save(sys.argv[1])
