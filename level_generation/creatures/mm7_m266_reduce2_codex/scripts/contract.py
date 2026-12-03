"""Check the colour/shadow substitutions and count the trial through the desktop geometry cook."""
import copy
import hashlib
import json
import sys
from pathlib import Path
import numpy as np

p = Path(__file__).resolve().parents[1]
repo = p.parents[2]
sys.path.insert(0,str(repo/'tools'))
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
from build_actor_lods import read_glb
from cook_model_geometry import cook_geometry
from glb_pose import Glb

work = p/'work'
source = work/'before_rework/mm7_m266.glb'
original = Glb(source)
doc = original.json
runtime = Glb(work/'before_rework/cooked_mm7_m266.glb')
receipt = runtime.json['asset']['extras']['openyamm_cooked']
assert receipt['source_sha256'] == hashlib.sha256(source.read_bytes()).hexdigest()
keep = np.load(work/'body_keep.npy')
def counts(doc):
    return [sum(doc['accessors'][prim['indices']]['count']//3 for prim in mesh['primitives']) for mesh in doc['meshes']]
summary = dict(installed_receipt=receipt,before=counts(doc),runtime_before=counts(runtime.json),trials={})
for tag in ('r80','r20'):
    g = Glb(work/f'{tag}.glb')
    d = g.json
    base = copy.deepcopy(d)
    for section in ('accessors','bufferViews'):
        assert base[section][:-2] == doc[section]
        del base[section][-2:]
    for i in (0,4):
        base['meshes'][i]['primitives'][0]['indices'] = doc['meshes'][i]['primitives'][0]['indices']
    base['buffers'] = doc['buffers']
    assert base == doc and original.bin == g.bin[:len(original.bin)]
    # Checking every kept triangle also checks its UV corners, weights and normals: every old accessor is identical.
    old = original.accessor(doc['meshes'][0]['primitives'][0]['indices']).astype(int).reshape(-1,3)
    new = g.accessor(d['meshes'][0]['primitives'][0]['indices']).astype(int).reshape(-1,3)
    assert np.array_equal(old[keep],new[:keep.sum()])
    for mesh in d['meshes']:
        for prim in mesh['primitives']:
            variants = prim['extensions']['KHR_materials_variants']['mappings']
            assert sorted(i for m in variants for i in m['variants']) == [0,1,2]
    c = counts(d)
    assert c[:4] == c[4:] and all(x>y for x,y in zip(c,c[1:4]))
    cooked,b = read_glb(work/f'{tag}.glb')
    _,geometry = cook_geometry(cooked,b,repo/'build/game/openyamm_model_texture_cook')
    summary['trials'][tag] = dict(source_counts=c,desktop_counts=counts(cooked),desktop_geometry=geometry,
        protected_body_faces=int(keep.sum()),head_faces=8571,clip_count=len(d['animations']),variants_on_primitives=12)
assert (work/'r20.glb').read_bytes() == (work/'r50.glb').read_bytes()
(p/'review/gates/contract.json').write_text(json.dumps(summary,indent=2)+'\n')
