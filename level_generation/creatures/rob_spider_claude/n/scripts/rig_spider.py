"""Exoskeleton rig for the Rise of Baa spider (after mm6_spi1_claude/scripts/rig_spi1.py, same bone names so the
installed MM6 spider's clips map one to one). Forward -Y, up +Z, the spider's left +X.

The Meshy mesh (reduced, n/work/clean_<tag>.blend with labels_<tag>.npy) is rigid pieces: one body (cephalothorax +
abdomen), two fangs, small beads (coxae, palps), and per leg a femur tube, a knee ball, a tibia tube and a tarsus tube
that reaches the floor. Pieces are classified and chained automatically:
  tarsus = touches the floor; tibia = the tube whose end is nearest the tarsus top; knee ball = small piece nearest the
  tibia top; femur = the remaining tube whose end is nearest that ball; hip = the femur's other end.
Every piece is bound 100 % to one bone; the body blends Thorax -> Abdomen across the pedicel (narrowest slice).
Bones: Thorax (root), Abdomen, Fang_L/R, per leg L1..L4 / R1..R4 front to back: Femur, Tibia, Tarsus.
Args: <tag>   (writes n/work/rig_<tag>.blend, joints_<tag>.json, review/rig_<tag>_*.png)"""
import bpy, os, sys, json
import numpy as np
from mathutils import Vector, Matrix

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if a != '--']
TAG = argv[0] if argv else 'v3'
bpy.ops.wm.open_mainfile(filepath=os.path.join(N, 'work', f'clean_{TAG}.blend'))
mesh = bpy.data.objects['Spider']
if mesh.data.color_attributes.get('piece'):
    mesh.data.color_attributes.remove(mesh.data.color_attributes['piece'])
label = np.load(os.path.join(N, 'work', f'labels_{TAG}.npy'))
co = np.array([tuple(v.co) for v in mesh.data.vertices])
K = label.max() + 1
P = {k: co[label == k] for k in range(K)}


def ends(p):
    """Two ends of an elongated piece: mean of the vertices within 6 mm of each extreme along the main axis."""
    c = p.mean(0); _, _, vt = np.linalg.svd(p - c, full_matrices=False); t = (p - c) @ vt[0]
    return p[t < t.min() + 0.006].mean(0), p[t > t.max() - 0.006].mean(0)


def length(p):
    c = p.mean(0); _, _, vt = np.linalg.svd(p - c, full_matrices=False); t = (p - c) @ vt[0]
    return t.max() - t.min()


body = max(range(K), key=lambda k: len(P[k]))
feet = [k for k in range(K) if k != body and P[k][:, 2].min() < 0.03]
tubes = [k for k in range(K) if k not in feet and k != body and length(P[k]) > 0.1]
small = [k for k in range(K) if k not in feet and k not in tubes and k != body]
fangs = sorted([k for k in small if P[k][:, 2].min() < 0.315 and P[k][:, 1].mean() < -0.13],
               key=lambda k: -P[k][:, 0].mean())  # +X first = L
assert len(feet) == 8 and len(tubes) == 16 and len(fangs) == 2, (len(feet), len(tubes), len(fangs))
small = [k for k in small if k not in fangs]


def nearest_end(points, cands, exclude=()):
    best = None
    for k in cands:
        if k in exclude:
            continue
        for i, e in enumerate(ends(P[k])):
            d = min(np.linalg.norm(e - q) for q in points)
            if best is None or d < best[0]:
                best = (d, k, i)
    return best


