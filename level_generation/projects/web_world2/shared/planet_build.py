"""What the Web of Worlds planets' generators share (Kore lane W, 2026-12-05; moved out of Hesper's
level_generation/projects/hesper_hive/world/tools/build_world.py, Kore's lanes/W_INVENTORY.md section B).

A planet's generator (hesper_hive/world/tools/build_world.py, web_world2/kore/world/tools/build_world.py) makes one
`Context` for its world folder and calls the shared builders below with its own sources; what only one planet does
(Hesper's hive rules and pods, Kore's seeds and Cradles) stays in that planet's generator. Every builder writes
through the context: nothing is written before `Context.check` and `check_contributions` pass.

Plain Python and PyYAML. Owner: Kore's lane W (one writer for both planets).
"""

from __future__ import annotations

import glob
import os
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[4]
ASSETS = REPO / 'assets_dev'


class BuildError(Exception):
    pass


# ---------------------------------------------------------------------------------------------------------------------
# Reading and writing


def load_yaml(path):
    with open(path, encoding='utf-8') as handle:
        return yaml.safe_load(handle)


def read_tsv(path):
    with open(path, encoding='utf-8', errors='replace', newline='') as handle:
        text = handle.read()
    return [line.split('\t') for line in text.replace('\r\n', '\n').replace('\r', '\n').split('\n') if line != '']


def cell(row, index):
    return row[index].strip() if index < len(row) else ''


def parse_int(value):
    text = str(value).strip().strip('"')
    return int(text) if text.isdigit() else None


def quote_text(text):
    text = str(text)
    if ',' in text or '"' in text or '\n' in text:
        return '"' + text.replace('"', '""') + '"'
    return text


def flag_cell(value):
    """A bolster row's Rain or Snow cell: x when a map says yes, - when it says no, empty when it says nothing (the
    engine then allows rain and no snow: MergedBaseTables.cpp)."""
    return {True: 'x', False: '-'}.get(value, '')


def format_cell(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'x' if value else '-'
    if isinstance(value, float):
        text = f'{value:.3f}'.rstrip('0').rstrip('.')
        return text or '0'
    text = str(value)
    if '\t' in text or '\r' in text:
        raise BuildError(f'a table cell holds a tab or a carriage return: {text!r}')
    if '\n' in text and not (text.startswith('"') and text.endswith('"')):
        raise BuildError(f'a table cell holds a line break outside quotes: {text!r}')
    return text


def dump_yaml(data):
    class Dumper(yaml.SafeDumper):
        def ignore_aliases(self, data):
            return True

    def represent_dict(dumper, value):
        flow = all(not isinstance(item, (dict, list)) for item in value.values()) and len(value) <= 6
        return dumper.represent_mapping('tag:yaml.org,2002:map', value.items(), flow_style=flow)

    def represent_list(dumper, value):
        flow = all(not isinstance(item, (dict, list)) for item in value)
        return dumper.represent_sequence('tag:yaml.org,2002:seq', value, flow_style=flow)

    Dumper.add_representer(dict, represent_dict)
    Dumper.add_representer(list, represent_list)
    return yaml.dump(data, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=120)


def flow_yaml(value):
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, dict):
        return '{' + ', '.join(f'{key}: {flow_yaml(item)}' for key, item in value.items()) + '}'
    return str(value)


def lua_string(text):
    return '"' + str(text).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'


# Lua 5.4's reserved words: a table key spelled like one must be written ['until'] = ..., or the file does not load.
LUA_KEYWORDS = frozenset(('and', 'break', 'do', 'else', 'elseif', 'end', 'false', 'for', 'function', 'goto', 'if',
                          'in', 'local', 'nil', 'not', 'or', 'repeat', 'return', 'then', 'true', 'until', 'while'))


def lua_value(value, indent=''):
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        return lua_string(value)
    if isinstance(value, list):
        if all(not isinstance(item, (dict, list)) for item in value):
            return '{' + ', '.join(lua_value(item) for item in value) + '}'
        inner = indent + '    '
        return '{\n' + ''.join(f'{inner}{lua_value(item, inner)},\n' for item in value) + indent + '}'
    if isinstance(value, dict):
        inner = indent + '    '
        parts = []
        for key, item in value.items():
            plain = re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', str(key)) and str(key) not in LUA_KEYWORDS
            name = key if plain else f'[{lua_value(key)}]'
            parts.append(f'{inner}{name} = {lua_value(item, inner)},\n')
        return '{\n' + ''.join(parts) + indent + '}'
    if value is None:
        return 'nil'
    raise BuildError(f'no Lua form for {value!r}')


def compact_ids(ids):
    result = []
    ordered = sorted(ids)
    start = previous = ordered[0]
    for value in ordered[1:] + [None]:
        if value is not None and value == previous + 1:
            previous = value
            continue
        result.append(start if start == previous else f'{start}-{previous}')
        if value is not None:
            start = previous = value
    return result


def wav_length(path):
    import wave
    with wave.open(str(path), 'rb') as handle:
        return handle.getframerate(), handle.getnframes()


def write_changed(outputs, check, repo=REPO):
    """Compare {path: text} with the files on disk; unless `check`, write each changed one through a temporary file
    and a rename. Returns the changed paths."""
    changed = [path for path, text in sorted(outputs.items())
               if not path.exists() or path.read_text(encoding='utf-8') != text]
    for path in changed:
        print(f"  {'differs' if check else 'wrote'}: {path.relative_to(repo)}")
    if not check:
        for path in changed:
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary = path.with_name(path.name + '.tmp')
            temporary.write_text(outputs[path], encoding='utf-8')
            temporary.chmod(0o644)
            temporary.replace(path)
    return changed


# ---------------------------------------------------------------------------------------------------------------------
# Tables and the build context


class Table:
    """A generated TSV in data_tables/: the generated note, the engine table's header rows, then the rows."""

    def __init__(self, ctx, file, contribution, domain, engine=None, header_rows=1, header=None, key_column=0,
                 repeat_keys=False, note=True):
        self.ctx = ctx
        self.file = file
        # The generated note line; off for a table whose loader takes no comment line (item_sets.txt).
        self.note = note
        # Several rows of one key from the same source entry (implants.txt: one row per part of an implant).
        self.repeat_keys = repeat_keys
        self.contribution = contribution
        self.domain = domain
        self.engine = engine
        self.key_column = key_column
        self.sources = set()
        if header is not None:
            self.header = [list(map(str, row)) for row in header]
        else:
            self.header = []
            for row in ctx.engine_table(engine)[:header_rows]:
                if parse_int(cell(row, key_column)) is not None:
                    break
                self.header.append(list(row))
        self.rows = []
        self.origins = []

    @property
    def width(self):
        return max([len(row) for row in self.header] + [0])

    def add(self, cells, origin):
        row = [format_cell(value) for value in cells]
        if self.width and len(row) > self.width:
            raise BuildError(f'{self.file}: a row has {len(row)} cells, the header {self.width} ({origin})')
        self.rows.append(row)
        self.origins.append(origin)

    def text(self):
        note = f"# Generated by {self.ctx.generator} from {', '.join(sorted(self.sources))}; do not edit."
        lines = ([note] if self.note else []) + ['\t'.join(row) for row in self.header]
        for row in self.rows:
            lines.append('\t'.join(row + [''] * (self.width - len(row))))
        return '\n'.join(lines) + '\n'


