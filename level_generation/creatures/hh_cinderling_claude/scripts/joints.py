"""G3 joints for the Cinderling from the mesh (work/step1.blend) -> work/joints.json.
Body joints: (x, z) read from the front grid view (review/prep/grid_front_grid.png) and y from the side view, then
refined on the mesh: y (and x for limbs) = centre of the main-body vertices in a 1.5 cm column/slab around the guess,
restricted to +-12 cm of the side-view y (two estimates; both printed, the refined one used when it moves < 4 cm).
Wing: mask grown from the wing tips through the mesh (main body + membrane/strut pieces) without entering the torso,
head or arms; wrist = the thumb-hook base; finger tips = the radial maxima of the wing outline around the wrist.
Tail: centreline from geodesic distance bins along the tail piece. Args: none"""
import bpy, bmesh, os, json, math
import numpy as np
from collections import deque
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(P, 'work', 'step1.blend'))
me = bpy.data.objects['Body'].data
co = np.array([v.co[:] for v in me.vertices]); lab = np.zeros(len(co), int); me.attributes['part'].data.foreach_get('value', lab)
E = np.array([e.vertices[:] for e in me.edges])
nb = [[] for _ in co]
for a, b in E: nb[a].append(b); nb[b].append(a)
main = lab == 0
# (x, y_side, z) guesses for the +x (creature's left) side; mirrored for -x
G = {'Pelvis': (0, 0.06, 0.60), 'Spine': (0, 0.06, 0.69), 'Spine1': (0, 0.05, 0.78), 'Spine2': (0, 0.05, 0.86),
     'Neck': (0, 0.0, 0.96), 'Head': (0, -0.10, 1.01),
     'Clavicle': (0.035, 0.02, 0.93), 'UpperArm': (0.16, 0.03, 0.925), 'Forearm': (0.36, 0.05, 0.81),
     'Hand': (0.47, -0.02, 0.645), 'Thigh': (0.085, 0.06, 0.585), 'Calf': (0.17, -0.07, 0.39),
     'Foot': (0.21, 0.16, 0.21), 'Toe0': (0.23, 0.0, 0.035)}
CENTRE = ('Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head')
J = {}
def refine(x, y, z, axis_xz):
    """centre of main-body verts in a slab perpendicular to the limb (approx. axis in x-z), near the guess"""
    d = co - np.array([x, y, z], float)
    ax = np.array([axis_xz[0], 0, axis_xz[1]], float); ax /= np.linalg.norm(ax)
    m = main & (np.abs(d @ ax) < 0.012) & (np.linalg.norm(d - np.outer(d @ ax, ax), axis=1) < 0.09) & (np.abs(d[:, 1]) < 0.12)
    if m.sum() < 6: return None, int(m.sum())
    c = co[m]; return (c.min(0) + c.max(0)) / 2, int(m.sum())
for n, (x, y, z) in G.items():
    for s, sg in ((('C',), 0),) if n in CENTRE else (('L', 1), ('R', -1)):
        pass
for n, (x, y, z) in G.items():
    sides = [('', 0)] if n in CENTRE else [('L_', 1), ('R_', -1)]
    for pre, sg in sides:
        gx = x * (sg if sg else 1)
        if n in CENTRE:
            m = main & (np.abs(co[:, 0]) < 0.11) & (np.abs(co[:, 2] - z) < 0.012) & (np.abs(co[:, 1] - y) < 0.13)
            c = co[m]; ry = float(c[:, 1].mean()) if len(c) else y
            r = np.array([0.0, ry, z]); cnt = int(m.sum())
        else:
            ax = {'Clavicle': (1, 0), 'UpperArm': (1, -0.6), 'Forearm': (0.6, -1), 'Hand': (0.5, -1), 'Thigh': (0.4, -1),
                  'Calf': (0.2, -1), 'Foot': (0.1, -1), 'Toe0': (0, 1)}[n]
            r, cnt = refine(float(gx), y, z, (ax[0] * (sg), ax[1]))
            if r is None or np.linalg.norm(r - [gx, y, z]) > 0.04 or n in ('Toe0', 'Clavicle'):
                r = np.array([gx, y if r is None else r[1], z], float)
            r = np.array(r)
        J[pre + n] = [round(float(v), 4) for v in r]
        print('JOINT %-11s guess %s refined %s (%d verts)' % (pre + n, np.round([gx, y, z], 3), np.round(r, 3), cnt))
# Toe0 = ball of the foot: lowest-forward main verts under the foot
for pre, sg in (('L_', 1), ('R_', -1)):
    m = main & (co[:, 2] < 0.05) & (np.abs(co[:, 0] - sg * 0.23) < 0.07) & (co[:, 1] > -0.06) & (co[:, 1] < 0.08)
    c = co[m]; J[pre + 'Toe0'] = [round(float(np.median(c[:, 0])), 4), round(float(np.median(c[:, 1])), 4), 0.035]
    tip = co[main & (co[:, 2] < 0.06) & (np.abs(co[:, 0] - sg * 0.23) < 0.1)]
    J[pre + 'Toe0_tip'] = [J[pre + 'Toe0'][0], round(float(tip[:, 1].min()), 4), 0.02]
    hand = co[main & (np.sign(co[:, 0]) == sg) & (np.abs(co[:, 0]) > 0.4) & (co[:, 2] < 0.66) & (co[:, 2] > 0.45)]
    J[pre + 'Hand_tip'] = [round(float(v), 4) for v in hand.mean(0) + (hand.mean(0) - np.array(J[pre + 'Hand'])) * 0.6]
