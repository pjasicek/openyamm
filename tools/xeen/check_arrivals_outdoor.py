#!/usr/bin/env python3
"""Outdoor arrival check (F90 of reviews/PLAYER_FEEDBACK_20261130.md, D1 p8 "when you leave Ellingers Tower you spawn
inside the jail"): every point the party lands on in a Xeen outdoor map against the map's solids.

  tools/xeen/check_arrivals_outdoor.py [<stem>...] [--assets ROOT] [--file built.odm --maps <stem>] [--list]
      (default: every xeen_*.odm of the asset root; run whole-world checks through tools/heavy.sh 4)

Arrival points (check_arrivals.py's collection, with the map's own names; deduplicated within 128):
- the named arrivals of `maps/<stem>.studio.yml` (`start` and every `entrance:<id>`: what `into: {map, arrival}` of
  another map lands on);
- every evt.MoveToMap onto the map in any installed Xeen map Lua or events/common Lua (a dungeon's exit, a fall, a
  rope), Lua table rows {x, y, z, yaw, "<map>"} (travel pyramids, sky falls), coaches and docks
  (transport_locations), mirrors, Town Portal points and edge spans that name the map.

Solids: the built ODM's model faces as the game draws them at load (oymap export; portal and invisible faces left
out), and once more for every later state of the map's script (check_faces.py `staged_states`: an event that shows
faces hidden at load, as D6's ruin), so an arrival inside a thing shown later is found too.

Rules (errors where a move lands on the point; a named arrival that no move of any installed script lands on is
listed as `unused` and does not fail: X4's `entrance:xd07_gate` in the gate's block, where XD-07's door lands on the
ramp before it by its own numbers):
- `arrival.inside`: the point is inside a closed shell. Of RAYS level rays from the party's chest (the point + 96), at
  least INSIDE_SHARE first meet a face from its back within REACH (a building's walls seen from inside: Castleview's
  jail round DD-02's return point, moved half a cell east over it by F49), or a face stands over the point within
  ROOF and at least ROOFED_SHARE of the rays do (under a roof with walls round it).
- `arrival.in_wall`: an upright solid face passes within BODY (the party's radius 37 and 11 to spare) of the point at
  the party's heights over its step (the game climbs 128: a stair's riser or a kerb is not a wall): the party lands
  in or against a wall.
- `arrival.under_land` (a warning, listed with --list): the point lies more than UNDER below the land (the game sets
  the party on the land) or more than OVER above the land and every model top under it (a fall: D-4's thrown
  arrivals are meant).

- `arrival.off_name` (D-239, an error since 2026-12-01): a dungeon's move onto the map lands within NAME_REACH of
  the map's named arrival for that dungeon (`entrance:<dungeon key>_...`) but not on it (more than NAME_ON away):
  the two spell one return point twice, and when one moves the other is left behind (D1's jail: the generators of
  D1 and DD-02 each spelled the point). The 22 found on 2026-11-30 (dungeons that land before the door by their own
  numbers) are recorded in check_arrivals_outdoor.yml (`{map, dungeon, name, offset: [dx, dy, dz], reason}`, the
  landing minus the named arrival). It fails when such a move has no line, when its offset differs from its line's by
  more than OFFSET_DRIFT in any axis (one of the two points moved without the other), and when a line of a checked
  map matches no move any more (`arrival.off_name_stale`: delete the line; the move lands on its name now, or drifted
  beyond NAME_REACH). A dungeon's generator reads the outdoor map's arrival by its name plus its line's offset
  (level_generation/projects/xeen/common/outdoor_arrival.py, as DD-02 does) at its next rebuild, and its line goes;
  the landing itself is judged by the rules above wherever it is. `--list` prints the recorded ones.

Each flagged arrival names where it is defined. Exit 1 on an error; `--list` prints every arrival with its measures.
Gate: tools/xeen/regressions.sh's outdoor loop (`check_arrivals_outdoor.py $outdoor`).
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_arrivals as CA  # noqa: E402
import check_faces as CF  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAYS = 16
REACH = 4096.0          # a shell's wall this far off still counts (the keep of a castle)
INSIDE_SHARE = 12       # of RAYS: walls seen from their backs most of the way round
ROOF = 1024.0           # a face this far over the point is a roof over it
ROOFED_SHARE = 6        # ... with this many of the rays meeting a back
BODY = 48.0             # the party's radius (37) and a little: a wall nearer than this at its heights
BODY_LOW, BODY_HIGH = 136.0, 176.0   # over the party's step (128), under its head
CHEST = 96.0
UNDER = 48.0            # the point this far under the land
NAME_ON = 64.0          # a move this near a named arrival lands on it
NAME_REACH = 1536.0     # ... and this near it is meant for it (a thrown arrival, a fall, lands elsewhere by design)
OVER = 192.0            # ... or this far over what it would stand on
OFFSET_DRIFT = 16       # D-239: a recorded off_name offset may differ by this much in each axis
RECORDED = Path(__file__).with_suffix('.yml')


def recorded_offsets() -> list[dict]:
    """check_arrivals_outdoor.yml's lines (D-239), each with a `matched` flag for this run."""
    if not RECORDED.exists():
        return []
    rows = (yaml.safe_load(RECORDED.read_text()) or {}).get('arrivals') or []
    return [dict(row, matched=False) for row in rows]


