"""Apply the Stage 2 gates to retained vertices of the final Blender import."""
import audit,clearance,bind
from reduce6 import np,work,stage,out,tags

mesh=np.load(stage/'reduced.npz')
used=np.unique(mesh['faces'])
for module in (audit,clearance,bind):
    module.T=mesh['faces']
    module.tags=tags[mesh['ids']]
    module.work=stage
    module.out=out
audit.rigid=set(used)&set(audit.rigid)
audit.shoes=[np.intersect1d(row,used) for row in audit.shoes]
assert min(audit.sword,key=lambda i:audit.V[i,2]) in used
poses={}
for name in audit.roles:
    # Bone data are unchanged. Stage 2 expects these files beside its contact log.
    for suffix,target in [('poses.npz',work/f'{name}_poses.npz'),('actual.npy',stage/f'{name}_reimport.npy')]:
        path=stage/f'{name}_{suffix}'
        if not path.exists():path.symlink_to(target)
        assert path.samefile(target)
    poses[name]=np.load(target,mmap_mode='r')
    audit.metrics(name)
clearance.arm_flags(poses)
for name in audit.roles:clearance.check(name)