J['Head_tip'] = [0.0, -0.30, 1.0]
# ---------------- wing mask: BFS from the tips, never entering the body core
def blocked(p):
    ax = abs(p[0])
    if p[2] < 0.93 and p[1] < 0.2 and not (ax > 0.42 and p[2] > 0.8): return True   # arms, torso (wing tips hang to z 0.85 beside the elbows)
    if ax < 0.075: return True                                   # spine, neck, head midline
    if ax < 0.15 and p[1] < 0.05 and p[2] < 1.3: return True    # head, horns, shoulders front
    if ax < 0.2 and p[2] < 0.99 and p[1] < 0.1: return True
    return False
wing = np.zeros(len(co), bool)
for sg in (1, -1):
    seed = np.where((np.sign(co[:, 0]) == sg) & (np.abs(co[:, 0]) > 0.6) & (co[:, 2] > 0.95))[0]
    q = deque(seed); wing[seed] = True
    while q:
        i = q.popleft()
        for j in nb[i]:
            if not wing[j] and not blocked(co[j]): wing[j] = True; q.append(j)
# all wing pieces whole
for r in set(lab[wing]) - {0}: wing[lab == r] = True
print('WING mask verts', int(wing.sum()), 'main-body share', int((wing & main).sum()))
W = {}
for pre, sg in (('L_', 1), ('R_', -1)):
    w = wing & (np.sign(co[:, 0]) == sg)
    c = co[w]
    root_v = c[np.abs(c[:, 0]) < np.abs(c[:, 0]).min() + 0.03]
    root = root_v.mean(0)
    # wrist: the thumb-hook base = highest region of the leading edge near the body (|x| < 0.35)
    top = c[(np.abs(c[:, 0]) < 0.35)]
    hook = top[top[:, 2] > top[:, 2].max() - 0.10]
    wrist = hook.mean(0); wrist[2] -= 0.04
    # tips: radial maxima around the wrist in the x-z plane
    d = c - wrist; ang = np.degrees(np.arctan2(d[:, 2], d[:, 0] * sg)); rad = np.hypot(d[:, 0], d[:, 2])
    bins = np.arange(-100, 40, 4); prof = []
    for b0 in bins:
        m = (ang >= b0) & (ang < b0 + 4)
        prof.append((rad[m].max(), np.where(m)[0][np.argmax(rad[m])]) if m.any() else (0, -1))
    rr = np.array([p[0] for p in prof])
    peaks = [k for k in range(1, len(rr) - 1) if rr[k] >= rr[k - 1] and rr[k] >= rr[k + 1] and rr[k] > 0.2]
    tips = sorted([c[prof[k][1]] for k in peaks], key=lambda t: -np.degrees(np.arctan2(t[2] - wrist[2], (t[0] - wrist[0]) * sg)))
    print('WING', pre, 'root', root.round(3), 'wrist', wrist.round(3), 'peaks', [(int(bins[k]), round(rr[k], 2)) for k in peaks])
    W[pre] = {'root': root.round(4).tolist(), 'wrist': wrist.round(4).tolist(), 'tips': [t.round(4).tolist() for t in tips]}
# ---------------- tail centreline: geodesic from the tail root
tailm = main & (co[:, 1] > 0.12) & (co[:, 2] < 0.62) & ~wing
start = np.where(tailm & (co[:, 2] > 0.5) & (co[:, 1] < 0.25) & (np.abs(co[:, 0]) < 0.05))[0]
dist = np.full(len(co), np.inf); dist[start] = 0; q = deque(start)
while q:
    i = q.popleft()
    for j in nb[i]:
        if tailm[j]:
            dd = dist[i] + np.linalg.norm(co[i] - co[j])
            if dd < dist[j]: dist[j] = dd; q.append(j)
ok = np.isfinite(dist); L = dist[ok].max()
cl = []
for t in np.linspace(0, L, 13):
    m = ok & (np.abs(dist - t) < L / 24)
    if m.any(): cl.append(co[m].mean(0).round(4).tolist())
print('TAIL length', round(float(L), 3), 'points', len(cl))
json.dump({'joints': J, 'wings': W, 'tail': cl}, open(os.path.join(P, 'work', 'joints.json'), 'w'), indent=1)
at = me.attributes.get('wing') or me.attributes.new('wing', 'FLOAT', 'POINT')
at.data.foreach_set('value', wing.astype(np.float32))
bpy.ops.wm.save_mainfile()