class Solids:
    """The drawn faces of one state, for level rays and the party's body."""

    def __init__(self, faces):
        self.faces = [f for f in faces if len(f.points) >= 3]
        self.normal = np.array([f.normal for f in self.faces], float).reshape(-1, 3)
        self.d = np.array([f.d for f in self.faces], float)
        pts = [np.array(f.points, float) for f in self.faces]
        self.pts = pts
        self.lo = np.array([p.min(0) for p in pts]).reshape(-1, 3)
        self.hi = np.array([p.max(0) for p in pts]).reshape(-1, 3)

    @staticmethod
    def _inside(points, hit, normal):
        axis = int(np.argmax(np.abs(normal)))
        keep = [i for i in range(3) if i != axis]
        return CF.point_in([tuple(p) for p in points[:, keep]], float(hit[keep[0]]), float(hit[keep[1]]))

    def first(self, origin, direction, reach):
        """(distance, face index, met from its back) of the first face on the ray, or None."""
        denom = self.normal @ direction
        with np.errstate(divide='ignore', invalid='ignore'):
            t = -(self.normal @ origin + self.d) / denom
        end = origin + direction * reach
        lo, hi = np.minimum(origin, end) - 1.0, np.maximum(origin, end) + 1.0
        near = np.where((np.abs(denom) > 1e-6) & (t > 0.5) & (t < reach) & np.all(self.hi >= lo, 1)
                        & np.all(self.lo <= hi, 1))[0]
        for k in near[np.argsort(t[near])]:
            hit = origin + direction * t[k]
            if self._inside(self.pts[k], hit, self.normal[k]):
                return float(t[k]), int(k), bool(denom[k] > 0)
        return None

    def wall_gap(self, x, y, z):
        """The nearest upright face to the point at the party's heights: (distance, face index)."""
        best = (float('inf'), None)
        box = np.where((np.abs(self.normal[:, 2]) < 0.7) & (self.hi[:, 2] > z + BODY_LOW)
                       & (self.lo[:, 2] < z + BODY_HIGH)
                       & (self.lo[:, 0] < x + BODY) & (self.hi[:, 0] > x - BODY) & (self.lo[:, 1] < y + BODY)
                       & (self.hi[:, 1] > y - BODY))[0]
        for k in box:
            p = self.pts[k]
            for a, b in zip(p, np.roll(p, -1, axis=0)):
                e = b[:2] - a[:2]
                length2 = float(e @ e)
                s = 0.0 if length2 < 1e-9 else min(1.0, max(0.0, float((np.array([x, y]) - a[:2]) @ e) / length2))
                q = a + (b - a) * s
                if not (z + BODY_LOW <= q[2] <= z + BODY_HIGH or min(a[2], b[2]) <= z + BODY_HIGH
                        and max(a[2], b[2]) >= z + BODY_LOW):
                    continue
                dist = math.hypot(q[0] - x, q[1] - y)
                if dist < best[0]:
                    best = (dist, int(k))
        return best

    def top_under(self, x, y, z):
        """The highest upward face at the point at or under z + 32 (what the party stands on), or None."""
        best = None
        box = np.where((self.normal[:, 2] > 0.7) & (self.lo[:, 0] <= x) & (self.hi[:, 0] >= x) & (self.lo[:, 1] <= y)
                       & (self.hi[:, 1] >= y))[0]
        for k in box:
            n = self.normal[k]
            top = -(n[0] * x + n[1] * y + self.d[k]) / n[2]
            if top <= z + 32.0 and (best is None or top > best) and CF.point_in(
                    [tuple(p) for p in self.pts[k][:, :2]], x, y):
                best = float(top)
        return best


