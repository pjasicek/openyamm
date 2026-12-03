"""Preserve the hand/haft and sole surfaces on shadow meshes where the normal inset would open a gap."""
from fit import P,OUT,Glb,write
import numpy as np
import json
g=Glb(OUT);built=Glb(P/'work/far/built.glb');names=np.array([g.json['nodes'][i]['name'] for i in g.json['skins'][0]['joints']])
counts={}
changed=False
for level in range(1,4):
    a=built.json['meshes'][level]['primitives'][0]['attributes']
    b=g.json['meshes'][level+4]['primitives'][0]['attributes']
    # The unwrapped atlas splits colour corners after the baked ladder's shadow has been copied.
    col=built.accessor(a['POSITION']);sh=g.accessor(b['POSITION'])
    w=g.accessor(b['WEIGHTS_0']);j=g.accessor(b['JOINTS_0']).astype(int)
    assert np.array_equal(built.accessor(a['JOINTS_0']),j) and np.array_equal(built.accessor(a['WEIGHTS_0']),w)
    dominant=names[j[np.arange(len(w)),w.argmax(1)]]
    protect=np.char.startswith(dominant,'B_R_Finger')|(dominant=='B_R_Hand')|(col[:,1]<.011)
    counts[str(level)]=int(protect.sum())
    if not np.array_equal(sh[protect],col[protect]):
        sh[protect]=col[protect];b['POSITION']=g.append_accessor(sh,'VEC3');changed=True
if changed:write(g,OUT)
(P/'work/far/shadow-contacts.json').write_text(json.dumps(counts,indent=2))
