"""Knee junction weights (detached-parts gate: the rigid lower-leg pieces parted 9-15 mm from the thigh at the rear
knees in Walking/Running). Thigh vertices within R_THIGH of the knee take up to 50 % Shin; lower-leg piece vertices
within R_SHIN of the knee take up to 35 % Thigh, so both sides of the junction meet halfway. Edits work/anim.blend
in place (weights only; mesh, UVs and clips unchanged). Usage: blender -b --factory-startup --python knee_blend.py"""
import os, bpy
from mathutils import Vector
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(P, 'work', 'anim.blend'))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']
R_THIGH, R_SHIN = 0.06, 0.05
gi = {g.name: g.index for g in body.vertex_groups}
changed = 0
for leg in ('FL', 'FR', 'RL', 'RR'):
    knee = rig.data.bones[f'Shin_{leg}'].head_local
    th, sh = f'Thigh_{leg}', f'Shin_{leg}'
    for v in body.data.vertices:
        w = {body.vertex_groups[g.group].name: g.weight for g in v.groups}
        d = (v.co - knee).length
        if w.get(th, 0) > 0.9 and d < R_THIGH:
            f = 0.5 * (1 - d / R_THIGH)
            body.vertex_groups[th].add([v.index], w[th] * (1 - f), 'REPLACE')
            body.vertex_groups[sh].add([v.index], w[th] * f, 'ADD')
            changed += 1
        elif w.get(sh, 0) > 0.9 and d < R_SHIN:
            f = 0.35 * (1 - d / R_SHIN)
            body.vertex_groups[sh].add([v.index], w[sh] * (1 - f), 'REPLACE')
            body.vertex_groups[th].add([v.index], w[sh] * f, 'ADD')
            changed += 1
print('KNEE_BLEND vertices', changed)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P, 'work', 'anim.blend'))