def named_arrivals(studio: Path) -> list[dict]:
    """The map's named arrivals: its studio file, or a build folder's build.json (`named_arrivals`)."""
    data = (yaml.safe_load(studio.read_text()) or {}) if studio.exists() else {}
    rows = data.get('named_arrivals') if studio.name == 'build.json' else data.get('arrivals')
    return [{'label': 'named %s' % a['name'], 'at': [float(v) for v in a['at']], 'facing_deg': None, 'from': None}
            for a in rows or [] if a.get('at')]


def collect(world, stem, studio: Path) -> list[dict]:
    points = named_arrivals(studio) + [
        {'label': ', '.join(a['labels']), 'at': a['at'], 'facing_deg': a['facing_deg'], 'from': None}
        for a in CA.arrivals(world, stem, {}, fname=stem + '.odm')]
    merged = []
    for p in points:
        for e in merged:
            if math.dist(e['at'][:2], p['at'][:2]) < CA.MERGE and abs(e['at'][2] - p['at'][2]) < 256:
                e['labels'].append(p['label'])
                break
        else:
            merged.append({'labels': [p['label']], 'at': p['at']})
    for e in merged:
        e['used'] = any(not label.startswith('named ') for label in e['labels'])
    return merged


def judge(solids, terrain, at):
    x, y, z = at
    land = terrain.height(x, y)
    origin = np.array([x, y, max(z, land) + CHEST])
    backs = 0
    nearest = None
    for k in range(RAYS):
        angle = 2 * math.pi * k / RAYS
        hit = solids.first(origin, np.array([math.cos(angle), math.sin(angle), 0.0]), REACH)
        if hit and hit[2]:
            backs += 1
            if nearest is None or hit[0] < nearest[0]:
                nearest = hit
    roof = solids.first(origin, np.array([0.0, 0.0, 1.0]), ROOF)
    gap, gap_face = solids.wall_gap(x, y, max(z, land))
    stand = solids.top_under(x, y, z)
    floor = max(land, stand if stand is not None else -1e9)
    return {'land': land, 'backs': backs, 'nearest': nearest, 'roof': roof, 'gap': gap, 'gap_face': gap_face,
            'floor': floor}


