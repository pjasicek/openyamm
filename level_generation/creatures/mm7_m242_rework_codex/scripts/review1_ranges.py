"""Plan matched outdoor captures at the engine's descending colour LOD switch sizes."""
import itertools,math
from common import Glb,Model,np
def ranges(path):
    rig=Model(Glb(path));body=rig.primitives[0]
    # The renderer bounds each influenced joint in bind space, then transforms the eight box corners.
    matrices=rig.world(rig.sample('Standing',.35))[rig.joints]@rig.inverse_binds
    boxes=[]
    for j,matrix in enumerate(matrices):
        keep=np.any((body['joints']==j)&(body['weights']>0),axis=1)
        if not keep.any():continue
        v=body['positions'][keep]
        corners=np.array(list(itertools.product(*zip(v.min(0),v.max(0)))))
        boxes.extend((matrix@np.c_[corners,np.ones(8)].T).T[:,:3])
    diameter=np.linalg.norm(np.ptp(boxes,axis=0))*91.4
    focal=900*.5/math.tan(math.pi/6)
    return {n:round(diameter*(.5+focal/px)) for n,px in enumerate([450,180,72],1)}