class Context:
    """One planet's build: its world folder (world.yml, where the generated files go), its id and generator path, and
    the asset root whose engine tables and other worlds it checks against (assets_dev)."""

    def __init__(self, world, world_id, generator, assets=ASSETS, display_name=None):
        self.world = Path(world)
        self.world_id = world_id
        self.generator = generator
        self.assets = Path(assets)
        self.engine_tables = self.assets / 'engine' / 'data_tables'
        self.display_name = display_name or world_id.capitalize()
        self.manifest = load_yaml(self.world / 'world.yml')
        self.ranges = {name: (int(v['begin']), int(v['end'])) for name, v in self.manifest['idRanges'].items()}
        self.tables = {}
        self.texts = {}
        self.shared = {}
        self.warnings = []
        self._engine = {}

    def engine_table(self, name):
        if name not in self._engine:
            self._engine[name] = read_tsv(self.engine_tables / name)
        return self._engine[name]

    def table(self, file, source, **kwargs):
        if file not in self.tables:
            self.tables[file] = Table(self, file, **kwargs)
        self.tables[file].sources.add(source)
        return self.tables[file]

    def text(self, relative, content, sources, comment='#'):
        if relative in self.texts:
            raise BuildError(f'{relative} is written twice')
        note = f"{comment} Generated by {self.generator} from {', '.join(sources)}; do not edit.\n"
        self.texts[relative] = note + content

    def in_range(self, domain, value, where):
        begin, end = self.ranges[domain]
        if not begin <= int(value) <= end:
            raise BuildError(f'{where}: {value} is outside idRanges.{domain} {begin}-{end}')

    # Checks --------------------------------------------------------------------------------------------------------

    def other_worlds(self):
        return [path for path in sorted((self.assets / 'worlds').glob('*/world.yml'))
                if path.parent.name != self.world_id]

    def other_ranges(self):
        """(owner, domain, begin, end) of every other world's and every ruleset's idRanges."""
        result = []
        for path in self.other_worlds() + sorted((self.assets / 'engine/rulesets').glob('*/ruleset.yml')):
            data = load_yaml(path) or {}
            for domain, value in (data.get('idRanges') or {}).items():
                result.append((path.parent.name, domain, int(value['begin']), int(value['end'])))
        return result

    def other_keys(self, contribution, column):
        keys = {}
        for path in self.other_worlds():
            data = load_yaml(path) or {}
            for entry in data.get('tableContributions') or []:
                if entry.get('table') != contribution or not entry.get('path'):
                    continue
                table_path = path.parent / entry['path']
                if table_path.exists() and table_path.suffix == '.txt':
                    for row in read_tsv(table_path):
                        key = parse_int(cell(row, column))
                        if key is not None:
                            keys[key] = path.parent.name
        return keys

    def check(self):
        problems = []
        # A planet is reached only through the Web of Worlds: no new-game card, no Dimension Door of its own.
        for entry in self.manifest.get('tableContributions') or []:
            if entry.get('table') in ('new_game_continents', 'dimension_doors'):
                problems.append(f"world.yml contributes {entry['table']}: {self.display_name} must not be a new-game "
                                'start')
        for owner, domain, begin, end in self.other_ranges():
            if domain in self.ranges:
                mine = self.ranges[domain]
                if begin <= mine[1] and mine[0] <= end:
                    problems.append(f'idRanges.{domain} {mine[0]}-{mine[1]} overlaps {owner} {begin}-{end}')
        for table in self.tables.values():
            if table.key_column is None:
                continue  # keyed by name (item_sets.txt: set ids)
            engine_keys = set()
            if table.engine:
                engine_keys = {parse_int(cell(row, table.key_column))
                               for row in self.engine_table(table.engine)} - {None}
            others = self.other_keys(table.contribution, table.key_column)
            begin, end = self.ranges[table.domain]
            seen = {}
            for row, origin in zip(table.rows, table.origins):
                key = parse_int(cell(row, table.key_column))
                where = f'{table.file} row {cell(row, table.key_column)!r} ({origin})'
                if key is None:
                    problems.append(f'{where}: no numeric key')
                    continue
                if not begin <= key <= end:
                    problems.append(f'{where}: outside idRanges.{table.domain} {begin}-{end}')
                if key in seen and not (table.repeat_keys and seen[key] == origin):
                    problems.append(f'{where}: the same key as {seen[key]}')
                seen[key] = origin
                if key in engine_keys:
                    problems.append(f'{where}: the engine table {table.engine} already has it')
                if key in others:
                    problems.append(f'{where}: world {others[key]} already contributes it')
        return problems

    def outputs(self):
        result = {Path(os.path.normpath(self.world / 'data_tables' / file)): table.text()
                  for file, table in self.tables.items()}
        result.update({self.world / relative: text for relative, text in self.texts.items()})
        return result

    def check_contributions(self):
        """A listed contribution whose file nobody writes would stop the game for every world."""
        written = set(self.outputs())
        return [f"world.yml lists {entry['path']} ({entry['table']}) but nothing writes it"
                for entry in self.manifest.get('tableContributions') or []
                if self.world / entry['path'] not in written]


# ---------------------------------------------------------------------------------------------------------------------
# Monster rows: the maths both planets use (Hesper's lane KB; Kore's baseline/combat/tools/derive.py imports these)

SCHOOLS = ['fire', 'air', 'water', 'earth', 'mind', 'spirit', 'body', 'light', 'dark', 'phys']
TIER_LETTERS = 'ABCDEFGHIJ'
# A boss's hit points are hp_x times its elite's (lane KB, the user 2026-11-25: "bosses 2-3x the elite monsters"); the
# Hive Queen, the finale, is the one boss above that range.
BOSS_HP_X = (2, 4)


def curve_at(points, level):
    if level <= points[0][0]:
        return float(points[0][1])
    for (left, left_value), (right, right_value) in zip(points, points[1:]):
        if level <= right:
            return left_value + (level - left) / (right - left) * (right_value - left_value)
    return float(points[-1][1])


def band_at(bands, level):
    for upper, value in bands:
        if level <= upper:
            return value
    return bands[-1][1]


def level_hp(level):
    """MM's own HP rule (every MMerge row of MM6-MM8: L^2/10 + 3L; Great Wyrm L100 1300, Ruby Dragon L125 1937)."""
    return level * level / 10 + 3 * level


