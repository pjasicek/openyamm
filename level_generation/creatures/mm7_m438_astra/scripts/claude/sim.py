"""Claude round, step 1: the trousers as real cloth. The MPFB tights are cut to a loose leg, get a longer and wider rest shape, and hang under gravity over the legs in the
STANDING pose, so the folds sit where the player sees them. The result goes back to the bind pose through the same weights. Writes work/c/pants_sim.npz (bind mm, quads, leg coordinates)."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import bpy, bmesh, anatomy as an
bpy.ops.wm.read_factory_settings(use_empty=True); mh = np.load(W / 'base.npz'); V, _, _ = an.fit(); raw = mh['co'] * 1000
CX = ([80, 190, 360, 530, 700, 780, 860], [193, 191, 173, 146, 114, 106, 100]); CY = ([80, 210, 355, 522, 700, 820, 910, 980, 1040], [-13, -8, 0, -29, -42, -37, -20, -29, -32])
LEN = ([68, 192, 365, 440, 500, 560, 650, 760, 820], [66, 66, 70, 74, 78, 78, 79, 82, 86])
def straight(q):
    """Leg coordinates of the raw body: bind position, angle and radius about the leg's axis."""
    x, y, z = q.T.copy(); side = np.where(x < 0, -1, 1); t = an.smooth(z, 919, 766); x = abs(x) - (np.interp(z, *CX) - 88) * t; y = y - np.interp(z, *CY); return x, y, z, side, t
ids = mh['g_helper-tights']; ob = an.mesh('Trousers', raw, ids[(raw[ids, 2] < 1100) & (abs(raw[ids, 0]) < 245) & (raw[ids, 2] > 66)]); an.modify(ob, 'SUBSURF', levels=2)
q = an.coords(ob); x, y, z, side, t = straight(q); r = np.hypot(x - 88, y); a = np.arctan2(y, x - 88); L = np.interp(z, *LEN); z = z + np.minimum(0, z - 95) * .1
rr = .15 * r + .85 * L; x += np.cos(a) * (rr - r) * t; y += np.sin(a) * (rr - r) * t
tight = an.smooth(z, 882, 1016); x *= 1 - .045 * tight; y *= 1 + .04 * an.smooth(z, 790, 876); line = (x / 156) ** 2 + (y / 113) ** 2; g = 1 + an.smooth(z, 940, 992) * (np.sqrt(1 / np.maximum(line, .12)) - 1) * .86
q = np.c_[x * side * g, y * g, z]; an.update(ob, q)
# cut: straight hem on the left, long uneven torn hem on the right
bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 1064 or (v.co.x > 0 and v.co.z < 76) or (v.co.x < 0 and v.co.z < 400)], context='VERTS'); bm.to_mesh(ob.data); bm.free(); q = an.coords(ob)
zmin = q[q[:, 0] > 0, 2].min(); hem = (q[:, 0] > 0) & (q[:, 2] < 90); q0 = q.copy()
# rest shape: longer below the seat and a little wider, more at the knee
x, y, z = q.T; k = np.where(x < 0, -1, 1); s_ = ss(960, 800, z); wide = 1 + s_ * (.06 + .06 * bell(z, 520, 120) + .06 * bell(z, 780, 110) + .13 * ss(420, 100, z) * (x > 0)); long_ = np.where(x > 0, 1.13, 1.09)
rest = np.c_[k * 88 + (x - k * 88) * wide, y * wide, 930 - (930 - z) * np.where(z < 930, long_, 1)] * s_[:, None] + np.c_[x * 1.02, y * 1.03, z] * (1 - s_[:, None])      # the rest shape stays straight: bent hip and knee have to fold
M = pose_matrices('Standing', 0); Wt = leg_weights(q); post = skin(q, Wt, M); rng = np.random.default_rng(4); post0 = post; post = post + 1.6 * np.stack([noise(q, 1 / 38, 300 + i, 2) for i in range(3)], 1) * ss(1000, 930, q[:, 2])[:, None]
# collider: the body's legs, a hand's breadth smaller than the cloth
bi = mh['g_body']; col = an.mesh('Legs', raw, bi[(raw[bi, 2] < 1070) & (raw[bi, 2] > 104) & (abs(raw[bi, 0]) < 250)]); an.modify(col, 'SUBSURF', levels=1); c = an.coords(col); x, y, z, side, t = straight(c); r = np.hypot(x - 88, y); a = np.arctan2(y, x - 88)
lim = np.interp(z, *LEN) - 11; f = np.where(z > 120, np.minimum(1, lim / np.maximum(r, 1)), 1); f = 1 + (f - 1) * an.smooth(z, 900, 780); x = 88 + (x - 88) * f; y = y * f; up = an.smooth(z, 860, 960); sc = 1 - .10 * up; x *= sc; y *= sc; line = (x / 146) ** 2 + (y / 103) ** 2; g = 1 + up * (np.minimum(1, np.sqrt(1 / np.maximum(line, .12))) - 1)
c = np.c_[x * side * g, y * g, z]; c[:, 1] += 12.2 * an.smooth(z, 200, 100); cp = skin(c, leg_weights(c), M); an.update(col, cp * .001)
an.update(ob, post * .001); ob.shape_key_add(name='Basis'); key = ob.shape_key_add(name='rest'); key.data.foreach_set('co', (rest * .001).astype('f').ravel()); key.value = 0
pin = ob.vertex_groups.new(name='pin'); [pin.add([int(i)], float(w), 'REPLACE') for i, w in enumerate(np.maximum(ss(968, 1000, q[:, 2]), .5 * ss(108, 84, q[:, 2]) * (q[:, 0] > 0)) + .06 * bell(q[:, 2], 480, 45)) if w > 0]
cm = col.modifiers.new('c', 'COLLISION'); col.collision.thickness_outer = .003; col.collision.cloth_friction = 12
m = ob.modifiers.new('cloth', 'CLOTH'); st = m.settings; st.quality = 5; st.mass = .28; st.tension_stiffness = st.compression_stiffness = 28; st.shear_stiffness = 12; st.bending_stiffness = .55; st.tension_damping = st.compression_damping = 14; st.shear_damping = 9; st.bending_damping = .6; st.air_damping = 3; st.vertex_group_mass = 'pin'; st.pin_stiffness = 1; st.rest_shape_key = key
cs = m.collision_settings; cs.use_collision = True; cs.distance_min = .004; cs.collision_quality = 2; cs.use_self_collision = True; cs.self_distance_min = .003
NF = int(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv else 90; sc_ = bpy.context.scene; sc_.frame_start = 1; sc_.frame_end = NF; m.point_cache.frame_start = 1; m.point_cache.frame_end = NF
import time; t0 = time.time(); print('points', len(q), flush=True)
for fr in range(1, NF + 1): sc_.frame_set(fr); fr % 5 or print('frame', fr, round(time.time() - t0), 's', flush=True)
ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); v = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float) * 1000
back = skin(v, Wt, M, True); d = np.linalg.norm(v - post, axis=1); print('SIM', len(v), 'points, moved mm mean/max', d.mean().round(1), d.max().round(1), 'hem z', v[hem, 2].min().round(), v[hem, 2].max().round())
faces = np.array([list(p.vertices) + [p.vertices[2]] * (4 - len(p.vertices)) for p in ob.data.polygons])
np.savez(N / 'pants_sim.npz', v=back, posed=v, q=faces, flat=q0, leg=cp, legbind=c, legq=np.array([list(p.vertices) + [p.vertices[2]] * (4 - len(p.vertices)) for p in col.data.polygons]))
