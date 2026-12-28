import sys; sys.argv=sys.argv[:1]; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/scripts'); sys.dont_write_bytecode=True
import clips as C; import numpy as np; from pathlib import Path; P=Path(C.P)
o=dict(np.load(P/'work/clips.npz')); r=dict(np.load(P/'work/tmp/rigid.npz')) if (P/'work/tmp/rigid.npz').exists() else {}
K_=__import__('os').environ['CL']; b=C.CLIPS[K_](); C.close(b,(o['Standing|R'][0],o['Standing|p'][0]),2); R,p=b.R,b.pos(); import eyes_joint; R,p=eyes_joint.put(R,p,getattr(b,'glow',0.))
np.savez(P/'work/tmp/try.npz',**{K_+'|R':R,K_+'|p':p,K_+'|s':1.})
