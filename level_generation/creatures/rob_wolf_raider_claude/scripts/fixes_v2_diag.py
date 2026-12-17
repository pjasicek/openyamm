"""Fixes v2, diagnostics (one Blender run, writes nothing outside work/diag_v2 and review/fixes_v2/diag):
1. fit_wr.py re-run with FIT_DUMP: the wolf positions after each fit step (global similarity, head ICP, chain posing).
2. Mesh dumps (npz) of every stage: clean_v1_keep (raw, interior faces still in), clean_v1 (interior deleted),
   fit_v1, rider_rig_v1 (with weights, bones, the pose matrices of all eight actions, the scimitar).
3. A raw AttackMelee candidate from MM9 Hattack2 (clips_mm9 resampling, no floor pass yet) on the v1 rig with the
   rider's carry pose, dumped as pose matrices.
4. Close-ups of the wolf's head, neck and chest at every stage (rider hidden): front, three-quarter, both sides, under
   the jaw; raw faces coloured interior red / crossing cyan / covered yellow; later stages flipped faces (normal turned
   more than 90 degrees from the global-similarity stage) magenta and faces on a hole rim orange; with back faces
   culled too. The rider's legs (rest pose) from both sides, front, back.
Args: none."""
import json
import os
import runpy
import sys

import bmesh
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clips_mm9 as C  # noqa: E402
import fixes_v2_lib as L  # noqa: E402
import wr_common as W  # noqa: E402

work = lambda *a: W.p('work', *a)  # noqa: E731
D = work('diag_v2')
R = W.p('review', 'fixes_v2', 'diag')
os.makedirs(D, exist_ok=True)
os.makedirs(R, exist_ok=True)
REP = {}

# ------------------------------------------------------------------ 1. fit stages
os.environ['FIT_DUMP'] = os.path.join(D, 'fitstages.npz')
os.environ['FIT_NO_RENDER'] = '1'
sys.argv = ['blender', '--', W.MM9_RIG, work('clean_v1.blend'), os.path.join(D, 'fit_diag.blend'),
            os.path.join(D, 'fit_diag.json')]
runpy.run_path(os.path.join(HERE, 'fit_wr.py'), run_name='__main__')
FS = np.load(os.path.join(D, 'fitstages.npz'))
M = FS['M']
P_glob = FS['P_glob']


def to_fit(co):
    return co @ M[:3, :3].T + M[:3, 3]


GREY, SMALL, TACK = (0.62, 0.62, 0.65), (0.85, 0.75, 0.4), (0.72, 0.38, 0.3)
RED, CYAN, YEL, MAG, ORA = (1.0, 0.12, 0.12), (0.1, 0.85, 1.0), (1.0, 0.85, 0.1), (0.95, 0.2, 0.95), (1.0, 0.5, 0.05)


def base_colours(group, plist):
    g = np.array([group[p[0]] for p in plist])
    rgb = np.tile(GREY, (len(plist), 1))
    rgb[g == 1] = SMALL
    rgb[g == 2] = TACK
    return rgb, g


def rim_faces(plist, keep):
    """Faces (among keep) with an edge used by one kept face only."""
    cnt = {}
    for i in np.nonzero(keep)[0]:
        p = plist[i]
        for a, b in zip(p, np.roll(p, -1)):
            k = (min(a, b), max(a, b))
            cnt[k] = cnt.get(k, 0) + 1
    out = np.zeros(len(plist), bool)
    for i in np.nonzero(keep)[0]:
        p = plist[i]
        out[i] = any(cnt[(min(a, b), max(a, b))] == 1 for a, b in zip(p, np.roll(p, -1)))
    return out


def region(co, mask):
    sel = mask & (co[:, 1] < -0.2) & (co[:, 2] > 0.9)
    return co[sel]


def stage_render(name, co, plist, rgb, keepf, frame_pts, culled=False):
    sub = [plist[i] for i in np.nonzero(keepf)[0]]
    ob = L.make_object('st_' + name, co, sub, face_rgb=rgb[keepf])
    L.hide_all_but([ob])
    L.shoot(R, name, frame_pts)
    if culled:
        L.shoot(R, name + '_culled', frame_pts, culled=True)
    W.remove_object(ob)


def setup():
    sc = W.setup_workbench(res=(700, 700))
    sc.display.shading.color_type = 'VERTEX'
    return sc


