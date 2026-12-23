"""Stand pose facts for candidate donors: axis columns of key joints in Blender axes (are the bone axes the 3ds Biped ones?)."""
import sys, numpy as np
from pathlib import Path
from pygltflib import GLTF2
P=Path(__file__).resolve().parents[1]; R=P.parents[2]; sys.path.insert(0,str(R/'level_generation/creatures/mm6_gua_rebuild_claude/scripts')); sys.argv=sys.argv[:1]
import clips_mm9 as cm
from scipy.spatial.transform import Rotation as Ro
C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
for r in ('lomm/BANDIT','lomm/NOBLEMAN','mm9/NOBLEMAN','mm9/HIGHWAYMAN','mm9/PEASANTMALE'):
    g=GLTF2().load(str(R/f'anim_library/rigs/{r}.glb')); N=g.nodes; js=g.skins[0].joints; print('==',r,[N[j].name for j in js])
    ib=cm.read(g,g.skins[0].inverseBindMatrices).reshape(-1,4,4).transpose(0,2,1); B=np.linalg.inv(ib)
    for k,j in enumerate(js):
        n=N[j].name
        if any(x in n for x in ('Spine1','Head','R UpperArm','R Forearm','R Hand','R Thigh','R Foot','L Hand','L Forearm')): print(n,(C@B[k,:3,:3]).round(2).tolist(),(B[k,:3,3]@C.T).round(2))
