"""Breeches in the boot's cuff and shin in the torn hem: weights by height, where it shows, over all clips"""
import sys; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('cuff.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
def table(n,lo,hi):
    i=np.unique(fs(n)); i=i[(V[i,2]>lo)&(V[i,2]<hi)]; i=i[np.argsort(V[i,2])]
    for j in i: w=W[j]; k=np.nonzero(w>.01)[0]; print('   ',n,j,(V[j]*1000).round().astype(int).tolist(),{NM[a][2:]:round(float(w[a]),2) for a in k})
if len(sys.argv)>0:
    table('Boot.shaft',.52,.75); table('Breeches.R',.5,.75); table('Breeches.L',.5,.64)
r=IX['B_R_Thigh'],IX['B_R_Calf'],IX['B_L_Thigh'],IX['B_L_Calf']; print('knees',(B[list(r)]*1000).round().tolist())
