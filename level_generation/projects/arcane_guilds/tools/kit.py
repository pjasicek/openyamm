"""The BModel kit of the Arcane guilds: buildings as textured polygons in world units, written for the map build
(`append_bmodels` faces files) and as OBJ for review renders.

Conventions, as on the shipped MM6-8 buildings:
- One texel per world unit: a 128 x 256 wall texture covers a 128-wide, 256-high wall panel.
- Faces are wound counter-clockwise seen from outside (the Newell normal points out). A building outline walked
  counter-clockwise seen from above has the outside on the right of each wall.
- A face's texels are the texture's logical pixels (u to the right, v down from the texture's top edge), as the
  native textureUs/Vs. A texture is named by its world texture key (at most 10 characters).
- The game draws BModel faces without back-face culling but lights them by their normal; faces seen from both sides
  are built twice (`both`).
"""
import math
from pathlib import Path

import numpy as np

BACK_OFFSET = 4.0


def normal_of(points):
    p = np.asarray(points, dtype=float)
    n = np.zeros(3)
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        n += [(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])]
    length = np.linalg.norm(n)
    return n / length if length > 1e-9 else n


class Model:
    def __init__(self, name):
        self.name = name
        self.faces = []  # dicts: points, texture, texels, event, extra

    def face(self, points, texture, texels, event=0, extra=0):
        assert len(points) == len(texels) >= 3, (texture, points)
        assert 0 < len(texture) <= 10, texture
        self.faces.append({"points": [tuple(map(float, p)) for p in points], "texture": texture,
                           "texels": [tuple(map(float, t)) for t in texels], "event": event, "extra": extra})
        return len(self.faces) - 1

    # Walls -----------------------------------------------------------------------------------------------------
    def wall(self, a, b, z0, z1, texture, top=None, u0=0.0, event=0, width=None):
        """A vertical quad from a to b (x, y), outside on the right. The texture's top edge sits at `top`
        (default z1) and u starts at u0 at a. `width` stretches one texture width over the wall (a door panel)."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        length = float(np.linalg.norm(b - a))
        top = z1 if top is None else top
        scale = 1.0 if width is None else width / length
        points = [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)]
        texels = [(u0, top - z0), (u0 + length * scale, top - z0), (u0 + length * scale, top - z1),
                  (u0, top - z1)]
        return self.face(points, texture, texels, event)

    def fitted(self, points, texture, size, event=0):
        """A quad (4 points: bottom-left, bottom-right, top-right, top-left seen from outside) showing the texture
        once, stretched to the quad (doors, emblems, windows)."""
        w, h = size
        return self.face(points, texture, [(0, h), (w, h), (w, 0), (0, 0)], event)

    def surface(self, points, texture, origin=None, extra=0):
        """Any planar face with texels at one per unit, projected along the face: u level and to the right seen
        from outside, v falling (on a level face, v runs south)."""
        n = normal_of(points)
        level = math.hypot(n[0], n[1])
        if level > 1e-6:
            across = np.array([-n[1] / level, n[0] / level, 0.0])
            down = np.cross(across, n)
            if down[2] > 0:
                down = -down
        else:
            across, down = np.array([1.0, 0.0, 0.0]), np.array([0.0, -1.0, 0.0])
        p = np.asarray(points, float)
        o = p[0] if origin is None else np.asarray(origin, float)
        texels = [(float(np.dot(q - o, across)), float(np.dot(q - o, down))) for q in p]
        return self.face(points, texture, texels, extra=extra)

    def both(self, points, texture):
        """A thin shell seen from both sides: the face and a reversed copy BACK_OFFSET behind it."""
        self.surface(points, texture)
        back = normal_of(points) * BACK_OFFSET
        self.surface([tuple(np.asarray(q) - back) for q in reversed(points)], texture)

    # Placement -------------------------------------------------------------------------------------------------
    def placed(self, x, y, z, yaw_degrees, name=None):
        """A copy turned by yaw (degrees, counter-clockwise seen from above) about the origin, then moved to
        (x, y, z). Models are authored with their door facing -y (south) at the origin, ground at z 0."""
        c, s = math.cos(math.radians(yaw_degrees)), math.sin(math.radians(yaw_degrees))
        copy = Model(name or self.name)
        for f in self.faces:
            points = [(x + c * px - s * py, y + s * px + c * py, z + pz) for px, py, pz in f["points"]]
            copy.faces.append({**f, "points": points})
        return copy

    # Output ----------------------------------------------------------------------------------------------------
    def faces_lines(self):
        lines = [f"model {self.name}"]
        for f in self.faces:
            corners = " ".join(f"{p[0]:.3f} {p[1]:.3f} {p[2]:.3f} {t[0]:.3f} {t[1]:.3f}"
                               for p, t in zip(f["points"], f["texels"]))
            lines.append(f"face {f['texture']} {f['event']} {f['extra']} {len(f['points'])} {corners}")
        return lines

    def bounds(self):
        p = np.array([q for f in self.faces for q in f["points"]])
        return p.min(axis=0), p.max(axis=0)


def write_obj(models, path, texture_sizes, texture_files):
    """OBJ + MTL for review renders: 1 OBJ unit = 1 world unit, z up; UVs from texels over the logical size."""
    path = Path(path)
    mtl = path.with_suffix(".mtl")
    lines = [f"mtllib {mtl.name}"]
    vertex = 1
    used = set()
    for model in models:
        lines.append(f"o {model.name}")
        for f in model.faces:
            w, h = texture_sizes[f["texture"]]
            used.add(f["texture"])
            for p in f["points"]:
                lines.append(f"v {p[0]:.2f} {p[1]:.2f} {p[2]:.2f}")
            for u, v in f["texels"]:
                lines.append(f"vt {u / w:.5f} {1 - v / h:.5f}")
            lines.append(f"usemtl {f['texture']}")
            n = len(f["points"])
            lines.append("f " + " ".join(f"{vertex + i}/{vertex + i}" for i in range(n)))
            vertex += n
    path.write_text("\n".join(lines) + "\n")
    materials = []
    for name in sorted(used):
        materials += [f"newmtl {name}", "Kd 1 1 1", f"map_Kd {texture_files[name]}", ""]
    mtl.write_text("\n".join(materials))
