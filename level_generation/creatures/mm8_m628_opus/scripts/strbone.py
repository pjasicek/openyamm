"""String against the bow arm's real bones: free space per frame, mm (string surface to bone surface, minus = inside); strbone.py <clip> ..."""
import sys; CC=sys.argv[1:]; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('strbone.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
from scipy.spatial import cKDTree
W3=np.array([(a/14,b/14,(14-a-b)/14) for a in range(15) for b in range(15-a)]); den=lambda y,f: np.einsum('kj,fja->fka',W3,y[f]).reshape(-1,3); fa,fb=fs('Bow.String'),fs('Bone.radius.L','Bone.ulna.L','Bone.humerus.L','Bone.wrist.L')
for c in CC:
    d=np.load(P/f'work/fin_{c}.npz'); v=skin(d['R'],d['p'],d['s']); o=[]
    for y in v:
        hit=cross(y,fa,fb)[0]>0; g=cKDTree(den(y,fb)).query(den(y,fa))[0].min()*1000; o.append(-round(float(g)) - 1 if hit else round(float(g)))
    print(c,o,'frames cut:',[i for i,x in enumerate(o) if x<0])
