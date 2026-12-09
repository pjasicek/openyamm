"""Kore's deck hull wall (lane P, route S; P_INVENTORY.md section 1, outdoor.md "How a deck is closed"):

- kr_hull_wall: one module six cells long (3,072) and 4,096 tall (and _c1 to _c5, one to five cells long), its face on the deck's wall line. A plinth, the
  lower third of panels under moss (kr_hullms), a trim band, two courses of raised hull plates (kr_hullpn) and a
  cornice (kr_hulltr). About 50 faces after the importer's joining (budget 120).
- kr_hull_wall_rib: a free-standing rib set against the wall's face every eight cells (outdoor.md: "a rib every
  eight cells"): a pier 384 wide that stands 320 proud at its foot and bends forward over the wall's top, where the
  sky's painted ribs (lane T's kr_ring_ribs) carry it on into the vault.

Frame: map units, x along the wall, the face on y = 0 facing -Y (the deck), the body behind it (+Y), z up from the
ground line; a skirt of SKIRT below it (place with raise = -SKIRT). Every length is a whole number of the panel
picture's 512, so the panels run on from module to module.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402

OUTDIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
H = HH = 4096.0
D = 384.0           # thickness behind the face
SKIRT = 512.0
PLINTH = PL = 256.0      # plinth top
MOSS_TOP = 1408.0   # the moss band: the lower third
TRIM = TR = (1408.0, 1536.0)
CORNICE = CO = 3840.0


def slab(p, x0, x1, z0, z1, y_front, y_back, mat, top=None, bottom=None, ends=True, side_mat=None):
    """A slab standing out of the face: its front at y_front (negative), its back on the face (not built)."""
    side_mat = side_mat or mat
    p.face([(x0, y_front, z0), (x1, y_front, z0), (x1, y_front, z1), (x0, y_front, z1)], mat, out=(0, -1, 0))
    if top:
        p.face([(x0, y_front, z1), (x1, y_front, z1), (x1, y_back, z1), (x0, y_back, z1)], top, out=(0, 0, 1))
    if bottom:
        p.face([(x0, y_front, z0), (x1, y_front, z0), (x1, y_back, z0), (x0, y_back, z0)], bottom, out=(0, 0, -1))
    if ends:
        p.face([(x0, y_front, z0), (x0, y_back, z0), (x0, y_back, z1), (x0, y_front, z1)], side_mat, out=(-1, 0, 0))
        p.face([(x1, y_front, z0), (x1, y_back, z0), (x1, y_back, z1), (x1, y_front, z1)], side_mat, out=(1, 0, 0))


PIVOT_Y = -512.0


def pivot(p, x=0.0):
    """A 16 x 16 face at ground level one cell in front of the face, material kr_pivot (the hook maps it invisible
    and untouchable): it moves the model's middle in front of the face. Studio stands a model by the land under its
    middle, and behind a deck's wall the land is raised to the wall's top: without it the wall would float there."""
    p.face([(x - 8, PIVOT_Y - 8, 0), (x + 8, PIVOT_Y - 8, 0), (x + 8, PIVOT_Y + 8, 0), (x - 8, PIVOT_Y + 8, 0)],
           'kr_pivot', out=(0, 0, 1))


def wall(cells=6, ns=False):
    """One module `cells` long: kr_hull_wall (6 cells) and the short ones kr_hull_wall_c1 to _c5, which close a
    wall line that is not a whole number of six-cell modules (a deck's face line is 125 cells: 20 modules and one
    of five). `ns` (stint 2): the twin for walls running north-south (a deck's west and east walls), every ledge
    (plinth, trim band, cornice, top) 4 lower and the skirt's foot unchanged, so where two walls meet in a deck's
    inner corner their ledges never lie in one plane (Studio's "faces in one plane", Firstleaf's corners)."""
    name = ('kr_hull_wall' if cells == 6 else f'kr_hull_wall_c{cells}') + ('_ns' if ns else '')
    dz = 4.0 if ns else 0.0
    H, PLINTH, TRIM, CORNICE = HH - dz, PL - dz, (TR[0] - dz, TR[1] - dz), CO - dz
    L = cells * 512.0
    X0, X1 = -L / 2, L / 2
    p = lm.Part(name)
    z0 = -SKIRT
    # Plinth: 64 proud, from the skirt to 256; its top a ledge back to the face.
    slab(p, X0, X1, z0, PLINTH, -64.0, 0.0, 'kr_hulltr', top='kr_hulltr', ends=False)
    # Lower third under moss, flush with the face.
    p.face([(X0, 0, PLINTH), (X1, 0, PLINTH), (X1, 0, MOSS_TOP), (X0, 0, MOSS_TOP)], 'kr_hullms', out=(0, -1, 0))
    # Trim band 32 proud.
    slab(p, X0, X1, TRIM[0], TRIM[1], -32.0, 0.0, 'kr_hulltr', top='kr_hulltr', bottom='kr_hulltr', ends=False)
    # Upper face behind the plates (the seams between plates).
    p.face([(X0, 0, TRIM[1]), (X1, 0, TRIM[1]), (X1, 0, CORNICE), (X0, 0, CORNICE)], 'kr_hullpn', out=(0, -1, 0))
    # Raised hull plates, columns of about 1,536 by two courses, 24 proud, with 32 of seam between them.
    gap = 32.0
    ncol = max(1, round(L / 1536.0))
    step = L / ncol
    cols = [(X0 + k * step + gap / 2, X0 + (k + 1) * step - gap / 2) for k in range(ncol)]
    rows = [(TRIM[1] + gap, 2688.0 - dz - gap / 2), (2688.0 - dz + gap / 2, CORNICE - gap)]
    for (a, b) in cols:
        for (c, d) in rows:
            slab(p, a, b, c, d, -24.0, 0.0, 'kr_hullpn', top='kr_hullpn', bottom='kr_hullpn')
    # Cornice: 96 proud with a sloped underside, its top running back over the wall.
    p.face([(X0, -96, CORNICE + 96), (X1, -96, CORNICE + 96), (X1, -96, H), (X0, -96, H)], 'kr_hulltr',
           out=(0, -1, 0))
    p.face([(X0, 0, CORNICE), (X1, 0, CORNICE), (X1, -96, CORNICE + 96), (X0, -96, CORNICE + 96)], 'kr_hulltr',
           out=(0, -1, -1))
    p.face([(X0, -96, H), (X1, -96, H), (X1, D, H), (X0, D, H)], 'kr_hulltr', out=(0, 0, 1))
    pivot(p)
    # No end faces: where modules meet they would lie back to back (Studio warns; the game draws outdoor faces from
    # both sides). A run's free end takes kr_hull_wall_end_l / _r (end()); at a deck's corners the other wall closes it.
    lm.export(os.path.join(OUTDIR, name + '.glb'), [p])


def end(side):
    """The end cap of a run: the module's end profile at x = 0, facing -X (_l, a run's low-x end) or +X (_r)."""
    s = -1 if side == 'l' else 1
    p = lm.Part(f'kr_hull_wall_end_{side}')
    z0, x = -SKIRT, 0.0
    p.face([(x, 0, z0), (x, D, z0), (x, D, H), (x, 0, H)], 'kr_hullpn', out=(s, 0, 0))
    p.face([(x, -96, CORNICE + 96), (x, 0, CORNICE), (x, 0, H), (x, -96, H)], 'kr_hulltr', out=(s, 0, 0))
    p.face([(x, -64, z0), (x, 0, z0), (x, 0, PLINTH), (x, -64, PLINTH)], 'kr_hulltr', out=(s, 0, 0))
    p.face([(x, -32, TRIM[0]), (x, 0, TRIM[0]), (x, 0, TRIM[1]), (x, -32, TRIM[1])], 'kr_hulltr', out=(s, 0, 0))
    pivot(p, x=-s * 8.0)
    lm.export(os.path.join(OUTDIR, f'kr_hull_wall_end_{side}.glb'), [p])


def rib():
    """The rib: rectangular sections along a spine that rises against the face and bends forward over the top."""
    p = lm.Part('kr_hull_wall_rib')
    W = 384.0
    spine = []   # (y_front, z): the rib's front edge; its back stays on the face (y = 0) until the bend
    for z in (-SKIRT, 0.0, 1200.0, 2400.0, 3400.0):
        proud = 320.0 - (z + SKIRT) / (3400.0 + SKIRT) * 96.0
        spine.append((-proud, z, 0.0))
    # The bend: the front edge sweeps forward over the cornice; the back edge leaves the face above the wall top.
    for k in range(1, 5):
        a = math.radians(22.5 * k)
        r = 900.0
        cy, cz = -224.0 - r * (1 - math.cos(a)) * 0.6, 3400.0 + r * math.sin(a)
        back = 0.0 if cz <= H else -(cz - H) * 0.55
        spine.append((cy - r * 0.0, cz, back))
    rings = []
    for y_front, z, back in spine:
        rings.append([(-W / 2, back, z), (W / 2, back, z), (W / 2 - 24, y_front, z), (-W / 2 + 24, y_front, z)])
    # Lofted bands: sides and front (the back face against the wall is left out below the top).
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for a, b, mat in ((1, 2, 'kr_hullrb'), (2, 3, 'kr_hullrb'), (3, 0, 'kr_hullrb'), (0, 1, 'kr_hullrb')):
            if (a, b) == (0, 1) and spine[i][2] == 0.0 and spine[i + 1][2] == 0.0:
                continue   # on the face: never seen
            quad = [r0[a], r0[b], r1[b], r1[a]]
            out = lm.centroid(quad) - (lm.centroid(r0) + lm.centroid(r1)) / 2
            lm.split_quad(p, *quad, mat, out)
    top = rings[-1]
    p.face(top, 'kr_hullrb', out=lm.centroid(top) - lm.centroid(rings[-2]))
    lm.export(os.path.join(OUTDIR, 'kr_hull_wall_rib.glb'), [p])


for c in (6, 1, 2, 3, 4, 5):
    wall(c)
    wall(c, ns=True)
end('l')
end('r')
rib()