def clean_hp(hp):
    """Hit points rounded to clean numbers: to 10 below 1,000, to 50 from 1,000 (lane KB)."""
    step = 10 if hp < 1000 else 50
    return max(step, int(hp / step + 0.5) * step)


def dice_for(average):
    average = max(1.0, average)
    count = max(1, round(average / 7))
    sides = max(2, min(20, round(average * 1.2 / count - 1)))
    bonus = round(average - count * (sides + 1) / 2)
    return f'{count}D{sides}' + (f'+{bonus}' if bonus > 0 else '')


def borrowed_rows(ctx):
    monsters, descriptors = {}, {}
    for row in ctx.engine_table('monster_data.txt'):
        if parse_int(cell(row, 0)) is not None:
            monsters.setdefault(cell(row, 2), row)
    for row in ctx.engine_table('monster_descriptors.txt'):
        if parse_int(cell(row, 0)) is not None:
            descriptors.setdefault(cell(row, 1), row)
    return monsters, descriptors


def known_spells(monsters):
    names = set()
    for row in monsters.values():
        for column in (25, 27):
            text = cell(row, column).strip('"')
            if text and text != '0':
                names.add(text.split(',')[0].strip())
    return names


# ---------------------------------------------------------------------------------------------------------------------
# Items

ITEM_WIDTH = 32
ITEMS_HEADER = ['Item #', 'Pic File', 'Name', 'Value', 'Equip Stat', 'Skill Group', 'Mod1', 'Mod2', 'material',
                'ID/Rep/St', 'Not identified name', 'Sprite Index', 'VarA', 'VarB', 'Equip X', 'Equip Y', 'Notes',
                'package_id', 'canonical_id', 'source_item_id', 'content_flags', 'normalized_tier', 'use_action',
                'use_target', 'set_id', 'effect_profile', 'allowed_class_roots', 'required_might',
                'required_accuracy', 'inventory_width', 'inventory_height', 'visual_status']
EFFECT_COLUMNS = ['might', 'intellect', 'personality', 'endurance', 'speed', 'accuracy', 'luck', 'max_health',
                  'max_sp', 'armor_class', 'melee_attack', 'ranged_attack', 'melee_damage', 'ranged_damage',
                  'all_resistances', 'fire_resistance', 'air_resistance', 'water_resistance', 'earth_resistance',
                  'mind_resistance', 'body_resistance', 'spirit_resistance', 'skill_bonuses', 'weapon_damage',
                  'recovery_reduction_ticks', 'health_regen_per_second', 'spell_regen_per_second', 'effect_flags',
                  'energy_resistance', 'personal_shield', 'shield_regen_delay', 'hum_points', 'ranged_damage_pct',
                  'melee_damage_pct', 'spell_damage_pct', 'energy_damage_taken_pct', 'gun_recovery_reduction_ticks',
                  'melee_recovery_reduction_ticks']
# Hesper's lane KI2 (DECISIONS H-91): an item with `implant:` is an implant (equip stat Implant, worn in a socket of the
# implants overlay) with no item effects of its own; its implants.txt rows, one per part, name the socket, what the
# part does (ImplantEffect in game/tables/ItemTable.h), the two stages' [per cent at Implants 0, per cent per level]
# and MAW's where they differ (maw_ columns, empty: Standard's).
IMPLANT_SOCKETS = ('cranial', 'cardiac', 'spinal', 'dermal', 'optic', 'neural')
IMPLANT_EFFECTS = ('intellect_personality', 'berserk', 'converter', 'max_health', 'max_sp', 'all_stats', 'siphon',
                   'recovery', 'fire_resistance', 'armor_class', 'reflect', 'projectile_speed', 'accuracy')
# A cost: only these parts may be negative (the game checks it too).
IMPLANT_SIGNED_EFFECTS = ('all_stats', 'max_health', 'max_sp')
IMPLANT_STATS = ('might', 'intellect', 'personality', 'endurance', 'accuracy', 'speed', 'luck')
IMPLANT_STAGE_TWO_KILLS = 250
WORN_SLOTS = ('Armor', 'Helm', 'Belt', 'Cloak', 'Boots')
# Hesper's lane KL: an item with `random: [w1, ..., w6]` rolls as random treasure on its world's maps only (its
# `World:<id>` flag; random_items.txt, the engine's format), `set` names an entry of items.yml `sets` (item_sets
# bonuses, the effect columns by name) and `maw` is its MAW base [rung, dice, two-handed, AC, reference AC, strength]
# (the world's maw_item_bases.yml, installed as rulesets/maw/worlds/<id>/item_bases.yml).
RANDOM_HEADER = ['Item #', 'Pic File', '1', '2', '3', '4', '5', '6', 'Name']
# Hesper's lane MG (DECISIONS H-100 (6)): an item with `maw_artifact: <budget>` gets a MAW artifact row (rulesets/maw/
# data/items.yml's format; ITEMS.md section 4.2) in item_bases.yml. MAW keeps an artifact's powers (melee and ranged
# attack and damage, immunities, regeneration) and replaces its table stats by a budget in units of one perfect Epic
# enchant at the party's level, about 3 for MM6-MM8's 98. The budget is split over the item's table effects in
# proportion to their amounts, as MAW split MM's (Forge Gauntlets: Fire 30, Might 15, Endurance 15 -> 1.5, 0.75,
# 0.75); "all resistances" counts once and gives its share to each of the six (as Archangel Wings, Glomenmail). A
# weapon is a top-rung weapon of its kind at the party's level with the table's dice count, at strength budget / 3; a
# helm, ring or amulet is flat, at MAW's slot multipliers. Worn armour (Kore's relics: a cloak, a shield) is MAW's
# `armor` base at its own slot multiplier, its printed and reference AC the table's Mod1 + Mod2 (as MAW's own rows:
# Galahad 6 + 38 = 44, Cloak of the Sheep 1 + 11 = 12).
MAW_ARTIFACT_STATS = {'might': 'Might', 'intellect': 'Intellect', 'personality': 'Personality',
                      'endurance': 'Endurance', 'speed': 'Speed', 'accuracy': 'Accuracy', 'luck': 'Luck',
                      'max_health': 'HP', 'max_sp': 'SP', 'armor_class': 'ArmorClass',
                      'fire_resistance': 'FireResistance', 'air_resistance': 'AirResistance',
                      'water_resistance': 'WaterResistance', 'earth_resistance': 'EarthResistance',
                      'mind_resistance': 'MindResistance', 'body_resistance': 'BodyResistance'}
MAW_ALL_RESISTANCES = ['FireResistance', 'AirResistance', 'WaterResistance', 'EarthResistance', 'MindResistance',
                       'BodyResistance']
# Kept by MAW as the artifact's powers, outside the budget (MawItemRules::applyEquippedEnchantEffects). Regeneration
# too: an item whose own effects regenerate counts as one of MAW's regeneration artifacts
# (mawWornRegenerationArtifacts), its flat rate dropped.
MAW_ARTIFACT_POWERS = ('melee_attack', 'ranged_attack', 'melee_damage', 'ranged_damage', 'health_regen_per_second',
                       'spell_regen_per_second')
