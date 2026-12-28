"""cloth_look.py <out.png>: outline of hem and sleeve ends, looks a and c, grey"""
import sys;import paint;from paint import *;from draw import shoot,soup
from PIL import Image
q=geo('Body');rows=[];CL='Skirt Under Lining LSleeve RSleeve LCuff RCuff LTails RTails LFray RFray LInside RInside Wrap'.split();k=np.isin(q['m'],CL)
for look in 'ac':
    paint.LOOK=look;parts=[]
    r=raster('Body');fa=r['face'];al=np.ones((N,N),'f4');o=fa>=0
    # alpha per texel
    f=fa[o];p=r['pos'][o];import far
    a2=np.asarray(ALPHA(look)) if 'ALPHA' in globals() else None
    rg=np.dstack([np.ones((N,N,3),'f4')*.75,al])
    b=np.load(O/f'cutuv_Body.npy') if (O/'cutuv_Body.npy').exists() else None
    if b is None:
        _,oo,_,_,cu=far.rast(q,N);b=np.zeros((N,N,2),'f4');b[oo]=cu;np.save(O/'cutuv_Body.npy',b)
    al[o]=cut_at(q['map'][f],b[o])[0];rg[...,3]=al
    S=soup([dict(v=q['v'],f=q['f'][k],n=q['n'][k],uv=q['uv'][k],tex=(rg,None,None),tint=(.8,.85,.8))]);rows.append(np.hstack([shoot(S,a,5,(0,0,.62),1.25,620,occ=6) for a in (-20,60,180)]))
Image.fromarray(np.vstack(rows)).save(sys.argv[1])
