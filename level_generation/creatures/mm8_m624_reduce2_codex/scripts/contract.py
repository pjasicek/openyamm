"""Verify the stored bindings, source receipt, byte-exact scope of each trial, protected faces and runtime counts."""
import copy
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import yaml

p=Path(__file__).resolve().parents[1]
repo=p.parents[2]
sys.path[:0]=[str(repo/'tools'),str(p.parent/'claude_shared/floor')]
from build_actor_lods import read_glb
from cook_model_geometry import cook_geometry
from glb_pose import Glb
work=p/'work'
src=work/'before_rework/mm8_m624.glb'
original=Glb(src)
sha=lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
source=repo/'assets_source/worlds/mm8/models/mm8_m624.glb'
runtime=repo/'assets_dev/worlds/mm8/models/mm8_m624.glb'
archives=[p.parent/f'mm8_m624{s}_claude/export/mm8_m624.glb' for s in ('','_reduce')]
hashes={str(path.relative_to(repo)):sha(path) for path in [src,source,runtime,*archives]}
assert sha(src)==sha(source)==Glb(runtime).json['asset']['extras']['openyamm_cooked']['source_sha256']
modelpath='worlds/mm8/models/mm8_m624.glb'
live=[]
for manifest in sorted((repo/'assets_dev/worlds').glob('*/models/actors.yml')):
    if modelpath in manifest.read_text():
        live.extend(x for x in yaml.safe_load(manifest.read_text())['actors'] if x.get('model')==modelpath)
backup=yaml.safe_load((work/'before_rework/actors_at_launch.yml').read_text())['actors']
assert live==backup and [a['descriptor'] for a in live]==['Naga A','Naga B','Naga C']
def counts(d):
    return [sum(d['accessors'][prim['indices']]['count']//3 for prim in m['primitives']) for m in d['meshes']]
def faces(g,i):
    return g.accessor(g.json['meshes'][i]['primitives'][0]['indices']).reshape(-1,3)
def topology(g):
    # The normal winding tool skips double-sided materials. Check closed pieces and open edges independently.
    sys.path.insert(0,str(repo/'level_generation/decorations/mm8_3d/animated/scripts'))
    from check_winding import components
    results=[]
    for level in range(len(g.json['meshes'])):
        pr=g.json['meshes'][level]['primitives'][0]
        v=g.accessor(pr['attributes']['POSITION']).astype(float)
        t=faces(g,level).astype(int)
        unique,inv=np.unique(v.round(5),axis=0,return_inverse=True)
        tf=inv.reshape(-1)[t]
        open_edges=closed=inverted=0
        for part in components(tf,list(range(len(unique)))):
            q=tf[part]
            edges=np.concatenate([q[:,[0,1]],q[:,[0,2]],q[:,[1,2]]])
            _,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
            open_edges+=int((count==1).sum())
            if (count==2).all():
                closed+=1
                a,b,c=v[t[part]].transpose(1,0,2)
                inverted+=int(np.einsum('ij,ij->',a,np.cross(b,c))<0)
        results.append(dict(open_edges=open_edges,closed=closed,negative_volume=inverted))
    return results

d=original.json
base_faces=faces(original,0)
keep=np.load(work/'keep.npy')
out=dict(hashes=hashes,bindings=[a['descriptor'] for a in live],source=counts(d),topology=topology(original),desktop=counts(Glb(runtime).json),
         clips=[a['name'] for a in d['animations']],swords={},trials={})
for prop in live[0]['attachments']:
    path=repo/'assets_source'/prop['model']
    assert sha(path)==sha(p/'review/viewer/swords'/path.name)
    out['swords'][prop['node']]=dict(hash=sha(path),source=counts(Glb(path).json),
        desktop=counts(Glb(repo/'assets_dev'/prop['model']).json))
for label in ('r80','r50','r20'):
    path=work/f'{label}.glb'
    g=Glb(path)
    base=copy.deepcopy(g.json)
    for section in ('accessors','bufferViews'):
        assert base[section][:-2]==d[section]
        del base[section][-2:]
    for i in (0,4):
        base['meshes'][i]['primitives'][0]['indices']=d['meshes'][i]['primitives'][0]['indices']
    base['buffers']=d['buffers']
    assert base==d and g.bin[:len(original.bin)]==original.bin
    new=faces(g,0)
    assert np.array_equal(new,faces(g,4)) and np.array_equal(base_faces[keep],new[:keep.sum()])
    assert np.array_equal(faces(original,4),base_faces)
    for mesh in g.json['meshes']:
        for pr in mesh['primitives']:
            assert sorted(i for m in pr['extensions']['KHR_materials_variants']['mappings'] for i in m['variants'])==[0,1,2]
    c=counts(g.json)
    assert c[:4]==c[4:] and all(a>b for a,b in zip(c,c[1:4]))
    cooked,b=read_glb(path)
    _,geometry=cook_geometry(cooked,b,repo/'build/game/openyamm_model_texture_cook')
    out['trials'][label]=dict(sha256=sha(path),topology=topology(g),source=c,desktop=counts(cooked),geometry=geometry)
assert sha(work/'r50.glb')==sha(work/'r20.glb')
(p/'review/gates/contract.json').write_text(json.dumps(out,indent=2)+'\n')