# A faster attack is MAW's `attack_delay` (0.9 on every swift artifact of rulesets/maw/data/items.yml: Percival,
# Merlin, Supreme Plate), outside the budget: any of these columns gives 0.9.
MAW_ARTIFACT_SWIFT = ('recovery_reduction_ticks', 'melee_recovery_reduction_ticks', 'gun_recovery_reduction_ticks')
MAW_FLAT_SLOTS = {'Helm': 1.875, 'Ring': 0.75, 'Amulet': 1}
# rulesets/maw/data/items.yml: body armour 1.5 (Galahad), boots and gauntlets 1.25 (Hermes' Sandals, Forge
# Gauntlets), cloaks, belts and shields 1 (Cloak of the Sheep, Hero's Belt, Valeria).
MAW_ARMOR_SLOTS = {'Armor': 1.5, 'Boots': 1.25, 'Gauntlets': 1.25, 'Cloak': 1, 'Belt': 1, 'Shield': 1}


def maw_artifact_row(spec, row, where):
    budget = spec['maw_artifact']
    if not isinstance(budget, (int, float)) or not 1 <= budget <= 3.75:
        raise BuildError(f'{where}: maw_artifact is the stat budget, 1-3.75 (3.6 for 1.2 x MM6-MM8\'s 3)')
    effects = spec.get('effects') or {}
    unknown = (set(effects) - set(MAW_ARTIFACT_STATS) - {'all_resistances'} - set(MAW_ARTIFACT_POWERS)
               - set(MAW_ARTIFACT_SWIFT))
    if unknown:
        raise BuildError(f'{where}: no MAW budget stat for {sorted(unknown)}')
    weights = {name: amount for name, amount in effects.items()
               if name not in MAW_ARTIFACT_POWERS and name not in MAW_ARTIFACT_SWIFT}
    total = sum(weights.values())
    if total <= 0:
        raise BuildError(f'{where}: a MAW artifact needs table stats to split its budget over')
    stats = {}
    for name, amount in weights.items():
        share = round(budget * amount / total, 2)
        for stat in MAW_ALL_RESISTANCES if name == 'all_resistances' else [MAW_ARTIFACT_STATS[name]]:
            stats[stat] = round(stats.get(stat, 0) + share, 2)
    swift = {'attack_delay': 0.9} if set(effects) & set(MAW_ARTIFACT_SWIFT) else {}
    equip = row[4]
    if equip in ('Weapon', 'Weapon2', 'Weapon1or2', 'Missile'):
        dice = re.fullmatch(r'(\d+)[dD]\d+', row[6])
        if dice is None:
            raise BuildError(f'{where}: a MAW artifact weapon needs table dice (Mod1 {row[6]!r})')
        two_handed = equip == 'Weapon2'
        slot = 1.25 if equip == 'Missile' else 2 if two_handed else 1
        return {'drop': 0, 'base': 'weapon', 'slot_mult': slot, 'two_handed': two_handed, 'dice': int(dice[1]),
                'strength': round(budget / 3, 4), 'stats': stats, **swift}
    if equip in MAW_FLAT_SLOTS:
        return {'drop': 0, 'base': 'flat', 'slot_mult': MAW_FLAT_SLOTS[equip], 'stats': stats, **swift}
    if equip in MAW_ARMOR_SLOTS:
        armour = (parse_int(row[6]) or 0) + (parse_int(row[7]) or 0)
        return {'drop': 0, 'base': 'armor', 'slot_mult': MAW_ARMOR_SLOTS[equip], 'printed_ac': armour,
                'reference_ac': armour, 'stats': stats, **swift}
    raise BuildError(f'{where}: no MAW artifact base for a {equip} yet (weapons, worn armour, helms, rings, '
                     'amulets)')


