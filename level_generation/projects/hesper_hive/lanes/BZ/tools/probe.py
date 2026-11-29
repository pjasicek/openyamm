#!/usr/bin/env python3
"""Lane BZ: judge candidate places for light decorations on a built map.

    python3 lanes/BZ/tools/probe.py hh_d05 name=x,y name=x,y;x,y ...   (several candidates per light, ';'-separated)
"""
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
sys.path.insert(0, str(PROJECT / 'tests'))
import deco_clearance as dc  # noqa: E402
from body_fit import monster_rows  # noqa: E402

root = PROJECT.parents[2] / 'assets_dev'
stem = sys.argv[1]
d = dc.Dungeon(root, stem)
bodies, _ = dc.route_bodies(d, root, monster_rows(root))
actors = [(a['position']['x'], a['position']['y'], float(a.get('radius') or 48))
          for a in d.scene['initial_state'].get('actors') or []]
actors += [(x, y, ir) for x, y, z, ir, label in d.interactives]
actors += [(s['position']['x'], s['position']['y'], 64.0) for s in d.blv['spawns']]
lights = {r['name']: r for r in d.lights}
for arg in sys.argv[2:]:
    name, spots = arg.split('=')
    r = lights[name]
    for spot in spots.split(';'):
        values = [float(v) for v in spot.split(',')]
        x, y = values[:2]
        m = dc.moved(d, r, x - r['x'], y - r['y'])
        if len(values) > 2:
            # Another room or floor: the light's solid rises or falls with it.
            dz = values[2] - r['z']
            m['z'] = values[2]
            for f in m['faces']:
                f.points[:, 2] += dz
                f.min[2] += dz
                f.max[2] += dz
                f.offset = float(f.normal @ f.points[0])
            m['sector'] = d.room_at(x, y, values[2] + 16)
            m['room'] = d.rooms.get(m['sector'], m['room'])
        ok = dc.placeable(d, m, actors)
        rec = dc.evaluate(d, m, bodies, {}, stem)
        print(f"{name} ({x:.0f}, {y:.0f}, {m['z']:.0f}) {m['room']} shift {math.hypot(x - r['x'], y - r['y']):.0f}: "
              f"{'placeable' if ok else 'NOT placeable'}, {rec['verdict']}, min gap {rec.get('min_gap')}, "
              f"{'; '.join(rec['reasons'])}", flush=True)
