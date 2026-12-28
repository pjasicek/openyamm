"""rehide.py: the same decision as the last line of hidden.py from the shares already stored (no Blender needed)."""
import numpy as np
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/work/'; h=dict(np.load(P+'hidden.npz')); z=np.load(P+'final_all.npz',allow_pickle=True); pn=np.array(list(map(str,z['parts'])))[z['part']]
sw=lambda *a: np.array([n.startswith(a) for n in pn]); inner=sw('Bone.ribs','Bone.blade','Bone.neck','Bone.femur','Bone.breast','Bone.spine','Lining','Skull','Jaw','Dark','Sinew'); assert len(pn)==len(h['hide'])
h['hide']=h['hide']|(inner&(h['share']<.0012)); np.savez(P+'hidden.npz',**h); print('hidden',h['hide'].sum(),'left',(~h['hide']).sum())
