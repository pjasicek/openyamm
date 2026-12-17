#!/usr/bin/env python3
"""Lane L8: write the draft bindings of the installed T families into rise_of_baa/bindings_draft.yml, between
"# >>> L8 <family>" / "# <<< L8 <family>" markers (rerunnable; other lanes' blocks stay as they are).

Each draft copies the base's installed binding (assets_dev/worlds/<w>/models/actors.yml: animation, clips, events,
look, attachments) and changes descriptor, monster ids, model (engine/models/rob_<family>.glb), skin, height and
radius (Rise of Baa 2.0 MonList, row = monster id - 1). Scale: the base's scale x the first tier's Rise of Baa height / the base
descriptor's MMerge MonList height (equal for batch 2, so its scales are the bases'; different in batch 3, e.g. the
dragons 487 against 400). Later tiers keep that scale with `scale_reference` to the first tier, as the bases do (the
rats' heights differ per tier: 77 / 107 / 59; the reference ratio comes from the sprites).

    bindings_l8.py <family> [...]"""
import copy
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[4]
DRAFT = REPO / 'level_generation/creatures/rise_of_baa/bindings_draft.yml'
MONLIST = REPO / 'reference/hotn_mods/rise_of_baa_2.0/Rise_of_Baa_v2_0/Data/Tables/MonList.txt'
MMERGE_MONLIST = REPO / 'reference/mmerge_data_forus/Data/Tables/MonList.txt'

