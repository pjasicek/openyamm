import sys,json; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus/scripts')
from fk import *
A='/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm6/models/'
g=G('x',A+'mm6_min1.glb')
print([ (a['name'],len(a['channels'])) for a in g.j['animations']]); 
t,W=g.world('Standing')
def rec(i,d=0):
    n=g.n[i]; print('  '*d+n.get('name','?'), np.round(W[n.get('name')][0,:3,3],3), 'mesh' if 'mesh' in n else '')
    for c in n.get('children',[]): rec(c,d+1)
for i in g.j['scenes'][0]['nodes']: rec(i)
h=G('x',A+'mm6_min1_axe.glb'); print(h.j['nodes'],h.j['meshes'],h.j.get('materials'))
for m in h.j['meshes']:
    for p in m['primitives']:
        P=h.acc(p['attributes']['POSITION']); print(m['name'],P.min(0),P.max(0),len(h.acc(p['indices']))//3)