def build_items(ctx, source, origin, implant_sounds):
    """Items, effects, paper-doll rows, implants, random loot, sets and MAW bases from a planet's items.yml.
    `implant_sounds` is (evolve, fit, remove): the sound ids every implant row plays (0: none yet)."""
    engine = {parse_int(cell(row, 0)): row for row in ctx.engine_table('items.txt')
              if parse_int(cell(row, 0)) is not None}
    dolls = {parse_int(cell(row, 1)): row for row in ctx.engine_table('complex_item_pictures.txt')
             if parse_int(cell(row, 0)) is not None and parse_int(cell(row, 1)) is not None}
    world_id = ctx.world_id
    items = ctx.table('items.txt', origin, contribution='items', domain='items', header=[ITEMS_HEADER])
    effects = ctx.table('item_effects.txt', origin, contribution='item_effects', domain='items',
                        header=[['item_id', 'effect_profile'] + EFFECT_COLUMNS])
    doll_table = ctx.table('complex_item_pictures.txt', origin, contribution='complex_item_pictures',
                           domain='items', engine='complex_item_pictures.txt', header_rows=2, key_column=1)
    # Hesper's lane KI2 (DECISIONS H-91): the game reads the columns by these header names.
    implants = ctx.table('implants.txt', origin, contribution='implants', domain='items',
                         header=[['item_id', 'socket', 'effect', 'base_i', 'per_level_i', 'base_ii', 'per_level_ii',
                                  'maw_base_i', 'maw_per_level_i', 'maw_base_ii', 'maw_per_level_ii', 'except',
                                  'evolve_ii', 'evolve_sound', 'fit_sound', 'remove_sound']], repeat_keys=True)
    random_items = ctx.table('random_items.txt', origin, contribution='random_items', domain='items',
                             header=[RANDOM_HEADER])
    sets = source.get('sets') or {}
    if sets:
        item_sets = ctx.table('item_sets.txt', origin, contribution='item_sets', domain='items',
                              header=[['set_id', 'required_piece_count', 'effect_profile'] + EFFECT_COLUMNS],
                              key_column=None, note=False)
    for set_key, bonuses in sets.items():
        for pieces, bonus in sorted(bonuses.items()):
            unknown = set(bonus) - set(EFFECT_COLUMNS)
            if unknown:
                raise BuildError(f'items.yml sets {set_key}: unknown effect columns {sorted(unknown)}')
            item_sets.add([f'{world_id}:set/{set_key}', pieces, f'{world_id}:set_effect/{set_key}_{pieces}']
                          + [bonus.get(column, '') for column in EFFECT_COLUMNS], origin=f'items.yml sets {set_key}')
    maw_bases = {}
    maw_artifacts = {}
    potions = {}
    ids = {}
    implant_names = {}
    implant_sockets = {socket: [] for socket in IMPLANT_SOCKETS}
    for key, spec in (source.get('items') or {}).items():
        where = f'items.yml {key}'
        item_id = spec['id']
        ctx.in_range('items', item_id, where)
        like = engine.get(spec['like'])
        if like is None:
            raise BuildError(f"{where}: engine item {spec['like']} does not exist")
        row = [cell(like, index) for index in range(17)] + [''] * (ITEM_WIDTH - 17)
        row[0] = str(item_id)
        if spec.get('icon'):
            row[1] = spec['icon']
        row[2] = spec['name']
        row[3] = str(spec.get('value', row[3] or 0))
        # An ordinary base's own numbers: weapon dice or armour value (Mod1) and the flat bonus (Mod2). A reagent's
        # `power` is its Mod1 too (Kore's herbs).
        if 'damage' in spec:
            row[6] = str(spec['damage'])
        if 'power' in spec:
            row[6] = str(spec['power'])
        if 'bonus' in spec:
            row[7] = str(spec['bonus'])
        if spec.get('equip'):
            row[4] = spec['equip']
        # Hesper's lane KP: `grip` [x, y] is Equip X / Y, where the doll's hand holds the item's own icon (logical
        # pixels of the icon); without it the like-item's grip, measured on the like-item's icon.
        if spec.get('grip') is not None:
            grip = spec['grip']
            if not isinstance(grip, list) or len(grip) != 2 or any(not isinstance(v, int) or v < 0 for v in grip):
                raise BuildError(f'{where}: grip must be [x, y], logical pixels of the icon')
            row[14], row[15] = str(grip[0]), str(grip[1])
        if spec.get('rarity'):
            row[8] = spec['rarity']
            row[9] = '20'
            row[10] = f"{spec['rarity']} {row[4]}"
            row[12], row[13] = '0', '0'
        row[16] = quote_text(spec['notes'])
        row[17] = world_id
        row[18] = f'{world_id}:item/{key}'
        row[19] = str(item_id)
        row[20] = '|'.join(spec.get('flags') or ['Unique', 'NoRandom', 'NoShop', f'World:{world_id}'])
        row[21] = str(spec.get('tier', 6))
        if spec.get('set'):
            if spec['set'] not in sets:
                raise BuildError(f"{where}: set {spec['set']!r} is not in items.yml sets")
            row[24] = f"{world_id}:set/{spec['set']}"
        weights = spec.get('random')
        if weights is not None:
            flags = row[20].split('|')
            if (not isinstance(weights, list) or len(weights) != 6
                    or any(not isinstance(weight, int) or weight < 0 for weight in weights)):
                raise BuildError(f'{where}: random must be six weights (treasure levels 1-6)')
            if 'NoRandom' in flags or f'World:{world_id}' not in flags:
                raise BuildError(f'{where}: a random item needs World:{world_id} and no NoRandom '
                                 f'({ctx.display_name} only)')
            random_items.add([item_id, row[1]] + weights + [spec['name']], origin=where)
        if spec.get('maw') is not None:
            base = spec['maw']
            if not isinstance(base, list) or len(base) != 6 or not 1 <= base[5] <= 1.25:
                raise BuildError(f'{where}: maw must be [rung, dice, two-handed, AC, reference AC, strength 1-1.25]')
            maw_bases[item_id] = (base, spec['name'])
        if spec.get('maw_artifact') is not None:
            maw_artifacts[item_id] = (maw_artifact_row(spec, row, where), spec['name'])
        profile = ''
        if spec.get('effects'):
            unknown = set(spec['effects']) - set(EFFECT_COLUMNS)
            if unknown:
                raise BuildError(f'{where}: unknown effect columns {sorted(unknown)}')
            profile = f'{world_id}:item_effect/{key}'
            effects.add([item_id, profile] + [spec['effects'].get(column, '') for column in EFFECT_COLUMNS],
                        origin=where)
        row[25] = profile
        implant = spec.get('implant')
        if implant:
            socket = implant['socket']
            parts = implant.get('parts') or [{key: implant[key] for key in ('effect', 'stage1', 'stage2')
                                              if key in implant}]
            if socket not in IMPLANT_SOCKETS or profile:
                raise BuildError(f'{where}: implant socket {socket!r}; an implant has no item effects of its own')

            def stage_pair(part, stages_of, key):
                stage = stages_of.get(key)
                signed = part.get('effect') in IMPLANT_SIGNED_EFFECTS
                if (not isinstance(stage, list) or len(stage) != 2
                        or any(not isinstance(value, (int, float)) or (value < 0 and not signed) for value in stage)):
                    raise BuildError(f'{where}: {part.get("effect")} {key} must be [per cent at Implants 0, per cent '
                                     f'per level] (negative only for {", ".join(IMPLANT_SIGNED_EFFECTS)})')
                return stage

            row[4], row[5], row[9] = 'Implant', 'Misc', '0'
            row[10] = f'{socket.capitalize()} Implant'
            for part in parts:
                effect = part.get('effect')
                if effect not in IMPLANT_EFFECTS:
                    raise BuildError(f'{where}: implant effect {effect!r}')
                except_stats = part.get('except') or []
                if any(stat not in IMPLANT_STATS for stat in except_stats) or (except_stats and effect != 'all_stats'):
                    raise BuildError(f'{where}: except {except_stats!r} (primary stats, all_stats only)')
                first, second = stage_pair(part, part, 'stage1'), stage_pair(part, part, 'stage2')
                maw = part.get('maw')
                maw_cells = ['', '', '', '']
                if maw is not None:
                    maw_first, maw_second = stage_pair(part, maw, 'stage1'), stage_pair(part, maw, 'stage2')
                    maw_cells = [maw_first[0], maw_first[1], maw_second[0], maw_second[1]]
                # `evolve` (Hesper) or `evolve_ii` (Kore): stage II's party-credited kills.
                evolve = implant.get('evolve', implant.get('evolve_ii', IMPLANT_STAGE_TWO_KILLS))
                implants.add([item_id, socket, effect, first[0], first[1], second[0], second[1]] + maw_cells
                             + ['|'.join(except_stats), evolve] + list(implant_sounds), origin=where)
            implant_names[item_id] = spec['name']
            implant_sockets[socket].append(item_id)
        items.add(row, origin=where)
        if row[4] in WORN_SLOTS:
            # Hesper's lane KP: `doll` names the engine item whose placement row the item's own fitted doll files share
            # (level_generation/ui/hesper_paperdoll, its `reference`), when it is not the like-item.
            placed_as = spec.get('doll', spec['like'])
            doll = dolls.get(placed_as)
            if doll is None:
                raise BuildError(f"{where}: engine item {placed_as} has no paper-doll row; pick a worn like-item")
            doll = list(doll)
            doll[1] = str(item_id)
            doll[2] = spec['name']
            doll_table.add(doll, origin=where)
        if spec.get('potion'):
            potions[item_id] = {'name': spec['name'], **spec['potion']}
        ids[key] = item_id
    # The world manifest contributes these item ids to the engine's potion effects table.
    ctx.text('data_tables/potion_effects.yml', dump_yaml({'potions': potions}), [origin])
    ctx.shared['items'] = ids
    ctx.shared['implant_names'] = implant_names
    ctx.shared['implant_sockets'] = implant_sockets
    ctx.shared['maw_item_bases'] = maw_bases
    ctx.shared['maw_artifacts'] = maw_artifacts
    ctx.shared['engine_items'] = source.get('engine_items') or {}