FAMILIES = {
    'rat': {'base': ('mm6', 'BRat A'), 'project': 'rob_rat_claude', 'route': 'T on mm6_rat, collar removed',
            'tiers': [('Blackfang Rat', 727, 'rob_rat_a'), ('Blood Rat', 728, 'rob_rat_b'),
                      ('Plague Rat', 729, 'rob_rat_c')]},
    'ghoul': {'base': ('mm7', 'Ghoul A'), 'project': 'rob_ghoul_claude', 'route': 'T on mm7_m470',
              'script_clips': {'rise': 'Rise'},
              'tiers': [('Plague Ghoul', 745, 'rob_ghoul_a'), ('Rotting Ghoul', 746, 'rob_ghoul_b'),
                        ('Pestbringer Ghoul', 747, 'rob_ghoul_c')]},
    'monk': {'base': ('mm6', 'BMonk A'), 'project': 'rob_monk_claude', 'route': 'T on mm6_mnk1',
             'tiers': [('Monk of Baa', 781, 'rob_monk_a'), ('Penitent of Baa', 782, 'rob_monk_b'),
                       ('Flagellant of Baa', 783, 'rob_monk_c')]},
    'bat': {'base': ('mm6', 'BBat A'), 'project': 'rob_bat_claude',
            'route': 'T on mm6_bat; engine/models/rob_bat.cook.yml (back_faces: keep) installed beside the source',
            'tiers': [('Night Bat', 760, 'rob_bat_a'), ('Blood Bat', 761, 'rob_bat_b'),
                      ('Plague Bat', 762, 'rob_bat_c')]},
    'dire_wolf': {'base': ('mm8', 'Dire Wolf A'), 'project': 'rise_of_baa', 'route': 'no model of its own, MM8\'s wolf as it is',
                  'model': 'worlds/mm8/models/mm8_wolf.glb',
                  'status': 'No new model: Rise of Baa draws 910-912 with MM8\'s Dire Wolf A sprite (m513, no tint).',
                  'note': 'Open decision dire_wolf (composite viewer): bind as is (recommended) or a younger-looking T.',
                  'tiers': [('Dire Wolf Yearling', 910, 'wolf_a'), ('Dire Wolf Yearling (911)', 911, 'wolf_a'),
                            ('Dire Wolf Yearling (912)', 912, 'wolf_a')]},
    'corrupted_angel': {'base': ('mm7', 'Angel A'), 'project': 'rob_corrupted_angel_claude', 'route': 'T on mm7_m150',
                        'note': 'One Maestro set (xm1002w) for 658-660: one skin. No helmet attachment (Maestro: '
                                'bareheaded); the MM7 sword and shield stand in for his lightning whip and round shield.',
                        'attachments': [{'model': 'worlds/mm7/models/mm7_m150_sword.glb', 'node': 'Sword'},
                                        {'model': 'worlds/mm7/models/mm7_m150_shield.glb', 'node': 'Shield'}],
                        'tiers': [('Corrupted Angel', 658, 'rob_corrupted_angel_a'),
                                  ('Corrupted Angel (659)', 659, 'rob_corrupted_angel_a'),
                                  ('Corrupted Angel (660)', 660, 'rob_corrupted_angel_a')]},
    'skeleton': {'base': ('mm7', 'Skeleton Warrior A'), 'project': 'rob_skeleton_claude', 'route': 'T on mm7_m398',
                 'tiers': [('Blight Skeleton', 799, 'rob_skeleton_a'), ('Bone Knight', 800, 'rob_skeleton_b'),
                           ('Grave Knight', 801, 'rob_skeleton_c')]},
    'griffin': {'base': ('mm7', 'Griffin A'), 'project': 'rob_griffin_claude', 'route': 'T on mm7_m258',
                'tiers': [('Corrupted Griffin', 784, 'rob_griffin_a'), ('Razorclaw Griffin', 785, 'rob_griffin_b'),
                          ('Fallen Griffin', 786, 'rob_griffin_c')]},
    'harpy': {'base': ('mm7', 'Harpy A'), 'project': 'rob_harpy_claude', 'route': 'T on mm7_m262',
              'tiers': [('Plague Harpy', 787, 'rob_harpy_a'), ('Carrion Harpy', 788, 'rob_harpy_b'),
                        ('Evil Harpy', 789, 'rob_harpy_c')]},
    'roc': {'base': ('mm7', 'Roc A'), 'project': 'rob_roc_claude', 'route': 'T on mm7_m390',
            'tiers': [('Carrion Roc', 793, 'rob_roc_a'), ('Corrupted Roc', 794, 'rob_roc_b'),
                      ('Fallen Roc', 795, 'rob_roc_c')]},
    'hydra': {'base': ('mm7', 'Hydra A'), 'project': 'rob_hydra_claude', 'route': 'T on mm7_m266',
              'tiers': [('Plague Hydra', 790, 'rob_hydra_a'), ('Rotting Hydra', 791, 'rob_hydra_b'),
                        ('Doom Hydra', 792, 'rob_hydra_c')]},
    'djinn': {'base': ('mm6', 'BGenie A'), 'project': 'rob_djinn_claude', 'route': 'T on mm6_djn',
              'tiers': [('Corrupted Djinn', 766, 'rob_djinn_a'), ('Withered Djinn', 767, 'rob_djinn_b'),
                        ('Fallen Djinn', 768, 'rob_djinn_c')]},
    'titan': {'base': ('mm7', 'Titan A'), 'project': 'rob_titan_claude', 'route': 'T on mm7_m414',
              'attachments': [{'model': 'engine/models/rob_titan_sword.glb', 'node': 'Sword'}],
              'note': 'The sword is rob_titan_sword.glb, the MM7 titan\'s sword with an emissive blade (ORCHESTRATOR.md §5).',
              'tiers': [('Corrupted Titan', 757, 'rob_titan_a'), ('Fallen Titan', 758, 'rob_titan_b'),
                        ('Doom Titan', 759, 'rob_titan_c')]},
    'drake': {'base': ('mm8', 'Wyvern A'), 'project': 'rob_drake_claude', 'route': 'T on mm8_m560',
              'tiers': [('Plague Drake', 751, 'rob_drake_a'), ('Venom Drake', 752, 'rob_drake_b'),
                        ('Black Drake', 753, 'rob_drake_c')]},
    'dragon': {'base': ('mm7', 'ADragon A'), 'project': 'rob_dragon_claude', 'route': 'T on mm7_m182',
               'tiers': [('Venom Dragon', 748, 'rob_dragon_a'), ('Frost Dragon', 749, 'rob_dragon_b'),
                         ('Inferno Dragon', 750, 'rob_dragon_c'), ('Rotting Dragon', 754, 'rob_dragon_d'),
                         ('Void Dragon', 755, 'rob_dragon_e'), ('Ashen Dragon', 756, 'rob_dragon_f')]},
    'earth_elemental': {'base': ('mm8', 'Earth Elemental A'), 'project': 'rob_earth_elemental_claude',
                        'route': 'T on mm8_m504',
                        'tiers': [('Cracked Elemental', 814, 'rob_earth_elemental_a'),
                                  ('Blight Terra Elemental', 815, 'rob_earth_elemental_b'),
                                  ('Magma Elemental', 816, 'rob_earth_elemental_c')]},
    'serpentfly': {'base': ('mm9', 'MM9 Dragonfly A'), 'project': 'rob_serpentfly_claude',
                   'route': 'T on a copy of mm9_dfly (user, 2026-12-10)',
                   'scale': 100.0,
                   'scale_note': 'scale 100.0 kept (MM9 Dragonfly A\'s): Rise of Baa\'s rows are MM7\'s dragonfly rows, '
                                 'height 20 / 30 / 50, which is not a body height (100 x 20 / 92 would draw it a fifth '
                                 'of MM9\'s size); check the size in game',
                   'note': 'A copy of MM9\'s dragonfly installed as an engine model: no dependency on the MM9 world. '
                           'The binding is MM9 Dragonfly A\'s (sockets, mouth release, script clips).',
                   'tiers': [('Serpentfly', 724, 'rob_serpentfly_a'), ('Venom Serpentfly', 725, 'rob_serpentfly_b'),
                             ('Plague Serpentfly', 726, 'rob_serpentfly_c')]},
    'storm_elemental': {'base': ('mm6', 'BGenie A'), 'project': 'rob_storm_elemental_claude',
                        'route': 'T on mm6_djn (user, 2026-12-10)',
                        'tiers': [('Whispering Elemental', 817, 'rob_storm_elemental_a'),
                                  ('Tempest Elemental', 818, 'rob_storm_elemental_b'),
                                  ('Storm Elemental', 819, 'rob_storm_elemental_c')]},
    'zombie': {'base': ('mm7', 'Zombie A'), 'project': 'rob_zombie_claude', 'route': 'T on mm7_m438',
               'script_clips': {'rise': 'Rise'},
               'note': 'A/B: the held forearm is the base\'s attachment, kept as a placeholder (Maestro: A '
                       'empty-handed, B a cleaver); the clips hold the fist closed. Plague Zombie (774, V: parts and '
                       'repaint, user 2026-12-10) is its own model, engine/models/rob_plague_zombie.glb (same rig and '
                       'clip names; helmet, boot, shirt shell, restored right forearm and hand, right-handed Attack), '
                       'with the pickaxe on Sword_R (a joint under B_R_Hand) and no forearm.',
               'tiers': [('Infected Dead', 772, 'rob_zombie_a'), ('Putrid Walker', 773, 'rob_zombie_b'),
                         ('Plague Zombie', 774, 'rob_zombie_c',
                          {'model': 'engine/models/rob_plague_zombie.glb',
                           'attachments': [{'model': 'engine/models/rob_plague_zombie_pickaxe.glb',
                                            'node': 'Sword_R'}]})]},
}