def check_map(world, stem, odm: Path, assets: Path, cache: Path, listing=False, recorded=()):
    data = CF.export_map(odm, assets, cache)
    terrain = CF.Terrain(data)
    lua = odm.with_suffix('.lua')
    if not lua.exists():
        lua = assets / 'worlds' / 'xeen' / 'events' / 'maps' / (stem + '.lua')
    states = [('at load', frozenset(), frozenset())] + [
        ('after event %d%s' % (number, ' (%s)' % name if name else ''), hides, shows)
        for number, name, hides, shows in CF.staged_states(lua) if shows]
    studio = odm.with_name(stem + '.studio.yml')
    if not studio.exists():
        studio = odm.with_name('build.json')          # a build folder (the installed scripts still move to the
    if not studio.exists():                           # installed map's points: a moved one shows at both places)
        studio = assets / 'worlds' / 'xeen' / 'maps' / (stem + '.studio.yml')
    points = collect(world, stem, studio)
    errors, lines = [], []
    # arrival.off_name: each dungeon's moves against the map's named arrival for that dungeon
    named = [(a['label'][len('named '):], a['at']) for a in named_arrivals(studio)]
    for move in CA.arrivals(world, stem, {}, fname=stem + '.odm'):
        for source in move['from']:
            key = source.replace('xeen_', '')
            mine = [(name, at) for name, at in named if name.split(':')[-1].split('_')[0] == key]
            if not mine:
                continue
            name, at = min(mine, key=lambda item: math.dist(item[1][:2], move['at'][:2]))
            off = math.dist(at[:2], move['at'][:2])
            if not NAME_ON < off <= NAME_REACH:
                continue
            offset = [round(m - a) for m, a in zip(move['at'], at)]
            text = ('%s: %s lands at [%d, %d, %d], %d from the map\'s %s at [%d, %d, %d] (offset %s)' % (
                stem, '; '.join(l for l in move['labels'] if source in l)[:120], *move['at'], off, name, *at, offset))
            lines_for = [r for r in recorded if (r['map'], r['dungeon'], r['name']) == (stem, source, name)]
            same = [r for r in lines_for
                    if all(abs(o - int(v)) <= OFFSET_DRIFT for o, v in zip(offset, r['offset']))]
            for r in lines_for:
                r['matched'] = True     # a moved one is reported below, not as stale too
            if same:
                lines.append('recorded arrival.off_name %s [%s]' % (text, same[0]['reason']))
            elif lines_for:
                errors.append('ERROR arrival.off_name %s: its line in check_arrivals_outdoor.yml records offset %s; '
                              'one of the two points moved without the other: make the dungeon read the map\'s '
                              'arrival by its name (common/outdoor_arrival.py) or move the point back' % (
                                  text, ' or '.join(str(r['offset']) for r in lines_for)))
            else:
                errors.append('ERROR arrival.off_name %s: one return point spelled twice; the dungeon reads the map\'s '
                              'arrival by its name (common/outdoor_arrival.py), or a line in '
                              'check_arrivals_outdoor.yml says why it lands apart' % text)
    for r in recorded:
        if r['map'] == stem and not r['matched']:
            errors.append('ERROR arrival.off_name_stale %s: the line for %s onto %s (offset %s) matches no move any '
                          'more: delete it from check_arrivals_outdoor.yml (the move lands on its name now, or more '
                          'than %d from it: check the landing)' % (stem, r['dungeon'], r['name'], r['offset'],
                                                                     NAME_REACH))
    seen = set()
    for label, hides, shows in states:
        solids = Solids(CF.faces_of(data, hides, shows))
        for point in points:
            x, y, z = point['at']
            m = judge(solids, terrain, point['at'])
            who = '%s (%s) at [%d, %d, %d], cell (%.2f, %.2f)' % (
                stem, '; '.join(point['labels'])[:160], x, y, z, x / 512.0 + 64, 64 - y / 512.0)
            if label == 'at load':
                lines.append('  %s: %d of %d rays meet a back, roof %s, nearest wall %s, stands %+d over its floor' % (
                    who, m['backs'], RAYS, '%d over' % m['roof'][0] if m['roof'] else 'none',
                    '%d' % m['gap'] if m['gap'] < 1e9 else 'none', z - m['floor']))
            found = []
            if m['backs'] >= INSIDE_SHARE or (m['roof'] and m['backs'] >= ROOFED_SHARE):
                model = solids.faces[m['nearest'][1]].model if m['nearest'] else '?'
                found.append(('arrival.inside', 'inside %s: %d of %d level rays meet a wall from its back%s; move the '
                              'point out before the door or the wall' % (
                                  model, m['backs'], RAYS, ', a roof %d over it' % m['roof'][0] if m['roof'] else '')))
            elif m['gap'] < BODY:
                found.append(('arrival.in_wall', 'a wall of %s passes %d from the point at the party\'s heights (its '
                              'body is 37 wide each way): it lands in or against the wall' % (
                                  solids.faces[m['gap_face']].model, m['gap'])))
            if label == 'at load' and listing and (z < m['land'] - UNDER or z > m['floor'] + OVER):
                lines.append('warning arrival.under_land %s: the point is %+d from what it would stand on (the land '
                             '%d, a top %d)' % (who, z - m['floor'], m['land'], m['floor']))
            for rule, text in found:
                key = (rule, tuple(point['at']), text.split(':')[0])
                if key in seen:
                    continue
                seen.add(key)
                sources = world.find_sources(int(x), int(y), [stem])[:4]
                line = '%s %s: %s%s%s' % (rule, who, text, '' if label == 'at load' else ' (%s)' % label,
                                          ' [%s]' % ', '.join(sources) if sources else '')
                if point['used']:
                    errors.append('ERROR ' + line)
                else:
                    lines.append('unused ' + line + ' (no move of an installed script lands on this name)')
    return errors, lines, len(points)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('stems', nargs='*')
    parser.add_argument('--assets', default=str(ROOT / 'assets_dev'))
    parser.add_argument('--file', help='a built .odm (its .lua and .studio.yml beside it when there); name its stem')
    parser.add_argument('--cache', default=str(ROOT / 'output' / 'xeen_fb' / 'faces_cache'))
    parser.add_argument('--list', action='store_true')
    args = parser.parse_args()
    assets = Path(args.assets)
    world = CA.World(str(assets))
    maps = assets / 'worlds' / 'xeen' / 'maps'
    stems = args.stems or sorted(p.stem for p in maps.glob('xeen_*.odm'))
    total = 0
    recorded = recorded_offsets()
    for stem in stems:
        odm = Path(args.file) if args.file else maps / (stem + '.odm')
        errors, lines, count = check_map(world, stem, odm, assets, Path(args.cache), args.list, recorded)
        shown = lines if args.list else [line for line in lines if line.startswith('unused ')]
        for line in shown + errors:
            print(line)
        print('%s: %d arrivals, %d error(s), %d recorded off their name' % (
            stem, count, len(errors), sum(1 for line in lines if line.startswith('recorded '))))
        total += len(errors)
    print('check_arrivals_outdoor: %d map(s), %d error(s)' % (len(stems), total))
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
