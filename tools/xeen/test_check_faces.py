#!/usr/bin/env python3
"""Tests of check_faces.py's indoor back-to-back rules on small built-by-hand rooms (D-213, 2026-11-27).

  python3 tools/xeen/test_check_faces.py        # prints each case, exits 1 on a failure

Map Studio no longer builds a block's side or underside that opposite faces of its plane wholly cover (D-213), so a
ray from inside such a block leaves through the gap and meets the cover's front. The cases:

- removed cover: a landing across a narrow room without its three wall sides and its bottom (the studio's D-213 output),
  a wall block standing on it with its underside built (a mover keeps its faces): the pair lies between two solids
  and is not a finding; without the new rule (`Rays.lost_face`) it was one.
- doubled sheet in open space: two faces back to back standing on the floor in the middle of a room: a finding.
- doubled partition from wall to wall (every edge on a wall, floor or ceiling, as a removed face's edges would be):
  a finding, since both sides are the room.
- a crystal on a cage's opaque lid, the cage's sides cut-out bars (XD-25's quartz before its fix): a finding, since
  the space under the lid shows through the bars.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_faces as cf  # noqa: E402

BARS = frozenset({'bars'})


def quad(points, normal):
    """Four corners wound so that their own normal (Newell) agrees with `normal`, as the studio writes them."""
    newell = [0.0, 0.0, 0.0]
    for index, a in enumerate(points):
        b = points[(index + 1) % len(points)]
        newell[0] += (a[1] - b[1]) * (a[2] + b[2])
        newell[1] += (a[2] - b[2]) * (a[0] + b[0])
        newell[2] += (a[0] - b[0]) * (a[1] + b[1])
    if sum(newell[axis] * normal[axis] for axis in range(3)) < 0:
        points = points[::-1]
    return points, normal


def sides(x0, y0, z0, x1, y1, z1, inward: bool):
    """The six faces of a box, facing out (a block) or in (a room)."""
    s = -1.0 if inward else 1.0
    return {
        'west': quad([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-s, 0.0, 0.0)),
        'east': quad([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (s, 0.0, 0.0)),
        'south': quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0.0, -s, 0.0)),
        'north': quad([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0.0, s, 0.0)),
        'bottom': quad([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0.0, 0.0, -s)),
        'top': quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0.0, 0.0, s)),
    }


class Builder:
    def __init__(self):
        self.faces = []

    def add(self, points, normal, texture):
        self.faces.append(cf.Face(len(self.faces), 'face %d (sector 1)' % len(self.faces), texture,
                                  [tuple(float(c) for c in p) for p in points], cf.unit(normal), 0))

    def room(self, *box, texture='wall'):
        for points, normal in sides(*box, inward=True).values():
            self.add(points, normal, texture)

    def block(self, *box, texture='block', omit=(), textures=None):
        for name, (points, normal) in sides(*box, inward=False).items():
            if name not in omit:
                self.add(points, normal, (textures or {}).get(name, texture))

    def sheet(self, points, normal, texture='sheet'):
        """Two faces on the same corners, back to back."""
        self.add(*quad(points, normal), texture)
        self.add(*quad(points, tuple(-c for c in normal)), texture)


def back_to_back(builder, rule=True):
    saved = cf.Rays.lost_face
    if not rule:
        cf.Rays.lost_face = lambda self, face, pair, held=False: False
    try:
        return [f for f in cf.coplanar_findings(builder.faces, None, BARS) if f['rule'] == 'faces.back_to_back']
    finally:
        cf.Rays.lost_face = saved


def removed_cover():
    room = Builder()
    room.room(0, 0, 0, 256, 1024, 512)
    # the landing across the south end of a narrow room: its west, east and south sides lie on the walls, its
    # bottom on the floor (XD-13's landing under its ramp wall)
    room.block(0, 0, 0, 256, 256, 128, texture='landing', omit=('west', 'east', 'south', 'bottom'))
    # a wall block (a mover: all its faces built) standing on the landing
    room.block(0, 0, 128, 256, 256, 384, texture='door')
    return room


def doubled_sheet():
    room = Builder()
    room.room(0, 0, 0, 1024, 1024, 512)
    room.sheet([(640, 400, 0), (640, 600, 0), (640, 600, 200), (640, 400, 200)], (1.0, 0.0, 0.0))
    return room


def doubled_partition():
    room = Builder()
    room.room(0, 0, 0, 1024, 1024, 512)
    room.sheet([(512, 0, 0), (512, 1024, 0), (512, 1024, 512), (512, 0, 512)], (1.0, 0.0, 0.0))
    return room


def crystal_on_cage():
    room = Builder()
    room.room(0, 0, 0, 1024, 1024, 512)
    # a cage of bars (cut-out sides) with an opaque lid, standing on the floor without a bottom
    room.block(384, 384, 0, 640, 640, 256, texture='bars', omit=('bottom',), textures={'top': 'lid'})
    # the crystal on the lid, every face built
    room.block(448, 448, 256, 576, 576, 384, texture='quartz')
    return room


def main() -> int:
    failures = []

    def expect(name, findings, count, textures=None):
        found = [f for f in findings if textures is None or set(f['textures']) == set(textures)]
        state = 'ok' if len(found) == count else 'FAIL'
        print('%s: %s (%d finding(s), expected %d)' % (state, name, len(found), count))
        if state != 'ok':
            failures.append(name)
            for finding in findings:
                print('    ', finding['text'])

    expect('removed cover: the landing top under the wall block is between two solids',
           back_to_back(removed_cover()), 0, ('landing', 'door'))
    expect('removed cover, without Rays.lost_face: the old reading (inside the landing as open space)',
           back_to_back(removed_cover(), rule=False), 1, ('landing', 'door'))
    expect('doubled sheet standing in open space', back_to_back(doubled_sheet()), 1, ('sheet', 'sheet'))
    expect('doubled partition from wall to wall', back_to_back(doubled_partition()), 1, ('sheet', 'sheet'))
    expect('crystal on a cage lid seen through the bars', back_to_back(crystal_on_cage()), 1, ('lid', 'quartz'))
    with tempfile.TemporaryDirectory() as directory:
        # D-241: the cogs whose land-shade state a bake wrote (its recipe beside a built map, else the installed one)
        root = Path(directory)
        installed = root / 'assets' / 'worlds' / 'xeen' / 'maps'
        installed.mkdir(parents=True)
        (installed / 'xeen_x5.bake.json').write_text(json.dumps({'profile': {}, 'land_shade_groups': [[1], [2]]}))
        built = root / 'build' / 'xeen_x5.odm'
        built.parent.mkdir()
        cases = [('the installed recipe', cf.baked_hidden_cogs(built, root / 'assets'), {1, 2}),
                 ('no recipe: nothing recorded', cf.baked_hidden_cogs(root / 'xeen_x7.odm', root / 'assets'), set())]
        built.with_suffix('.bake.json').write_text(json.dumps({'profile': {}}))
        cases.append(('a recipe beside the build without groups (before D-241)',
                      cf.baked_hidden_cogs(built, root / 'assets'), set()))
        for name, got, want in cases:
            state = 'ok' if set(got) == want else 'FAIL'
            print('%s: baked_hidden_cogs, %s (%s)' % (state, name, sorted(got)))
            if state != 'ok':
                failures.append(name)
    print('test_check_faces: %s' % ('FAIL' if failures else 'ok'))
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
