"""Replace only the sampled Walking outputs in the reviewed body and verify everything else bytewise."""
from pathlib import Path
import copy
import hashlib
import json
import sys
import numpy as np

P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb

old_path=P/'work/walk_review2_before/export/mm7_m302.glb'
old=Glb(old_path)
revised=Glb(sys.argv[1])
target=Glb(old_path)
def channels(g):
    clip=next(c for c in g.json['animations'] if c['name']=='Walking')
    return {(c['target']['node'],c['target']['path']):clip['samplers'][c['sampler']] for c in clip['channels']}
src,dst=channels(revised),channels(target)
assert src.keys()==dst.keys() and revised.json['nodes']==target.json['nodes']
changed=[]
for key,s in src.items():
    orig=dst[key]
    assert np.array_equal(revised.accessor(s['input']),target.accessor(orig['input']))
    values=revised.accessor(s['output'])
    if np.array_equal(values,target.accessor(orig['output'])):continue
    index=orig['output']
    assert all(c['name']=='Walking' or all(a['output']!=index for a in c['samplers']) for c in target.json['animations'])
    acc=target.json['accessors'][index]
    view=target.json['bufferViews'][acc['bufferView']]
    assert not view.get('byteStride') and not acc.get('byteOffset') and values.nbytes==view['byteLength']
    start=view['byteOffset'];target.bin[start:start+values.nbytes]=values.tobytes()
    for k in ('min','max'):
        if k in acc:acc[k]=revised.json['accessors'][s['output']][k]
    changed.append(index)
assert changed
path=P/sys.argv[2];target.write(path)
check=Glb(path)
for index in changed:
    a=check.json['accessors'][index];view=check.json['bufferViews'][a['bufferView']]
    off,size=view['byteOffset'],view['byteLength']
    check.bin[off:off+size]=old.bin[off:off+size]
    check.json['accessors'][index]=copy.deepcopy(old.json['accessors'][index])
assert check.bin==old.bin and old.json==check.json
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
print(json.dumps(dict(previous_sha256=sha(old_path),revised_sha256=sha(path),walk_outputs_changed=len(changed),
  identical_after_masking_walking_outputs=True,other_clips=[a['name'] for a in target.json['animations'] if a['name']!='Walking'],
  club_sha256=sha(P/'export/mm7_m302_club.glb')),indent=2))
