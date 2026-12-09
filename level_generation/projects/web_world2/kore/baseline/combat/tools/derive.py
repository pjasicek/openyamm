#!/usr/bin/env python3
"""Kore baseline, lane C: derive every monster row's numbers, count the placement, check it against lanes W and S.

Reads ../monsters.yml and ../placement.yml, lane W's ../../world/dungeons.yml (doors) and, through hesper_xp.py,
Hesper's tables. Applies the rules of Hesper's world/tools/build_world.py (HP, XP, AC, damage dice, attack 2 at 0.7, bosses from their
elite), with the row maths imported from ../../../shared/planet_build.py. Writes, in this folder only:
  ROWS.md           every row with its numbers
  BODIES.md         every row's body as placed (radius x height after scale), its class in lane W's terms, whether it
                    is confined, and each dungeon room's largest roamer against that room's openings
  TOTALS.md         monsters and kill experience per map, by side, the comparison with Hesper (ruling 8), the rows
                    that stay and the rows that retire (K-15), both planets under MAW's formulas (K-29) and the deck
                    triggers that ask where a party is (K-30)
  maw_balance.yml   MAW map bands by Hesper's formula, the rows left out of a map's clearing and the fixtures' shares
  AMBUSH_TABLE.md   the 41 ambushes joined from lane W's spaces, placement.yml and ambushes.yml
Run: python3 tools/derive.py
"""
import collections
import csv
import math
import pathlib
import re
import sys

import yaml

sys.dont_write_bytecode = True      # no cache folder beside the tools
import hesper_xp  # noqa: E402
# The row maths both planets' generators use (lane W, production wave 0: imported, no longer copied here).
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'shared'))
from planet_build import clean_hp, curve_at, dice_for, level_hp  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent.parent
REPO = HERE.parents[5]
ENGINE_MONSTERS = REPO / 'assets_dev/engine/data_tables/monster_data.txt'
WORLD_DUNGEONS = HERE.parent / 'world' / 'dungeons.yml'
WORLD_OUTDOOR = HERE.parent / 'world' / 'outdoor.yml'
WORLD_BREAKABLES = HERE.parent / 'world' / 'breakables.yml'
QUIET_MARGIN = 2      # cells of margin over placement.yml's quiet distances (third pass)
TIER_LETTERS = 'ABCDEFGHIJK'
SCHOOLS = ['fire', 'air', 'water', 'earth', 'mind', 'spirit', 'body', 'light', 'dark', 'phys']
ALWAYS_MOUNTED = ('new', 'mm6', 'mm7', 'mm8')
# Lane W's body classes (world/dungeons.yml rules.body_classes): radius, height.
CLASSES = [('man', 60, 220), ('large', 120, 300), ('huge', 300, 500)]
# A body passes an opening that is at least 2 x radius + 64 wide and height + 16 high (lane C's margin; Hesper's
# lane PF kept bodies 8 under a 256 lintel and half a doorway wide).
MARGIN_W, MARGIN_H = 64, 16
# Lane S's Directive experience per stage (systems/progression.md section 2.1), millions.
DIRECTIVES = {'Kore': [0.65, 0.90, 3.20, 1.90], 'Hesper': [0.60, 1.00, 2.75, 0.90]}
STAGES = [('1. The Rind, D01-D03', ['kr_rind', 'kr_d01', 'kr_d02', 'kr_d03'], [('kreegfall', 0.5), ('d01', 1), ('d02', 1), ('d03', 1)]),
          ('2. Firstleaf, D04-D07', ['kr_firstleaf', 'kr_d04', 'kr_d05', 'kr_d06', 'kr_d07'],
           [('kreegfall', 0.5), ('d04', 1), ('d05', 1), ('d06', 1), ('d07', 1)]),
          ('3. Lastleaf, D08-D12', ['kr_lastleaf', 'kr_d08', 'kr_d09', 'kr_d10', 'kr_d11', 'kr_d12'],
           [('vharakesh', 1), ('d08', 1), ('d09', 1), ('d10', 1), ('d11', 1), ('d12', 1)]),
          ('4. The Sun Rail, Midsummer', ['kr_d13', 'kr_d14'], [('d13', 1), ('d14', 1)])]


# ---- MAW's formulas (ruling K-29), ported from the engine for a desk check of both planets ---------------------------
MAW_GOLDEN = REPO / 'devdocs/maw/data/balance_golden.csv'            # the balance model's output, by level
HESPER_MAW = REPO / 'assets_dev/engine/rulesets/maw/worlds/hesper/balance.yml'
MAW_SURCHARGE = 0.005                                               # game/rules/maw/MawExperienceCurve.h
MAW_MODES = [('Free progression, no banked levels', False, 0), ('Free progression, 100 levels banked', False, 100),
             ('Horizontal progression', True, 0)]


def maw_round(value):
    return math.floor(value + 0.5) if value >= 0 else -math.floor(-value + 0.5)


class MawCurve:
    """MawExperienceCurve: vanilla to level 100, then each level 0.5 % dearer than the last."""

    def __init__(self):
        self.table = [0.0, 0.0]
        for level in range(2, 2001):
            self.table.append(self.table[-1] + self.step(level - 1))

    @staticmethod
    def step(level):
        return 1000 * level * max(1 + (level - 100) * MAW_SURCHARGE, 1.0)

    def experience(self, level):
        if level <= 1:
            return 0.0
        whole = min(int(math.floor(level)), 2000)
        return self.table[whole] + (level - whole) * self.step(whole)

    def level(self, experience):
        if experience <= 0:
            return 1.0
        low, high = 1, 2000
        while low < high:                       # the highest level whose requirement does not exceed it
            middle = (low + high + 1) // 2
            if self.table[middle] <= experience:
                low = middle
            else:
                high = middle - 1
        return low + (experience - self.table[low]) / self.step(low)

    def bolstered(self, floor_level, levels):
        """mawBolsteredLevel: `levels` vanilla levels' worth of experience on top of MAW's curve at `floor_level`."""
        floor_level = max(floor_level, 0.0)
        if levels <= 0:
            return floor_level + levels
        top = floor_level + levels
        climb = 500 * (top * (top - 1) - floor_level * (floor_level - 1))
        return self.level(self.experience(floor_level) + climb)


def maw_health_curve():
    """A B row's health by level: MAW difficulty, a party of five (MawBalanceModel::monsterHealth, golden output)."""
    points = {}
    with MAW_GOLDEN.open() as handle:
        for line in csv.DictReader(handle):
            if line['config'] == 'maw' and line['party_count'] == '5':
                points[int(line['level'])] = float(line['monster_hp_b'])
    levels = sorted(points)

    def at(level):
        level = min(max(level, levels[0]), levels[-1])
        low = max(l for l in levels if l <= level)
        high = min(l for l in levels if l >= level)
        if low == high:
            return points[low]
        return points[low] + (level - low) / (high - low) * (points[high] - points[low])
    return at


def maw_family_b(table, by_picture, row_id):
    """mawMonsterFamily(...).row(2): the B row of a picture that ends in ' A', ' B' or ' C', else the row itself."""
    picture = table[row_id]['picture']
    if len(picture) >= 2 and picture[-2] == ' ' and picture[-1] in 'ABC':
        return by_picture.get(picture[:-1] + 'B', row_id), 'ABC'.index(picture[-1]) + 1
    return row_id, 0


