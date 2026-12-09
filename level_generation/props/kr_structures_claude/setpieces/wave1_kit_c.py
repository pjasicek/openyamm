"""Wave 1, lane D's requests of 14:5x (route B; views/raw/d01_v2_pressure_hall.png):

- kr_pressure_tank: D01's pressure tank, 256 across and 256 tall: a frosted bone-alloy drum on four verdigris feet,
  bands, a frosted dome and cap, a small cyan gauge on its front (-Y). Solid by its row's radius; four are cover.
- kr_ice_spike: the Pressure hall's great ice spike hanging from the rail, 192 across at its root and 768 long, a
  faceted clear spike with a slight belly and two small side spikes. Origin at its tip (as kr_icicle): place it
  768 under the hang point (tips at 960 over the floor); its kr_fault_tag_hung goes 192 under the tip. kr_icicle stays the small one.
Map units, origin at the bottom centre, front toward -Y (glTF +Z).
"""
import math
import os
import random
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sp  # noqa: E402
from wave1_rind import alloy_mat, from_bmesh, ice_mat  # noqa: E402
from wave1_kit_b import axis_cyl, box, tcyl, verdigris  # noqa: E402
from wave1_rind2 import glow_mat  # noqa: E402


def pressure_tank():
    """The orchestrator's size (2026-12-05): 256 across, 256 to the dome's top, frosted bone alloy, a small cyan gauge
    on its front; four stand in a row across D01's Pressure hall as cover."""
    _sp.reset()
    v = verdigris('kr_tank_band')
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        x, y = 100 * math.cos(a), 100 * math.sin(a)
        box(f'foot_{k}', v, x - 18, x + 18, y - 18, y + 18, 0, 24)
    tcyl('body', alloy_mat('kr_tank_body'), 120, 16, 180, sides=16)      # bone alloy; the frost is on the dome
    tcyl('band_lo', v, 128, 28, 50, sides=16)
    tcyl('band_hi', v, 128, 160, 176, sides=16)
    bm = bmesh.new()       # the dome: four rings closing on the cap
    rings = []
    for r, z in ((120, 180), (108, 206), (82, 228), (44, 244)):
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / 16 + math.pi / 16),
                                    r * math.sin(2 * math.pi * i / 16 + math.pi / 16), z)) for i in range(16)])
    bm.faces.new(list(reversed(rings[0])))
    for a, b in zip(rings, rings[1:]):
        for i in range(16):
            j = (i + 1) % 16
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[-1])
    from_bmesh('dome', bm, alloy_mat('kr_tank_dome', 'kr_rafrost_x2.png'), smooth=True)
    tcyl('cap', v, 40, 240, 256, 30, sides=10)
    axis_cyl('gauge_rim', v, (0, -118, 112), (0, -132, 112), 26, sides=12)
    axis_cyl('gauge', glow_mat('kr_tank_gauge', (0.35, 0.92, 1.0), 4.0, pulse=[0.7, 3.0]), (0, -130, 112),
             (0, -136, 112), 18, sides=12)
    axis_cyl('pipe', v, (0, 96, 130), (0, 128, 130), 22, sides=10)
    _sp.export('kr_pressure_tank')


def ice_spike():
    _sp.reset()
    rng = random.Random(17)
    L, n = 768.0, 7
    bm = bmesh.new()

    def ring(r, z, jit):
        return [bm.verts.new((r * (1 + rng.uniform(-jit, jit)) * math.cos(2 * math.pi * i / n),
                              r * (1 + rng.uniform(-jit, jit)) * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
    top = ring(96.0, L, 0.12)
    belly = ring(84.0, L * 0.72, 0.18)
    low = ring(38.0, L * 0.28, 0.2)
    tip = bm.verts.new((rng.uniform(-8, 8), rng.uniform(-8, 8), 0.0))
    bm.faces.new(top)
    for a, b in ((belly, top), (low, belly)):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for i in range(n):
        bm.faces.new((low[(i + 1) % n], low[i], tip))
    for k, (ang, z0, ln) in enumerate(((0.6, 590.0, 200.0), (3.4, 510.0, 150.0))):
        cx, cy = 64 * math.cos(ang), 64 * math.sin(ang)
        rr = [bm.verts.new((cx + 28 * math.cos(2 * math.pi * i / 5), cy + 28 * math.sin(2 * math.pi * i / 5), z0))
              for i in range(5)]
        t = bm.verts.new((cx * 1.6, cy * 1.6, z0 - ln))
        bm.faces.new(rr)
        for i in range(5):
            bm.faces.new((rr[(i + 1) % 5], rr[i], t))
    from_bmesh('spike', bm, ice_mat('kr_spike_ice', 0.72))
    _sp.export('kr_ice_spike')


if __name__ == '__main__':
    pressure_tank()
    ice_spike()
