"""Clay renders of posed frames with the real props (work/props.blend) placed as at export (orc_prop_place.py).
Args: -- <blend> <out png> <props: e.g. spear+shield | staff+helm | sword+shield> <view list> <action:frame> ...
Env: CENTER=x,y,z SIZE=m (default the whole body), RES=px."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, orc_prop_place as PP
a = sys.argv[sys.argv.index('--') + 1:]
blend, outp, props, views, picks = a[0], a[1], a[2].split('+'), a[3].split(','), a[4:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; scene = bpy.context.scene
FR = PP.rest_frames(rig)
if os.environ.get('ONLY_GARMENT'):
    import bmesh
    keep = int(os.environ['ONLY_GARMENT']); gv = [0] * len(body.data.vertices)
    body.data.attributes['garment'].data.foreach_get('value', gv)
    bm = bmesh.new(); bm.from_mesh(body.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(gv[v.index] != keep for v in f.verts)], context='FACES')
    bm.to_mesh(body.data); bm.free()
NAME = {'spear': 'SpearMesh', 'sword': 'SwordMesh', 'staff': 'StaffMesh', 'shield': 'ShieldMesh', 'helm': 'HelmMesh'}
SLOT = {'spear': 'Weapon', 'sword': 'Weapon', 'staff': 'Weapon', 'shield': 'Shield', 'helm': 'Helm'}
with bpy.data.libraries.load(os.path.join(common.WORK, 'props.blend'), link=False) as (src, dst):
    dst.objects = [NAME[p] for p in props if p in NAME]
objs = []
for p, o in zip([p for p in props if p in NAME], dst.objects):
    scene.collection.objects.link(o); bone, *_ = FR[SLOT[p]]
    objs.append((o, bone, rig.data.bones[bone].matrix_local.inverted() @ PP.rest_matrix(FR[SLOT[p]])))
common.workbench_clay(scene)
res = int(os.environ.get('RES', '420'))
tiles = []
for pk in picks:
    act, f = pk.split(':')
    if act == 'REST':
        PP.set_act(rig, None)
        for pb in rig.pose.bones: pb.matrix_basis.identity()
    else:
        PP.set_act(rig, bpy.data.actions[act])
    scene.frame_set(int(float(f)))
    for o, bone, loc in objs:
        o.matrix_world = rig.matrix_world @ rig.pose.bones[bone].matrix @ loc
    bpy.context.view_layer.update()
    if os.environ.get('CENTER'):
        cx, cy, cz = [float(x) for x in os.environ['CENTER'].split(',')]; size = float(os.environ.get('SIZE', '0.5'))
    else:
        deps = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(deps); me = ev.to_mesh()
        co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices]); ev.to_mesh_clear()
        lo, hi = co.min(0), co.max(0); cx, cy, cz = (lo + hi) / 2; size = float(os.environ.get('SIZE', '2.3'))
    for v in views:
        p = f'{outp}_{act}_{f}_{v}'
        common.render_views(p, cz, size, views=(v,), resolution=(res, res), target=(cx, cy))
        tiles.append(p + f'_{v}.png')
print('SHOTS', len(tiles))
open(outp + '_tiles.txt', 'w').write('\n'.join(tiles))