legs = []
used = set()
for f in feet:
    q = P[f]; top = q[q[:, 2] > q[:, 2].max() - 0.01].mean(0)
    d, tib, i = nearest_end([top], tubes, used)
    used.add(tib)
    tib_ends = ends(P[tib]); tib_top = tib_ends[1 - i]
    ball = min(small, key=lambda k: np.linalg.norm(P[k].mean(0) - tib_top))
    knee = P[ball].mean(0)
    d2, fem, j = nearest_end([knee], tubes, used | {tib})
    used.add(fem)
    hip = ends(P[fem])[1 - j]
    # ankle: closest-vertex junction of tibia and tarsus
    pa, pb = P[tib], P[f]
    dd = np.linalg.norm(pa[:, None, :] - pb[None, :, :], axis=2)
    ii, jj = np.unravel_index(np.argsort(dd, axis=None)[:20], dd.shape)
    ankle = ((pa[ii] + pb[jj]) / 2).mean(0)
    foot = q[np.argsort(q[:, 2])[:6]].mean(0)
    legs.append(dict(femur=fem, ball=ball, tibia=tib, tarsus=f, hip=hip, knee=knee, ankle=ankle, foot=foot,
                     gaps=[round(float(d), 4), round(float(d2), 4)]))
# names: side by hip x, front to back by foot y
for g in legs:
    print('CHAIN', g['femur'], g['ball'], g['tibia'], g['tarsus'], 'hip', g['hip'].round(3), 'knee',
          g['knee'].round(3), 'ankle', g['ankle'].round(3), 'foot', g['foot'].round(3), 'gaps', g['gaps'])
named = {}
for s, sel in (('L', [g for g in legs if g['hip'][0] > 0]), ('R', [g for g in legs if g['hip'][0] < 0])):
    assert len(sel) == 4, (s, len(sel))
    for i, g in enumerate(sorted(sel, key=lambda g: g['foot'][1])):
        named[f'{s}{i + 1}'] = g
balls = {g['ball'] for g in legs}
beads = [k for k in small if k not in balls]

# pedicel: narrowest x-width slice of the body piece between cephalothorax and abdomen
bp = P[body]
ys = np.linspace(bp[:, 1].min() + 0.03, bp[:, 1].max() - 0.03, 60)
widths = [np.ptp(bp[np.abs(bp[:, 1] - y) < 0.006, 0]) if (np.abs(bp[:, 1] - y) < 0.006).sum() > 3 else 9 for y in ys]
# search only in the front half of the body length (the waist lies behind the cephalothorax)
ymid = ys[int(np.argmin(widths))]
sl = bp[np.abs(bp[:, 1] - ymid) < 0.008]
pedicel = Vector((0.0, float(ymid), float((sl[:, 2].min() + sl[:, 2].max()) / 2)))
front = bp[bp[:, 1] < bp[:, 1].min() + 0.01].mean(0)
rear = bp[bp[:, 1] > bp[:, 1].max() - 0.01].mean(0)
print('BODY y', round(bp[:, 1].min(), 3), round(bp[:, 1].max(), 3), 'pedicel', tuple(round(x, 3) for x in pedicel),
      'width', round(float(min(widths)), 3))