def monlist():
    rows = {}
    for line in MONLIST.read_text(errors='replace').splitlines()[1:]:
        f = line.split('\t')
        if len(f) > 3 and f[0].strip().isdigit():
            rows[int(f[0]) + 1] = (int(f[1]), int(f[2]), int(f[3]), f[13])
    return rows


def mmerge_height(name):
    for line in MMERGE_MONLIST.read_text(errors='replace').splitlines()[1:]:
        f = line.split('\t')
        if len(f) > 13 and f[13].strip() == name:
            return int(f[1])
    raise SystemExit(f'{name}: not in the MMerge MonList')


def base_binding(world, descriptor):
    data = yaml.safe_load((REPO / f'assets_dev/worlds/{world}/models/actors.yml').read_text())
    entries = data if isinstance(data, list) else next(v for v in data.values() if isinstance(v, list))
    return next(e for e in entries if isinstance(e, dict) and e.get('descriptor') == descriptor)


def block(fam, spec, rows):
    base = base_binding(*spec['base'])
    out = []
    first = None
    first_h = rows[spec['tiers'][0][1]][0]
    if 'scale' in spec:
        scale, scale_note = spec['scale'], spec['scale_note']
    else:
        base_h = mmerge_height(spec['base'][1])
        scale = round(base['scale'] * first_h / base_h, 4)
        scale_note = (f'scale {base["scale"]} unchanged (Rise of Baa height {first_h} = the base row\'s)'
                      if first_h == base_h else
                      f'scale {base["scale"]} x {first_h} / {base_h} (Rise of Baa height / the base row\'s) = {scale}')
    for name, mid, skin, *extra in spec['tiers']:
        tier = extra[0] if extra else {}  # per-tier overrides: model, attachments (the Plague Zombie's own model)
        h, r, v, mon = rows[mid]
        e = {'descriptor': name, 'monster_ids': [mid],
             'model': tier.get('model', spec.get('model', f'engine/models/rob_{fam}.glb')), 'scale': scale}
        if first:
            e['scale_reference'] = first
        for key in ('yaw_offset', 'animation', 'clips'):
            if key in base:
                e[key] = copy.deepcopy(base[key])
        e['height'] = h
        e['radius'] = r
        if spec.get('script_clips') or base.get('script_clips'):
            e['script_clips'] = {**(base.get('script_clips') or {}), **(spec.get('script_clips') or {})}
        e['skin'] = skin
        if 'attachments' in tier:
            e['attachments'] = copy.deepcopy(tier['attachments'])
        elif spec.get('attachments') or base.get('attachments'):
            e['attachments'] = copy.deepcopy(spec.get('attachments') or base['attachments'])
        out.append((e, f'{mon}: height {h}, radius {r}, velocity {v}'))
        first = first or name
    lines = [f'# >>> L8 {fam}',
             f'# --- Rise of Baa {", ".join(t[0] for t in spec["tiers"])} (lane L8, {spec["route"]}; project',
             f'#     level_generation/creatures/{spec["project"]}/). ' + spec.get('status', 'Installed 2026-12-10 (user: '
             f'"Approve, install T families"): assets_source/engine/models/rob_{fam}.glb.'),
             f'# Base binding: {spec["base"][1]} (assets_dev/worlds/{spec["base"][0]}/models/actors.yml); '
             f'{scale_note}.']
    if spec.get('note'):
        lines.append(f'# {spec["note"]}')
    for e, why in out:
        lines.append(f'# MonList {why}')
        lines.append(yaml.safe_dump([e], sort_keys=False, width=120).rstrip())
    lines.append(f'# <<< L8 {fam}')
    return '\n'.join(lines) + '\n'


def main():
    rows = monlist()
    text = DRAFT.read_text()
    for fam in sys.argv[1:]:
        new = block(fam, FAMILIES[fam], rows)
        start, end = f'# >>> L8 {fam}', f'# <<< L8 {fam}\n'
        if start in text:
            i = text.index(start)
            j = text.index(end, i) + len(end)
            text = text[:i] + new + text[j:]
        else:
            text = text.rstrip('\n') + '\n\n' + new
        print('BINDING', fam, len(FAMILIES[fam]['tiers']), 'descriptors')
    DRAFT.write_text(text)
    yaml.safe_load(DRAFT.read_text())
    print('WROTE', DRAFT)


if __name__ == '__main__':
    main()
