#!/usr/bin/env python3
"""Turn the troglodyte's spear hand the right way round (user 2026-12-12, front view, Standing: "the right hand's claws
wrap the shaft from the wrong side; it reads as a backwards/inside-out grip").

Cause: spear_build.py twisted the right forearm and hand -45 deg each about the forearm / finger axis (spear_search's
pick for clearance). From the base's hanging hand (palm, the claws' flexion side = hand local +z, facing back and
down) that turned the palm OUT, to the creature's right: the hand sat on the body side of the shaft, the claws
wrapped round its outer side, and the index (Finger1) was at the butt end. Maestro (xm1214-16 views 0-3) holds the
spear with the back of the hand outward, the palm toward the body and the claws curling round the shaft's front to
its inner side.

The fist itself (claw curl, shaft centre in hand local, finger keys) is right relative to the hand, so this script
only turns the hand about the shaft's own frame by 180 deg: post-multiplies the forearm's and the hand's local
rotation (rest and every rotation key of every clip) by a further twist (default +90 each, so -45 -> +45 on both: the
same 45 deg of twist per joint as before, now toward the base's neutral instead of past full pronation), and turns
the Spear socket 180 deg about its hand-local z (spear_build's sign -1 -> +1), so the spear's tip keeps its world
direction (the knuckle axis reverses with the hand). The socket's inverse bind is re-set to its new rest world.
Rotation keys that several channels share are split first. Nothing else changes (finger keys, translations, LODs,
materials).
Usage: spear_regrip.py <body in> <body out> [--fore 90] [--hand 90] [--no-flip]"""
import argparse
import copy
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('dst')
ap.add_argument('--fore', type=float, default=90.0)
ap.add_argument('--hand', type=float, default=90.0)
ap.add_argument('--no-flip', action='store_true')
ap.add_argument("--abduct", type=float, default=0.0, help="deg: the right upper arm swung out (away from the body) about "
                "the body's forward axis at the shoulder, a constant offset in the clavicle frame (Standing 0 s)")
ap.add_argument("--exact", action="store_true", help="hand: exact 180 deg about its finger axis (default on)")
ap.add_argument("--split", dest="exact", action="store_false", help="hand: +hand deg about its finger axis (Standing-only exact)")
ap.set_defaults(exact=True)
o = ap.parse_args()

HAND, FORE, SOCKET = 'Bip02 R Hand', 'Bip02 R Forearm', 'Spear'


def qmul(a, b):
    x1, y1, z1, w1 = a
    x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def qaxis(axis, deg):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    h = np.radians(deg) / 2
    return np.append(axis * np.sin(h), np.cos(h))


g = Glb(o.src)
doc = g.doc
names = [n.get('name') for n in doc['nodes']]
idx = {n: i for i, n in enumerate(names)}
fore_axis = np.array(doc['nodes'][idx[HAND]]['translation'], float)       # forearm local: towards the hand
off = {idx[FORE]: qaxis(fore_axis, o.fore), idx[HAND]: qaxis([-1.0, 0.0, 0.0], o.hand)}
pre = {}
if o.exact:
    # the hand's world orientation turns exactly 180 deg about its own finger axis in every key, whatever the wrist
    # flex: h_new = Ra(-fore) h_old Rx(180), Ra the forearm roll; the spear's tip keeps its world direction per frame
    pre[idx[HAND]] = qaxis(fore_axis, -o.fore)
    off[idx[HAND]] = qaxis([-1.0, 0.0, 0.0], 180.0)
if not o.no_flip:
    off[idx[SOCKET]] = qaxis([0.0, 0.0, 1.0], 180.0)
if o.abduct:
    # the shaft now runs on the body side of the hand, next to the thigh (the base's hand hangs 4 cm from it): swing
    # the arm out. A world turn about +z at the shoulder moves the right hand (-x side, below it) out for -deg.
    UA = idx['Bip02 R UpperArm']
    w0 = glb_pose.Model(glb_pose.Glb(Path(o.src))).world(
        glb_pose.Model(glb_pose.Glb(Path(o.src))).sample('Standing', 0.0))
    par = next(i for i, n in enumerate(doc['nodes']) if UA in n.get('children', []))
    C = w0[par][:3, :3] / np.linalg.norm(w0[par][:3, :3], axis=0)
    pre[UA] = qaxis(C.T @ np.array([0.0, 0.0, 1.0]), -o.abduct)
    off[UA] = np.array([0.0, 0.0, 0.0, 1.0])
    print('abduct', o.abduct, 'deg about the clavicle-local axis', np.round(C.T @ [0, 0, 1.0], 3).tolist())

seen, edited = set(), 0
for anim in doc['animations']:
    for ch in anim['channels']:
        node = ch['target']['node']
        if ch['target']['path'] != 'rotation' or node not in off:
            continue
        sampler = anim['samplers'][ch['sampler']]
        ai = sampler['output']
        if ai in seen or sum(1 for a2 in doc['animations'] for c2 in a2['channels']
                             if a2['samplers'][c2['sampler']]['output'] == ai) > 1:
            doc['accessors'].append(copy.deepcopy(doc['accessors'][ai]))
            sampler['output'] = ai = len(doc['accessors']) - 1
        seen.add(ai)
        keys = g.accessor(ai).astype(np.float64)
        keys = np.array([qmul(qmul(pre.get(node, [0, 0, 0, 1.0]), k / np.linalg.norm(k)), off[node]) for k in keys])
        g.set_accessor(ai, keys.astype(np.float32))
        edited += 1
for node, q in off.items():
    n = doc['nodes'][node]
    n["rotation"] = qmul(qmul(pre.get(node, [0, 0, 0, 1.0]), np.array(n.get("rotation", [0, 0, 0, 1]), float)), q).tolist()
print('rotation channels edited', edited, 'nodes', [names[k] for k in off])
g.save(o.dst)

# the socket's inverse bind = its new rest world (as spear_build.py sets it)
pw = glb_pose.Model(glb_pose.Glb(Path(o.dst))).world({})
g = Glb(o.dst)
skin = g.doc['skins'][0]
si = idx[SOCKET]
k = skin['joints'].index(si)
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).copy()
ibm[k] = np.linalg.inv(pw[si]).T
g.set_accessor(skin['inverseBindMatrices'], ibm.reshape(-1, 16).astype(np.float32))
g.save(o.dst)
print('WROTE', o.dst)
