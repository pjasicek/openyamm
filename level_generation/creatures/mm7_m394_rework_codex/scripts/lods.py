"""Measure the same meshes the engine selects by its LOD extras, including their animated mouths."""
import sys
import numpy as np
from common import C, OUT, P, Glb, Model, save
sys.path.insert(0,str(C/'claude_shared'))
import motion_audit
import detached_parts_audit

for lod in [1,2,3]:
    g=Glb(OUT)
    node=next(n for n in g.json['nodes'] if 'mesh' in n)
    near=g.json['meshes'][node['mesh']]
    mesh=g.json['meshes'][near['extras']['openyamm_lods'][lod-1]]
    # The motion auditor counts all declared meshes, even unreferenced ones.
    g.json['meshes']=[mesh]
    node['mesh']=0
    mesh['name']='A18 audit surface'
    ref=P/f'work/lod{lod}.glb'
    g.write(ref)
    parts=detached_parts_audit.audit(ref,48,log=lambda *_:None)
    parts.pop('_creature')
    save(P/f'review/after/lod{lod}-parts.json',parts)
    stats=motion_audit.audit(ref,30)
    assert stats['mesh']['triangles']=={'lod0':g.json['accessors'][mesh['primitives'][0]['indices']]['count']//3}
    save(P/f'review/after/lod{lod}-motion.json',stats)
    assert all('error' not in c for c in stats['clips'].values())
    print(lod,parts['components'],len(parts['parts']),flush=True)
