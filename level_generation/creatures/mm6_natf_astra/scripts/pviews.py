"""Paint, step 1: the sculpt in the sets of psets.py, straight views, for the picture model to paint over. pviews.py [set ...] -> work/repaint/<set>_<view>.png. Flat colours only tell the materials apart."""
import sys
import psets
from geo import *
from rast import view
from PIL import Image
O=P/'work/repaint'; O.mkdir(exist_ok=True); S=1254; BG=(.16,.215,.30)
SHOW={'Lining':(.27,.21,.17),'Armour':(.42,.44,.20),'Back':(.42,.44,.20),'LoinInside':(.45,.49,.185)}
def lips(c,col):      # where the lips and brows of the sculpt are, so that the painter finds them
    return col
only=[a[1:] for a in sys.argv[1:] if a[0]=='+']      # +view: only these views
for s in [a for a in sys.argv[1:] if a[0]!='+'] or list(psets.SETS):
    H=psets.high(psets.folder(s)); F,lab=H['f'],H['lab']; cen=H['v'][F].mean(1); it,w=psets.itemof(s,lab,cen); LV,LF,LL=psets.low(psets.folder(s)); li,_=psets.itemof(s,LL,LV[LF].mean(1)); L,size=psets.layout(s,LV,LF,li)
    if s=='bands': k=np.flatnonzero(lab=='Band'); it[k[Tree(LV,LF[LL=='Band']).near(cen[k],.05)[0]>.004]]=-1      # the part under the hair is not in the game mesh
    for name,A in L.items():
        if only and name not in only: continue
        size=A['size']
        d,r,u=A['d'],A['r'],A['u']; V_,F_,C_,N_=[],[],[],[]; o=0
        for i in range(len(psets.SETS[s]['items'])):
            k=it==i
            if (s,name) in psets.RANGE: a,b=psets.RANGE[s,name]; k=k&(cen[:,1]>a)&(cen[:,1]<b)
            if not k.any(): continue
            vi,f=np.unique(F[k],return_inverse=True); f=f.reshape(-1,3); v=H['v'][vi]-A['c'][i]; v=np.c_[v@r+A['o'][i,0],-(v@d),v@u+A['o'][i,1]]      # picture axes: x right, y away, z up
            V_.append(v); F_.append(f+o); o+=len(v); c=H['col'][k].copy()
            for n,q in SHOW.items(): c[lab[k]==n]=q
            if s=='trunk': c[(cen[k][:,2]<.97)&np.isin(lab[k],['Skin','Lining'])]=SHOW['Lining']      # she wears her hip cloth in the pictures; merge.py takes no skin from there
            C_.append(c)
        v,f,c=np.concatenate(V_),np.concatenate(F_),np.concatenate(C_)
        im=view(v,f,c,0,0,(0,0,0),size,S,ss=2,bg=BG); Image.fromarray((np.clip(im,0,1)*255+.5).astype('u1')).save(O/f'{s}_{name}.png')
    print('SET',s,'size',round(size,3),'px per mm',round(S/1000/size,2),flush=True)
