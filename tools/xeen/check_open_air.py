#!/usr/bin/env python3
"""Who stands where on the Xeen BLVs, the open-air ones above all: placed monsters, people, spawn markers and
arrivals against the floor under them (F87 and F90 of reviews/PLAYER_FEEDBACK_20261130.md, D-217).

An open-air BLV (world.yml `openAirMaps`: D7, X8, X9, P1-P5, XD-17) is one room from a safety floor far under its
clouds up to the sky; that floor is a sky face (IndoorSky), unseen. Map Studio stands a placed object on the highest
floor at its place, so a monster whose place misses its road or island, by however little, is stood on the safety
floor: six of D7's golems and four of its dragons stood 6,800 to 7,600 under the Skyroads (D7 p2, p4, p5, p7, p9-p12:
"not reachable"; a group's middle was taken on the ring's line while the tilted roads run up to 277 beside it), and no
party reaches them. A flyer keeps the height it is placed at and climbs or sinks only toward a target, so one placed
over the void hangs at the safety floor. Under MAW the map's "Cleared n / m" then never completes.

  tools/xeen/check_open_air.py [--maps xeen_d7 ...] [--assets ROOT] [--file BLV --scene SCENE [--studio FILE]]
      [--cache DIR] [--json OUT] [--verbose]
      (default: every xeen_*.blv of the asset root that has a scene; whole-world runs through tools/heavy.sh 4)

What is measured, on the built BLV (`oymap export`) and its scene: every actor of `initial_state.actors` (hostile or
not, hidden or not), every monster spawn marker of the BLV, every copy of MAW's pack reserve for the map
(`engine/rulesets/maw/maps/<stem>_zz_maw.scene.yml`, when it is there), and every arrival (the scene's start, every
evt.MoveToMap onto the map and the tables' landings, as check_arrivals.py collects them, and the names of the map's
`<stem>.studio.yml`, live or not). A body's floor is the highest floor face under its place that lies no more than a
step (56) over its feet.

Rules (exit 1 on an error; KEPT below lists kept sites with their reasons):
- `post.void` (error, D-217 rule 1, every BLV): the body's floor is a sky face, or there is no floor under it. Fix the
  place in the map's generator (stand it on its road, island or room), never the built file. (Whether the party can
  walk to that floor is `oymap audit --reach`'s to say; this rule reads the floor only.)
- `post.rim` (error, open-air maps): a walker whose floor is real but whose body reaches over the void: a point of the
  ring at its body's radius (the scene's `radius`, capped at the world's actorMovement.levelRadiusLimit, 60) plus RIM
  (32) has only the safety floor under it.
- `flyer.unleashed` (error, D-217 rule 2, open-air maps): a placed flyer (monster_data's Fly column Y) with no leash,
  or one over LEASH (1,536; D-217 allows 2,048 where a playtest shows 1,536 is tight: say so in KEPT).
- `flyer.high` (error, open-air maps): a flyer's post more than HOVER (1,024) over its floor (D-217's band, floor - 128
  to floor + 1,024; the moving half of the band is each map's playtest_flyers.yml).
- `arrival.void` (error, every BLV): an arrival with the safety floor or nothing under it.
- `arrival.edge` (error, open-air maps; F90, D7 p14/p15 "too close to the border"): the void lies within EDGE (512) of
  an arrival. D7's four returns from the planes stood 64 to 480 from it.
"""
import argparse
import glob
import json
import math
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_arrivals as arrivals  # noqa: E402

