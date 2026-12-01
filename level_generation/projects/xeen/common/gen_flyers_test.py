#!/usr/bin/env python3
"""Writes an open-air map's L4 playtest_flyers.yml and judges its run (D-217, 2026-11-30: flyers stay near the
floors).

    python3 level_generation/projects/xeen/common/gen_flyers_test.py <map key> [--build DIR] [--level N] [--check]
    python3 level_generation/projects/xeen/common/gen_flyers_test.py <map key> [--build DIR] --judge <scenario log>

Reads the map's fresh build (default output/studio_cal/<key>/build: xeen_<key>.blv and .scene.yml) and writes
devdocs/xeen/briefs/<key>/L4/playtest_flyers.yml: for every group of placed flyers (monster_data's Fly column Y; by
the scene's group number) an immortal party that does not attack stands on a floor about 1,500 from the group for
40 s, then on a floor 6,000 or more away for 40 s. Each second every flyer of the group must be alive and reports
where it is (`actor_visible.report_state`: an ACTOR line in the run's log). After the 40 s away every flyer must be
within its leash + 256 of its post and no lower than its post's floor - 128.

`--judge` reads those ACTOR lines from the run's log and applies D-217's measure to every sample: the flyer no more
than 1,664 (plan) from the nearest walkable floor of the build, no lower than its post's floor - 128 and no higher than
its post's floor + 1,024. It prints the worst sample of each flyer and exits 1 on any sample outside the band. (The
scenario language has no assertion for the nearest floor or for a height's upper bound, so the run and the judge
together are the playtest.) `--check` writes nothing and exits 1 when the file would change.
A map without placed flyers gets no file (an old one is reported, not removed).
"""
import argparse
import json
import math
import os
import subprocess
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'xeen'))
import check_arrivals as arrivals  # noqa: E402
import check_open_air as open_air  # noqa: E402

NEAR, FAR, SECONDS = 1500, 6000, 40
SLACK_END, BELOW, ABOVE, FLOOR_REACH = 256, 128, 1024, 1664


def party(level):
    return {'gold': 0, 'food': 20, 'members': [
        {'name': name, 'class': cls, 'level': level, 'skills': [], 'equipment': {}}
        for name, cls in (('Brokk', 'Knight'), ('Hild', 'Cleric'), ('Ivar', 'Archer'), ('Sefa', 'Sorcerer'))]}


def stand(floors, middle, z, radius, taken=()):
    """A point on a real floor about `radius` from `middle` (plan), the one with the most floor round it."""
    best = None
    for r in [radius + d for d in (0, -64, 64, -128, 128, -256, 256, -384, -512)]:
        for k in range(48):
            x = middle[0] + r * math.cos(k * math.pi / 24)
            y = middle[1] + r * math.sin(k * math.pi / 24)
            hit = floors.under(x, y, 1e9)
            if hit is None or hit[1] or abs(hit[0] - z) > 1024:
                continue
            void = open_air.void_distance(floors, x, y, hit[0], 512) or 544
            if any(math.dist((x, y), t[:2]) < 64 for t in taken):
                continue
            if best is None or void > best[0]:
                best = (void, x, y, hit[0])
        if best and best[0] >= 192:
            break
    return best and (int(round(best[1])), int(round(best[2])), int(round(best[3])))


def far_point(floors, middle, candidates):
    """A real-floor point FAR or more from the group: the nearest such candidate, else a scan."""
    ranked = sorted((math.dist(c[:2], middle), c) for c in candidates if math.dist(c[:2], middle) >= FAR)
    for _, c in ranked:
        hit = floors.under(c[0], c[1], c[2] + 56)
        if hit and not hit[1]:
            return int(c[0]), int(c[1]), int(round(hit[0]))
    for r in range(FAR, FAR * 4, 512):
        for k in range(48):
            x, y = middle[0] + r * math.cos(k * math.pi / 24), middle[1] + r * math.sin(k * math.pi / 24)
            hit = floors.under(x, y, 1e9)
            if hit and not hit[1] and (open_air.void_distance(floors, x, y, hit[0], 256) or 512) >= 192:
                return int(x), int(y), int(round(hit[0]))
    return None


def floor_distance(floors, x, y, limit=4096):
    """The plan distance from (x, y) to the nearest real floor (0 over one), or None beyond `limit`."""
    hit = floors.under(x, y, 1e9)
    if hit and not hit[1]:
        return 0
    for ring in range(64, limit + 1, 64):
        for k in range(32):
            q = floors.under(x + ring * math.cos(k * math.pi / 16), y + ring * math.sin(k * math.pi / 16), 1e9)
            if q and not q[1]:
                return ring
    return None


