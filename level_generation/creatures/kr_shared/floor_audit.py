#!/usr/bin/env python3
"""Floor audit of Kore's own bodies (lane C), on the shared rules of claude_shared/floor/README.md.

claude_shared/floor/floor_audit.py reads a world's actors.yml and monster_data.txt from assets_dev; Kore's package is
in the private root (output/kore/root, PLAN.md rule 9) until lane E's mount switch, so this reads them from there and
judges only bindings whose model is a Kore body (worlds/kore/models/kr_*.glb), posed from assets_source.

Hanging prop-actors (HANG below: `anchored` rows placed over the ground, the Hung Hive) are judged by their own rule:
the living clips keep the hang point (the model's lowest point at y = 0, the actor's placed height), the death clip
never goes under the ground the row hangs over (y = -hang), and the corpse rests on it.

    kr_shared/floor_audit.py [--root output/kore/root] [--match 'KR Pruner*'] [--json out.json]
"""
import argparse
import fnmatch
import json
from pathlib import Path
import sys

import yaml

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import floor_audit  # noqa: E402

# Descriptor -> hang height in world units (baseline/world/outdoor.yml: every Hung Hive at 512).
HANG = {'KR Hung Hive': 512.0}


def kore_flying(root, cell):
    path = root / 'worlds/kore/data_tables/monster_data.txt'
    rows = floor_audit.read_table(path)
    if cell == 'S':
        return {fields[2] for fields in rows if 'S' in fields[9].upper()}
    return {fields[2] for fields in rows if fields[9].upper().startswith(cell)}


def hang_result(actor, hang, absolute, relative):
    model = floor_audit.ModelFloor(REPO / 'assets_source' / actor['model'])
    scale = float(actor['scale'])
    clips = actor['clips']
    living = {clips[role] for role in floor_audit.LIVING_ROLES if role in clips} & set(model.model.clips)
    top = model.model.highest(clips['standing'], model.model.clip_times(clips['standing'])[0]) * scale
    tolerance = max(absolute, relative * top)
    living_low = min(min(model.lows(clip)) for clip in living) * scale
    dying = [low * scale for low in model.lows(clips['dying'])]
    dead = [low * scale for low in model.lows(clips['dead'])]
    problems = []
    if abs(living_low) > tolerance:
        problems.append(f'living lowest at {living_low:+.1f}, not at the hang point')
    if min(dying) < -hang - tolerance:
        problems.append(f'dying sinks to {min(dying) + hang:+.1f} under the ground')
    if abs(dead[-1] + hang) > tolerance:
        problems.append(f'corpse at {dead[-1] + hang:+.1f} from the ground')
    standing = [low * scale for low in model.lows(clips['standing'])]
    return {'descriptor': actor['descriptor'], 'model': actor['model'], 'kind': f'hangs {hang:g}',
            'scale': scale, 'tolerance': round(tolerance, 2), 'z_offset': 0.0, 'notes': [],
            'standing': [round(min(standing), 2), round(max(standing), 2)], 'walking': None,
            'living_lowest': round(living_low, 2), 'dead': round(dead[-1] + hang, 2),
            'dying_lowest': round(min(dying) + hang, 2), 'problems': problems}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--root', type=Path, default=REPO / 'output/kore/root')
    parser.add_argument('--match', help="descriptor glob, e.g. 'KR Pruner*'")
    parser.add_argument('--tolerance', type=float, default=2.5)
    parser.add_argument('--relative', type=float, default=0.01)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    actors = yaml.safe_load((args.root / 'worlds/kore/models/actors.yml').read_text())['actors']
    own = [a for a in actors if Path(a['model']).name.startswith('kr_') and a['model'].startswith('worlds/kore/')
           and (not args.match or fnmatch.fnmatch(a['descriptor'], args.match))]
    floor_audit.flying_descriptors = lambda world=None, cell='Y': kore_flying(args.root, cell)
    floor_audit.standing_sprite_scales = lambda world=None: {}
    hanging = [a for a in own if a['descriptor'] in HANG]
    rest = [a for a in own if a['descriptor'] not in HANG and 'kr_breakable_actor' not in a['model']]
    results = floor_audit.audit('kore', None, args.tolerance, args.relative, actors=rest) if rest else []
    results += [hang_result(a, HANG[a['descriptor']], args.tolerance, args.relative) for a in hanging]
    for result in results:
        walking = result['walking'] or result['standing']
        status = '; '.join(result['problems']) or 'ok'
        print(f"{result['descriptor'][:28]:28} {result['kind']:9} stand {result['standing'][0]:+7.1f}.."
              f"{result['standing'][1]:+7.1f}  walk {walking[0]:+7.1f}..{walking[1]:+7.1f}  living "
              f"{result['living_lowest']:+7.1f}  dead {result['dead'] if result['dead'] is not None else '-':>6}  "
              f"{status}")
    skipped = [a['descriptor'] for a in own if 'kr_breakable_actor' in a['model']]
    if skipped:
        print(f'not judged (the unseen box, nothing drawn): {len(skipped)} bindings')
    if args.json:
        args.json.write_text(json.dumps(results, indent=1) + '\n')
    failing = [r for r in results if r['problems']]
    print(f'\n{len(results)} Kore bindings, {len(failing)} with floor problems')
    return 1 if failing else 0


if __name__ == '__main__':
    sys.exit(main())