SKY = 0x00400000      # IndoorSky
STEP = 56.0           # the engine's step (MaximumRise 50) with rounding, as check_monster_fit
RIM = 32.0            # a walker's body keeps this much floor beyond its radius on an open-air map
HOVER = 1024.0        # a flyer's post over its floor at most (D-217)
LEASH = 1536.0        # a flyer's leash on an open-air map at most (D-217)
EDGE = 512.0          # an arrival's distance from the void at least
DEFAULT_LIMIT = 60.0
# (map stem, who) -> reason; `who` is the finding's own label ("actor 12", "spawn 3", "reserve 68",
# "arrival entrance:d1_rope" or "arrival (x, y)")
KEPT = {
    ('xeen_d7', 'arrival entrance:d1_rope'): "the head of D1's rope: the rope hangs from the rim (416 from the void)",
    ('xeen_d7', 'arrival start'): "the head of D1's rope (the map's start is entrance:d1_rope)",
    ('xeen_d7', 'arrival entrance:dd15_sky'): "the Pyramid's sky door: the party steps out of the door in the "
                                              "capstone's east face, 416 from the cloud's east rim",
    ('xeen_d7', 'arrival entrance:dd14_roof'): "Blackfang's hatch island is 1,300 across: the arrival beside its "
                                               'hatch, 384 from the void (not live)',
    ('xeen_d7', 'arrival entrance:olympus_dock'): "Lucio's jetty is 640 wide: the landing on its middle line",
}


