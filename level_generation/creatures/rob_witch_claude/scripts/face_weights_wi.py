"""Witch copy of rob_archpriest_claude/scripts/face_weights_ap.py (2026-12-11): the jaw plane of head_uv_wi.py
(camera space: z lifted onto the floor; Z0 1.649 at Y0 0.04). The whole face on the head bone (2026-12-11). EBORA's donor weights put everything below the nose on Bip01 Neck
(upper lip 0.71 neck, lower lip and chin 1.0 neck: EBORA has no jaw), so whenever the head nodded the nose slid over the
upper lip and smeared it dark in the viewer (the "dark nose smear" and part of the "lumpy lower face" since v5).
Skin (part 1, not the hands) relative to the jaw plane head_uv_ap.py uses (z 0.834 at y 0.03, rising 0.6 per metre to
the nape) blends to Bip01 Head from LO (keeps its weights) to HI (all head) metres about the plane, smoothstep. Trials
on the runtime GLB (neck_seam_check.py REWEIGHT=lo,hi, skin within 6 cm below to 8 cm above the plane): a 1.5 cm band
above the plane folded the under-chin 175 deg in the attacks; -0.05..0 keeps every clip's worst fold under 52 deg
except Death (79) and the worst stretch 2.7 (the cast's head thrown back). The eye shells (part 3) go to the head
whole. Positions, UVs and the head set are untouched. Args: <in blend> <out blend> [LO=-0.05] [HI=0.0]"""
import bpy, sys
import numpy as np
argv = sys.argv[sys.argv.index('--') + 1:]
IN, OUT = argv[:2]
opt = dict(a.split('=', 1) for a in argv[2:])
LO = float(opt.get('LO', -0.05)); HI = float(opt.get('HI', 0.0))
Z0, Y0, SLOPE = 1.649, 0.04, 0.6
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig and rig.animation_data: rig.animation_data.action = None
if rig:
    for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
M = np.array(body.matrix_world)
nf = len(me.polygons)
part = np.zeros(nf, np.int32); me.attributes['part'].data.foreach_get('value', part)
hand = np.zeros(nf, np.int32)
if 'hand' in me.attributes: me.attributes['hand'].data.foreach_get('value', hand)
vskin = np.zeros(len(me.vertices), bool); veye = np.zeros(len(me.vertices), bool)
for f, p in enumerate(me.polygons):
    if part[f] == 1 and not hand[f]: vskin[list(p.vertices)] = True
    if part[f] == 3: veye[list(p.vertices)] = True
co = np.array([tuple(v.co) for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
co[:, 2] -= co[:, 2].min()   # export_wi.py's lift
plane = Z0 + np.clip(co[:, 1] - Y0, 0, None) * SLOPE
t = np.clip((co[:, 2] - (plane + LO)) / (HI - LO), 0, 1); s = t * t * (3 - 2 * t)
s[~vskin | (np.abs(co[:, 0]) > 0.14)] = 0
s[veye] = 1
head = body.vertex_groups['Bip01 Head']
changed = 0; moved_from = 0.0
for i in np.nonzero(s > 0)[0]:
    v = me.vertices[int(i)]
    old = {g.group: g.weight for g in v.groups}
    tot = sum(old.values()) or 1.0
    old = {k: w / tot for k, w in old.items()}
    new = {k: w * (1 - s[i]) for k, w in old.items()}
    new[head.index] = new.get(head.index, 0.0) + s[i]
    moved_from += 1 - old.get(head.index, 0.0)
    for g in list(v.groups):
        body.vertex_groups[g.group].remove([v.index])
    for k, w in new.items():
        if w > 1e-4:
            body.vertex_groups[k].add([v.index], w, 'REPLACE')
    changed += 1
print('FACEWEIGHTS vertices', changed, 'full head', int((s > 0.999).sum()), 'mean non-head weight moved %.2f' % (moved_from / max(changed, 1)))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