# ------------------------------------------------------------------ 2a. raw (interior faces in)
bpy.ops.wm.open_mainfile(filepath=work('clean_v1_keep.blend'))
setup()
ob = bpy.data.objects['WolfRaider']
Mw = np.array(ob.matrix_world)
d = L.dump_mesh(os.path.join(D, 'keep.npz'), ob, extra={'matrix_world': Mw})
co = to_fit(d['co'] @ Mw[:3, :3].T + Mw[:3, 3])
pl = L.polys(d['loop_verts'], d['loop_tot'])
rgb, g = base_colours(d['group'], pl)
G = json.load(open(work('groups_v1.json')))
body_polys = np.array([i for i, p in enumerate(pl) if (d['group'][p] == 0).all()])
lists = G['body_audit_lists']
for key, colr in (('covered_faces_body_mesh', YEL), ('self_intersecting_pairs', CYAN),
                  ('interior_faces_body_mesh', RED)):
    ids = lists[key]
    if key == 'self_intersecting_pairs':
        ids = sorted(set(i for pr in ids for i in pr))
    rgb[body_polys[ids]] = colr
keepf = np.array(g <= 2)
stage_render('s0_raw', co, pl, rgb, keepf, region(co, d['group'] <= 1))
REP['raw'] = {'verts': len(co), 'faces': len(pl)}

# ------------------------------------------------------------------ 2b. clean (interior deleted), 2c. after head ICP
bpy.ops.wm.open_mainfile(filepath=work('clean_v1.blend'))
setup()
ob = bpy.data.objects['WolfRaider']
Mw = np.array(ob.matrix_world)
d = L.dump_mesh(os.path.join(D, 'clean.npz'), ob, extra={'matrix_world': Mw})
co = to_fit(d['co'] @ Mw[:3, :3].T + Mw[:3, 3])
REP['clean_vs_P_glob_max'] = float(np.abs(co - P_glob).max())
pl = L.polys(d['loop_verts'], d['loop_tot'])
rgb, g = base_colours(d['group'], pl)
keepf = g <= 2
rim = rim_faces(pl, g == 0)
rgb[rim & (g == 0)] = ORA
n_glob = L.tri_normals(P_glob, pl)
stage_render('s1_clean', co, pl, rgb, keepf, region(co, d['group'] <= 1), culled=True)
for nm, P in (('s2_icp', FS['P_head']), ('s3_fit', FS['P_end'])):
    nrm = L.tri_normals(P, pl)
    flip = (np.einsum('ij,ij->i', nrm, n_glob) < 0) & (g == 0)
    rgb2 = rgb.copy()
    rgb2[flip] = MAG
    REP[nm + '_flipped_faces'] = int(flip.sum())
    stage_render(nm, P, pl, rgb2, keepf, region(P, d['group'] <= 1), culled=True)

# ------------------------------------------------------------------ 2d. fit_v1 (the saved stage, should equal s3_fit)
bpy.ops.wm.open_mainfile(filepath=work('fit_v1.blend'))
ob = bpy.data.objects['Body']
d = L.dump_mesh(os.path.join(D, 'fit.npz'), ob)
REP['fit_v1_vs_dump_max'] = float(np.abs(d['co'] - FS['P_end']).max())

# ------------------------------------------------------------------ 2e. rider_rig_v1: dump, rest and posed close-ups
bpy.ops.wm.open_mainfile(filepath=work('wolf_rig_v1.blend'))
REP['wolf_rig_v1_fps'] = [bpy.context.scene.render.fps, bpy.context.scene.render.fps_base]
bpy.ops.wm.open_mainfile(filepath=work('rider_rig_v1.blend'))
sc = setup()
REP['rider_rig_v1_fps'] = [sc.render.fps, sc.render.fps_base]
rig = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
sw = bpy.data.objects['Scimitar']
acts = [a for a in bpy.data.actions]
REP['actions'] = {a.name: list(a.frame_range) for a in acts}
bones = rig.data.bones
bone_names = [b.name for b in bones]
pose_names = [pb.name for pb in rig.pose.bones]
assert bone_names == pose_names
mats, frames = L.dump_actions(rig, acts)
# raw Hattack2 candidate, rider in the carry pose (Standing frame 0: the rider bones keep it, the new action has no
# rider keys)
L.assign(rig, bpy.data.actions['Standing'])
sc.frame_set(0)
with bpy.data.libraries.load(W.MM9_RIG, link=False) as (s_data, d_data):
    d_data.actions = ['Hattack2', 'Hattack1']
rec = C.read_keys(bpy.data.actions['Hattack2'], 24.0)
dur = next(iter(rec.values()))['t'][-1] - next(iter(rec.values()))['t'][0]
sc.render.fps, sc.render.fps_base = 30, 1
act2, n2 = C.write_action(rig, 'AttackMeleeH2', rec, dur, False)
REP['hattack2'] = {'duration': dur, 'frames': n2, 'source_keys': len(next(iter(rec.values()))['t'])}
m2, f2 = L.dump_actions(rig, [act2])
mats.update(m2)
frames.update(f2)
np.savez(os.path.join(D, 'poses_v1.npz'), bone_names=np.array(bone_names),
         parents=np.array([b.parent.name if b.parent else '' for b in bones]),
         matrix_local=np.array([np.array(b.matrix_local) for b in bones]),
         heads=np.array([b.head_local[:] for b in bones]), tails=np.array([b.tail_local[:] for b in bones]),
         action_names=np.array(list(mats)), **{'act_' + k: v for k, v in mats.items()},
         **{'frames_' + k: np.array(v) for k, v in frames.items()})