def maw_item_bases_text(ctx, origin):
    """MAW bases of a planet's random loot (items.yml `maw`) and its boss artifacts, the format of
    rulesets/maw/worlds/*/item_bases.yml."""
    lines = [f'# Generated by {ctx.generator} from {origin}; do not edit.',
             f"# MAW base items of {ctx.display_name}'s random loot: [rung, dice, two-handed, AC, reference AC, "
             'strength].',
             'bases:' + ('' if ctx.shared.get('maw_item_bases') else ' {}')]
    for item_id, (base, name) in sorted(ctx.shared.get('maw_item_bases', {}).items()):
        lines.append(f"  {item_id}: [{', '.join(str(value) for value in base)}]  # {name}")
    artifacts = ctx.shared.get('maw_artifacts', {})
    if artifacts:
        # Hesper's lane MG (DECISIONS H-100 (6)): the boss artifacts, never in MAW's drop list (`maw_artifact`).
        lines.append('artifacts:')
        for item_id, (artifact, name) in sorted(artifacts.items()):
            fields = ', '.join(f'{key}: {flow_yaml(value)}' for key, value in artifact.items())
            lines.append(f'  {item_id}: {{{fields}}}  # {name}')
    return '\n'.join(lines) + '\n'


# ---------------------------------------------------------------------------------------------------------------------
# Maps


def build_maps(ctx, source, origin, families, loading_icons):
    """map_stats, bolster_maps, continent_settings and map_navigation from a planet's maps.yml. `families`: the
    monster family pictures a spawn slot may name; `loading_icons`: the folder of the world's loading pictures."""
    defaults = source.get('defaults') or {}
    stats = ctx.table('map_stats.txt', origin, contribution='map_stats', domain='maps', engine='map_stats.txt',
                      header_rows=3)
    bolster = ctx.table('bolster_maps.txt', origin, contribution='bolster_maps', domain='maps',
                        engine='bolster_maps.txt', header_rows=1)
    continents = ctx.table('continent_settings.txt', origin, contribution='continent_settings', domain='continents',
                           engine='continent_settings.txt', header_rows=1)
    continent = source['continent']
    ctx.in_range('continents', continent['id'], 'maps.yml continent')
    death = continent['death']
    # Hesper's lane V-W: death map 2 serves every map whose area is not death map 1's.
    death2 = continent.get('death2') or death
    continents.add([continent['id'], continent['name'], '', '', '', '', 'x', '0.9225', '1.06', 'losegame', '',
                    death['map'], *death['at'], death.get('direction', 0), death2['map'], *death2['at'],
                    death2.get('direction', 0), ', '.join(continent['skies']),
                    ','.join(continent.get('loading') or [])],
                   origin='continent')
    # Hesper's lane K9: a map on a larger ODM v2 grid carries its walkable square (`outdoor_bounds`, map units from the
    # middle) in the world's map_navigation rows; the engine's default is the classic +/-23143.
    navigation = [entry for entry in source['maps'] if entry.get('outdoor_bounds')]
    header = ctx.engine_table('map_navigation.txt')[:1]
    lines = ['\t'.join(row) for row in header]
    for entry in navigation:
        bound = int(entry['outdoor_bounds'])
        lines.append('\t'.join([entry['stem'], str(-bound), str(bound), str(-bound), str(bound)] + ['0'] * 12))
    ctx.text('data_tables/map_navigation.txt', '\n'.join(lines) + '\n', [origin])
    maps = []
    for entry in source['maps']:
        where = f"maps.yml {entry['key']}"
        ctx.in_range('maps', entry['id'], where)
        kind = entry['stem'].rsplit('.', 1)[1]
        slots = entry.get('slots') or []
        if len(slots) > 3:
            raise BuildError(f'{where}: at most three spawn slots')
        weights, slot_cells = [], []
        for slot in slots:
            if slot['family'] not in families:
                raise BuildError(f"{where}: no monster family {slot['family']!r} (monsters.yml pictures)")
            low, high = slot.get('count', [2, 3])
            slot_cells.append([slot['family'], slot['family'], slot.get('tier', 1), f' {low}-{high}'])
            weights.append(slot.get('weight', 0))
        if weights and sum(weights) != 100:
            ctx.warnings.append(f'{where}: slot weights add to {sum(weights)}, not 100')
        while len(slot_cells) < 3:
            slot_cells.append([0, 0, 0, 0])
            weights.append(0)
        value = lambda name: entry.get(name, defaults.get(name))  # noqa: E731
        row = [entry['id'], entry['name'], entry['stem'], 0, 0, value('perception'), value('refill_days'),
               value('alert_days'), value('steal_perm'), value('lock'), value('trap'), value('treasure_level'),
               value('encounter_chance')] + weights
        for cells in slot_cells:
            row += cells
        environment = entry.get('environment') or (defaults.get('environment') or {}).get(kind, 'STONEROOM')
        # Hesper's lane V-W: `area` (map_stats column 32) groups a dungeon with its outdoor map for the death point
        # (GameApplication's effectiveRespawnAreaIdForMap). An outdoor map with `area` is not its own top-level area
        # (column 33 empty).
        area = entry.get('area', 0)
        in_area = '' if area and kind == 'odm' else '-'
        row += [entry.get('music', 0), environment, 'map_studio', 0, area, in_area, '']
        stats.add(row, origin=where)
        settings = dict(defaults.get('bolster') or {})
        settings.update(entry.get('bolster') or {})
        bolster.add([entry['id'], entry['name'], continent['id'], settings.get('kind', 'LowerToEqual'),
                     bool(settings.get('spells', True)), bool(settings.get('summons', False)),
                     bool(entry.get('weather', kind == 'odm')), settings.get('extra', 0), 0,
                     entry.get('sky', ''), flag_cell(settings.get('rain')), flag_cell(settings.get('snow'))],
                    origin=where)
        maps.append(entry)
    registered = {entry['stem'] for entry in maps}
    for stem, icon in ctx.manifest.get('mapLoadingScreens', {}).items():
        if stem not in registered:
            raise BuildError(f'world.yml mapLoadingScreens names an unregistered map: {stem}')
        if not (Path(loading_icons) / (icon + '.png')).is_file():
            raise BuildError(f'world.yml mapLoadingScreens: {stem} needs loading picture {icon}')
    # The engine refuses an open-air map that is not one of the world's BLV maps (MapStats::applyOpenAirMaps).
    for stem in ctx.manifest.get('openAirMaps') or []:
        if stem not in registered or not stem.endswith('.blv'):
            raise BuildError(f'world.yml openAirMaps names {stem}, which is not a BLV map of maps.yml')
    ctx.shared['maps'] = maps


