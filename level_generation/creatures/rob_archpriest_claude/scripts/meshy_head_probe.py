"""Landmarks of the head-only Meshy model (Blender axes: x, y = -z_gl (front -y), z = y_gl) and of our head.
Prints the mid-sagittal profile (front-most y per z band), nose tip, and face widths, to choose the graft fit.
Args: <project>"""
import os
import sys

import numpy as np

project = sys.argv[1]
sys.path.insert(0, os.path.join(project, 'scripts'))
import glbmesh

v, f = glbmesh.load(os.path.join(project, 'meshy', 'ap_head_multiview_v1', 'model_urls_pre_remeshed_glb.glb'))
m = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
print('MESHY bbox', m.min(0).round(3), m.max(0).round(3), len(m))
mid = m[np.abs(m[:, 0]) < 0.015]
zs = np.arange(m[:, 2].min(), m[:, 2].max(), 0.02)
print('MESHY profile z: front y')
for z in zs[::-1]:
    s = mid[np.abs(mid[:, 2] - z) < 0.01]
    if len(s):
        print('  %.3f %.3f' % (z, s[:, 1].min()))
for z in np.arange(0.5, -0.3, -0.04):
    s = m[(np.abs(m[:, 2] - z) < 0.01) & (m[:, 1] < -0.2)]
    if len(s):
        print('  width z %.2f front x %.3f..%.3f' % (z, s[:, 0].min(), s[:, 0].max()))

d = np.load(os.path.join(project, 'work', 'head_tris.npz'))
p = d['p'].reshape(-1, 3)
pt = np.repeat(d['part'], 3)
skin = p[pt == 1]
mid = skin[np.abs(skin[:, 0]) < 0.004]
print('OURS profile z: front y')
for z in np.arange(1.04, 0.78, -0.01):
    s = mid[np.abs(mid[:, 2] - z) < 0.005]
    if len(s):
        print('  %.3f %.4f' % (z, s[:, 1].min()))
for z in np.arange(1.0, 0.80, -0.02):
    s = skin[(np.abs(skin[:, 2] - z) < 0.005) & (skin[:, 1] < 0.09)]
    if len(s):
        print('  width z %.2f x %.3f..%.3f' % (z, s[:, 0].min(), s[:, 0].max()))
hair = p[pt == 2]
for z in np.arange(1.1, 0.84, -0.02):
    s = hair[np.abs(hair[:, 2] - z) < 0.006]
    if len(s):
        print('  hair z %.2f x %.3f..%.3f y %.3f..%.3f' % (z, s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max()))