class Floors:
    """The BLV's floor faces (normal z over 0.5), bucketed by 1,024 cells: (polygon, plane, is sky)."""

    CELL = 1024.0

    def __init__(self, data):
        m = data['map']
        verts = m['vertices']
        self.faces = []
        self.grid = {}
        for f in m['faces']:
            n = f.get('plane_normal') or [0, 0, 65536]
            ln = math.sqrt(sum(c * c for c in n)) or 1.0
            n = [c / ln for c in n]
            if n[2] < 0.5 or f.get('is_portal') or f['attributes'] & 1:
                continue
            pts = [verts[i] for i in f['vertices'] if i < len(verts)]
            if len(pts) < 3:
                continue
            d = n[0] * pts[0][0] + n[1] * pts[0][1] + n[2] * pts[0][2]
            lo = [min(p[k] for p in pts) for k in range(2)]
            hi = [max(p[k] for p in pts) for k in range(2)]
            index = len(self.faces)
            self.faces.append((pts, n, d, bool(f['attributes'] & SKY), lo, hi))
            for gx in range(int(lo[0] // self.CELL), int(hi[0] // self.CELL) + 1):
                for gy in range(int(lo[1] // self.CELL), int(hi[1] // self.CELL) + 1):
                    self.grid.setdefault((gx, gy), []).append(index)

    def under(self, x, y, z):
        """(height, is sky) of the highest floor at (x, y) no more than a step over z, or None."""
        best = None
        for index in self.grid.get((int(x // self.CELL), int(y // self.CELL)), ()):
            pts, n, d, sky, lo, hi = self.faces[index]
            if not (lo[0] - 0.5 <= x <= hi[0] + 0.5 and lo[1] - 0.5 <= y <= hi[1] + 0.5):
                continue
            inside = False
            for e in range(len(pts)):
                x1, y1 = pts[e][0], pts[e][1]
                x2, y2 = pts[(e + 1) % len(pts)][0], pts[(e + 1) % len(pts)][1]
                if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                    inside = not inside
            if not inside:
                continue
            h = (d - n[0] * x - n[1] * y) / n[2]
            if h <= z + STEP and (best is None or h > best[0] or (h == best[0] and not sky)):
                best = (h, sky)
        return best


def load_limit(assets):
    world = arrivals.load_yaml(os.path.join(assets, 'worlds', 'xeen', 'world.yml'))
    return float((world.get('actorMovement') or {}).get('levelRadiusLimit') or DEFAULT_LIMIT)


def bodies(world, scene, data, reserve):
    """(who, monster row, x, y, z, radius, flies, immobile) of every placed actor, spawn marker and reserve copy."""
    out = []

    def actor(who, a):
        mid = int(a.get('monster_info_id') or 0)
        p = a['position']
        flies = world.cell(mid, 9).upper().startswith('Y') if mid else False
        out.append((who, mid, float(p['x']), float(p['y']), float(p['z']), float(a.get('radius') or 32), flies,
                    bool(a.get('immobile')), a.get('leash_radius')))

    for a in (scene.get('initial_state') or {}).get('actors') or []:
        actor(f"actor {a.get('actor_index')}", a)
    for i, s in enumerate(data['map'].get('spawns') or []):
        if int(s.get('type_id', 3)) != 3:
            continue
        p = s['position']
        out.append((f'spawn {i}', 0, float(p[0]), float(p[1]), float(p[2]), float(s.get('radius') or 32), False, False,
                    None))
    for entry in ((reserve.get('initial_state') or {}).get('pack_reserve') or {}).get('actors') or []:
        a = entry['actor']
        actor(f"reserve {a.get('actor_index')}", a)
    return out


def void_distance(floors, x, y, z, limit=1024):
    """How far the nearest point over the void (a sky floor, the safety floor) lies, or None within `limit`."""
    for ring in range(32, limit + 1, 32):
        for k in range(32):
            q = floors.under(x + ring * math.cos(k * math.pi / 16), y + ring * math.sin(k * math.pi / 16), z + STEP)
            if q is not None and q[1]:
                return ring
    return None


def arrival_points(world, stem, scene, studio):
    """(label, x, y, z) of every arrival: the collected ones, named by the studio file where it has them."""
    named = [(a['name'], [float(v) for v in a['at']]) for a in (studio.get('arrivals') or []) if a.get('at')]
    out = [(name, *at) for name, at in named]
    for a in arrivals.arrivals(world, stem, scene):
        x, y, z = a['at']
        if not any(math.dist((x, y), at[:2]) < 96 for _, at in named):
            out.append((f'({x:.0f}, {y:.0f}) {a["labels"][0]}', x, y, z))
    return out


def check_map(world, stem, data, scene, reserve, limit, studio=None, open_air_maps=()):
    floors = Floors(data)
    open_air = any(f[3] for f in floors.faces)
    listed = stem + '.blv' in open_air_maps
    findings = []

    def add(who, rule, text, **extra):
        findings.append(dict({'map': stem, 'who': who, 'rule': rule, 'text': text, 'kept': KEPT.get((stem, who))},
                             **extra))

    for who, mid, x, y, z, radius, flies, immobile, leash in bodies(world, scene, data, reserve):
        name = world.cell(mid, 1) if mid else 'spawn marker'
        where = f'{who} {name} at ({x:.0f}, {y:.0f}, {z:.0f})'
        hit = floors.under(x, y, z)
        if hit is None or hit[1]:
            near = ''
            if open_air:
                best = None
                for ring in range(64, 2049, 64):
                    for k in range(16):
                        q = floors.under(x + ring * math.cos(k * math.pi / 8), y + ring * math.sin(k * math.pi / 8),
                                         1e9)
                        if q and not q[1]:
                            best = (ring, q[0])
                            break
                    if best:
                        break
                near = (f'; the nearest floor is about {best[0]} away at {best[1]:.0f}' if best
                        else '; no floor within 2,048')
            add(who, 'post.void', where + (' stands on the safety floor (a sky face)' if hit
                                           else ' has no floor under it') + near, monster=mid, at=[x, y, z])
            continue
        if flies and (open_air or listed):
            if z - hit[0] > HOVER:
                add(who, 'flyer.high', f'{where} hangs {z - hit[0]:.0f} over its floor at {hit[0]:.0f} '
                                       f'(at most {HOVER:.0f})', monster=mid, at=[x, y, z])
            if who.startswith('actor') and not immobile and not (leash and 0 < float(leash) <= LEASH):
                add(who, 'flyer.unleashed', f'{where} flies with ' + (f'a leash of {leash}' if leash else 'no leash')
                    + f' (D-217: at most {LEASH:.0f})', monster=mid, at=[x, y, z])
        elif open_air and not flies:
            reach = min(radius, limit) + RIM
            over = 0
            for k in range(16):
                q = floors.under(x + reach * math.cos(k * math.pi / 8), y + reach * math.sin(k * math.pi / 8), z + STEP)
                if q is not None and q[1]:
                    over += 1
            if over:
                add(who, 'post.rim', f'{where} stands on the rim of its floor: {over} of 16 points {reach:.0f} round '
                                     'it lie over the void', monster=mid, at=[x, y, z])
    for label, x, y, z in arrival_points(world, stem, scene, studio or {}):
        who = 'arrival ' + label
        hit = floors.under(x, y, z)
        if hit is None or hit[1]:
            add(who, 'arrival.void', f'{who} at ({x:.0f}, {y:.0f}, {z:.0f}) '
                + ('lands on the safety floor (a sky face)' if hit else 'has no floor under it'), at=[x, y, z])
        elif open_air:
            void = void_distance(floors, x, y, z, int(EDGE))
            if void is not None and void < EDGE:
                add(who, 'arrival.edge', f'{who} at ({x:.0f}, {y:.0f}, {z:.0f}) stands {void} from the void '
                                         f'(at least {EDGE:.0f})', at=[x, y, z])
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--maps', nargs='*', help='map stems (default: every xeen_*.blv with a scene)')
    parser.add_argument('--assets', default=os.path.join(arrivals.ROOT, 'assets_dev'))
    parser.add_argument('--file', help='a built BLV to read in place of the installed one (one map in --maps)')
    parser.add_argument('--scene', help="that build's scene file")
    parser.add_argument('--studio', help="that build's <stem>.studio.yml (its arrivals by name)")
    parser.add_argument('--cache', default=os.path.join(arrivals.ROOT, 'output', 'xeen_fb', 'faces_cache'))
    parser.add_argument('--json', help='write the findings here')
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()
    assets = os.path.abspath(args.assets)
    maps_dir = os.path.join(assets, 'worlds', 'xeen', 'maps')
    stems = args.maps or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(maps_dir, 'xeen_*.blv'))
                                if os.path.exists(p[:-4] + '.scene.yml'))
    if args.file and len(stems) != 1:
        parser.error('--file needs exactly one map in --maps')
    world = arrivals.World(assets)
    limit = load_limit(assets)
    open_air_maps = (arrivals.load_yaml(os.path.join(assets, 'worlds', 'xeen', 'world.yml')) or {}).get('openAirMaps') or ()
    os.makedirs(args.cache, exist_ok=True)
    findings = []
    counted = 0
    for stem in stems:
        blv = args.file or os.path.join(maps_dir, stem + '.blv')
        scene_path = args.scene or os.path.join(maps_dir, stem + '.scene.yml')
        if not os.path.exists(blv) or not os.path.exists(scene_path):
            print(f'{stem}: no BLV or scene (skipped)')
            continue
        out = os.path.join(args.cache, f'{stem}.open_air.json')
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(blv):
            import subprocess
            subprocess.run([arrivals.OYMAP, 'export', blv, '--world', 'xeen', '--assets', assets, '--out', out],
                           check=True, capture_output=True, timeout=600)
        data = json.load(open(out))
        scene = arrivals.load_yaml(scene_path)
        reserve_path = os.path.join(assets, 'engine', 'rulesets', 'maw', 'maps', stem + '_zz_maw.scene.yml')
        reserve = arrivals.load_yaml(reserve_path) if os.path.exists(reserve_path) and not args.file else {}
        studio_path = args.studio or (None if args.file else os.path.join(maps_dir, stem + '.studio.yml'))
        studio = arrivals.load_yaml(studio_path) if studio_path and os.path.exists(studio_path) else {}
        found = check_map(world, stem, data, scene, reserve or {}, limit, studio or {}, open_air_maps)
        findings += found
        counted += 1
        errors = [f for f in found if not f['kept']]
        if errors or args.verbose:
            print(f'{stem}: {len(errors)} error(s), {len(found) - len(errors)} kept')
        for f in found:
            print(f"  {'kept ' if f['kept'] else 'error'} {f['rule']}: {f['text']}"
                  + (f" [{f['kept']}]" if f['kept'] else ''))
    if args.json:
        json.dump(findings, open(args.json, 'w'), indent=1)
    errors = [f for f in findings if not f['kept']]
    print(f'check_open_air: {counted} maps, {len(errors)} error(s), {len(findings) - len(errors)} kept')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
