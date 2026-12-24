import bpy,json,numpy as np
from pathlib import Path
P=Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m226_opus')
bpy.ops.wm.open_mainfile(filepath=str(P/'work/body.blend')); v=np.array([x.co[:] for x in bpy.data.objects['Body'].data.vertices]); J=json.loads((P/'work/body_joints.json').read_text()); E=np.array(J['eye.L'][0])
src=(P/'scripts/face_low.py').read_text().split('RIM_U')[0].split('from mathutils.kdtree import KDTree\n')[1].split('\n',1)[1]; exec(src)
print('eye',E.round(4)); 
for n,L in (('R1',R1),('R2',R2),('R3',R3)): print(n,((v[L]-[0,0,E[2]])*1000).round(1).tolist())
print('UP',{k:((v[k]-[0,0,E[2]])*1000).round(1).tolist() for k in UP}); print('LO',{k:((v[k]-[0,0,E[2]])*1000).round(1).tolist() for k in LO})
print('PIT',((v[PIT]-[0,0,E[2]])*1000).round(1).tolist()); print('RIM_N',((v[RIM_N]-[0,0,E[2]])*1000).round(1).tolist()); print('SEAM',(SEAM*1000).round(1).tolist())
