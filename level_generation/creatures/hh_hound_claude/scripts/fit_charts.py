"""Grow unpacked room around the Hound's established charts, keeping a two-texel gap and their angles intact.

Run in claude_shared/sparrow_venv/py/bin/python before repack_hound.py. The original uploads and bind-pose mesh
stay unchanged until the new layout measures above the shipping threshold.
"""
from pathlib import Path
import sys
import numpy as np
from shapely import geometry, ops
from shapely.affinity import scale, translate

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / 'claude_shared'))
import texture_quality as tq

g, data = tq.read_glb(project / 'texturing/hound_upload.glb')
pr = g['meshes'][0]['primitives'][0]
faces = tq.accessor(g, data, pr['indices']).astype(int).ravel().reshape(-1, 3)
uv = tq.accessor(g, data, pr['attributes']['TEXCOORD_0'])[faces].astype(float)
pos = tq.accessor(g, data, pr['attributes']['POSITION'])[faces]
labels = tq.islands(uv, pos)
keys = np.unique(labels)
shapes = []
for key in keys:
    cuts = [geometry.Polygon(x) for x in uv[labels == key]]
    shapes.append(ops.unary_union([p for p in cuts if p.area > 1e-15]))
order = np.argsort([-s.area for s in shapes])
bounds = np.array([s.bounds for s in shapes])
areas = np.array([s.area for s in shapes])
points = np.array([[s.centroid.x, s.centroid.y] for s in shapes])
totals = np.ones(len(shapes))
offsets = np.zeros_like(points)
gap = 2 / 2048
directions = [(0.0, 0.0)] + [(np.cos(theta), np.sin(theta)) for theta in np.arange(16) * np.pi/8]
for expansion in (0.035, 0.025, 0.015, 0.008, 0.005):
    for k in order:
        if totals[k] > 1.14:
            continue
        center = points[k] + offsets[k]
        bigger = scale(shapes[k], expansion + 1, expansion + 1, origin=tuple(center))
        base = np.array(bigger.bounds)
        radius = max(base[2]-base[0], base[3]-base[1]) * expansion
        done = False
        for displacement in (radius / 3, radius * 0.75, radius * 1.25, radius * 2):
            for dx, dy in directions:
                delta = np.array([dx, dy]) * displacement
                b = base + np.tile(delta, 2)
                if min(b[:2]) < gap / 2 or max(b[2:]) > 1 - gap / 2:
                    continue
                near = (bounds[:, 0] < b[2] + gap) & (bounds[:, 1] < b[3] + gap) & (bounds[:,2] > b[0] - gap) & (bounds[:,3] > b[1] - gap)
                near[k] = False
                moved = translate(bigger, *delta)
                if any(moved.distance(shapes[j]) < gap for j in np.flatnonzero(near)):
                    continue
                shapes[k] = moved
                bounds[k] = b
                totals[k] *= expansion + 1
                offsets[k] += delta
                done = True
                break
            if done: break
    coverage = np.sum(areas * totals**2)
    print(f'FIT: {coverage:.3%} on {len(shapes)} charts', flush=True)
    if coverage > 0.658:
        break
if coverage < 0.651:
    raise SystemExit('The clear space around these charts is insufficient')
new = uv.copy()
for n, key in enumerate(keys):
    selected = labels == key
    new[selected] = (uv[selected] - points[n]) * totals[n] + points[n] + offsets[n]
np.savez(project / 'work/hound_chart_fit.npz', old=uv, new=new)

# Keep the old upload for correspondence with the animated master. The independently checked file below is the only
# mesh submitted for the body paint, and its position and index accessors are untouched.
sys.path.insert(0, str(project.parent / 'hh_kreegan_claude/scripts'))
from glb import Glb
model = Glb(project / 'texturing/hound_upload.glb')
vertices = faces.ravel()
coords = model.accessor(pr['attributes']['TEXCOORD_0'])
coords[vertices] = new.reshape(-1, 2)
if not np.allclose(coords[vertices].reshape(new.shape), new, atol=1e-6):
    raise ValueError('A previously unseamed vertex needs two post-fit UVs')
model.set_accessor(pr['attributes']['TEXCOORD_0'], coords)
model.save(project / 'texturing/hound_repacked_upload.glb')