def maw_map(table, counts, band, natives, multipliers, excluded, horizontal, banked, curve, health_at):
    """One map under MAW (resolveMawMonsterLevels, MawMonsterRules::resolveMonsterByRules, rewardMapProgress).

    table: every row of the world, id -> picture, level, hp. counts: id -> how many the map holds. natives: the
    map's encounter pictures. multipliers: the balance file's `bosses`. excluded: `completion_exclude` ids.
    """
    by_picture = {row['picture']: row_id for row_id, row in table.items()}
    low, mid, high = band
    mean = (low + mid + high) / 3
    native_rows = []
    for row_id in sorted(table):
        for picture in natives:
            if picture + ' B' == table[row_id]['picture']:
                native_rows.append(row_id)
    native_rows = sorted(native_rows[:3], key=lambda row_id: table[row_id]['level'])
    bolster = max(banked - 4, 0)
    levels = {}

    def level_of(row_id):
        if row_id in levels:
            return levels[row_id]
        base = table[row_id]['level']
        family, _ = maw_family_b(table, by_picture, row_id)
        family_level = table[family]['level']
        extra = (low - family_level) / 2 if family_level < low else (high - family_level) / 2 if family_level > high else 0
        adjust = 0.0
        for index, native in enumerate(native_rows):
            if family != native:
                continue
            slot = low if index == 0 else mid if index == 1 and len(native_rows) == 3 else high
            extra, adjust = slot - family_level, (mean - slot) * 1.5
        if horizontal:
            level = max(base * 2.5 + extra * 2.5 - 5 - (base - family_level) * 1.5 + adjust - 4, 5.0)
        else:
            level = curve.bolstered(bolster, base + extra)
        levels[row_id] = int(maw_round(max(level, 1.0)))
        return levels[row_id]

    result = collections.Counter()
    for row_id, number in counts.items():
        row = table[row_id]
        family, tier = maw_family_b(table, by_picture, row_id)
        level, family_level = level_of(row_id), level_of(family)
        ratio = 1.0 if tier == 2 or table[family]['hp'] <= 0 else min(max(row['hp'] / table[family]['hp'], 0.6), 1.8)
        health = health_at(max(1, family_level)) * ratio * multipliers.get(row_id, 1)
        health = max(1, maw_round(health / 10) * 10 if health > 1000 else maw_round(health))
        own = min(max(float(row['level']), level / 3), 100.0)
        experience = maw_round((own * 20 + own ** 1.8) * level / own) if own > 0 else 0
        result['bodies'] += number
        result['level'] += number * level
        result['health'] += number * health
        result['experience'] += number * experience
        result['paid'] += number * experience * health        # a member is paid experience x health / its own level's
        if row_id not in excluded:
            result['counted'] += number
            result['counted_level'] += number * level
    if result['counted']:
        clear = (level_of(native_rows[(len(native_rows) + 1) // 2 - 1]) if native_rows
                 else result['counted_level'] / result['counted'])
        result['clearing'] = math.ceil(result['counted'] ** 0.7 * (clear * 20 + clear ** 1.8) / 3 / 1000) * 1000
    result['levels'] = levels
    return result


def engine_rows():
    pictures, spells = set(), set()
    for line in ENGINE_MONSTERS.read_text(encoding='utf-8', errors='replace').splitlines():
        cells = line.split('\t')
        if cells and cells[0].isdigit():
            pictures.add(cells[2])
            for column in (25, 27):
                text = cells[column].strip('"') if len(cells) > column else ''
                if text and text != '0':
                    spells.add(text.split(',')[0].strip())
    return pictures, spells


def body_class(radius, height):
    for name, class_radius, class_height in CLASSES:
        if radius <= class_radius and height <= class_height:
            return name
    return 'over huge'


def million(value):
    return f'{value / 1e6:.2f} M'


def main():
    source = yaml.safe_load((HERE / 'monsters.yml').read_text())
    curves, themes = source['curves'], source['themes']
    pictures, spells = engine_rows()
    errors, rows, by_key, seen_ids, seen_pictures = [], [], {}, {}, set()

    def resist(level, settings):
        bases = {school: round(curve_at(curves['resist_base'], level)) for school in SCHOOLS}
        bases['phys'] = round(curve_at(curves['phys_base'], level))
        values = dict(themes.get(settings.get('theme'), {}))
        values.update(settings.get('resist') or {})
        cells = []
        for school in SCHOOLS:
            text = str(values.get(school, 'base'))
            cells.append('Imm' if text == 'Imm' else bases[school] if text == 'base'
                         else bases[school] + int(text[1:]) if text.startswith('+') else int(text))
        return cells

    def add(key, row_id, family_key, settings, boss, letter, where):
        if not source['id_base'] <= row_id < source['id_base'] + 1000:
            errors.append(f'{where}: id {row_id} outside the range')
        if row_id in seen_ids:
            errors.append(f'{where}: id {row_id} also {seen_ids[row_id]}')
        seen_ids[row_id] = where
        picture = settings['descriptor'] if 'descriptor' in settings else (
            settings['picture'] if boss else f"{settings['picture']} {letter}")
        if picture in seen_pictures:
            errors.append(f'{where}: descriptor {picture!r} used twice')
        seen_pictures.add(picture)
        # Ruling 7: `borrow` names an engine row (the merged MM6-MM8 table), which is always present.
        borrow = f"{settings['borrow']} {settings.get('look', letter if letter in 'ABC' else 'C')}"
        if borrow not in pictures:
            errors.append(f'{where}: no engine row wears {borrow!r}')
        body = settings.get('body') or {}
        if not str(body.get('file', '')).startswith('kr_'):
            errors.append(f'{where}: its body has no model file of Kore\'s own (body.file kr_*.glb)')
        level = int(settings['level'])
        if 'hp' in settings:
            hp = int(settings['hp'])
        elif boss:
            if not 2 <= settings.get('hp_x', 1) <= 4:
                errors.append(f'{where}: boss hp_x {settings.get("hp_x")}')
            hp = clean_hp(level_hp(settings['elite_level']) * settings['hp_x'])
        else:
            hp = clean_hp(level_hp(level) * settings.get('hp_x', 1))
        xp = round(level * (level + 10) * settings.get('xp_x', 1))
        armour = round(curve_at(curves['ac'], level) * settings.get('ac_x', 1))
        average = curve_at(curves['damage'], level) * settings.get('damage_x', 1)
        no_attack = settings.get('no_attack')
        damage = '-' if no_attack else settings.get('damage') or dice_for(average)
        attack2 = settings.get('attack2')
        attack2_text = ''
        if attack2:
            kind, dice, missile, chance = attack2
            if dice == 'curve':
                dice = dice_for(average * 0.7)
            attack2_text = f'{chance}% {kind} {dice}' + (f' ({missile})' if missile else '')
        cast = []
        for slot in ('spell', 'spell2'):
            if settings.get(slot):
                name, mastery, skill, chance = settings[slot]
                if name not in spells:
                    errors.append(f'{where}: spell {name!r} is not in the engine monster table')
                cast.append(f'{chance}% {name} {mastery}{skill}')
        shield = settings.get('shield') or {}
        shield_text = ''
        if 'shield_fraction' in shield:
            shield_text = f"{round(shield['shield_fraction'] * hp)} {shield['grade']}"
        elif 'shield' in shield:
            shield_text = f"{shield['shield']} {shield['grade']}"
        if shield.get('requires_link'):
            shield_text += ' (linked)'
        if shield.get('link'):
            shield_text = (shield_text + ' ' if shield_text else '') + 'link source'
        mods = []
        for modifier in settings.get('modifiers') or []:
            mods.append(modifier if isinstance(modifier, str) else next(iter(modifier)))
        size = float(settings.get('size', 1))
        stationary = settings.get('move') == 'Stationary'
        faction = settings.get('faction', '?')
        if faction in ('fixtures', 'banks'):
            confined = 'fixture'
        elif boss:
            confined = 'its arena' if key not in ('boss.white_hart',) else 'no (it roams its meadow)'
        elif stationary or 'anchored' in mods:
            confined = 'rooted'
        elif settings.get('behavior') == 'kore/koi':
            confined = 'leashed to its water'
        else:
            confined = 'no'
        row = {'key': key, 'id': row_id, 'family': family_key, 'name': settings['name'], 'descriptor': picture,
               'level': level, 'hp': hp, 'ac': armour, 'xp': xp, 'type': settings.get('type', 'Phys'),
               'damage': damage, 'average': 0 if no_attack else round(average), 'missile': settings.get('missile') or '',
               'attack2': attack2_text, 'spells': '; '.join(cast), 'bonus': settings.get('bonus') or '',
               'fly': settings.get('fly', '?'), 'move': settings.get('move', '?'),
               'speed': 0 if stationary else settings.get('speed', '?'),
               'height': round(settings.get('height', 0) * size), 'radius': round(settings.get('radius', 0) * size),
               'resist': resist(level, settings), 'shield': shield_text, 'modifiers': ', '.join(mods),
               'faction': faction, 'seed': '' if boss else settings.get('seed', ''),
               'boss': boss, 'behavior': settings.get('behavior', ''), 'body': body, 'confined': confined,
               'special': settings.get('special') or '', 'cut_with': settings.get('cut_with', ''),
               'stays': bool(settings.get('stays')), 'retires': settings.get('retires_with', ''),
               'tag': settings.get('tag', ''), 'shield_grade': shield.get('grade', ''),
               # its hit points as a share of a plain monster's of its level: MAW's multiplier for it (K-15, K-29)
               'share': hp / clean_hp(level_hp(level))}
        if settings.get('young_of') or settings.get('xp_x') == 0 or no_attack:
            row['seed'] = ''
        rows.append(row)
        by_key[key] = row

    for family_key, family in source['families'].items():
        base = {k: v for k, v in family.items() if k not in ('tiers', 'bosses', 'block', 'resist')}
        base['resist'] = family.get('resist') or {}
        tiers = family.get('tiers') or {}
        if not family.get('placed_only') and [letter for letter in 'ABC' if letter not in tiers]:
            errors.append(f'{family_key}: a spawnable family needs tiers A, B and C')
        for index, letter in enumerate(TIER_LETTERS):
            if letter not in tiers:
                continue
            settings = dict(base)
            settings.update({k: v for k, v in tiers[letter].items() if k != 'resist'})
            settings['resist'] = {**base['resist'], **(tiers[letter].get('resist') or {})}
            add(f'{family_key}.{letter}', family['block'] + index, family_key, settings, False, letter,
                f'{family_key} {letter}')
        elite = tiers.get('C', {}).get('level')
        for boss in family.get('bosses') or []:
            settings = dict(base)
            settings.update({k: v for k, v in boss.items() if k != 'resist'})
            settings['resist'] = {**base['resist'], **(boss.get('resist') or {})}
            settings.setdefault('elite_level', elite)
            for scale in ('hp_x', 'xp_x'):
                if scale not in boss:
                    settings.pop(scale, None)
            if not family['block'] <= boss['id'] <= family['block'] + 9:
                errors.append(f"{boss['key']}: id {boss['id']} outside its family's block")
            if 'seeds' in (boss.get('drops') or {}):
                errors.append(f"{boss['key']}: a boss gives no stat seed (lane S, cradles.md 2.1)")
            add(f"boss.{boss['key']}", boss['id'], family_key, settings, True, 'C', f"boss {boss['key']}")

    declared = {name: set(members) for name, members in source['factions'].items()}
    for family_key, family in source['families'].items():
        if family_key not in declared.get(family.get('faction'), set()):
            errors.append(f'{family_key}: missing from factions.{family.get("faction")}')

    # ---- ROWS.md ----------------------------------------------------------------------------------------------
    lines = ['# Kore: every monster row with its numbers',
             '',
             'Written by `tools/derive.py` from `monsters.yml`; do not edit. Damage is the average of one hit of '
             'attack 1 (the dice beside it). Resistances in the table order: fire, air, water, earth, mind, spirit, '
             'body, light, dark, physical. Body sizes are in BODIES.md.',
             '']
    groups = collections.OrderedDict()
    for row in rows:
        groups.setdefault(row['faction'], []).append(row)
    for faction, members in groups.items():
        lines += [f'## {faction.capitalize()}', '']
        if faction == 'fixtures':
            lines += ['Ruling K-15. Sensor posts, hung hives and hung seed pods **stay rows**: each carries lane W\'s '
                      'fault tag and a KoreTag shield, one point that takes nothing from spells, so a spell that '
                      'strikes the whole map cannot break them; blows, arrows and blasters do. The eleven kinds from '
                      'Thin Hedge Panel to Glasshouse Pane **stand in for structures and retire with W-9**: they are '
                      'in slice 0 and slice 1 only. The decanting banks (above) stay rows too.', '']
        lines += ['| Id | Name | L | HP | AC | XP | Attack 1 | Avg | Attack 2 | Spells | Bonus | Fly | Speed | '
                  'Resistances | Shield | Modifiers | Seed |',
                  '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- '
                  '| --- |']
        for row in members:
            attack = f"{row['type']} {row['damage']}" + (f" ({row['missile']})" if row['missile'] else '')
            name = ('**' + row['name'] + '**') if row['boss'] else row['name']
            lines.append(f"| {row['id']} | {name} | {row['level']} | {row['hp']} | {row['ac']} | {row['xp']} | "
                         f"{attack} | {row['average']} | {row['attack2']} | {row['spells']} | {row['bonus']} | "
                         f"{row['fly']} | {row['speed']} | "
                         f"{' '.join(str(v) for v in row['resist'])} | {row['shield']} | {row['modifiers']} | "
                         f"{row['seed']} |")
        lines.append('')
    (HERE / 'ROWS.md').write_text('\n'.join(lines))

    # ---- placement ----------------------------------------------------------------------------------------------
    placement = yaml.safe_load((HERE / 'placement.yml').read_text())
    family_by_picture = {family['picture']: key for key, family in source['families'].items()}
    totals = collections.OrderedDict()
    band_lines = []
    where_placed = collections.defaultdict(set)       # row key -> map keys
    maw_counts = collections.OrderedDict()            # map key -> row id -> how many (placed and spawned)
    maw_bands, maw_natives = {}, {}
    room_bodies = collections.OrderedDict()           # (map, room) -> [row]
    for map_key, entry in placement['maps'].items():
        count = collections.Counter()
        maw_counts[map_key] = collections.Counter()
        slots = {slot['slot']: slot for slot in entry.get('slots', [])}
        for slot in slots.values():
            if slot['family'] not in family_by_picture:
                errors.append(f"{map_key}: slot family {slot['family']!r} is no family picture")
        ids = set()
        for area in entry.get('areas', []) + entry.get('rooms', []):
            room = area.get('room')
            for group in area.get('groups') or []:
                if group['id'] in ids:
                    errors.append(f"{map_key}: group id {group['id']} twice")
                ids.add(group['id'])
                if 'spawn' in group:
                    slot = slots.get(group['spawn']['slot'])
                    if slot is None:
                        errors.append(f"{group['id']}: no slot {group['spawn']['slot']}")
                        continue
                    family_key = family_by_picture[slot['family']]
                    each = sum(slot['count']) / 2 * group['spawn']['markers']
                    count['markers'] += group['spawn']['markers']
                    count['spawned'] += each
                    count['xp'] += each * by_key[f'{family_key}.B']['xp']
                    maw_counts[map_key][by_key[f'{family_key}.B']['id']] += each
                    count['side:' + source['families'][family_key]['faction']] += each
                    for letter in 'ABC':
                        where_placed[f'{family_key}.{letter}'].add(map_key)
                        if room:
                            room_bodies.setdefault((map_key, room), []).append(by_key[f'{family_key}.{letter}'])
                    continue
                for who, number in (group.get('who') or {}).items():
                    row = by_key.get(who)
                    if row is None:
                        errors.append(f"{group['id']}: unknown row {who}")
                        continue
                    where_placed[who].add(map_key)
                    if room:
                        room_bodies.setdefault((map_key, room), []).append(row)
                    kind = 'scripted' if group.get('mode') == 'scripted' else 'placed'
                    if kind == 'placed':
                        maw_counts[map_key][row['id']] += number
                    if row['damage'] == '-' and not row['boss'] and kind == 'placed':
                        count['fixtures'] += number
                        count['fixtures_xp'] += number * row['xp']
                        continue
                    count[kind] += number
                    if kind == 'placed':
                        count['xp'] += number * row['xp']
                        count['side:' + row['faction']] += number
                        count['bosses'] += number if row['boss'] else 0
                    lo, hi = entry['levels']
                    if (kind == 'placed' and not row['boss'] and not group.get('exhibit')
                            and not lo - 20 <= row['level'] <= hi + 2):
                        errors.append(f"{group['id']}: {who} L{row['level']} outside the map's {lo}-{hi}")
        totals[map_key] = count
        # MAW band, Hesper's rule (world/source/maw_balance.yml): X = 105 + 0.6 (the native family's B level - 40).
        xs = []
        for slot in slots.values():
            family_key = family_by_picture.get(slot['family'])
            if family_key:
                xs.append(round(105 + 0.6 * (by_key[f'{family_key}.B']['level'] - 40)))
        xs.sort()
        if xs:
            band = [xs[0], round(sum(xs) / len(xs)) if len(xs) != 3 else xs[1], xs[-1]]
            maw_bands[map_key] = band
            maw_natives[map_key] = [slot['family'] for slot in slots.values() if slot['family'] in family_by_picture]
            natives = ', '.join(f"{slot['family']} B{by_key[family_by_picture[slot['family']] + '.B']['level']}"
                                for slot in slots.values() if slot['family'] in family_by_picture)
            band_lines.append(f"  # {entry['name']}: natives {natives}.")
            band_lines.append(f"  {entry['stem']}: {{band: [{band[0]}, {band[1]}, {band[2]}], "
                              f"madness_level: {band[2] * 5}}}")

    # Rooms: every room placement.yml names is lane W's (K-26: the Dock, the Lamp Room), and a room lane W calls
    # quiet or without a fight holds nobody (K-16: the Dock and the heated track).
    if WORLD_DUNGEONS.exists():
        lane_w = {dungeon['stem']: dungeon for dungeon in yaml.safe_load(WORLD_DUNGEONS.read_text())['dungeons']}
        for map_key, entry in placement['maps'].items():
            dungeon = lane_w.get(entry['stem'])
            if dungeon is None or 'rooms' not in entry:
                continue
            theirs = {room['name'].lower(): room for room in dungeon['rooms']}
            for room in entry['rooms']:
                match = theirs.get(room['room'].lower())
                if match is None:
                    errors.append(f"{map_key}: lane W has no room named {room['room']!r}")
                    continue
                note = str(match.get('note', ''))
                quiet = bool(re.search(r'(^|[.:] )Quiet\b', note)) or 'No fight' in note or match['name'] == 'Heated track'
                if quiet and room.get('groups'):
                    errors.append(f"{map_key}: lane W's {match['name']} is quiet, placement.yml puts "
                                  f"{[group['id'] for group in room['groups']]} in it")

    # K-27: this lane's stand-ins for slice 0 are rows that exist; walkers on a slab fit a recess of 448.
    for entry in placement.get('slice0') or []:
        for who in entry['who']:
            if who not in by_key:
                errors.append(f"slice0 {entry['proof']}: unknown row {who}")
            elif entry['proof'] in ('P4', 'P5') and by_key[who]['height'] > 300:
                errors.append(f"slice0 {entry['proof']}: {by_key[who]['name']} is too tall for a recess of 448")
    for proof in ('P4', 'P5', 'P6', 'P12', 'P13'):
        if proof not in [entry['proof'] for entry in placement.get('slice0') or []]:
            errors.append(f'slice0: no stand-in row for lane W\'s proof {proof} (K-27)')

    # K-30: every deck group that asks where a party is has a caller class of the one helper.
    near = placement.get('party_near') or {}
    caller_groups = collections.OrderedDict((caller['use'], []) for caller in near.get('callers') or [])
    by_match = {caller['match']: caller['use'] for caller in near.get('callers') or []}
    for map_key in ('kr_firstleaf', 'kr_lastleaf'):
        for area in placement['maps'][map_key]['areas']:
            for group in area.get('groups') or []:
                asks = [key for key in ('reveal', 'ambush', 'young') if key in group]
                asks += [key for key in ('wakes', 'when') if 'within' in str(group.get(key, ''))]
                for key in asks:
                    if key not in by_match:
                        errors.append(f"{group['id']}: asks where a party is ({key}) and no caller of "
                                      f"{near.get('helper', 'the helper')} covers it (K-30)")
                    else:
                        caller_groups[by_match[key]].append(group['id'])
        if 'sweeps' in by_match:
            caller_groups[by_match['sweeps']].append(f"{placement['sweeps'][map_key]['name']} ({map_key})")
    if 'heliostats' in by_match:
        caller_groups[by_match['heliostats']] += sorted(
            group['id'] for map_key in ('kr_firstleaf', 'kr_lastleaf') for area in placement['maps'][map_key]['areas']
            for group in area.get('groups') or [] if any(who.startswith('heliostats.') for who in group.get('who') or {}))
    for use, groups in caller_groups.items():
        if not groups:
            errors.append(f'party_near: the caller {use!r} has no group (K-30)')

    # Third pass: every outdoor group against lane W's Cradles, type beds, halts, beacon lamps and seed canister
    # (placement.yml rules: 3 cells for a placed group, 5 for a spawn marker, each with QUIET_MARGIN on top), and
    # against the arrival points and the first look (quiet_radius_cells).
    quiet_rows = []
    sweep_points = collections.OrderedDict()
    if WORLD_OUTDOOR.exists():
        outdoor = yaml.safe_load(WORLD_OUTDOOR.read_text())
        rule = placement['rules']['cradle_quiet_cells']
        arrive = placement['rules']['quiet_radius_cells']
        for world_key, map_key in (('first', 'kr_firstleaf'), ('last', 'kr_lastleaf')):   # the Rind is indoors (K-11)
            sites = outdoor['maps'][world_key]['sites']
            kept = [site for site in sites if site['kind'] in ('cradle', 'typebed', 'halt', 'beacon', 'canister')
                    and not (world_key == 'rind' and site['kind'] == 'beacon')]
            arrivals = [site for site in sites if site['kind'] == 'gate' or site['id'] == 'look']
            closest = {'placed': (99.0, '', ''), 'marker': (99.0, '', '')}
            for area in placement['maps'][map_key]['areas']:
                for group in area.get('groups') or []:
                    at = group.get('at')
                    members = [by_key[who] for who in (group.get('who') or {}) if who in by_key]
                    if not at or (members and all(row['damage'] == '-' and not row['boss'] for row in members)):
                        continue
                    kind = 'marker' if 'spawn' in group else 'placed'
                    need = (5 if kind == 'marker' else rule) + QUIET_MARGIN
                    if group.get('ambush') or 'sweep' in group['id']:
                        need = 6        # lane W's fairness rule for an ambush or a hostile arrival
                    for site in kept:
                        distance = math.dist(at, site['cell'])
                        if distance < closest[kind][0]:
                            closest[kind] = (distance, group['id'], site['name'])
                        if distance < need:
                            errors.append(f"{group['id']} at {at}: {distance:.1f} cells from {site['name']} "
                                          f"(needs {need})")
                    for site in arrivals:
                        if group.get('mode') != 'scripted' and math.dist(at, site['cell']) < arrive:
                            errors.append(f"{group['id']} at {at}: inside {arrive} cells of {site['name']}")
            quiet_rows.append((placement['maps'][map_key]['name'], len(kept), closest))
            # Sweeps come down from the rail between halts (the ruling after revision 2): the drop points.
            sweep = placement['rules']['sweep']
            halts = [site for site in sites if site['kind'] == 'halt']
            lairs = [site for site in sites if site['kind'] == 'boss']
            points = []
            for index, halt in enumerate(halts):
                nxt = halts[(index + 1) % len(halts)]
                leg = []
                for fraction in sweep['rail_leg_fractions']:
                    point = [round(halt['cell'][0] + fraction * (nxt['cell'][0] - halt['cell'][0]), 1),
                             round(halt['cell'][1] + fraction * (nxt['cell'][1] - halt['cell'][1]), 1)]
                    near_site = min(math.dist(point, site['cell']) for site in kept)
                    ok = (near_site >= sweep['min_cells_from_sites']
                          and all(math.dist(point, site['cell']) >= arrive for site in arrivals)
                          and all(math.dist(point, site['cell']) >= placement['rules']['boss_lair_cells']
                                  for site in lairs))
                    if ok:
                        leg.append((point, near_site))
                if not leg:
                    errors.append(f"sweeps on {map_key}: the rail leg {halt['name']} to {nxt['name']} keeps no drop point")
                points.append((halt['name'], nxt['name'], leg))
            sweep_points[placement['maps'][map_key]['name']] = points
            # A sweep with a fixed arrival (the scripted first sweep) stands on one of those points.
            valid = [point for _, _, leg in points for point, _ in leg]
            for area in placement['maps'][map_key]['areas']:
                for group in area.get('groups') or []:
                    if 'sweep' in group['id'] and group.get('at'):
                        nearest = min(valid, key=lambda point: math.dist(group['at'], point))
                        if math.dist(group['at'], nearest) > 0.5:
                            errors.append(f"{group['id']} at {group['at']}: a sweep arrives at a rail drop point "
                                          f"(the nearest is {[round(v, 1) for v in nearest]})")

    # Revision 2 (K-14): every ambush space of lane W's is filled, and its occupants fit it.
    ambush_groups = collections.OrderedDict()
    for map_key, entry in placement['maps'].items():
        for area in entry.get('areas', []) + entry.get('rooms', []):
            for group in area.get('groups') or []:
                if group.get('ambush'):
                    ambush_groups.setdefault(group['ambush'], []).append((map_key, area.get('room') or area.get('area'), group))
    words = yaml.safe_load((HERE / 'ambushes.yml').read_text())
    spaces = collections.OrderedDict()
    fixture_counts = {}
    fixture_rows = []
    if WORLD_BREAKABLES.exists():
        breakables = yaml.safe_load(WORLD_BREAKABLES.read_text())
        for world_key, world_map in breakables['maps'].items():
            for space in world_map.get('ambushes') or []:
                if not space.get('secret'):
                    spaces[space['id']] = (world_key, space)
            for item in world_map.get('breakables') or []:
                if item.get('built') in ('row', 'structure'):
                    fixture_counts[(world_key, item['what'])] = (item['count'], item['built'], item.get('tag', ''))
                if not item.get('tag'):
                    errors.append(f"lane W's {item['what']} on {world_key} has no fault tag (K-25)")
        for ambush_id, (world_key, space) in spaces.items():
            if ambush_id not in ambush_groups:
                errors.append(f'ambush {ambush_id}: nobody waits in it (placement.yml)')
                continue
            if ambush_id not in words['ambushes']:
                errors.append(f'ambush {ambush_id}: no entry in ambushes.yml')
            for _, _, group in ambush_groups[ambush_id]:
                for who in group.get('who') or {}:
                    row = by_key[who]
                    tall = {448: 300, 640: 400}.get(space.get('recess'))
                    if tall and row['height'] > tall:
                        errors.append(f"ambush {ambush_id}: {row['name']} ({row['height']} tall) does not fit a recess of {space['recess']}")
                    if space.get('height') and row['height'] + MARGIN_H > space['height']:
                        errors.append(f"ambush {ambush_id}: {row['name']} is too tall for a space {space['height']} high")
                    if space.get('opening') and row['confined'] == 'no' and 2 * row['radius'] + MARGIN_W > space['opening'][0]:
                        errors.append(f"ambush {ambush_id}: {row['name']} does not pass its opening")
                    if 'flyers only' in str(space.get('holds', '')) and row['fly'] != 'Y':
                        errors.append(f"ambush {ambush_id}: {row['name']} cannot rise from a pit without a slope")
        for ambush_id in ambush_groups:
            if ambush_id not in spaces:
                errors.append(f'ambush {ambush_id}: lane W has no such space')
        # K-15: lane W's deck breakables. `built: row` kinds stay rows; `built: structure` kinds have a stand-in row
        # that retires with W-9. Counts are lane W's.
        row_of = {'Thin hedge panel': ['breakables.A'], 'Cracked aqueduct pier': ['breakables.B'],
                  'Ice block': ['breakables.C'], 'Wax cap': ['breakables.D'], 'Cracked silo wall': ['breakables.E'],
                  'Brass fence panel': ['breakables.F'], 'Crust plate': ['breakables.G'], 'Hollow log': ['breakables.H'],
                  'Fuel cell': ['breakables.I'], 'Side hatch': ['breakables.J'], 'Glasshouse pane': ['breakables.K'],
                  'Hung hive': ['hung.A'], 'Hung seed pod': ['hung.B'],
                  'Sensor post': [key for key in by_key if key.startswith('sensor_posts.')],
                  'Decanting bank': [key for key in by_key if key.startswith('banks')]}
        deck_of = {'first': 'kr_firstleaf', 'last': 'kr_lastleaf'}
        placed_rows = collections.defaultdict(collections.Counter)
        for map_key in deck_of.values():
            for area in placement['maps'][map_key]['areas']:
                for group in area.get('groups') or []:
                    for who, number in (group.get('who') or {}).items():
                        placed_rows[map_key][who] += number
        for (world_key, what), (number, built, tag) in fixture_counts.items():
            keys = row_of.get(what)
            if not keys:
                errors.append(f"fixtures: no row for lane W's {what}")
                continue
            have = sum(placed_rows[deck_of[world_key]][key] for key in keys)
            if have != number:
                errors.append(f'fixtures: lane W places {number} of {what} on {world_key}, placement.yml {have}')
            for key in keys:
                row = by_key[key]
                if built == 'row' and (not row['stays'] or row['retires']):
                    errors.append(f"fixtures: {what} stays a row (K-15), but {key} is not marked `stays`")
                if built == 'structure' and (row['stays'] or not row['retires']):
                    errors.append(f"fixtures: {what} is a structure (K-15), but {key} is not marked `retires_with`")
                if built == 'row' and row['tag'] != tag:
                    errors.append(f"fixtures: lane W's fault tag on {what} is {tag!r}, {key} says {row['tag']!r}")
            fixture_rows.append((what, world_key, number, built, tag,
                                 [by_key[key] for key in keys if placed_rows[deck_of[world_key]][key]]))
        for row in rows:
            if row['faction'] == 'fixtures' and row['stays'] and row['shield_grade'] != 'KoreTag':
                errors.append(f"{row['key']}: a fixture row that stays needs the KoreTag shield (K-15)")
            if row['faction'] == 'fixtures' and not row['stays'] and not row['retires']:
                errors.append(f"{row['key']}: a fixture row either stays or retires with W-9 (K-15)")
            if row['faction'] in ('fixtures', 'banks') and not (row['stays'] or row['retires']):
                errors.append(f"{row['key']}: neither `stays` nor `retires_with`")
        # K-19: every drop names its second form (the room's own hidden group moved under the slab, never a summon)
        # and takes lane W's last resort. K-24: every kind says what it does in turn-based mode.
        for ambush_id, (world_key, space) in spaces.items():
            text = words['ambushes'].get(ambush_id, {})
            if space['kind'] == 'drop':
                fallback = text.get('fallback') or {}
                if not fallback.get('waits') or 'summon' in str(fallback).lower().replace('never a summon', ''):
                    errors.append(f'ambush {ambush_id}: a drop names where its group waits in the second form, '
                                  'and never summons (K-19)')
                if not space.get('last_resort'):
                    errors.append(f'ambush {ambush_id}: lane W gives no last resort')
                if space.get('hp') != 150:
                    errors.append(f'ambush {ambush_id}: a drop slab has 150 hit points (K-25), lane W says {space.get("hp")}')
            elif text.get('fallback'):
                errors.append(f'ambush {ambush_id}: only a drop has a fallback form')
        for kind in {space['kind'] for _, space in spaces.values()}:
            if kind not in (words.get('turn_based') or {}).get('kinds', {}):
                errors.append(f'ambushes.yml turn_based: nothing said about the {kind} kind (K-24)')

    lines = ['# Kore: the ambush table (K-14)', '',
             'Written by `tools/derive.py`; do not edit. It joins three files: the space, trigger and tell from lane '
             "W's `world/breakables.yml`; who waits from `placement.yml` (groups with `ambush:`); what the player sees "
             'and hears, why it is fair and how a Studio map scripts it from `ambushes.yml`. The rules common to all are '
             'at the end. A star marks the ones meant to be remembered.', '',
             '| Map | Ambushes | By kind | Bodies that wait | Share of the map\'s fighting monsters |',
             '| --- | --- | --- | --- | --- |']
    per_map = collections.OrderedDict()
    for ambush_id, (world_key, space) in spaces.items():
        per_map.setdefault(world_key, []).append(ambush_id)
    name_of = {'R00': 'kr_rind', 'first': 'kr_firstleaf', 'last': 'kr_lastleaf'}
    total_bodies = 0
    for world_key, ids in per_map.items():
        map_key = name_of.get(world_key, 'kr_' + world_key.lower())
        kinds = collections.Counter(spaces[i][1]['kind'] for i in ids)
        bodies = sum(number for i in ids for _, _, group in ambush_groups.get(i, [])
                     for who, number in (group.get('who') or {}).items() if by_key[who]['damage'] != '-')
        total_bodies += bodies
        fighting = totals[map_key]['placed'] + round(totals[map_key]['spawned'])
        lines.append(f"| {placement['maps'][map_key]['name']} | {len(ids)} | "
                     f"{', '.join(f'{n} {k}' for k, n in kinds.items())} | {bodies} | {round(100 * bodies / fighting)} % |")
    lines.append(f"| **All** | **{len(spaces)}** | | **{total_bodies}** | |")
    for world_key, ids in per_map.items():
        map_key = name_of.get(world_key, 'kr_' + world_key.lower())
        lines += ['', f"## {placement['maps'][map_key]['name']}", '']
        for ambush_id in ids:
            space = spaces[ambush_id][1]
            text = words['ambushes'].get(ambush_id, {})
            star = ' ★' if text.get('memorable') else ''
            where = [room for _, room, _ in ambush_groups.get(ambush_id, [])]
            occupants = collections.Counter()
            for _, _, group in ambush_groups.get(ambush_id, []):
                for who, number in (group.get('who') or {}).items():
                    occupants[by_key[who]['name']] += number
            size = ''
            if space.get('slabs'):
                size = f"{space['slabs']} slabs {space['slab'][0]} x {space['slab'][1]}, recess {space['recess']}"
            elif space.get('plates'):
                size = f"{space['plates']} plates {space['plate'][0]} x {space['plate'][1]}, pit {space.get('pit', '-')}"
            elif space.get('size'):
                size = f"{space.get('count', 1)} x {space['size'][0]} x {space['size'][1]}"
            elif space.get('space'):
                size = space['space']
            lines += [f"### {ambush_id} {text.get('name', '')}{star}", '',
                      f"- **Kind and place:** {space['kind']}; {where[0] if where else space.get('where', '')}"
                      + (f" ({space['where']})" if space.get('where') else '') + (f"; {size}" if size else '') + '.',
                      f"- **Trigger (lane W):** {space['trigger']}. **Tell:** "
                      f"{breakables['rules']['tells'].get(space['tell'], space['tell'])}",
                      f"- **Who waits:** {', '.join(f'{n} {name}' for name, n in occupants.items())}.",
                      f"- **The player sees and hears:** {' '.join(str(text.get('sees', '')).split())}",
                      f"- **Why it is fair:** {' '.join(str(text.get('fair', '')).split())} "
                      f"The way back: {space.get('back', '-')}.",
                      f"- **In Studio:** {' '.join(str(text.get('script', '')).split())}"]
            if space['kind'] == 'drop':
                fallback = text.get('fallback') or {}
                lines.append(f"- **If the slab drop fails its proof (K-19):** second form: the same "
                             f"{'flyers wait' if fallback.get('flyers') else 'group waits'} hidden "
                             f"{' '.join(str(fallback.get('waits', '')).split())}, and "
                             f"{'are' if fallback.get('flyers') else 'is'} moved under the slab as it "
                             f"breaks{'' if fallback.get('flyers') else ' (needs W-12)'}. "
                             f"Last resort (lane W): {space.get('last_resort')}.")
            lines.append('')
    lines += ['## Rules common to all', '']
    for key, value in words['rules'].items():
        lines.append(f"- **{key.replace('_', ' ').capitalize()}.** {' '.join(str(value).split())}")
    lines += ['', '## How each kind is scripted in a Studio map', '']
    for key, value in words['kinds'].items():
        lines.append(f"- **{key.capitalize()}.** {' '.join(str(value).split())}")
    turn_based = words.get('turn_based') or {}
    lines += ['', '## In turn-based mode (K-24)', '']
    for key, value in turn_based.items():
        if key != 'kinds':
            lines.append(f"- **{key.replace('_', ' ').capitalize()}.** {' '.join(str(value).split())}")
    lines += ['', '| Kind | In turn-based mode |', '| --- | --- |']
    for key, value in (turn_based.get('kinds') or {}).items():
        lines.append(f"| {key} | {' '.join(str(value).split())} |")
    (HERE / 'AMBUSH_TABLE.md').write_text('\n'.join(lines) + '\n')

    # The Drift's canisters: lane W's counts, lane S's seeds, and exactly one seed in the ice-cased pair.
    canisters = placement['maps']['kr_rind'].get('canisters') or {}
    if canisters:
        seeds = {number: kind for number, kind in canisters['loot'].items() if kind != 'loot'}
        if sorted(seeds.values()) != ['aimgrain', 'clover', 'pearl', 'skyseed']:
            errors.append(f"the Drift: its four seeds are lane S's Skyseed, Pearl, Clover and Aim-grain, not {sorted(seeds.values())}")
        if len(canisters['loot']) != 8 or len(canisters['stock']) != 6:
            errors.append('the Drift: lane W has eight loot canisters and six with stock')
        cased = list(canisters['ice_cased'])
        if WORLD_BREAKABLES.exists():
            for item in yaml.safe_load(WORLD_BREAKABLES.read_text())['maps']['R00']['breakables']:
                if item['what'].lower().startswith('ice-cased canister'):
                    if item['count'] != len(cased):
                        errors.append(f"the Drift: lane W cases {item['count']} canisters in ice, placement.yml {len(cased)}")
                    found = re.search(r'canisters (\d) and (\d)', item.get('does', ''))
                    theirs = [int(found.group(1)), int(found.group(2))] if found else None
                    if theirs is None:
                        errors.append("the Drift: lane W's ice-cased canisters are not numbered")
                    elif sorted(theirs) != sorted(cased):
                        errors.append(f"the Drift: lane W's ice-cased canisters are {theirs}, placement.yml has {cased}")
        if sum(1 for number in cased if number in seeds) != 1:
            errors.append(f'the Drift: exactly one of the ice-cased canisters {cased} must hold a seed (lane S)')
        stock = collections.Counter()
        for entry in canisters['stock']:
            stock.update(entry)
        group = next(g for r in placement['maps']['kr_rind']['rooms'] for g in r.get('groups') or []
                     if g['id'] == 'rind.drift.canisters')
        if dict(stock) != dict(group['who']):
            errors.append('the Drift: the stock canisters do not add up to the ambush group R-1')

    # Lane S, C-c: every seed kind has a family on the Rind or Firstleaf.
    early = collections.defaultdict(set)
    for row in rows:
        if row['seed'] and where_placed[row['key']] & {'kr_rind', 'kr_firstleaf', 'kr_d01', 'kr_d02', 'kr_d03',
                                                        'kr_d04', 'kr_d05', 'kr_d06'}:
            early[row['seed']].add(row['family'])
    for kind in source['seed_kinds']:
        if not early[kind]:
            errors.append(f'seed kind {kind}: no family before the Season Lock')

    # Budgets: sweeps and bank young (placement.yml rules and sweeps), for the experience comparison.
    budget_xp = collections.Counter()
    for map_key, sweep in placement['sweeps'].items():
        per_sweep = sum(by_key[who]['xp'] * number for who, number in sweep['who'].items())
        budget_xp[map_key] += per_sweep * sweep.get('budget', placement['rules']['sweep']['budget_per_deck'])
    lifetime = placement['rules']['bank']['lifetime_budget']
    for map_key, entry in placement['maps'].items():
        for area in entry.get('areas', []):
            for group in area.get('groups') or []:
                if group.get('young'):
                    budget_xp[map_key] += lifetime * by_key[group['young']]['xp']

    # ---- TOTALS.md --------------------------------------------------------------------------------------------
    out = ['# Kore: monsters and kill experience per map', '',
           'Written by `tools/derive.py` from `placement.yml`; do not edit. Placed = fighting monsters the map places '
           '(bosses included). Spawned = spawn markers at the middle of their slot\'s range, at the family\'s B row. '
           'Fixtures = bodies that do not attack (decanting banks, ice shelves, sensor posts, hung things, carpets). '
           'Scripted = arrive during a fight or an event (not in the total). Kill XP is what the fighting monsters pay; '
           'fixtures\' XP is beside it. Budget XP = every sweep and every bank young the budgets allow.', '',
           '| Map | Placed | Markers | Spawned | Total | Gardeners | Stock and herd | Bosses | Fixtures | Scripted | '
           'Kill XP | Fixtures\' XP | Budget XP |',
           '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for map_key, count in totals.items():
        entry = placement['maps'][map_key]
        stock = count['side:stock'] + count['side:herd'] + count['side:gleaners']
        out.append(f"| {entry['name']} ({entry.get('size', 'ODM')}) | {count['placed']} | {count['markers']} | "
                   f"{round(count['spawned'])} | {count['placed'] + round(count['spawned'])} | "
                   f"{round(count['side:gardeners'])} | {round(stock)} | {count['bosses']} | {count['fixtures']} | "
                   f"{count['scripted']} | {million(count['xp'])} | {million(count['fixtures_xp'])} | "
                   f"{million(budget_xp[map_key])} |")
    kore_kill = sum(count['xp'] for count in totals.values())
    kore_fix = sum(count['fixtures_xp'] for count in totals.values())
    kore_budget = sum(budget_xp.values())
    out.append(f"| **All of Kore** | {sum(c['placed'] for c in totals.values())} | | | "
               f"{sum(c['placed'] + round(c['spawned']) for c in totals.values())} | | | | "
               f"{sum(c['fixtures'] for c in totals.values())} | | **{million(kore_kill)}** | {million(kore_fix)} | "
               f"{million(kore_budget)} |")

    hesper = hesper_xp.sums()
    out += ['', '## Hesper, by the same rule (tools/hesper_xp.py)', '',
            'Placed monsters from the installed scenes (outdoor) and the map projects\' `objects.yml` (dungeons); '
            'spawn markers at the middle of the slot\'s count and the family\'s B row. Cinder Reach is the frozen slice '
            'map that Kreegfall replaced and is not part of the planet.', '',
            '| Map | Fighting | Kill XP | Fixtures\' XP (pods, eggs, hearts, columns) |', '| --- | --- | --- | --- |']
    for key, value in hesper.items():
        if key != 'cinder':
            out.append(f"| {value['name']} | {round(value['count'])} | {million(value['xp'])} | "
                       f"{million(value['fixtures_xp'])} |")
    dungeon_fight = sum(v['xp'] for k, v in hesper.items() if k.startswith('d'))
    dungeon_fix = sum(v['fixtures_xp'] for k, v in hesper.items() if k.startswith('d'))
    outdoor_fight = hesper['kreegfall']['xp'] + hesper['vharakesh']['xp']
    outdoor_fix = hesper['kreegfall']['fixtures_xp'] + hesper['vharakesh']['fixtures_xp']
    out += [f"| **Fourteen dungeons** | | **{million(dungeon_fight)}** | {million(dungeon_fix)} |",
            f"| **Two outdoor maps** | | **{million(outdoor_fight)}** | {million(outdoor_fix)} |",
            '',
            f"Lane S's estimate of Hesper's dungeons, 13.41 M, **holds**: it is the fights ({million(dungeon_fight)}) "
            f"plus the fixtures ({million(dungeon_fix)}), {million(dungeon_fight + dungeon_fix)} by this tool.",
            '',
            '## The two planets, stage by stage (ruling 8)', '',
            'For one member of a party of four: kills are shared, a Directive pays each member. Kills here include '
            'fixtures on both planets (like with like) and half of Kore\'s budgets, as lane S counts them. Directive '
            'experience per stage is lane S\'s (`systems/progression.md` section 2.1).', '',
            '| Stage | Hesper kills | Hesper Directives | Hesper, a member | Kore kills | Kore Directives | '
            'Kore, a member | Kore / Hesper |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
    sum_h = sum_k = sum_hd = sum_kd = 0.0
    for index, (name, kore_maps, hesper_maps) in enumerate(STAGES):
        h_kills = sum((hesper[key]['xp'] + hesper[key]['fixtures_xp']) * share for key, share in hesper_maps)
        k_kills = sum(totals[key]['xp'] + totals[key]['fixtures_xp'] + budget_xp[key] / 2 for key in kore_maps)
        h_dir, k_dir = DIRECTIVES['Hesper'][index] * 1e6, DIRECTIVES['Kore'][index] * 1e6
        h_member, k_member = h_kills / 4 + h_dir, k_kills / 4 + k_dir
        out.append(f"| {name} | {million(h_kills)} | {million(h_dir)} | {million(h_member)} | {million(k_kills)} | "
                   f"{million(k_dir)} | {million(k_member)} | {round(100 * k_member / h_member)} % |")
        sum_h, sum_k, sum_hd, sum_kd = sum_h + h_kills, sum_k + k_kills, sum_hd + h_dir, sum_kd + k_dir
    h_member, k_member = sum_h / 4 + sum_hd, sum_k / 4 + sum_kd
    out.append(f"| **All** | **{million(sum_h)}** | **{million(sum_hd)}** | **{million(h_member)}** | "
               f"**{million(sum_k)}** | **{million(sum_kd)}** | **{million(k_member)}** | "
               f"**{round(100 * k_member / h_member)} %** |")
    out += ['', '## Quiet round Cradles, type beds, halts and beacon lamps (third pass)', '',
            f"Lane W's cells (`world/outdoor.yml`). The rule is {placement['rules']['cradle_quiet_cells']} cells for a "
            f"placed group and 5 for a spawn marker; every group is kept {QUIET_MARGIN} cells beyond that, and no "
            f"group stands within {placement['rules']['quiet_radius_cells']} cells of an arrival point or the first "
            'look. Fixtures (banks, shelves, posts, hung things) are not hostile and are not counted. The tool '
            'refuses a group that breaks this.', '',
            '| Map | Sites checked | Nearest placed group | Nearest spawn marker |', '| --- | --- | --- | --- |']
    for name, number, closest in quiet_rows:
        cells = []
        for kind in ('placed', 'marker'):
            distance, group_id, site = closest[kind]
            cells.append(f'`{group_id}`, {distance:.1f} cells from {site}' if group_id else '-')
        out.append(f'| {name} | {number} | {cells[0]} | {cells[1]} |')
    sweep = placement['rules']['sweep']
    out += ['', '## Where a sweep comes down', '',
            f"A sweep never arrives at a halt. It comes down from the rail between two halts, at a drop point at least "
            f"{sweep['min_cells_from_sites']} cells from every halt, Cradle, type bed, beacon lamp and seed canister "
            f"(lane W's rule for ambushes and hostile arrivals), and it uses the point nearest the party that is at "
            f"least {sweep['min_cells_from_party']} cells from it. The points are the quarter, half and three-quarter "
            "points of each rail leg, lane W's halts joined in their listed order; the rail's true line is lane W's, "
            'and the points move with it. Cells (x, y), with the distance to the nearest protected site.', '',
            '| Deck | Rail leg | Drop points |', '| --- | --- | --- |']
    for name, points in sweep_points.items():
        for start, end, leg in points:
            out.append(f"| {name} | {start} to {end} | "
                       + '; '.join(f'({p[0]:g}, {p[1]:g}): {d:.1f}' for p, d in leg) + ' |')
    # ---- K-15: the rows that stay and the rows that retire -------------------------------------------------------
    multipliers = {}
    for row in rows:
        if row['boss']:
            multipliers[row['id']] = next(b for f in source['families'].values() for b in f.get('bosses') or []
                                          if b['id'] == row['id'])['hp_x']
        elif row['stays'] or row['retires']:
            multipliers[row['id']] = round(row['share'], 3)
    excluded = sorted(row['id'] for row in rows if row['stays'] or row['retires'])
    curve, health_at = MawCurve(), maw_health_curve()
    kore_table = {row['id']: {'picture': row['descriptor'], 'level': row['level'], 'hp': row['hp']} for row in rows}
    stem_of = {map_key: entry['stem'] for map_key, entry in placement['maps'].items()}

    def kore_maw(map_key, horizontal, banked, with_multipliers=True):
        return maw_map(kore_table, maw_counts[map_key], maw_bands[map_key], maw_natives[map_key],
                       multipliers if with_multipliers else {}, set(excluded), horizontal, banked, curve, health_at)

    out += ['', '## Rows that stay and rows that retire (K-15)', '',
            "Lane W's `world/breakables.yml` marks each deck breakable `row` or `structure`. A **row that stays** "
            'carries the fault tag and, bar the banks, the KoreTag shield: one point that takes nothing from spells, '
            'so Armageddon (50 + skill to every actor on the map, no resistance roll) cannot break it; blows, arrows '
            'and blasters can. A **stand-in** is the unseen box for a structure until W-9 and never ships. All of '
            "them are in `maw_balance.yml` `completion_exclude`, and each has a `bosses` multiplier there: MAW sizes "
            'every row as a monster of its level, so without it a hive would have the health in the last column.', '',
            "| Lane W's thing | Deck | Count | Built | Row | Hit points | Tag | Guard against map-wide spells | "
            'MAW multiplier | Health under MAW, with and without it |',
            '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    stay_count = retire_count = 0
    for what, world_key, number, built, tag, members in fixture_rows:
        map_key = {'first': 'kr_firstleaf', 'last': 'kr_lastleaf'}[world_key]
        row = members[0]
        with_it = kore_maw(map_key, False, 0)['levels'].get(row['id'])
        level = with_it or 0
        sized = health_at(max(1, level))
        ids = f"{members[0]['id']}" + (f" to {members[-1]['id']}" if len(members) > 1 else '')
        guard = ('KoreTag shield' if row['shield_grade'] == 'KoreTag' else
                 f"none: its health ({math.ceil(row['hp'] / 110)} casts of Armageddon at a Dark skill of 60)"
                 if row['stays'] else
                 'none: a structure breaks under a spell\'s missile')
        stay_count += number if built == 'row' else 0
        retire_count += number if built == 'structure' else 0
        share = multipliers.get(row['id'], round(row['share'], 3))      # a row the checks above refused has none
        out.append(f"| {what} | {placement['maps'][map_key]['name']} | {number} | "
                   f"{'stays a row' if built == 'row' else 'stand-in, retires with W-9'} | {ids} {row['name']} | "
                   f"{row['hp']} | {tag} | {guard} | {share:g} | "
                   f"{maw_round(sized * share):,} / {maw_round(sized):,} (level {level}) |")
    out += ['', f'Placed: {stay_count} rows that stay and {retire_count} stand-ins. Rows left out of MAW\'s map '
                f'completion: {len(excluded)} ({excluded[0]} to {excluded[-1]}).']
    if (stay_count, retire_count) != (44, 61):
        errors.append(f'K-15: lane W has 44 rows that stay and 61 structures; placed {stay_count} and {retire_count}')

    # ---- K-27: stand-ins for slice 0 ---------------------------------------------------------------------------
    out += ['', '## Stand-in rows for slice 0 (K-27)', '',
            "Lane W's two proof maps (`world/SLICE_0.md`). The rows wear their `borrow` bodies until Kore's art exists.",
            '', '| Proof | Map and place | Rows | Body (radius x height) | Note |', '| --- | --- | --- | --- | --- |']
    for entry in placement.get('slice0') or []:
        members = [by_key[who] for who in entry['who']]
        out.append(f"| {entry['proof']} | {entry['map']}, {entry.get('room') or entry.get('where')} | "
                   + ', '.join(f"{n} {by_key[who]['name']} ({by_key[who]['id']})" for who, n in entry['who'].items())
                   + f" | {', '.join(str(m['radius']) + ' x ' + str(m['height']) for m in members)} | "
                   + ' '.join(str(entry.get('note', '')).split())
                   + (f" (asked of {entry['asked_of']})" if entry.get('asked_of') else '') + ' |')

    # ---- K-30: who asks where a party is ------------------------------------------------------------------------
    out += ['', '## Deck triggers that ask where a party is (K-30)', '',
            f"One helper: `{near.get('helper')}` in {near.get('file')}. It returns "
            f"{' '.join(str(near.get('returns', '')).split())}. Today: {' '.join(str(near.get('today', '')).split())} "
            f"One deck clock of {near.get('clock_seconds')} s drives every caller. Every other deck trigger of this "
            'lane is an event somebody set off (a broken structure or row, a click, with W-9 a trigger volume).', '',
            '| Caller | Radius | Asks | Callers | Which |', '| --- | --- | --- | --- | --- |']
    for caller in near.get('callers') or []:
        groups = caller_groups[caller['use']]
        which = ', '.join(f'`{g}`' for g in groups[:6]) + (f' and {len(groups) - 6} more' if len(groups) > 6 else '')
        out.append(f"| {caller['use']} | {caller['radius']} | {' '.join(str(caller['asks']).split())} | "
                   f"{len(groups)} | {which} |")
    out += ['', f"Not covered: {' '.join(str(near.get('not_covered', '')).split())}"]

    # ---- K-29: both planets under MAW's formulas ------------------------------------------------------------------
    hesper_rows = hesper_xp.rows()[1]
    hesper_table = {row_id: {'picture': row['picture'], 'level': row['level'], 'hp': row['hp']}
                    for row_id, row in hesper_rows.items()}
    hesper_balance = yaml.safe_load(HESPER_MAW.read_text())
    hesper_bands = {stem.lower(): entry['band'] for stem, entry in hesper_balance['maps'].items()}
    hesper_bosses = {int(row_id): float(value) for row_id, value in (hesper_balance.get('bosses') or {}).items()}

    def hesper_maw(key, horizontal, banked):
        value = hesper[key]
        return maw_map(hesper_table, value['ids'], hesper_bands[value['stem'].lower()], value['natives'],
                       hesper_bosses, set(), horizontal, banked, curve, health_at)

    out += ['', "## Both planets under MAW's formulas (K-29)", '',
            'A desk check, not a balance. The formulas are the engine\'s, ported into `tools/derive.py`: a row\'s '
            'level from its map\'s band and natives (`resolveMawMonsterLevels`); its health from the level of its '
            "family's B row on the balance model's curve (`devdocs/maw/data/balance_golden.csv`, MAW difficulty, a "
            'party of five), times its table ratio to that B row within 0.6 to 1.8, times its balance file\'s '
            'multiplier; its experience `(e 20 + e^1.8) L / e` with `e` its table level, at least L / 3 and at most '
            '100; the first clearing of a map `m^0.7 (C 20 + C^1.8) / 3` rounded up to a thousand '
            '(`MawMonsterRules.cpp`, `MawExperienceRules.cpp`). Kore\'s bands are `maw_balance.yml`\'s; Hesper\'s '
            'are its installed balance file\'s. The same monsters as the tables above (placed, and spawn markers at '
            'their B row), fixtures included on both planets; sweeps, bank young and summons are not. **Paid** is '
            'what the kills pay one member of five: MAW multiplies a kill\'s experience by the monster\'s health '
            'over the health of a monster of the member\'s own level, taken here as Hesper\'s mean monster level '
            'of that stage. Directive experience is scaled by one MAW rule on both planets and is not in the '
            'table. A **gap** is Kore over Hesper, less one; over a tenth it is bold and is corrected in MAW\'s '
            'own Kore balance file in slice 5 (K-29).']
    maw_summary = []
    for title, horizontal, banked in MAW_MODES:
        out += ['', f'### {title}', '',
                '| Stage | Monsters, Kore / Hesper | Mean level | Health, M | Paid for kills, M | First clearings, M | '
                'Directives, M | A member of five, M | **Gap** |',
                '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
        grand = [collections.Counter(), collections.Counter()]
        over = []
        for index, (name, kore_maps, hesper_maps) in enumerate(STAGES + [('**All**', None, None)]):
            if kore_maps is None:
                kore_sum, hesper_sum = grand
            else:
                kore_sum, hesper_sum = collections.Counter(), collections.Counter()
                for map_key in kore_maps:
                    result = kore_maw(map_key, horizontal, banked)
                    for key in ('bodies', 'level', 'health', 'experience', 'paid', 'clearing'):
                        kore_sum[key] += result[key]
                for key_h, share in hesper_maps:
                    result = hesper_maw(key_h, horizontal, banked)
                    for key in ('bodies', 'level', 'health', 'experience', 'paid', 'clearing'):
                        hesper_sum[key] += result[key] * share
                # what the kills pay a member of five whose level is Hesper's mean monster level of the stage
                reference = health_at(hesper_sum['level'] / hesper_sum['bodies']) * 5
                # MAW's eventExperience: value x (1 + banked / 100) for each of five (its 500 x banked an event is
                # left out: the same on both planets for the same number of Directives)
                for planet, total in (('Kore', kore_sum), ('Hesper', hesper_sum)):
                    total['kills'] = total['paid'] / reference
                    total['directives'] = DIRECTIVES[planet][index] * 1e6 * (1 + banked / 100)
                    total['member'] = total['kills'] + total['clearing'] + total['directives']
                grand[0].update(kore_sum)
                grand[1].update(hesper_sum)

            def pair(key, scale=1e6, digits=2):
                value = kore_sum[key] / hesper_sum[key] - 1
                return (f"{kore_sum[key] / scale:.{digits}f} / {hesper_sum[key] / scale:.{digits}f} "
                        f"({value * 100:+.0f} %)")
            gap = kore_sum['member'] / hesper_sum['member'] - 1
            if kore_maps is not None and abs(gap) > 0.1:
                over.append(f'{name.split(".")[0]} ({gap * 100:+.0f} %)')
            gap_text = f'{gap * 100:+.0f} %'
            out.append(f"| {name} | {kore_sum['bodies']:.0f} / {hesper_sum['bodies']:.0f} | "
                       f"{kore_sum['level'] / kore_sum['bodies']:.0f} / {hesper_sum['level'] / hesper_sum['bodies']:.0f} | "
                       f"{pair('health')} | {pair('kills')} | {pair('clearing')} | {pair('directives')} | "
                       f"{kore_sum['member'] / 1e6:.2f} / {hesper_sum['member'] / 1e6:.2f} | "
                       + (f'**{gap_text}**' if abs(gap) > 0.1 else gap_text) + ' |')
            if kore_maps is None:
                maw_summary.append((title, gap, grand[0]['kills'] / grand[1]['kills'] - 1, over))
    out += ['', '**Reading it.** ' + ' '.join(
        f"{title}: a member's total {total * 100:+.0f} %, kills alone {kills * 100:+.0f} %; stages over a tenth: "
        f"{', '.join(over) if over else 'none'}." for title, total, kills, over in maw_summary),
        'Three things make the gaps. (1) Kore has fewer monsters in its last stage (the Sun Rail and Midsummer are '
        'set pieces: 104 bodies against 360 in the Hive-Ship and the Brood Throne) and pays for it in Directives '
        '(1.90 M against 0.90 M), so that stage moves with what a kill is worth. In free progression a kill pays a '
        'member about a third of its Standard experience and the stage tips toward Kore; in horizontal progression '
        'monsters stand near level 340, kills pay more, and it tips toward Hesper. (2) MAW gives every family '
        'the health of its B row\'s level, so Kore\'s light swarm bodies (60 to 70 % health under Standard rules) '
        'are whole monsters under MAW, and Hesper\'s too. (3) The bands follow one rule on both planets, so mean '
        'levels agree within 5 %. The levers MAW\'s Kore balance file has are a map\'s `band` and `density`; they '
        'move kills and clearings only. A stage whose gap comes from Directives needs a Directive factor in that '
        'file, read by the Directive Lua under MAW as Hesper\'s Lua reads its meteor factor: lane S\'s, slice 5.']
    (HERE / 'TOTALS.md').write_text('\n'.join(out) + '\n')

    # ---- BODIES.md ---------------------------------------------------------------------------------------------
    dungeon_keys = [key for key, entry in placement['maps'].items() if 'rooms' in entry]
    lines = ['# Kore: every body as placed, for lane W', '',
             'Written by `tools/derive.py`; do not edit. **Radius x height** is the collision body after the row\'s '
             '`size`, in map units (the party is 37 x 192). Class is lane W\'s (`world/dungeons.yml` '
             '`rules.body_classes`): man up to 60 x 220, large up to 120 x 300, huge up to 300 x 500. '
             f'**Needs** is the smallest opening the body passes: 2 x radius + {MARGIN_W} wide, height + {MARGIN_H} '
             'high. **Confined**: a fixture or a rooted body never moves; a boss never leaves its arena (its gate may '
             'be any size); a leashed body stays in its water. Only rows with "no" must fit doors. **Where**: '
             'outdoor means it is never placed in a dungeon.', '',
             '| Id | Row | Radius x height | Class | Flies | Confined | Needs (w x h) | Where |',
             '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for row in rows:
        maps = where_placed.get(row['key'], set())
        indoor = sorted(placement['maps'][key]['stem'].split('.')[0].replace('kr_', '').upper()
                        for key in maps if key in dungeon_keys)
        where = ', '.join(indoor) if indoor else ('outdoor' if maps else 'summoned only')
        if maps - set(dungeon_keys) and indoor:
            where = 'outdoor, ' + where
        need = '-' if row['confined'] != 'no' else f"{2 * row['radius'] + MARGIN_W} x {row['height'] + MARGIN_H}"
        lines.append(f"| {row['id']} | {row['name']} | {row['radius']} x {row['height']} | "
                     f"{body_class(row['radius'], row['height'])} | {row['fly']} | {row['confined']} | {need} | "
                     f"{where} |")
    lines += ['', '## Each dungeon room\'s largest roamer against lane W\'s openings', '',
              'From `placement.yml` (who is in the room) and `world/dungeons.yml` (the links that touch the room; '
              'panes, ladders and holes are not counted). "Fits" means the largest roaming body of the room passes the '
              "room's widest opening, so it can leave the room to chase. A room with only confined bodies needs "
              'nothing.', '',
              '| Dungeon | Room | Largest roamer | Needs | Widest opening of the room | Fits |',
              '| --- | --- | --- | --- | --- | --- |']
    world = yaml.safe_load(WORLD_DUNGEONS.read_text()) if WORLD_DUNGEONS.exists() else {'dungeons': []}
    world_by_stem = {dungeon['stem']: dungeon for dungeon in world['dungeons']}
    misfits = 0
    for (map_key, room), bodies in room_bodies.items():
        roamers = [row for row in bodies if row['confined'] == 'no']
        dungeon = world_by_stem.get(placement['maps'][map_key]['stem'])
        label = placement['maps'][map_key]['stem'].split('.')[0].replace('kr_', '').upper()
        if dungeon is None:
            continue
        match = [r for r in dungeon['rooms'] if r['name'].lower() == room.lower()]
        if not match:
            errors.append(f'{label}: lane W has no room named {room!r}')
            continue
        if not roamers:
            continue
        number = match[0]['n']
        links = [link for link in dungeon['links'] if number in (link['a'], link['b'])
                 and link['kind'] not in ('pane', 'ladder', 'hole')]
        widest = max(links, key=lambda link: (link['door'][0], link['door'][1])) if links else None
        need_w = max(2 * row['radius'] + MARGIN_W for row in roamers)
        need_h = max(row['height'] + MARGIN_H for row in roamers)
        biggest = max(roamers, key=lambda row: (row['radius'], row['height']))
        fits = bool(widest) and widest['door'][0] >= need_w and widest['door'][1] >= need_h
        opening = f"{widest['door'][0]} x {widest['door'][1]} ({widest['kind']})" if widest else 'none'
        if widest is None and all(row['fly'] == 'Y' for row in roamers):
            fits, opening = True, 'a deck in the open: flyers only'
        misfits += 0 if fits else 1
        lines.append(f"| {label} | {room} | {biggest['name']} ({biggest['radius']} x {biggest['height']}) | "
                     f"{need_w} x {need_h} | {opening} | {'yes' if fits else '**no**'} |")
    lines += ['', f'Rooms whose largest roamer does not fit: {misfits}.']
    # Lane W's harder test (world/REVIEW.md section 2): a dungeon's widest and tallest roamers against every opening
    # a monster can use in it.
    lines += ['', "## Each dungeon's largest roamers against its narrowest opening (lane W's test)", '',
              "The widest and the tallest roaming body placed anywhere in the dungeon against the narrowest and the "
              'lowest opening a monster can use there (doors, arches, gates, ramps, lifts, bridges).', '',
              '| Dungeon | Widest roamer | Tallest roamer | Needs | Narrowest, lowest opening | To spare | Fits |',
              '| --- | --- | --- | --- | --- | --- | --- |']
    by_dungeon = collections.OrderedDict()
    for (map_key, room), bodies in room_bodies.items():
        by_dungeon.setdefault(map_key, []).extend(row for row in bodies if row['confined'] == 'no')
    for map_key, roamers in by_dungeon.items():
        dungeon = world_by_stem.get(placement['maps'][map_key]['stem'])
        if dungeon is None or not roamers:
            continue
        label = placement['maps'][map_key]['stem'].split('.')[0].replace('kr_', '').upper()
        usable = [link for link in dungeon['links'] if link['kind'] not in ('pane', 'ladder', 'hole')]
        narrow, low = min(link['door'][0] for link in usable), min(link['door'][1] for link in usable)
        wide_row = max(roamers, key=lambda row: row['radius'])
        tall_row = max(roamers, key=lambda row: row['height'])
        need_w, need_h = 2 * wide_row['radius'] + MARGIN_W, tall_row['height'] + MARGIN_H
        fits = narrow >= need_w and low >= need_h
        misfits += 0 if fits else 1
        lines.append(f"| {label} | {wide_row['name']} ({wide_row['radius']} x {wide_row['height']}) | "
                     f"{tall_row['name']} ({tall_row['radius']} x {tall_row['height']}) | {need_w} x {need_h} | "
                     f"{narrow} x {low} | {narrow - need_w}, {low - need_h} | {'yes' if fits else '**no**'} |")
    (HERE / 'BODIES.md').write_text('\n'.join(lines) + '\n')

    bosses = '\n'.join(f"  {row['id']}: {multipliers[row['id']]:g}  # {row['name']}" for row in rows if row['boss'])
    shares = '\n'.join(
        f"  {row['id']}: {multipliers[row['id']]:g}  # {row['name']}: {row['hp']} of a level-{row['level']} monster's "
        f"{clean_hp(level_hp(row['level']))}" + ('; retires with W-9' if row['retires'] else '')
        for row in rows if not row['boss'] and row['id'] in multipliers)
    (HERE / 'maw_balance.yml').write_text(
        '# MAW in Kore: the numbers MAW uses, in the form of Hesper\'s world/source/maw_balance.yml (the engine reads\n'
        '# `maps`, `bosses` and `completion_exclude`: game/rules/maw/MawMonsterLevels.cpp loadWorldBalance). Written by\n'
        '# tools/derive.py; difficulty.md explains.\n'
        '# Bands: each native family\'s B level X = 105 + 0.6 (B - 40), low/mid/high over the map\'s slots; Beyond\n'
        '# Madness level 5 x the band\'s high. The same rule as Hesper, so the two planets sit on one MAW curve.\n'
        '# Installed as rulesets/maw/worlds/kore/balance.yml (lane S, progression.md).\n'
        'version: 4\nchangelog:\n  - {version: 1, date: 2026-12-04, note: "baseline: Hesper\'s formula on Kore\'s natives"}\n'
        '  - {version: 2, date: 2026-12-04, note: "second pass: no change to the bands; fixtures are not natives"}\n'
        '  - {version: 3, date: 2026-12-04, note: "K-15: fixture rows and banks left out of a map\'s clearing, and their '
        'own hit points kept as a share of a monster of their level; K-29: the desk check is TOTALS.md"}\n'
        '  - {version: 4, date: 2026-12-05, note: "PLAN.md 10.17: implants.evolve_factor, Hesper\'s 3 (a graft\'s stage '
        'II at 750 party-credited kills under MAW)"}\n'
        'regard:\n  damage_factor: 1.0   # the Regard and other scripted strikes, as Hesper\'s meteors (H-43)\n'
        '# Implants (Hesper\'s H-91): MAW multiplies stage II\'s kill threshold by this, read by MawMapLevels\n'
        '# (game/rules/maw/MawMonsterLevels.cpp). Kore\'s three grafts evolve at 250 x 3 = 750 kills (progression.md 10).\n'
        'implants:\n  evolve_factor: 3.0\n'
        '# K-15: rows that do not count toward a map\'s clearing: the sensor posts, the hung hives and seed pods, the\n'
        '# decanting banks (shut by their own Directives) and, until W-9, the stand-ins for lane W\'s structures.\n'
        'completion_exclude: [' + ', '.join(str(row_id) for row_id in excluded) + ']\n'
        'maps:\n' + '\n'.join(band_lines) + '\n'
        '# `bosses` multiplies a row\'s MAW health once (any row, above 0 and at most 20). Bosses: their hp_x.\n'
        'bosses:\n' + bosses + '\n'
        '  # K-15: fixtures and banks keep their own hit points as a share of a plain monster of their level. MAW would\n'
        '  # otherwise size a hung hive as a monster of the map.\n' + shares + '\n')

    sources = collections.Counter(row['body'].get('from', '?') for row in rows)
    print(f'{len(rows)} rows, {sum(1 for r in rows if r["boss"])} bosses; body sources {dict(sources)}')
    print(f'Kore kill XP {million(kore_kill)}, fixtures {million(kore_fix)}, budgets {million(kore_budget)}; '
          f'Hesper dungeons {million(dungeon_fight)} + {million(dungeon_fix)}; misfits {misfits}')
    for title, total, kills, over in maw_summary:
        print(f"MAW, {title}: a member {total * 100:+.0f} %, kills alone {kills * 100:+.0f} %; "
              f"stages over a tenth: {', '.join(over) if over else 'none'}")
    if errors:
        print('\n'.join(['ERRORS:'] + errors))
        sys.exit(1)


if __name__ == '__main__':
    main()
