#!/usr/bin/env python3
"""Kore stand-in bindings (lane C, lanes/C.md section 6.4). Every monster row of Kore's monsters.yml whose own body is
not installed yet gets a binding here, so it has a body in the game. Writes binding.yml (the fragment lane W's build
merges; a creature project's own binding of the same descriptor replaces it once its model is installed),
STANDINS.md (every stand-in, by row) and the "Stand-ins" section of lanes/C_STATE.md between its markers.

What a row wears:
- `body.from` mm6, mm7 or mm8: the binding of `body.descriptor` (a boss without its own takes its family's), model
  path unchanged, scale times the body's `scale_x` (a boss's own `scale_x` when it has one).
- anything else (new bodies, new meshes, copies from MM9, Xeen or Hesper): the binding of "<borrow> A", scaled so
  its bind pose is the row's height. Never a model of MM9, Xeen or Hesper.
- a source binding with `scale_reference` (sized by its sprite, which a Kore row has not): scaled to the row's height.
- rows whose body is the unseen box (kr_breakable_actor.glb, line C-01): none. That file is their stand-in.
The scale is for size 1: lane W's build multiplies it by the row's `size`, as it does for every binding.
Every stand-in gets `animation.cast` when its source has none (the build refuses a caster without it).

Run after every install of a Kore body, then `python3 level_generation/projects/web_world2/kore/build.py`.

    python3 level_generation/creatures/kr_standins/make_binding.py [--root <asset root>]

The asset root holds the installed Kore models: assets_dev once worlds/kore/world.yml is there (lane E's mount
switch, PLAN.md rule 9), output/kore/root before it.
"""
import argparse
import copy
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/creatures/kr_shared'))
from glb_info import bind_pose_height_range  # noqa: E402

KORE = REPO / 'level_generation/projects/web_world2/kore'
MONSTERS = KORE / 'baseline/combat/monsters.yml'
WORKLIST = KORE / 'lanes/C_WORKLIST.md'
STATE = KORE / 'lanes/C_STATE.md'
SOURCE_WORLDS = ('mm6', 'mm7', 'mm8')
UNSEEN_BOX = 'kr_breakable_actor.glb'
BEGIN, END = '<!-- standins:begin -->', '<!-- standins:end -->'
KEY_ORDER = ('descriptor', 'model', 'skin', 'scale', 'yaw_offset', 'z_offset', 'death_rate', 'death_effect',
             'animation', 'clips', 'script_clips', 'attachments')


def package_root(argument):
    if argument:
        return Path(argument).resolve()
    if (REPO / 'assets_dev/worlds/kore/world.yml').is_file():
        return REPO / 'assets_dev'
    return REPO / 'output/kore/root'


def source_bindings():
    """{descriptor: binding} of the MM6 to MM8 packages (their descriptors are unique across the three)."""
    out = {}
    for world in SOURCE_WORLDS:
        data = yaml.safe_load((REPO / f'assets_dev/worlds/{world}/models/actors.yml').read_text()) or {}
        for row in data.get('actors') or []:
            if row['descriptor'] in out:
                raise SystemExit(f"{row['descriptor']}: bound in two of {SOURCE_WORLDS}")
            out[row['descriptor']] = row
    return out


def worklist_lines():
    """{body file: work list line} from C_WORKLIST.md's tables."""
    out = {}
    for match in re.finditer(r'^\| (C-\d+) \| `(kr_[a-z0-9_]+\.glb)`', WORKLIST.read_text(), re.M):
        out.setdefault(match.group(2), match.group(1))
    return out


def rows(monsters):
    """Every row as a dict: id, descriptor, body, borrow, height."""
    out = []
    for key, family in (monsters.get('families') or {}).items():
        family_body = family.get('body') or {}
        for index, (letter, tier) in enumerate((family.get('tiers') or {}).items()):
            tier = tier or {}
            out.append({'id': tier.get('id') or family['block'] + index, 'family': key,
                        'descriptor': tier.get('descriptor') or f"{family['picture']} {letter}",
                        'body': {**family_body, **(tier.get('body') or {})}, 'borrow': family.get('borrow'),
                        'height': float(tier.get('height') or family.get('height') or 0)})
        for boss in family.get('bosses') or []:
            body = {**family_body, **(boss.get('body') or {})}
            if 'descriptor' not in (boss.get('body') or {}):
                body['descriptor'] = family_body.get('descriptor')
            if 'scale_x' not in (boss.get('body') or {}):
                body['scale_x'] = family_body.get('scale_x', 1.0)
            out.append({'id': boss['id'], 'family': key, 'descriptor': boss.get('descriptor') or boss['picture'],
                        'body': body, 'borrow': boss.get('borrow') or family.get('borrow'),
                        'height': float(boss.get('height') or family.get('height') or 0)})
    return out


def own_fragments():
    """{descriptor: (binding, fragment path)} of every Kore body project but this one."""
    out = {}
    for pattern in ('level_generation/creatures/kr_*/binding.yml', 'level_generation/props/kr_*/binding.yml'):
        for path in sorted(REPO.glob(pattern)):
            if path.parent == HERE:
                continue
            data = yaml.safe_load(path.read_text()) or []
            for row in (data.get('actors', []) if isinstance(data, dict) else data) or []:
                out[row['descriptor']] = (row, path.relative_to(REPO).as_posix())
    return out


def ordered(row):
    head = {key: row[key] for key in KEY_ORDER if key in row}
    return {**head, **{key: value for key, value in row.items() if key not in head}}