def town_portal_arrival(ctx, description):
    """A town's own Town Portal arrival (engine town_portal_switch.txt, by its Description) as {map, x, y, z,
    direction}: the way home's buttons (K-22)."""
    files = {parse_int(cell(row, 0)): cell(row, 2) for row in ctx.engine_table('map_stats.txt')
             if parse_int(cell(row, 0)) is not None}
    for row in ctx.engine_table('town_portal_switch.txt'):
        if cell(row, 13) == description and parse_int(cell(row, 1)) in files:
            return {'map': files[parse_int(cell(row, 1))], 'x': int(cell(row, 2)), 'y': int(cell(row, 3)),
                    'z': int(cell(row, 4)), 'direction': int(cell(row, 5))}
    raise BuildError(f'no Town Portal arrival named {description!r} in town_portal_switch.txt')


# ---------------------------------------------------------------------------------------------------------------------
# The Lantern's NPC rows, the Web of Worlds


def build_lantern(ctx, lantern, origin):
    """The Lantern's npc, greeting and topic rows (one row a planet; the same Lantern, added as a follower on each
    planet's map load). Topic texts show only where the world's common Lua is not loaded."""
    planet = ctx.display_name
    npc_id = lantern['npc']
    ctx.in_range('npcs', npc_id, 'directives.yml lantern npc')
    npc = ctx.table('npc.txt', origin, contribution='npc', domain='npcs', engine='npc.txt', header_rows=2)
    greet = ctx.table('npc_greet.txt', origin, contribution='npc_greet', domain='npcs', engine='npc_greet.txt',
                      header_rows=1)
    topics = ctx.table('npc_topic.txt', origin, contribution='npc_topic', domain='npc_topics',
                       engine='npc_topic.txt', header_rows=1)
    texts = ctx.table('npc_topic_text.txt', origin, contribution='npc_topic_text', domain='npc_topics',
                      engine='npc_topic_text.txt', header_rows=1)
    topic_ids = [topic['id'] for topic in lantern['topics']]
    npc.add([npc_id, lantern['name'], lantern['portrait'], 0, 0, 0, 0, 0, npc_id, 0] + topic_ids
            + [0] * (6 - len(topic_ids)) + [f'The Lantern, an Ancient seeker AI ({planet} follower)', ''],
            origin='lantern')
    greet.add([npc_id, quote_text(lantern['greeting']), quote_text(lantern['greeting']), 'Lantern', planet],
              origin='lantern')
    for topic in lantern['topics']:
        ctx.in_range('npc_topics', topic['id'], 'directives.yml lantern topic')
        topics.add([topic['id'], topic['title'], 0, 'Lantern', f"{topic['id']}. Lantern", 'Lantern', npc_id],
                   origin='lantern')
        texts.add([topic['id'], quote_text(topic['text']),
                   f'Lantern (live text from {ctx.world_id}_common.lua)', planet], origin='lantern')


def build_web(ctx, web, origin):
    if not web:
        return
    ctx.text('data_tables/web_of_worlds.yml', dump_yaml(web), [origin])


# ---------------------------------------------------------------------------------------------------------------------
# Bindings: the lanes' fragments merged into the package's model manifests, decoration rows and sprites

MODEL_MANIFESTS = ['actors', 'decorations', 'indoor_decorations', 'decoration_overlays', 'light_fixtures']
# Each manifest file's top-level key (as engine/models/*.yml).
MANIFEST_KEYS = {'actors': 'actors', 'decorations': 'decorations', 'indoor_decorations': 'decorations',
                 'decoration_overlays': 'overlays', 'light_fixtures': 'fixtures'}


def build_bindings(ctx, fragment_globs, ledger_path, sprite_offset, standin_prefix, model_root, expand=None,
                   install_hint=''):
    """Merge `binding.yml` fragments into models/*.yml, decoration_data.txt (numbers from the append-only ledger) and
    the decorations' sprite rows. `expand` {descriptor: [descriptors]} binds one fragment entry under several rows
    (Hesper's pods); `standin_prefix` names the stand-in fragments a real binding of the same descriptor replaces;
    `model_root` is the asset root a binding's model must be installed in before its actor row is written."""
    monsters = ctx.shared['monsters']
    descriptors = {info['descriptor']: info for info in monsters.values()}
    expand = expand or {}
    world_models = f'worlds/{ctx.world_id}/'
    ledger = (load_yaml(ledger_path) or {}).get('decorations') or {} if ledger_path.exists() else {}
    manifests = {name: [] for name in MODEL_MANIFESTS}
    actor_sources = []    # the fragment of each manifests['actors'] entry
    decoration_rows = {}
    sources = []
    for pattern in fragment_globs:
        for path in sorted(glob.glob(str(REPO / pattern))):
            relative = Path(path).relative_to(REPO).as_posix()
            sources.append(relative)
            fragment = load_yaml(path) or {}
            if isinstance(fragment, list):
                # A bare list is a list of actors.yml rows.
                fragment = {'actors': fragment}
            unknown = set(fragment) - set(MODEL_MANIFESTS) - {'schema', 'notes'}
            if unknown:
                ctx.warnings.append(f'{relative}: keys {sorted(unknown)} are not model manifests; left out')
            for entry in fragment.get('actors') or []:
                name = entry.get('descriptor')
                if name in expand:
                    for each in expand[name]:
                        manifests['actors'].append({**entry, 'descriptor': each})
                        actor_sources.append(relative)
                    continue
                if name not in descriptors:
                    ctx.warnings.append(f'{relative}: actor descriptor {name!r} is not in monsters.yml; left out')
                    continue
                if descriptors[name]['casts'] and not entry.get('animation', {}).get('cast'):
                    raise BuildError(f'{relative}: spellcaster {name} needs animation.cast')
                model = entry.get('model', '')
                if model.startswith(world_models) and not (Path(model_root) / model).exists():
                    # The game quits on an actor binding whose model is missing: a binding waits for its install
                    # (the stand-in fragment covers the row until then).
                    ctx.warnings.append(f'{relative}: {name} left out until {model} is installed in {install_hint}')
                    continue
                manifests['actors'].append(entry)
                actor_sources.append(relative)
            for manifest in MODEL_MANIFESTS[1:]:
                for entry in fragment.get(manifest) or []:
                    entry = dict(entry)
                    row = entry.pop('row', None)
                    if row is not None:
                        decoration_rows[entry['name']] = (row, relative)
                    manifests[manifest].append(entry)
            for manifest in MODEL_MANIFESTS:
                for entry in fragment.get(manifest) or []:
                    model = entry.get('model', '')
                    warning = f'{relative}: {model} is not installed in {install_hint} yet'
                    if model.startswith(world_models) and not (Path(model_root) / model).exists() \
                            and warning not in ctx.warnings:
                        ctx.warnings.append(warning)

    # A stand-in fragment gives way to a creature lane's own binding of the same descriptor once that lane's model is
    # installed (uninstalled ones were left out above), so a delivery never needs the stand-in script rerun first.
    # Two real bindings of one descriptor are still an error.
    def stand_in(source):
        return f'/{standin_prefix}' in f'/{source}'
    real = {entry['descriptor'] for entry, source in zip(manifests['actors'], actor_sources) if not stand_in(source)}
    kept = [(entry, source) for entry, source in zip(manifests['actors'], actor_sources)
            if not (stand_in(source) and entry['descriptor'] in real)]
    # A row's `size` scales its model with its collision.
    manifests['actors'] = [{**entry, 'scale': round(entry['scale'] * descriptors[entry['descriptor']]['size'], 6)}
                           if 'scale' in entry and descriptors.get(entry['descriptor'], {}).get('size', 1) != 1
                           else entry for entry, _ in kept]
    seen = {}
    for entry, source in kept:
        if entry['descriptor'] in seen:
            raise BuildError(f"actor descriptor {entry['descriptor']} bound twice ({seen[entry['descriptor']]} "
                             f"and {source})")
        seen[entry['descriptor']] = source
    fragment_note = ', '.join(sources) or 'no fragments yet'
    for manifest, entries in manifests.items():
        # A manifest written before stays (empty) when its last entry goes, so no stale binding survives.
        if manifest == 'actors' or entries or (ctx.world / 'models' / f'{manifest}.yml').exists():
            ctx.text(f'models/{manifest}.yml', dump_yaml({MANIFEST_KEYS[manifest]: entries}), [fragment_note])
    # Decoration rows: numbers from the append-only ledger (new names take the next free number).
    begin, end = ctx.ranges['decorations']
    next_id = max([begin - 1] + list(ledger.values())) + 1
    for name in sorted(decoration_rows):
        if name not in ledger:
            ledger[name] = next_id
            next_id += 1
    ctx.shared['decoration_ledger'] = ledger
    table = ctx.table('decoration_data.txt', 'binding fragments', contribution='decorations', domain='decorations',
                      engine='decoration_data.txt', header_rows=2)
    sprites = []
    for name, number in sorted(ledger.items(), key=lambda item: item[1]):
        if name not in decoration_rows:
            continue
        row, relative = decoration_rows[name]
        ctx.in_range('decorations', number, f'{relative} {name}')
        light = row.get('light') or {}
        color = light.get('color', [0, 0, 0])
        table.add([number, name, row.get('hint', name), 0, row.get('radius', 0), row.get('height', 0),
                   light.get('radius', 0), *color, row.get('sound', 0), row.get('flags', 0),
                   number + sprite_offset, relative], origin=relative)
        sprites.append({'sprite_id': number + sprite_offset, 'sprite_name': name,
                        'frames': [{'texture_name': 'pending', 'frame_length_raw': 0, 'flags': ['First'],
                                    'scale': 1.0}]})
    ctx.text('rendering/sprite_frame_data_world_decorations.yml',
             dump_yaml({'format_version': 1, 'kind': 'world_decoration_sprite_frames', 'package_id': ctx.world_id,
                        'sprites': sprites}), ['binding fragments'])