L.assign(rig, None)
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
d = L.dump_mesh(os.path.join(D, 'rig_v1.npz'), body, weights=True)
swco, swlv, swtot = L.mesh_arrays(sw.data)
Msw = np.array(sw.matrix_world)
np.savez(os.path.join(D, 'scimitar_v1.npz'), co_world=swco @ Msw[:3, :3].T + Msw[:3, 3], loop_verts=swlv,
         loop_tot=swtot, matrix_world=Msw, sword_rest=np.array(bones['Sword'].matrix_local))
co = d['co']
pl = L.polys(d['loop_verts'], d['loop_tot'])
rgb, g = base_colours(d['group'], pl)
wolf_v = np.nonzero(d['group'] == 0)[0]
fit_d = np.load(os.path.join(D, 'fit.npz'))
fit_wolf = np.nonzero(fit_d['group'] == 0)[0]
REP['wolf_verts_v1_vs_fit'] = [int(len(wolf_v)), int(len(fit_wolf))]
REP['wolf_rest_v1_vs_fit_max'] = float(np.abs(co[wolf_v] - fit_d['co'][fit_wolf]).max())
Pg = co.copy()
Pg[wolf_v] = P_glob[fit_wolf]
n_glob = L.tri_normals(Pg, pl)
keepf = g <= 2
rim = rim_faces(pl, g == 0)
nrm = L.tri_normals(co, pl)
flip = (np.einsum('ij,ij->i', nrm, n_glob) < 0) & (g == 0)
REP['v1_rest_flipped_faces'] = int(flip.sum())
rgb_r = rgb.copy()
rgb_r[rim & (g == 0)] = ORA
rgb_r[flip] = MAG
frame_pts = region(co, d['group'] <= 1)
stage_render('s4_v1rest', co, pl, rgb_r, keepf, frame_pts, culled=True)
for nm, an, f in (('s5_v1stand', 'Standing', 0), ('s6_v1hit', 'Hit', 18), ('s7_v1walk', 'Walking', 14)):
    L.assign(rig, bpy.data.actions[an])
    sc.frame_set(f)
    P = L.evaluated_co(body)
    nrmP = L.tri_normals(P, pl)
    flipP = (np.einsum('ij,ij->i', nrmP, nrm) < 0) & (g == 0)
    REP[nm + '_flipped_vs_rest'] = int(flipP.sum())
    rgbP = rgb.copy()
    rgbP[flip] = MAG
    rgbP[flipP] = RED
    stage_render(nm, P, pl, rgbP, keepf, region(P, d['group'] <= 1))
L.assign(rig, None)
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
# rider legs at rest: rider only, and with the wolf
rid = d['group'] == 3
legs = co[rid & (co[:, 2] < 2.15)]
colr = np.tile(GREY, (len(pl), 1))
colr[g == 3] = (0.55, 0.42, 0.28)
colr[(g == 3) & (np.array([d['piece'][p[0]] for p in pl]) == 31)] = (0.85, 0.75, 0.35)
obr = L.make_object('legs_rider', co, [pl[i] for i in np.nonzero(g == 3)[0]], face_rgb=colr[g == 3])
L.hide_all_but([obr])
L.shoot(R, 'legs_rider', legs, views=['left', 'right', 'front', ('back', (0, 1, 0.1), (0, 0, 1)),
                                       ('below', (0, 0, -1), (0, -1, 0))], margin=1.15)
W.remove_object(obr)
oba = L.make_object('legs_all', co, pl, face_rgb=colr)
L.hide_all_but([oba])
L.shoot(R, 'legs_all', legs, views=['left', 'right', 'front'], margin=1.3)
W.remove_object(oba)
# the Hattack2 candidate, side view, the whole model
oba = None
body.hide_render = False
sw.hide_render = False
L.hide_all_but([body, sw])
L.assign(rig, act2)
allp = []
for f in range(0, n2 + 1, 3):
    sc.frame_set(f)
    allp.append(L.evaluated_co(body)[::5])
allp = np.vstack(allp)
cam = W.ortho_camera(allp, (1, 0, 0.1), (0, 0, 1), margin=1.05, res=(560, 560), name='camH2')
for f in (0, 6, 9, 12, 15, 18, 24, 30):
    sc.frame_set(f)
    W.render_to(os.path.join(R, f'h2_raw_f{f:02d}.png'), cam)
W.remove_object(cam)
json.dump(REP, open(os.path.join(D, 'diag.json'), 'w'), indent=1, default=float)
print('DIAG', json.dumps(REP, default=float))
