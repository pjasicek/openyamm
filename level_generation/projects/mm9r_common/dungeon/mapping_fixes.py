"""
Corrections of MM9's own texture mapping.

By rule: a mapping with no area on its face (one texture axis along the face's normal, or the two axes along one line)
smears the picture into stripes (Thjorgard City's roof end, pin 156 of 2026-12-17; 794 faces on 36 maps). The axis that
lies least in the face is laid across the other one, in the face, at its own scale, running down the face.

By name (overrides.yml `mapping_fixes`): a picture that stands upside down in MM9's data (a house's window in
Thronheim City, pin 117). Faces whose texture is only turned against its usual way are mostly meant so (beams, trim,
door edges: 298 in Thronheim City), so those are not corrected by rule.

    mapping_fixes:
      - {texture: thjorwallightwindow, at: [16435, 7905, 3707], fix: flip_v, reason: "pin 117: upside down"}

texture: the DTX's stem; at: a native point on the face (its plane and outline hold it, within 8 units); fix: flip_v
(top to bottom) or flip_u (left to right), the same texels in mirrored order. An entry that finds no face stops the
build.
"""

from __future__ import annotations

from pathlib import PureWindowsPath

import numpy as np

REACH_LT = 8.0 / 2.56
SMEARED = 0.05              # a texture square drawn on the face with less than this of its area smears


def smear_fixed(polygon) -> tuple | None:
    """The mapping laid into the face when it has no area there (the module's rule), else None."""
    origin, *axes = (np.asarray(part, float) for part in polygon.mapping)
    lengths = [float(np.linalg.norm(axis)) for axis in axes]
    normal = polygon.normal
    if min(lengths) < 1e-9 or not normal.any():
        return None
    if abs(float(np.cross(*axes) @ normal)) >= SMEARED * lengths[0] * lengths[1]:
        return None
    in_face = [axis - normal * float(axis @ normal) for axis in axes]
    shares = [float(np.linalg.norm(flat)) / length for flat, length in zip(in_face, lengths)]
    kept = int(np.argmax(shares))
    if shares[kept] < SMEARED:                                  # neither axis lies in the face
        return None
    across = np.cross(normal, in_face[kept])
    across /= np.linalg.norm(across)
    if across[1] > 1e-6:                                        # down the face, as a wall's texture runs
        across = -across
    axes[1 - kept] = across * lengths[1 - kept]
    return origin, axes[0], axes[1]


def flipped(polygon, axis: int) -> tuple:
    """The mapping with one texture axis mirrored over the face's own range, so the same texels stay on it."""
    mapping = [np.asarray(part, float) for part in polygon.mapping]
    origin, direction = mapping[0], mapping[1 + axis]
    values = (polygon.points - origin) @ direction
    shift = float(values.min() + values.max())
    square = float(direction @ direction)
    other = mapping[2 - axis]
    # the origin moves along the mirrored axis only: take out the part the other axis would see
    step = direction * (shift / square)
    if abs(float(direction @ other)) > 1e-6 * square:
        across = direction - other * (float(direction @ other) / float(other @ other))
        step = across * (shift / float(across @ direction))
    mapping[0] = origin + step
    mapping[1 + axis] = -direction
    return tuple(mapping)


def holds(polygon, point: np.ndarray) -> bool:
    normal, centre = polygon.normal, polygon.points.mean(0)
    if abs(float(normal @ (point - polygon.points[0]))) > REACH_LT:
        return False
    for a, b in zip(polygon.points, np.roll(polygon.points, -1, axis=0)):
        out = np.cross(b - a, normal)
        length = np.linalg.norm(out)
        if length < 1e-9:
            continue
        if out @ (centre - a) > 0:
            out = -out
        if (point - a) @ (out / length) > REACH_LT:
            return False
    return True


def apply(project, polygons: list, stats) -> None:
    for polygon in polygons:
        if polygon.role == "static":
            mapping = smear_fixed(polygon)
            if mapping is not None:
                polygon.mapping = mapping
                stats["smeared_mappings_fixed"] += 1
    for fix in project.overrides.get("mapping_fixes") or []:
        point = project.lt_from_native(fix["at"])
        found = [p for p in polygons if p.role == "static"
                 and PureWindowsPath(p.texture).stem.lower() == fix["texture"].lower() and holds(p, point)]
        if not found or fix["fix"] not in ("flip_u", "flip_v"):
            raise SystemExit(f"mapping_fixes: no face for {fix}" if not found else f"mapping_fixes: unknown fix {fix}")
        for polygon in found:
            polygon.mapping = flipped(polygon, 1 if fix["fix"] == "flip_v" else 0)
            stats["mapping_fixes"] += 1
