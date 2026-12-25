import sys,numpy as np; P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m456_opus'
g=np.load(P+'/work/frozen/rig.npz'); PN=np.array([str(x) for x in g['parts']]); a=np.load(P+'/work/frozen/geo_Body.npz'); b=np.load(P+'/work/frozen/geo_Head.npz'); lab=np.r_[PN[a['part']],PN[b['part']]]; nB=len(a['f']); inner=np.r_[a['inner'],b['inner']].astype(bool)
rows={'LOD0':np.char.array(lab)}
import collections; f=lambda L:collections.Counter(str(x).split('.')[0] for x in L); C={'LOD0':f(lab)}; I={'LOD0':f(lab[inner])}
W=sys.argv[1] if len(sys.argv)>1 else P+'/work/lod'
for k in ('LOD1','LOD2','LOD3'):
    z=np.load(f'{W}/{k}.npz'); T=z[z.files[0]]; i=T[:,4]+nB*(T[:,0]==1); C[k]=f(lab[i]); I[k]=f(lab[i[inner[i]]])
for n in sorted(C['LOD0'],key=lambda x:-C['LOD0'][x]): print('%-11s'%n,*['%5d'%C[k][n]+('/%-4d'%I[k][n] if I[k][n] else '     ') for k in C])
print({k:sum(v.values()) for k,v in C.items()})
