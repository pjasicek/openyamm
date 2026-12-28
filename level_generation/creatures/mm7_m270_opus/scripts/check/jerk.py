import sys; n=sys.argv[1]; r=sys.argv[2]; sys.argv=['x',n]; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/scripts/check')
import skprof as K, numpy as np
from skprof import *
if r!='-': g2=np.load(r+'/rig.npz',allow_pickle=True); K.V,K.W=g2['v'],g2['w']; K.BR,K.Bp=g2['R'],g2['pos']
N=[str(x) for x in g['names']]; pel=N.index('B_Pelvis'); X=np.array([(K.skin('Jog',f,S)-c['Jog|p'][f,pel])@c['Jog|R'][f,pel] for f in range(18)]); a=np.linalg.norm(np.roll(X,-1,0)-2*X+np.roll(X,1,0),axis=2)*1000
print(n[-14:],'95% per frame',np.percentile(a,95,axis=1).round().astype(int).tolist(),'max',a.max(1).round().astype(int).tolist())
