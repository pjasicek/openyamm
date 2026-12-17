#!/usr/bin/env python3
"""Choose and verify the dorsal normal of 'Bip01 R Hand' in its local frame.

Curl test: a finger flexes toward the palm, so (distal segment centroid - proximal joint), with the component along
the hand's long axis (hand origin -> Middle1) removed, points palmward. Done on the bind pose (rest skin, inverse bind
matrices) and on Standing t=0 (the grip). The dorsal normal is minus that, expressed in the hand bone's local frame.
Second test: the palm (hand-bone) vertices' normals: the dorsal side's vertex normals should agree with it.
Usage: grip_audit_dorsal.py <body glb>"""
import sys

import numpy as np

from grip_audit_lib import FINGERS, Rig, HERE

rig = Rig(sys.argv[1] if len(sys.argv) > 1 else HERE / 'export' / 'rob_soldier.glb',
          HERE / 'export' / 'rob_soldier_spear.glb')
m = rig.m
jl = list(m.joints)
IB = m.inverse_binds
bindW = {n: np.linalg.inv(IB[jl.index(rig.names.index(n))]) for n in rig.joint_node}
P0 = rig.body['positions']


def curl(W, pts):
    Hr = W['Bip01 R Hand'][:3, :3]
    ho = W['Bip01 R Hand'][:3, 3]
    along = W['Bip01 R Middle1'][:3, 3] - ho
    along /= np.linalg.norm(along)
    res = []
    for f in FINGERS:
        tip = pts[rig.parts[f + '3']].mean(0)
        v = tip - W[f'Bip01 R {f}1'][:3, 3]
        v -= (v @ along) * along
        res.append(Hr.T @ (v / np.linalg.norm(v)))
    return np.array(res), Hr.T @ along


cb, along_b = curl(bindW, P0)
w = m.world(m.sample('Standing', 0.0))
Ws = {n: w[i] for n, i in rig.joint_node.items()}
pal = w[m.joints] @ IB
B = np.einsum('vk,vkij->vij', rig.body['weights'], pal[rig.body['joints']])
Ps = np.einsum('vij,vj->vi', B, np.c_[P0, np.ones(len(P0))])[:, :3]
cs, along_s = curl(Ws, Ps)
np.set_printoptions(precision=3, suppress=True)
print('hand long axis (local) bind', along_b, 'standing', along_s)
print('palmward curl per finger (hand local), bind:\n', cb)
print('palmward curl per finger (hand local), Standing t=0:\n', cs)
mean = -(cb.mean(0) + cs.mean(0))
k = int(np.argmax(abs(mean)))
axis = np.zeros(3)
axis[k] = np.sign(mean[k])
print('mean dorsal (local)', mean / np.linalg.norm(mean), '-> chosen axis', axis)
# vertex-normal check on the palm vertices in bind pose
g = rig.g
nidx = g.json['meshes'][next(n['mesh'] for n in g.json['nodes'] if 'skin' in n and 'mesh' in n)]['primitives'][0]
N = g.accessor(nidx['attributes']['NORMAL']).astype(float)[rig.parts['palm']]
Hr = bindW['Bip01 R Hand'][:3, :3]
nd_w = Hr @ axis
pp = P0[rig.parts['palm']]
h = (pp - pp.mean(0)) @ nd_w
top = h > np.percentile(h, 80)
bot = h < np.percentile(h, 20)
print('bind: mean vertex normal . dorsal, top 20 % of palm verts', float((N[top] @ nd_w).mean()),
      'bottom 20 %', float((N[bot] @ nd_w).mean()))
print('bind: hand thickness along dorsal (p95-p5) mm', float(np.percentile(h, 95) - np.percentile(h, 5)) * 1000)