def stand_in(row, sources, heights):
    """(binding, source descriptor, how) for one row, or (None, None, reason)."""
    body = row['body']
    if body.get('file') == UNSEEN_BOX:
        return None, None, 'its body is the unseen box (C-01)'
    if body.get('from') in SOURCE_WORLDS:
        source_name = body.get('descriptor')
        factor = float(body.get('scale_x') or 1.0)
    else:
        source_name = f"{row['borrow']} A"
        factor = None
    base = sources.get(source_name)
    if base is None:
        return None, None, f'no binding {source_name!r} in {SOURCE_WORLDS}'
    binding = copy.deepcopy(base)
    binding['descriptor'] = row['descriptor']
    if factor is not None and 'scale_reference' not in binding:
        binding['scale'] = round(float(binding.get('scale', 100)) * factor, 4)
        how = f'x {factor:g}'
    else:
        model = binding['model']
        if model not in heights:
            heights[model] = bind_pose_height_range(REPO / 'assets_dev' / model)
        low, high = heights[model]
        binding['scale'] = round(row['height'] / (high - low), 4)
        how = f"to height {row['height']:g}" + (' (source sized by sprite)' if factor is not None else '')
    binding.pop('scale_reference', None)
    animation = binding.setdefault('animation', {})
    if not animation.get('cast'):
        clips = binding.get('clips') or {}
        animation['cast'] = clips.get('attack_ranged') or clips.get('attack_melee')
    return ordered(binding), source_name, how


def write_state(lines):
    text = STATE.read_text()
    if BEGIN not in text or END not in text:
        print(f'{STATE}: no stand-in markers; section not written')
        return
    head, rest = text.split(BEGIN, 1)
    _, tail = rest.split(END, 1)
    STATE.write_text(head + BEGIN + '\n' + '\n'.join(lines) + '\n' + END + tail)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--root', help='asset root holding the installed Kore models (default: see above)')
    args = parser.parse_args()
    root = package_root(args.root)
    monsters = yaml.safe_load(MONSTERS.read_text())
    sources = source_bindings()
    lines_by_file = worklist_lines()
    frags = own_fragments()
    heights = {}
    out, table, bound, missing = [], [], [], []
    for row in rows(monsters):
        own = frags.get(row['descriptor'])
        if own is not None and (root / own[0].get('model', '')).is_file():
            bound.append(row['descriptor'])
            continue
        binding, source_name, how = stand_in(row, sources, heights)
        line = lines_by_file.get(row['body'].get('file'), '?')
        if binding is None:
            missing.append((row, line, how))
            continue
        out.append(binding)
        table.append((row, line, source_name, binding, how))
    header = ('# GENERATED by make_binding.py (lane C stand-ins, lanes/C.md section 6.4; STANDINS.md and C_STATE.md '
              'list them). Do not edit.\n# A Kore body project that installs its own model for a descriptor replaces '
              'its stand-in on the next run.\n')
    (HERE / 'binding.yml').write_text(header + yaml.safe_dump({'actors': out}, sort_keys=False, width=120))

    md = ['# Kore stand-ins (generated by make_binding.py; do not edit)', '',
          f'Asset root: `{root.relative_to(REPO) if root.is_relative_to(REPO) else root}`. '
          f'{len(out)} rows wear a stand-in, {len(bound)} their own body, {len(missing)} none.', '',
          '| Row | Descriptor | Body (line) | Wears | Model | Scale (size 1) |', '| --- | --- | --- | --- | --- | --- |']
    for row, line, source_name, binding, how in table:
        md.append(f"| {row['id']} | {row['descriptor']} | `{row['body'].get('file')}` ({line}) | {source_name}, "
                  f"{how} | `{binding['model'].rsplit('/', 1)[-1]}` | {binding['scale']:g} |")
    for row, line, reason in missing:
        md.append(f"| {row['id']} | {row['descriptor']} | `{row['body'].get('file')}` ({line}) | none: {reason} | | |")
    (HERE / 'STANDINS.md').write_text('\n'.join(md) + '\n')

    # The state file: one line per body file, its descriptors and what they wear.
    groups = {}
    for row, line, source_name, binding, how in table:
        key = (line, row['body'].get('file'))
        groups.setdefault(key, []).append(f"{row['descriptor']} ({row['id']}): {source_name} "
                                          f"`{binding['model'].rsplit('/', 1)[-1]}` {how}")
    state = [f'{len(out)} rows wear a stand-in, {len(bound)} their own body, {len(missing)} none (generated by '
             '`level_generation/creatures/kr_standins/make_binding.py`; full table in '
             '`level_generation/creatures/kr_standins/STANDINS.md`).', '']
    for (line, body_file), items in sorted(groups.items(), key=lambda kv: (int(kv[0][0][2:]) if kv[0][0] != '?'
                                                                            else 999, kv[0][1])):
        state.append(f'- {line} `{body_file}`: ' + '; '.join(items))
    for row, line, reason in missing:
        state.append(f"- {line} `{row['body'].get('file')}`: {row['descriptor']} ({row['id']}) has no body: {reason}")
    write_state(state)
    print(f'root {root}: wrote {len(out)} stand-in bindings; {len(bound)} rows bound by their own projects; '
          f'{len(missing)} without a body')
    for row, line, reason in missing:
        print(f"  no body: {row['descriptor']} ({row['id']}): {reason}")


if __name__ == '__main__':
    main()
