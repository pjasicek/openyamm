"""D06's petal storm at the crown (dungeons.yml D06 room 9: "falling petals are shells with a scrolling texture, since
an indoor open sky's weather is rain or snow only"): three open shells round the bough platform (4,608 across),
outside its parapet, from 256 under the platform's top to 2,560 over it, each with lane T's
kore/art/textures/structures/petal_storm.png (512 x 1,024 RGBA, wraps both ways) scrolling down and a little sideways
(openyamm_uv_scroll; the shells at different speeds and drifts give parallax), alpha-blended (petals are pink: an
additive draw would wash them white against the bright sky), two-sided, no collision, no light. The picture is laid
at its texel size (one repeat 512 wide and 1,024 tall; at twice it the petals read huge in the test field).
Origin at the bottom centre: place it 256 under the platform's top at the platform's middle; height 2,816.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sp  # noqa: E402

TOP, BELOW = 2560.0, 256.0   # the model runs from z 0 (256 under the platform's top) to 2,816
SIDES = 24


def shell(name, radius, scroll_v, drift_u, tint):
    pic = os.path.join(_sp.KORE_ART, 'textures', 'structures', 'petal_storm.png')
    mat = _sp.material(name, base=pic, alpha_from_base=True, blend=True, tint=(tint, tint, tint), double=True,
                       roughness=1.0, extras={'openyamm_uv_scroll': [drift_u, scroll_v], 'openyamm_specular': 0.0})
    reps = max(1, round(2 * math.pi * radius / 512.0))       # 1:1 (round w2c: at 2x the petals read huge)
    ob = _sp.prism_object(name, SIDES, radius, 0.0, TOP + BELOW, mat, open_mesh=True, uv_rep=float(reps))
    layer = ob.data.uv_layers[0]
    for poly in ob.data.polygons:
        for li in poly.loop_indices:
            z = ob.data.vertices[ob.data.loops[li].vertex_index].co.z
            layer.data[li].uv = (layer.data[li].uv[0], z / 1024.0)
    return ob


_sp.reset()
shell('kr_petals_near', 2496.0, -0.09, 0.012, 1.0)      # just outside the parapet: falls about 92 units a second
shell('kr_petals_far', 3072.0, -0.05, -0.008, 0.85)    # (round w2c: three shells read as a wall of petals)
_sp.export('kr_petal_storm')
