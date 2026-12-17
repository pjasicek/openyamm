"""Weight the fitted wolf raider 'Body' to the MM9 WOLF.abc skeleton (from mm9_wolf_claude/scripts/rig_body.py).

Args: <fit blend> <groups json> <out blend> <report json>

- Wolf body (part 0): each vertex takes the bone of the nearest MM9 vertex (a limb vertex only its own chain's MM9
  vertices, a core vertex only those outside the chains), then diffusion along the mesh (RIG_DIFFUSE iterations with
  the muzzle/jaw labels held, RIG_HINGE free), at most four influences: rig_body.py unchanged.
- Wolf small pieces (group 1): teeth rigid (1.0) on Bone28 or Bone30 by the least-squares MM9 mouth plane; eyes and
  studs rigid with their nearest body vertex (the whole piece takes that vertex's weight row), as rig_body.py.
- Tack (group 2): each piece rigid (1.0) on the spine bone under it: the spine bone (Bone33/Bone35/Bone32/Bone26)
  that carries most weight over the body vertices nearest to the piece.
- Rider (group 3): every vertex rigid (1.0) on the spine bone under the saddle (the same vote over the body vertices
  nearest to the trouser vertices that touch the back), and in a vertex group 'RIDER' (1.0) for the rider rig.
The MM9 meshes and the MM9 actions are removed (bind pose, no actions); 'bone_colour' shows the weights.
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wr_common as W  # noqa: E402

FIT, GJ, OUT, REP = W.args()[:4]
DIFFUSE = int(os.environ.get('RIG_DIFFUSE', '10'))
HINGE = int(os.environ.get('RIG_HINGE', '2'))
CHAINS = [['Bone11', 'Bone12', 'Bone13', 'Bone19'], ['Bone16', 'Bone17', 'Bone18', 'Bone05'],
          ['Bone01', 'Bone02', 'Bone03', 'Bone09'], ['Bone06', 'Bone07', 'Bone08', 'Bone42'],
          ['Bone34', 'Bone21', 'Bone22', 'Bone23', 'Bone24']]
FIXED = {'Bone28', 'Bone30'}
SPINE = ['Bone33', 'Bone35', 'Bone32', 'Bone26']

bpy.ops.wm.open_mainfile(filepath=FIT)
arm = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
G = json.load(open(GJ))
kind_of = {d['piece']: d['kind'] for d in G['pieces']}
mpos, mlab = [], []
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name == 'Body':
        continue
    for v in o.data.vertices:
        g = max(v.groups, key=lambda g: g.weight)
        mpos.append(o.matrix_world @ v.co)
        mlab.append(o.vertex_groups[g.group].name)
mlab = np.array(mlab)
chain_bones = set(b for c in CHAINS for b in c[1:])


def tree(ids):
    k = KDTree(len(ids))
    for j, i in enumerate(ids):
        k.insert(mpos[i], j)
    k.balance()
    return k, ids


trees = [tree([i for i in range(len(mpos)) if mlab[i] in c]) for c in CHAINS]
core_tree = tree([i for i in range(len(mpos)) if mlab[i] not in chain_bones])
bones = [b.name for b in arm.data.bones]
bidx = {b: i for i, b in enumerate(bones)}
me = body.data
n = len(me.vertices)


def attr(name):
    a = np.zeros(n, np.int32)
    me.attributes[name].data.foreach_get('value', a)
    return a


part, group, piece, chain = attr('part'), attr('group'), attr('piece'), attr('chain')
co = np.array([tuple(v.co) for v in me.vertices])
Wm = np.zeros((n, len(bones)))
body_v = part == 0
for i in np.nonzero(body_v)[0]:
    k, ids = trees[chain[i]] if 0 <= chain[i] < len(CHAINS) else core_tree
    Wm[i, bidx[mlab[ids[k.find(Vector(co[i]))[1]]]]] = 1
nbr = [[] for _ in range(n)]
for e in me.edges:
    a, b = e.vertices
    nbr[a].append(b); nbr[b].append(a)
fixed = np.array([body_v[i] and any(Wm[i, bidx[b]] > 0 for b in FIXED if b in bidx) for i in range(n)])


def diffuse(Wm, iters, hold):
    for _ in range(iters):
        avg = np.array([Wm[nb].mean(0) if nb else Wm[i] for i, nb in enumerate(nbr)])
        new = 0.5 * Wm + 0.5 * avg
        keep = hold | ~body_v
        new[keep] = Wm[keep]
        Wm = new
    return Wm


Wm = diffuse(Wm, DIFFUSE, fixed)
Wm = diffuse(Wm, HINGE, np.zeros(n, bool))
body_ids = np.nonzero(body_v)[0]
kb = KDTree(len(body_ids))
for j, i in enumerate(body_ids):
    kb.insert(Vector(co[i]), j)
kb.balance()
mouth_ids = [i for i in range(len(mpos)) if mlab[i] in ('Bone28', 'Bone30')]
Xm = np.array([tuple(mpos[i]) + (1.0,) for i in mouth_ids])
ym = np.array([1.0 if mlab[i] == 'Bone28' else -1.0 for i in mouth_ids])
MOUTH_PLANE = np.linalg.lstsq(Xm, ym, rcond=None)[0]


def nearest_body(i):
    return body_ids[kb.find(Vector(co[i]))[1]]


def spine_vote(ids):
    """Spine bone carrying most weight over the body vertices nearest to ids."""
    near = sorted(set(int(nearest_body(i)) for i in ids))
    tot = {b: float(Wm[near, bidx[b]].sum()) for b in SPINE}
    return max(tot, key=tot.get), {b: round(v, 1) for b, v in tot.items()}, len(near)


pieces_rep = []
teeth = []
for k in sorted(set(piece[group == 1].tolist())):
    comp = np.nonzero((piece == k) & (group == 1))[0]
    best = min(comp, key=lambda i: kb.find(Vector(co[i]))[2])
    row = Wm[nearest_body(best)].copy()
    cen = co[comp].mean(0)
    if kind_of[k] == 'wolf tooth':
        side = 'Bone28' if np.append(cen, 1) @ MOUTH_PLANE > 0 else 'Bone30'
        Wm[comp] = 0
        Wm[comp, bidx[side]] = 1
        teeth.append({'piece': k, 'n': len(comp), 'c': np.round(cen, 3).tolist(), 'bone': side,
                      'nearest_body_jaw_weight': round(float(row[bidx['Bone28']] + row[bidx['Bone30']]), 2)})
    else:
        Wm[comp] = row
        top = np.argsort(-row)[:2]
        pieces_rep.append({'piece': k, 'kind': kind_of[k], 'n': len(comp),
                           'weights': {bones[j]: round(float(row[j]), 2) for j in top if row[j] > 0}})
tack = []
# TACK_BONES="2:Bone35,24:Bone33" overrides the vote per piece (the horn goes with the saddle and the rider's hand)
override = dict(x.split(':') for x in os.environ.get('TACK_BONES', '').split(',') if x)
for k in sorted(set(piece[group == 2].tolist())):
    comp = np.nonzero((piece == k) & (group == 2))[0]
    bone, votes, nn = spine_vote(comp)
    voted = bone
    bone = override.get(str(k), bone)
    Wm[comp] = 0
    Wm[comp, bidx[bone]] = 1
    tack.append({'piece': k, 'kind': kind_of[k], 'n': len(comp), 'bone': bone, 'voted': voted, 'spine_votes': votes,
                 'body_verts_voting': nn})
# rider: the trouser vertices that touch the back (within 2 % of the wolf length of the body) vote
rider = np.nonzero(group == 3)[0]
wolf_len = float(np.ptp(co[group <= 1][:, 1]))
trousers = np.nonzero((group == 3) & (piece == 0))[0]
dist = np.array([kb.find(Vector(co[i]))[2] for i in trousers])
seat = trousers[dist < 0.02 * wolf_len]
rider_bone, rider_votes, nn = spine_vote(seat)
Wm[rider] = 0
Wm[rider, bidx[rider_bone]] = 1
order = np.argsort(-Wm, axis=1)
for i in range(n):
    keep = order[i, :4]
    row = np.zeros(len(bones)); row[keep] = Wm[i, keep]
    row[row < 0.02] = 0
    Wm[i] = row / row.sum()
for b in bones:
    body.vertex_groups.new(name=b)
for i in range(n):
    for j in np.nonzero(Wm[i])[0]:
        body.vertex_groups[bones[j]].add([i], float(Wm[i, j]), 'REPLACE')
for g in list(body.vertex_groups):
    if not np.any(Wm[:, bidx[g.name]] > 0):
        body.vertex_groups.remove(g)
rg = body.vertex_groups.new(name='RIDER')
rg.add([int(i) for i in rider], 1.0, 'REPLACE')
body.parent = arm
body.matrix_parent_inverse = arm.matrix_world.inverted()
mod = body.modifiers.new('Armature', 'ARMATURE')
mod.object = arm
rng = np.random.default_rng(7)
pal = rng.uniform(0.15, 1.0, (len(bones), 3))
W.set_vertex_colours(body, 'bone_colour', (Wm[:, :, None] * pal).sum(1))
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name != 'Body':
        bpy.data.objects.remove(o)
if arm.animation_data:
    arm.animation_data.action = None
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
for pb in arm.pose.bones:
    pb.matrix_basis.identity()
usage = {bones[j]: int((Wm[body_v, j] > 0.5).sum()) for j in range(len(bones)) if (Wm[body_v, j] > 0).any()}
rep = {'verts': n, 'rig_diffuse': DIFFUSE, 'rig_hinge': HINGE, 'teeth': teeth, 'small_pieces': pieces_rep,
       'tack': tack, 'rider': {'verts': int(len(rider)), 'bone': rider_bone, 'spine_votes': rider_votes,
                               'seat_trouser_verts': int(len(seat)), 'body_verts_voting': nn},
       'mouth_plane_accuracy': float(((Xm @ MOUTH_PLANE > 0) == (ym > 0)).mean()),
       'body_dominant_counts': usage, 'max_influences': int((Wm > 0).sum(1).max()),
       'unweighted': int((Wm.sum(1) == 0).sum())}
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('RIG ' + json.dumps({k: v for k, v in rep.items() if k not in ('teeth', 'small_pieces')}))
print('TEETH', json.dumps(teeth))
print('SMALL', json.dumps(pieces_rep))
