import json, sys, numpy as np; from scipy.spatial import cKDTree
R='/home/pjasicek/github/OpenYAMM/level_generation/creatures/'; sys.path.insert(0,R+'mm8_m464_opus/scripts/reduce'); import glb as G
P=R+'mm8_m620_opus/work/'; g=np.load(P+'rig_split.npz'); b=G.Glb(P+'reduce/before/source/mm8_m620.glb'); V,F,_,_,_=b.geo(b.lod(0)); X=V[F].mean(1)
def fam(n):
    k=n.split('.')[0].split('_')[0]
    if k=='Boot': return 'Sole' if n.endswith(('_ball','_heel','_sole')) else 'Cuff' if n.endswith('_cuff') else 'Boot'
    return 'Cord' if k in ('Cord','Knot','Loop','End') else k
pt=np.array([fam(str(x)) for x in g['parts']])[g['part'][g['f'][:,0]]]; inner=g['inner'][g['f']].min(1)>0; C=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); d,i=cKDTree((g['v']@C.T)[g['f']].mean(1)).query(X); print('far',d.max()); n=pt[i].astype('<U20'); n[inner[i]]=np.char.add(n[inner[i]],'.lining')
u,c=np.unique(n,return_counts=True); print(dict(zip(u,c))); np.savez(P+'reduce/lod0/parts.npz',centre=X,name=n)
json.dump({**{k:.7 for k in u if k not in ('Face','Eye','Hair','Mouth')},'_mm':2.,'_norm':.966,'_texel':.5},open(P+'reduce/lod0/lim.json','w'))
