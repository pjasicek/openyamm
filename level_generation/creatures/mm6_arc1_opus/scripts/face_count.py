import bpy, numpy as np, json
from pathlib import Path
P=Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus'); J=json.loads((P/'work/body_joints.json').read_text()); e=np.array(J['eye.L'][0]); print('EYE',e.round(3))
c=np.load(P/'work/skin_cage.npz'); v,q=c['v'],c['q']; m=v[q].mean(1); L=np.linalg.norm((m-(0,-.145,e[2]-.069))/(.029,.026,.0125),axis=1)<1
print('CAGE lips quads',L.sum(),'y range',m[L][:,1].min().round(3),m[L][:,1].max().round(3))
s=(np.abs(m[:,0])<.004)&(m[:,2]>e[2]-.11)&(m[:,2]<e[2]-.03); 
for x in sorted(m[s].round(4).tolist(),key=lambda a:-a[2]): print('CAGE mid',x)
inn=(np.abs(m[:,0])<.03)&(m[:,1]>-.13)&(m[:,1]<-.06)&(abs(m[:,2]-(e[2]-.069))<.03); print('CAGE inside mouth',inn.sum())
bpy.ops.wm.open_mainfile(filepath=str(P/'work/low.blend')); o=bpy.data.objects['Skin']; m=np.array([p.center[:] for p in o.data.polygons]); n=np.array([p.normal[:] for p in o.data.polygons]); z=m[:,2]-e[2]
f=lambda k:int(k.sum()); li=np.linalg.norm((m-(0,-.145,e[2]-.069))/(.029,.026,.0125),axis=1)<1; ey=np.zeros(len(m),bool)
for k in (1,-1): ey|=np.linalg.norm((m-(k*e[0],e[1]-.008,e[2]))/(.0205,.024,.0115),axis=1)<1
print('LOW skin',len(m),'eyes',f(ey),'lips',f(li),'lips deep',f(li&(m[:,1]>-.134)),'face rest',f((z>-.12)&~li&~ey&(m[:,1]<-.06)),'head behind',f((z>-.12)&(m[:,1]>=-.06)),'neck chest',f(z<=-.12))