arm = bpy.data.armatures.new('Spider_Rig')
rig = bpy.data.objects.new('Spider_Rig', arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects:
    o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones


def bone(name, head, tail, parent=None, connect=False):
    b = eb.new(name); b.head = Vector(head); b.tail = Vector(tail); b.parent = parent; b.use_connect = connect
    b.align_roll(Vector((0, 0, 1)) if abs((b.tail - b.head).normalized().z) < 0.9 else Vector((0, -1, 0)))
    return b


thorax = bone('Thorax', pedicel, Vector((0.0, float(front[1]), float(pedicel.z))))
bone('Abdomen', pedicel, Vector((0.0, float(rear[1]), float(rear[2]))), thorax)
for s, k in zip('LR', fangs):
    p = P[k]
    top = p[np.argsort(-p[:, 2])[:8]].mean(0); tip = p[np.argsort(p[:, 2])[:6]].mean(0)
    bone(f'Fang_{s}', top, tip, thorax)
for leg, g in sorted(named.items()):
    f = bone(f'Femur_{leg}', g['hip'], g['knee'], thorax)
    t = bone(f'Tibia_{leg}', g['knee'], g['ankle'], f, True)
    bone(f'Tarsus_{leg}', g['ankle'], g['foot'], t, True)
bpy.ops.object.mode_set(mode='OBJECT')

groups = {b.name: mesh.vertex_groups.new(name=b.name) for b in arm.bones}
owner = {fangs[0]: 'Fang_L', fangs[1]: 'Fang_R'}
for leg, g in named.items():
    owner[g['femur']] = f'Femur_{leg}'; owner[g['ball']] = f'Tibia_{leg}'
    owner[g['tibia']] = f'Tibia_{leg}'; owner[g['tarsus']] = f'Tarsus_{leg}'
bead_owner = {}
for k in beads:
    c = P[k].mean(0)
    leg, d = min(((leg, np.linalg.norm(c - g['hip'])) for leg, g in named.items()), key=lambda x: x[1])
    bead_owner[k] = ('Thorax', leg, round(float(d), 3))   # coxae and palps stay on the body (spheres at the hips)
    owner[k] = bead_owner[k][0]
for i, v in enumerate(mesh.data.vertices):
    k = int(label[i])
    if k == body:
        w = float(np.clip((v.co.y - (pedicel.y - 0.015)) / 0.03, 0, 1))
        if w < 1:
            groups['Thorax'].add([i], 1 - w, 'REPLACE')
        if w > 0:
            groups['Abdomen'].add([i], w, 'REPLACE')
    else:
        groups[owner[k]].add([i], 1.0, 'REPLACE')
mod = mesh.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
mesh.parent = rig
J = {leg: {k: [round(float(x), 4) for x in g[k]] for k in ('hip', 'knee', 'ankle', 'foot')} | {'gaps': g['gaps']}
     for leg, g in named.items()}
J['_body'] = {'pedicel': list(pedicel), 'front': front.round(4).tolist(), 'rear': rear.round(4).tolist(),
              'beads': {str(k): v for k, v in bead_owner.items()}}
json.dump(J, open(os.path.join(N, 'work', f'joints_{TAG}.json'), 'w'), indent=1)
for leg, g in sorted(named.items()):
    print('LEG', leg, 'femur %.3f tibia %.3f tarsus %.3f' % (np.linalg.norm(g['knee'] - g['hip']),
          np.linalg.norm(g['ankle'] - g['knee']), np.linalg.norm(g['foot'] - g['ankle'])),
          'hip', g['hip'].round(3), 'knee z %.3f' % g['knee'][2], 'gaps', g['gaps'])
print('BEADS', {k: v for k, v in bead_owner.items()})
print('RIGGED bones', len(arm.bones), 'unweighted', sum(1 for v in mesh.data.vertices if not v.groups))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(N, 'work', f'rig_{TAG}.blend'))

# renders: rest with bones (x-ray rods), top and three-quarter
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_xray = True; sh.xray_alpha = 0.55
sh.background_type = 'VIEWPORT'; sh.background_color = (0.82, 0.82, 0.8)
sc.render.resolution_x, sc.render.resolution_y = 1100, 800
import bmesh
bm = bmesh.new()
for b in rig.pose.bones:
    h = b.head; t = b.tail; v = t - h
    m = Matrix.Translation((h + t) / 2) @ v.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.008, radius2=0.003, depth=v.length, matrix=m)
me = bpy.data.meshes.new('rods'); bm.to_mesh(me); rods = bpy.data.objects.new('rods', me)
sc.collection.objects.link(rods)
mat = bpy.data.materials.new('r'); mat.diffuse_color = (1, 0.1, 0.1, 1); me.materials.append(mat)
mm = bpy.data.materials.new('m'); mm.diffuse_color = (0.78, 0.72, 0.64, 1); mesh.data.materials.append(mm)
for name, d, sc_ in (('top', (0, 0, 1), 1.1), ('tq', (0.7, -0.7, 0.45), 1.1), ('side', (1, 0, 0), 1.1)):
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = sc_; cd.clip_end = 20
    cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam)
    ctr = Vector((0, 0, 0.27)); loc = ctr + Vector(d).normalized() * 4
    cam.matrix_world = Matrix.Translation(loc) @ (ctr - loc).normalized().to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    sc.camera = cam
    sc.render.filepath = os.path.join(N, 'review', f'rig_{TAG}_{name}.png')
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
print('RENDERED')
