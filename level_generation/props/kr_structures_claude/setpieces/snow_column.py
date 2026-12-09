"""The Fall's column of falling snow (P_INVENTORY.md section 2, plan 10.11, proof P11; painting f03_the_fall): two
open, tapered shells, 512 across at the foot and 300 at the top (outer) and 360 / 220 (inner; stint 3), from the frost circle
up into kr_fall_panel's hole (HEIGHT), each with a scrolling picture of sparse flakes (openyamm_uv_scroll: they fall
at about 60 and 40 units a second (stint 3), parallax between the shells), drawn additive (openyamm_additive: the flakes
sparkle and fog fades them). No collision; no light. Two-sided.

Picture: lane T's kore/art/textures/structures/snow_column.png (512 x 1,024 RGBA, tiling) since stint 2: one
repeat 512 wide and 1,024 tall, so five round the outer shell and four round the inner keep its flakes round.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sp  # noqa: E402

HEIGHT = 7168.0 + 512.0   # the panel's underside 7,168 over the ground, and up inside its hole
SIDES = 10


def shell(name, radius, top, scroll, rep_u, tint=0.62):
    pic = os.path.join(_sp.KORE_ART, 'textures', 'structures', 'snow_column.png')
    mat = _sp.material(name, base=pic, alpha_from_base=True, blend=True, tint=(tint, tint * 1.03, tint * 1.08),
                       double=True, roughness=1.0,
                       extras={'openyamm_uv_scroll': [0.0, scroll], 'openyamm_specular': 0.0,
                               'openyamm_additive': True})
    ob = _sp.prism_object(name, SIDES, radius, 0.0, HEIGHT, mat, open_mesh=True, uv_rep=rep_u)
    for v in ob.data.vertices:   # taper toward the hole
        k = top / radius if v.co.z > 1.0 else 1.0
        v.co.x *= k
        v.co.y *= k
    # v along the height: one picture (1,024 tall) every 1,024 units.
    layer = ob.data.uv_layers[0]
    for poly in ob.data.polygons:
        for li in poly.loop_indices:
            vi = ob.data.loops[li].vertex_index
            z = ob.data.vertices[vi].co.z
            layer.data[li].uv = (layer.data[li].uv[0], z / 1024.0)
    return ob


# Stint 3 (the orchestrator's read of Firstleaf round 1: "reads as a waterfall"): thinner (512 across at the foot),
# slower (flakes drift down at about 60 and 40 units a second), fainter (the picture tinted to 0.62 additive), so it
# reads as loose flakes, not a sheet (f03, first_v12).
def discs(tint=0.3):
    """Stint 4 (lane T's note: from below the shells read as streaks, being seen edge-on): flat layers of the same
    flakes across the column, face-on to a party looking up, edge-on (unseen) from the side; each drifts its own way
    (openyamm_uv_scroll in u and v), so from below the snow seems to come down through the layers into the frost."""
    pic = os.path.join(_sp.KORE_ART, 'textures', 'structures', 'snow_column.png')
    for k, (z, drift) in enumerate(((1400.0, (0.010, 0.006)), (2600.0, (-0.008, 0.009)), (3800.0, (0.006, -0.010)),
                                    (5000.0, (-0.011, -0.005)), (6200.0, (0.009, 0.004)))):
        f = z / HEIGHT
        r = 256.0 + (150.0 - 256.0) * f      # inside the outer shell's taper at that height
        mat = _sp.material(f'kr_snow_disc{k}', base=pic, alpha_from_base=True, blend=True,
                           tint=(tint, tint * 1.03, tint * 1.08), double=True, roughness=1.0,
                           extras={'openyamm_uv_scroll': list(drift), 'openyamm_specular': 0.0,
                                   'openyamm_additive': True})
        verts = [(r * math.cos(2 * math.pi * i / SIDES), r * math.sin(2 * math.pi * i / SIDES), z) for i in range(SIDES)]
        uvs = [[(x / 512.0, y / 512.0) for x, y, _ in verts]]
        _sp.mesh_object(f'kr_snow_disc{k}', verts, [tuple(range(SIDES))], uvs, [mat])


_sp.reset()
shell('kr_snow_outer', 256.0, 150.0, -0.06, 3.0, tint=0.36)      # 19:0x: still a bright streak in the field: fainter
shell('kr_snow_inner', 180.0, 110.0, -0.04, 2.0, tint=0.26)
discs()
_sp.export('kr_snow_column')
