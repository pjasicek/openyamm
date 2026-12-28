"""Turn of each skirt strip against the pelvis, deg per frame, solved clips: skirtstep.py [clip ...]"""
import sys; CL_=sys.argv[1:] or ['Attack']; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('skirtstep.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
from scipy.spatial.transform import Rotation as Q
for c in CL_:
    d=np.load(P/f'work/fin_{c}.npz'); R=d['R']; pe=IX['B_Pelvis']; o={}
    for n in IX:
        if n.startswith('Skirt'): r=np.einsum('nba,nbc->nac',R[:,pe],R[:,IX[n]]); s=np.degrees(Q.from_matrix(np.einsum('nba,nbc->nac',r[:-1],r[1:])).magnitude()); o[n]=(round(float(s.max())),int(s.argmax()))
    print(c,o,'pelvis tilt max',round(float(np.degrees(np.arccos((np.einsum('nab,cb->nac',R[:,pe],BR[pe])[:,2,2]).min())))))