def judge(key, log, floors, groups, world):
    import re
    line = re.compile(r'^ACTOR index=(\d+) .*? dead=(\w+) .*?position=(-?[\d.]+),(-?[\d.]+),(-?[\d.]+)')
    posts = {}
    for (group, mid), members in groups.items():
        for a in members:
            p = a['position']
            floor = floors.under(float(p['x']), float(p['y']), float(p['z']) + 56)[0]
            posts[int(a['actor_index'])] = (world.cell(mid, 1), group, float(p['x']), float(p['y']), floor)
    worst, samples, faults = {}, 0, 0
    for text in open(log, errors='replace'):
        m = line.match(text)
        if not m or int(m.group(1)) not in posts:
            continue
        index = int(m.group(1))
        x, y, z = float(m.group(3)), float(m.group(4)), float(m.group(5))
        name, group, px, py, floor = posts[index]
        reach = floor_distance(floors, x, y)
        samples += 1
        bad = reach is None or reach > FLOOR_REACH or z < floor - BELOW or z > floor + ABOVE
        faults += bad
        w = worst.setdefault(index, {'reach': 0, 'low': 0.0, 'high': 0.0, 'post': 0.0, 'bad': 0})
        w['reach'] = max(w['reach'], 9999 if reach is None else reach)
        w['low'] = min(w['low'], z - floor)
        w['high'] = max(w['high'], z - floor)
        w['post'] = max(w['post'], math.hypot(x - px, y - py))
        w['bad'] += bad
    for index in sorted(worst):
        w = worst[index]
        name, group = posts[index][0], posts[index][1]
        print(f"{'FAIL' if w['bad'] else 'ok  '} actor {index} {name} (group {group}): farthest from a floor "
              f"{w['reach']}, height over its post's floor {w['low']:.0f} to {w['high']:+.0f}, farthest from its post "
              f"{w['post']:.0f}" + (f"; {w['bad']} samples outside the band" if w['bad'] else ''))
    missing = sorted(set(posts) - set(worst))
    if missing:
        print(f'{key}: no sample of actors {missing}')
    print(f'{key}: flyers judged: {samples} samples of {len(worst)} flyers, {faults} outside D-217\'s band '
          f'(floor within {FLOOR_REACH}, height {-BELOW} to +{ABOVE})')
    return 1 if faults or missing or not samples else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('key')
    parser.add_argument('--build')
    parser.add_argument('--assets', default=os.path.join(ROOT, 'assets_dev'))
    parser.add_argument('--level', type=int, default=55)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--judge', help="a run's log of playtest_flyers.yml: D-217's measure on every sample")
    parser.add_argument('--installed', action='store_true',
                        help="judge against the installed map (the asset root's maps), not a build folder")
    parser.add_argument('--export', help='where the map export goes (default: beside the build)')
    args = parser.parse_args()
    key, stem = args.key, 'xeen_' + args.key
    build = args.build or os.path.join(ROOT, 'output', 'studio_cal', key, 'build')
    if args.installed:
        build = os.path.join(args.assets, 'worlds', 'xeen', 'maps')
    blv, scene_path = os.path.join(build, stem + '.blv'), os.path.join(build, stem + '.scene.yml')
    out = args.export or os.path.join(build, stem + '.flyers_export.json')
    if args.installed and not args.export:
        raise SystemExit('--installed needs --export <file> (nothing is written beside the installed map)')
    subprocess.run([arrivals.OYMAP, 'export', blv, '--world', 'xeen', '--assets', args.assets, '--out', out],
                   check=True, capture_output=True, timeout=600)
    floors = open_air.Floors(json.load(open(out)))
    scene = arrivals.load_yaml(scene_path)
    world = arrivals.World(args.assets)
    groups = {}
    for a in scene['initial_state'].get('actors') or []:
        mid = int(a.get('monster_info_id') or 0)
        if not mid or not world.cell(mid, 9).upper().startswith('Y') or a.get('immobile'):
            continue
        if a.get('attributes', 0) & 0x00010000:        # hidden at the start: staged by a script
            continue
        groups.setdefault((int(a.get('group') or 0), mid), []).append(a)
    target = os.path.join(ROOT, 'devdocs', 'xeen', 'briefs', key, 'L4', 'playtest_flyers.yml')
    if args.judge:
        return judge(key, args.judge, floors, groups, world)
    if not groups:
        print(f'{key}: no placed flyers' + (f'; {target} is left over' if os.path.exists(target) else ''))
        return 0
    start = (scene.get('party_start_points') or [{}])[0].get('position') or [0, 0, 0]
    candidates = [tuple(float(v) for v in start)]
    for members in groups.values():
        p = members[0]['position']
        candidates.append((float(p['x']), float(p['y']), float(p['z'])))
    steps = [{'new_game_flow': {'start_map': stem + '.blv', 'party': party(args.level)}},
             {'setup_shortcut': {'kind': 'immortal', 'value': True}},
             {'play_lua': {'source': 'wait(2); close()'}}, {'assert': {'map': stem + '.blv'}}]
    taken = []
    for (group, mid), members in sorted(groups.items()):
        posts = [(float(a['position']['x']), float(a['position']['y']), float(a['position']['z'])) for a in members]
        middle = (sum(p[0] for p in posts) / len(posts), sum(p[1] for p in posts) / len(posts))
        spread = max(math.dist(p[:2], middle) for p in posts)
        leash = max(float(a.get('leash_radius') or 0) for a in members)
        floor = min(floors.under(p[0], p[1], p[2] + 56)[0] for p in posts)
        near = stand(floors, middle, floor, NEAR, taken)
        far = far_point(floors, middle, candidates)
        name = world.cell(mid, 1)
        if near is None or far is None:
            raise SystemExit(f'{key}: no floor to stand on {NEAR} from group {group} ({name}) or {FAR} away')
        taken.append(near)
        sample = [{'assert': {'actor_visible': {'actor_index': int(a['actor_index']), 'dead': False,
                                                 'report_state': True}}} for a in members]
        each = [{'assert': {'actor_visible': {
            'actor_index': int(a['actor_index']), 'dead': False,
            'near': {'x': int(p[0]), 'y': int(p[1]), 'max_distance': int(leash + SLACK_END),
                     'min_z': int(round(floors.under(p[0], p[1], p[2] + 56)[0] - BELOW))}}}}
                for a, p in zip(members, posts)]
        yaw = int(math.degrees(math.atan2(middle[1] - near[1], middle[0] - near[0])))
        steps.append({'note': f'Group {group}: {len(members)} {name} (leash {leash:.0f}). The party stands {NEAR} from '
                              f'them for {SECONDS} s; each second every one of them lives and reports its place.'})
        steps.append({'set_pose': {'map': stem + '.blv', 'x': near[0], 'y': near[1], 'z': near[2] + 8,
                                   'yaw_degrees': yaw, 'pitch': 0}})
        for _ in range(SECONDS):
            steps += [{'advance_runtime': {'seconds': 1.0}}] + sample
        steps.append({'note': f'{FAR} or more away for {SECONDS} s: they come back to their posts (each within '
                              f'{leash + SLACK_END:.0f} of its own at the end).'})
        steps.append({'set_pose': {'map': stem + '.blv', 'x': far[0], 'y': far[1], 'z': far[2] + 8,
                                   'yaw_degrees': 0, 'pitch': 0}})
        for _ in range(SECONDS):
            steps += [{'advance_runtime': {'seconds': 1.0}}] + sample
        steps += each
    total = sum(len(m) for m in groups.values())
    data = {'id': f'xeen.{key}.l4.flyers',
            'title': f'{stem}: its {total} placed flyers in {len(groups)} groups keep near the floors with the party '
                     f'{NEAR} away and {FAR} away (D-217)',
            'world': 'xeen', 'mode': 'faithful', 'steps': steps}
    text = ('# Flyers stay near the floors (D-217): leashed, never far out over the void, never under their floor.\n'
            '# Written by level_generation/projects/xeen/common/gen_flyers_test.py from the build; run with --world xeen '
            f'--map {stem}.blv.\n' + yaml.safe_dump(data, sort_keys=False, width=120, allow_unicode=True))
    if args.check:
        same = os.path.exists(target) and open(target).read() == text
        print(f'{key}: playtest_flyers.yml ' + ('is current' if same else 'would change'))
        return 0 if same else 1
    open(target, 'w').write(text)
    print(f'{key}: playtest_flyers.yml: {total} flyers in {len(groups)} groups, {len(steps)} steps')
    return 0


if __name__ == '__main__':
    sys.exit(main())
