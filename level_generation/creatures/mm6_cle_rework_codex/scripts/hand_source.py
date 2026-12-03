"""Recover the original MPFB finger frames and weights before the historical mesh-only hand export."""
from pathlib import Path
import sys
import numpy as np
from mathutils import Vector

project = Path(__file__).resolve().parents[1]
src = project.parent / 'mm6_cle_reduce_claude/hands'
sys.argv = [str(src/'build_hands.py'), '--', str(src/'measure.json')]
# Run the original solver up to the point where it discards the rig and writes the posed meshes.
code = (src/'build_hands.py').read_text().split('# cut each hand out')[0]
import bl_ext.blender_org
bl_ext.blender_org.__path__.append(str(Path.home()/".config/blender/5.2/extensions/blender_org"))
ctx = {'__file__': str(src/'build_hands.py')}
exec(compile(code,ctx['__file__'],'exec'),ctx)
positions = ctx['posed_verts']()
body = ctx['body_v']
out = {}
for side in ('L','R'):
    names = [name+'.'+side for chain in ctx['FING'].values() for name in chain]
    palm = ['wrist.'+side] + [f'metacarpal{i}.{side}' for i in range(1,5)]
    w = ctx['W']
    weights = np.stack([sum(w[n] for n in palm)]+[w[n] for n in names],axis=1)
    select = body & (weights.sum(1) > .5)
    out[side+'positions'] = positions[select]
    out[side+'weights'] = weights[select]
    out[side+'matrices'] = np.array([np.array(ctx['rig'].matrix_world @ ctx['rig'].pose.bones[n].matrix) for n in names])
    out[side+'tips'] = np.array([ctx['J'](n,True)[:] for n in names])
    assert len(names)==15 and np.all(out[side+'weights'].max(0)>.2)
np.savez(project/'work/posed_mpfb.npz',**out)
