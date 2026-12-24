import bpy, numpy as np
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_thf_opus/'
bpy.ops.wm.open_mainfile(filepath=P+'work/parts.blend'); out={}
for o in bpy.data.objects:
    if o.type=='MESH' and not o.name.endswith('_low') and o.name not in('Suit','Torso'): out[o.name]=np.array([v.co[:] for v in o.data.vertices],'f4')
np.savez(P+'work/garment_pts.npz',**out)
