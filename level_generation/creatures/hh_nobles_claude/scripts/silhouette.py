"""H-73 silhouette sheet: actors posed at a clip time (body + socket attachments), drawn black on white.

    silhouette.py <spec.json> <out.png>

spec: {"views": [yaw degrees...], "px_per_m": 90, "rows": [{"label", "glb", "clip", "time", "scale" (binding
scale, 100 = model metres), "yaw_offset" (radians, binding), "attachments": [[glb, node], ...]}]}
Views look horizontally at the actor; yaw 0 = the actor's front (after yaw_offset), 90 = its left side.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402

CACHE = {}


def model(path):
    if path not in CACHE:
        CACHE[path] = glb_pose.Model(glb_pose.Glb(path))
    return CACHE[path]


def posed_triangles(row):
    body = model(row['glb'])
    nodes = body.glb.json['nodes']
    world = body.world(body.sample(row['clip'], row.get('time', 0.0)) if row.get('clip') else {})
    tris = []
    for points, triangles in body.skinned_positions(world):
        tris.append(points[triangles])
    names = {n.get('name'): i for i, n in enumerate(nodes)}
    for glb, node in row.get('attachments', []):
        part = model(glb)
        local = part.skinned_positions(part.world({}))
        m = world[names[node]]
        for points, triangles in local:
            p = np.concatenate([points, np.ones((len(points), 1))], 1) @ m.T
            tris.append(p[:, :3][triangles])
    t = np.concatenate(tris) * row.get('scale', 100) / 100.0
    a, b, c = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0], None
    keep = np.linalg.norm(np.cross(a, t[:, 2] - t[:, 0]), axis=1) > 1e-10
    return t[keep]


def project(tris, yaw):
    # glTF: +Y up. The engine maps glTF (x, y, z) to world (x, -z, y); actor facing after yaw_offset is world +X.
    # View direction: we look at the actor's front from yaw degrees around it.
    r = np.radians(yaw)
    # horizontal axis in glTF xz-plane perpendicular to the view direction
    view = np.array([np.cos(r), 0.0, -np.sin(r)])
    right = np.array([np.sin(r), 0.0, np.cos(r)])
    return np.stack([tris @ right, tris[..., 1]], -1)


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    ppm = spec.get('px_per_m', 90)
    views = spec.get('views', [0, 45, 90])
    rows = spec['rows']
    cells = []
    for row in rows:
        tris = posed_triangles(row)
        yo = row.get('yaw_offset', 0.0)
        # rotate about +Y by yaw_offset so the actor's front is glTF +X (world +X)
        c, s = np.cos(yo), np.sin(yo)
        rot = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        tris = tris @ rot.T
        imgs = []
        for yaw in views:
            p = project(tris, yaw)
            imgs.append(p)
        cells.append(imgs)
    lo = min(min(p[..., 0].min() for p in imgs) for imgs in cells)
    hi = max(max(p[..., 0].max() for p in imgs) for imgs in cells)
    top = max(max(p[..., 1].max() for p in imgs) for imgs in cells)
    w = int((hi - lo) * ppm) + 40
    h = int((top + 0.2) * ppm) + 60
    sheet = Image.new('L', (w * len(rows), h * len(views)), 255)
    draw = ImageDraw.Draw(sheet)
    for j, row in enumerate(rows):
        for i, p in enumerate(cells[j]):
            ox, oy = j * w + 20 - lo * ppm, i * h + h - 30
            for m in range(0, int(top) + 2):
                y = oy - m * ppm
                draw.line([(j * w, y), (j * w + w - 4, y)], fill=215)
            for tri in p:
                draw.polygon([(ox + x * ppm, oy - y * ppm) for x, y in tri], fill=0)
            draw.text((j * w + 4, i * h + 4), '%s  yaw %d' % (row['label'], views[i]), fill=90)
    sheet.save(sys.argv[2])
    print('wrote', sys.argv[2], sheet.size)


if __name__ == '__main__':
    main()
