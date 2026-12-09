"""kr_canister (route BP): Kore's loot canister, built after painting p05 (the capsule on two feet, lid on top).

A horizontal capsule (radius 112, domed ends, 384 long) on two saddle feet with a cyan lamp on each outer face, two
bronze bands, a hinged lid panel between the bands (the cap above a horizontal seam), a grip on the lid's front and a
hasp under it. The body is an open tub (wall 8) and the lid a shell (wall 8), 1.5 apart along the seam, so prep_uv
keeps them apart. Writes work/kr_canister/geometry.glb (both parts, closed state) and work/kr_canister/chest.json
(seam and lid extent as fractions of the model's height, for chest_split.py).
Usage: blender -b --factory-startup --python build_canister.py"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bp_lib as B  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(KIT, 'work', 'kr_canister')
R, ZC = 112.0, 168.0          # capsule radius and axis height (feet 56)
LC, A = 136.0, 56.0           # cylinder half length, dome depth (384 overall)
LH, T, G = 92.0, 8.0, 1.5     # lid half length, wall, gap
SEAM = ZC + 0.25 * R          # 196
ZF = ZC - 0.55 * R            # the tub's floor
SEG = 40

B.reset()


def capsule(name):
    prof = [(-LC - A, 0.0)]
    for k in range(1, 8):
        phi = math.pi / 2 * k / 8
        prof.append((-LC - A * math.cos(phi), R * math.sin(phi)))
    for x in (-LC, -124.0, -96.0, -LH, -(LH - T), (LH - T), LH, 96.0, 124.0, LC):
        prof.append((x, R))
    for k in range(7, 0, -1):
        phi = math.pi / 2 * k / 8
        prof.append((LC + A * math.cos(phi), R * math.sin(phi)))
    prof.append((LC + A, 0.0))
    return B.revolve_x(name, prof, SEG, zc=ZC)


def cylinder(name, x0, x1, r):
    return B.revolve_x(name, [(x0, 0.0), (x0, r), (x1, r), (x1, 0.0)], SEG, zc=ZC)


# --- body: capsule + bands + feet, minus the lid's box, minus the tub
body = capsule('body')
parts = []
for s in (-1, 1):
    parts.append(B.revolve_x(f'band{s}', [(s * 96.0, R - 3), (s * 124.0, R - 3), (s * 124.0, R + 6), (s * 96.0, R + 6)],
                             SEG, zc=ZC, closed=True))
    foot = B.prism_yz(f'foot{s}', [(-124, 0), (124, 0), (124, 16), (80, 122), (-80, 122), (-124, 16)],
                      s * 100.0 - 18, s * 100.0 + 18)
    B.boolean(foot, B.box('arch', s * 60.0, -54, -5, s * 160.0, 54, 26))
    x_out = s * 118.0                     # the foot's outer face
    lamp = B.revolve_x(f'lamp{s}', [(x_out - s * 2, 0.0), (x_out - s * 2, 11.0), (x_out + s * 5, 9.0),
                                    (x_out + s * 5, 0.0)] if s > 0 else
                       [(x_out - 5, 0.0), (x_out - 5, 9.0), (x_out + 2, 11.0), (x_out + 2, 0.0)], 16, zc=52.0)
    B.boolean(foot, lamp, 'UNION')
    parts.append(foot)
parts.append(B.box('hasp', -16, -117, 170, 16, -104, 191))
B.union_all(body, parts)
B.boolean(body, B.box('lidbox', -LH, -200, SEAM, LH, 200, 400))
cavity = cylinder('cavity', -(LH - T), LH - T, R - T)
B.boolean(cavity, B.box('below', -200, -200, -10, 200, 200, ZF))
B.boolean(body, cavity)
B.finish_solid(body)

# --- lid: the capsule inside the lid's box, hollowed, with its grip
lid = capsule('lid')
B.boolean(lid, B.box('lidbox2', -(LH - G), -200, SEAM + G, LH - G, 200, 400), 'INTERSECT')
B.boolean(lid, cylinder('hollow', -(LH - G - T), LH - G - T, R - T))
grip_y = -math.sqrt(R * R - (207 - ZC) ** 2)
B.boolean(lid, B.box('grip', -22, grip_y - 12, 200, 22, grip_y + 4, 214), 'UNION')
B.finish_solid(lid)

lo, hi = B.bounds([body, lid])
height = hi.z - lo.z
B.export(os.path.join(OUT, 'geometry.glb'), [body, lid])
pivot_y = math.sqrt(R * R - (SEAM + G - ZC) ** 2)
json.dump({'height': height, 'seam_frac': (SEAM + 0.75) / height, 'lid_half_frac': (LH - 0.75) / height,
           'pivot_y_frac': pivot_y / height, 'pivot_z_frac': (SEAM + G) / height,
           'note': 'fractions of the model height (bottom 0); a lid face has z > seam and |x| < lid_half; the hinge '
                   'runs along X through (pivot_y, pivot_z) in Blender axes (+y is the back)'},
          open(os.path.join(OUT, 'chest.json'), 'w'), indent=1)
print('CHEST', json.load(open(os.path.join(OUT, 'chest.json'))))