def decoration_ledger_text(ctx):
    ledger = {'decorations': dict(sorted(ctx.shared['decoration_ledger'].items(), key=lambda item: item[1]))}
    return ('# Decoration numbers of the world (append-only; build_world.py adds new names, a number never moves).\n'
            + dump_yaml(ledger))


# ---------------------------------------------------------------------------------------------------------------------
# Objects: copies of engine object rows under the world's own ObjectIds


def build_objects(ctx, source, origin):
    table = ctx.table('object_descriptors.txt', origin, contribution='object_descriptors', domain='objects',
                      engine='object_list.txt', header_rows=1, key_column=2)
    engine = {parse_int(cell(row, 2)): row for row in ctx.engine_table('object_list.txt')
              if parse_int(cell(row, 2)) is not None}
    for entry in source.get('objects') or []:
        where = f"objects.yml {entry['id']}"
        like = engine.get(entry['like'])
        if like is None:
            raise BuildError(f"{where}: engine object {entry['like']} does not exist")
        row = list(like)
        row[0] = entry['name']
        row[2] = str(entry['id'])
        if 'sprite' in entry:
            row[1] = entry['sprite']
        if 'sprite_id' in entry:
            row[7] = str(entry['sprite_id'])
        # add_flags: object_list Flags names appended to the like-object's (Hesper's lane CV: SparesParty).
        if entry.get('add_flags'):
            flags = [flag for flag in cell(row, 12).split(',') if flag and flag != '0']
            row[12] = ','.join(flags + [flag for flag in entry['add_flags'] if flag not in flags])
        table.add(row, origin=where)


# ---------------------------------------------------------------------------------------------------------------------
# Sounds, map entrances


def audio_installs(pattern):
    """(install.yml path, its data) of every audio delivery matching the glob (relative to the repository)."""
    return [(Path(path), load_yaml(path) or {}) for path in sorted(glob.glob(str(REPO / pattern)))]


def build_sounds(ctx, pattern, prefix, title):
    """data_tables/sounds.txt from the audio deliveries: every sound a new `<prefix>*` name, its file present."""
    header = [['/NAME', 'ID', 'TYPE', '3D', 'COMMENTS'], [title]]
    table = ctx.table('sounds.txt', pattern, contribution='sounds', domain='sounds', header=header, key_column=1)
    sound_ids = {}
    for path, data in audio_installs(pattern):
        relative = path.relative_to(REPO).as_posix()
        for entry in data.get('sounds') or []:
            where = f"{relative} {entry.get('name')}"
            if not str(entry.get('name', '')).startswith(prefix) or entry['name'] in sound_ids:
                raise BuildError(f'{where}: a sound needs a new {prefix}* name')
            sound_ids[entry['name']] = entry['id']
            if not (path.parent / entry['file']).exists():
                raise BuildError(f"{where}: {entry['file']} does not exist")
            table.add([entry['name'], entry['id'], entry.get('type', 'swap'), 0, entry.get('comment', '')],
                      origin=where)
    ctx.shared['sound_ids'] = sound_ids


def build_map_entrances(ctx, worlds_root, sources):
    """data_tables/map_entrances.txt, the outdoor maps' dungeon doors for the minimap and journal map markers: the
    installed maps' scripts' MoveToMap events into a .blv and the centres of the faces carrying them
    (tools/map_entrances.py, shared with other worlds). `worlds_root` is the folder of installed world packages."""
    sys.path.insert(0, str(REPO / 'tools'))
    import map_entrances
    saved = map_entrances.WORLDS
    map_entrances.WORLDS = Path(worlds_root)
    try:
        rows, left_out = map_entrances.map_entrances(ctx.world_id)
    finally:
        map_entrances.WORLDS = saved
    for reason in left_out:
        ctx.warnings.append(f'map_entrances: left out {reason}')
    ctx.text('data_tables/map_entrances.txt', map_entrances.table_text(rows), sources)
