"""look.py <out.png> <looks abc> <px> [az,el,cx,cy,cz,size ...]: the three wraiths with their maps, rest pose (rows = looks)"""
import sys
from draw import *;from paint import geo,M,P
from grey import WEAR
from PIL import Image
load=lambda f:np.asarray(Image.open(M/f))/255.
def wraith(l,emit=1.):
    nb,nh,nx=load('body_normal.png'),load('head_normal.png'),load('w_extra_normal.png');B,H,X=geo('Body'),geo('Head'),geo('Extra');g=load('w_extra_glow.png')[...,:1]*np.array(dict(a=(0,0,0),b=(1,1,1),c=(1,.05,.02))[l]);k=np.ones(len(H['f']),bool) if l!='b' else ~np.isin(H['m'],['Hair','Underhair']);kx=np.isin(X['m'],WEAR[l])
    return soup([dict(v=q['v'],f=q['f'][k_],n=q['n'][k_],uv=q['uv'][k_],tex=t) for q,k_,t in ((B,np.ones(len(B['f']),bool),(load(f'w_body_{l}.png'),nb,None)),(H,k,(load('w_head_c.png' if l=='c' else 'w_head_ab.png'),nh,None)),(X,kx,(load('w_extra.png'),nx,g)))])
if __name__=='__main__':
    V=[tuple(map(float,a.split(','))) for a in sys.argv[4:]] or [(a,3,0,0,.92,2.0) for a in (0,-45,90,180)]
    Image.fromarray(np.vstack([np.hstack([shoot(s,a,e,(x,y,z),z_,int(sys.argv[3]),occ=0) for a,e,x,y,z,z_ in V]) for s in map(wraith,sys.argv[2])])).save(sys.argv[1])
