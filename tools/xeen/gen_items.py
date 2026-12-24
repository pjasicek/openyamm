"""Xeen items: items.txt, item_effects.txt, item_sets.txt and random_items.txt from
source/items.yml (MONSTERS_AND_ITEMS.md section 4; the file's header for its fields).

Every row copies an engine item (`like`), so slot, skill, sprite and paper-doll placement are an existing item's,
and changes name, value, description, numbers and flags. Quest items carry Quest|NoRandom|NoShop (and may have an icon
of their own); artifacts and relics Unique|NoRandom|NoShop|World:xeen (they come only from fixed places); books
NoRandom|World:xeen (sold in shops); spellbooks World:xeen copies of MM8's (`spellbooks`, below). Artifacts, relics and the gemsmith gear wear an MM6-MM8 item's skin (the user,
2026-11-20, DECISIONS U-1): picture, paper-doll art and ground model are the like-item's, never an icon of their own.
The armour ladder (`armour`, DECISIONS U-20, 2026-12-01) and the second delivery (`accessories` and artifacts
12800-12899, U-21, D-246, D-247) are the exceptions to "no new equipment": contributed items with art of their own
(tools/xeen/armour_art.py installs icons_x2/xeen_item_<id>*.png and source/item_dolls.yml), each normal row World:xeen
with its own random_items weights; every other new item still wears an engine item's look.
random_items.txt holds the spellbooks' weights (MM8's) and the contributed equipment's, raised by `loot_share`
(raise_loot_share, U-25).
Spellbooks: every world has its own book of each spell (docs/LOOT_POOL.md; a book is World:-flagged, and a guild sells
and random loot drops only its own world's, ItemTable::spellbookItemIdForSpell). Xeen had none, so every Xeen guild's
shelf was empty (feedback F7, 2026-11-21). Xeen copies MM8's original and Arcane books under id_base + spell id:
name, price, picture, ground object, description and random-treasure weights; no new art
(U-1).
Readable items (`readable: a3`) get their text from A3: gen_quests writes their readable_items rows, and
ctx.shared['readable_items'] (id -> key) lists them. Publishes ctx.shared['items'] (key -> id) for the quest and town
modules.
"""

from __future__ import annotations

import struct

import xeenlib
from xeenlib import BuildError

SOURCE = 'items.yml'
WIDTH = 32  # the standard columns 0-31 (ItemTable.cpp); 17-19 are package, canonical id and source id
EFFECT_COLUMNS = ['might', 'intellect', 'personality', 'endurance', 'speed', 'accuracy', 'luck', 'max_health',
                  'max_sp', 'armor_class', 'melee_attack', 'ranged_attack', 'melee_damage', 'ranged_damage',
                  'all_resistances', 'fire_resistance', 'air_resistance', 'water_resistance', 'earth_resistance',
                  'mind_resistance', 'body_resistance', 'spirit_resistance', 'skill_bonuses', 'weapon_damage',
                  'recovery_reduction_ticks', 'health_regen_per_second', 'spell_regen_per_second', 'effect_flags',
                  # Hesper's columns (ItemTable parseContentEffect 28-37), then a weapon's own elemental damage per
                  # hit, "Fire:20-40" (DECISIONS D-249), and per-cent physical damage taken, -25 a quarter less (D-255).
                  'energy_resistance', 'personal_shield', 'shield_regen_delay', 'hum_points', 'ranged_damage_pct',
                  'melee_damage_pct', 'spell_damage_pct', 'energy_damage_taken_pct', 'gun_recovery_reduction_ticks',
                  'melee_recovery_reduction_ticks', 'elemental_damage', 'physical_damage_taken_pct']
ITEMS_HEADER = ['Item #', 'Pic File', 'Name', 'Value', 'Equip Stat', 'Skill Group', 'Mod1', 'Mod2', 'material',
                'ID/Rep/St', 'Not identified name', 'Sprite Index', 'VarA', 'VarB', 'Equip X', 'Equip Y', 'Notes',
                'package_id', 'canonical_id', 'source_item_id', 'content_flags', 'normalized_tier', 'use_action',
                'use_target', 'set_id', 'effect_profile', 'allowed_class_roots', 'required_might',
                'required_accuracy', 'inventory_width', 'inventory_height', 'visual_status']


def engine_items():
    rows = {}
    for row in xeenlib.engine_table('items.txt'):
        item_id = xeenlib.parse_int(xeenlib.cell(row, 0))
        if item_id is not None:
            rows[item_id] = row
    return rows


WORN_SLOTS = ('Armor', 'Helm', 'Belt', 'Cloak', 'Boots')


def engine_doll_positions():
    """Engine complex_item_pictures rows (the paper-doll offsets of worn items) by item id."""
    rows = {}
    for row in xeenlib.engine_table('complex_item_pictures.txt'):
        item_id = xeenlib.parse_int(xeenlib.cell(row, 1))
        if item_id is not None and xeenlib.parse_int(xeenlib.cell(row, 0)) is not None:
            rows[item_id] = row
    return rows


# Fields an artifact, relic or gemsmith row may not carry: its look is its like-item's (DECISIONS U-1).
OWN_ART_FIELDS = ('icon', 'icon_needed', 'doll_art_needed', 'grip')
BORROWED_RARITIES = ('Artifact', 'Relic', 'Special')


class Items:
    def __init__(self, ctx):
        self.ctx = ctx
        self.engine = engine_items()
        self.items = ctx.table('items.txt', sources=[f'source/{SOURCE}'], domain='items', engine='items.txt',
                               header=[ITEMS_HEADER])
        self.effects = ctx.table('item_effects.txt', sources=[f'source/{SOURCE}'], domain='items',
                                 header=[['item_id', 'effect_profile'] + EFFECT_COLUMNS])
        self.sets = ctx.table('item_sets.txt', sources=[f'source/{SOURCE}'], numeric_key=False,
                              header=[['set_id', 'required_piece_count', 'effect_profile'] + EFFECT_COLUMNS])
        # A contribution table of world.yml: only the spellbooks' rows (the world adds no bases).
        self.random = ctx.table('random_items.txt', sources=[f'source/{SOURCE}'], domain='items', engine='random_items.txt',
                  header_rows=2)
        self.dolls = ctx.table('complex_item_pictures.txt', sources=[f'source/{SOURCE}'], domain='items',
                               engine='complex_item_pictures.txt', header_rows=2, key_column=1)
        self.engine_dolls = engine_doll_positions()
        self.ids: dict[str, int] = {}
        self.icons_needed: list[tuple[int, str, str]] = []
        self.readable_ids: dict[int, str] = {}

    def like_row(self, like, where):
        row = self.engine.get(like)
        if row is None:
            raise BuildError(f'{where}: engine item {like} does not exist')
        cells = [xeenlib.cell(row, index) for index in range(17)]
        return cells + [''] * (WIDTH - len(cells))

    def add(self, key, spec, flags, where, rarity=None, tier=0, set_id='', effect_profile='', borrowed_skin=False,
            doll_points=None):
        item_id = spec.get('id')
        if not isinstance(item_id, int):
            raise BuildError(f'{where}: no id')
        if key in self.ids:
            raise BuildError(f'{where}: key {key} is used twice')
        row = self.like_row(spec['like'], where)
        row[0] = str(item_id)
        if borrowed_skin:
            own = [field for field in OWN_ART_FIELDS if field in spec]
            if own:
                raise BuildError(f'{where}: {own}: the look is the like-item\'s (DECISIONS U-1)')
        elif spec.get('icon'):
            row[1] = spec['icon']
        if row[8] in BORROWED_RARITIES:
            # The like-item's own enchantment (a Special's VarA) and rarity stay with it; a common row (gemsmith gear)
            # drops the "Artifact " of its unidentified name.
            row[12], row[13] = '0', '0'
            if not rarity:
                row[8] = '0'
                row[10] = row[10].split(' ', 1)[1] if ' ' in row[10] else row[5]
        row[2] = spec['name']
        row[3] = str(spec.get('value', row[3] or 0))
        if spec.get('equip'):
            row[4] = spec['equip']
        if spec.get('skill'):
            # A weapon on a peer of another skill (D-255: the two-handed maces on the four-dice two-handed swords and
            # axes): the skill group, and the unidentified name that goes with it.
            row[5] = spec['skill']
            row[10] = f"Two-Handed {spec['skill']}" if row[4] == 'Weapon2' else spec['skill']
        if 'damage' in spec:
            row[6] = str(spec['damage'])
        if 'bonus' in spec:
            row[7] = str(spec['bonus'])
        if spec.get('grip'):
            row[14], row[15] = (str(value) for value in spec['grip'])
        if rarity:
            row[8] = rarity
            row[9] = '20'
        row[16] = xeenlib.quote_text(spec.get('notes', ''))
        row[17] = xeenlib.WORLD_ID
        row[18] = f'{xeenlib.WORLD_ID}:item/{key}'
        row[19] = str(item_id)
        row[20] = '|'.join(flags)
        row[21] = str(tier) if tier else ''
        row[24] = set_id
        row[25] = effect_profile
        if spec.get('readable'):
            # The text is A3's: gen_quests writes the readable_items row (source/npcs/books.yml and the quest hooks);
            # the driver warns about a readable item that ends up without one.
            if spec['readable'] != 'a3':
                raise BuildError(f"{where}: readable is `a3` (A3 writes the text); A2's wording goes in readable_draft")
            row[4] = 'Mscroll'
            row[6] = '0'
            row[7] = '0'
            row[22] = 'ReadText'
            row[20] = '|'.join(flags + ['Readable'])
            self.readable_ids[item_id] = key
        self.items.add(row, origin=key)
        if row[4] in WORN_SLOTS and doll_points is not None:
            self.dolls.add([str(item_id), str(item_id), spec['name'], '']
                           + [str(value) for point in doll_points for value in point], origin=f'doll {item_id}')
        elif row[4] in WORN_SLOTS:
            self.add_doll_position(item_id, row[1], spec['like'], spec['name'], where)
        self.ids[key] = item_id
        if spec.get('icon_needed'):
            self.icons_needed.append((item_id, spec['name'], spec['icon_needed']))

    def add_doll_position(self, item_id, picture, like, name, where):
        """A worn item is drawn on the paper doll from its picture's doll files (<pic>v1 ...) at the offsets of the
        engine item that owns that picture: copy that item's complex_item_pictures row under our id."""
        owners = [like] + sorted(item for item, row in self.engine.items() if xeenlib.cell(row, 1).lower() == picture.lower())
        source = next((self.engine_dolls[item] for item in owners
                       if item in self.engine_dolls and xeenlib.cell(self.engine[item], 1).lower() == picture.lower()),
                      None)
        if source is None:
            raise BuildError(f'{where}: worn picture {picture} has no paper-doll row (complex_item_pictures) in the '
                             'engine; a new worn picture needs its doll art and offsets first')
        row = list(source)
        row[1] = str(item_id)
        row[2] = name
        self.dolls.add(row, origin=f'doll {item_id}')

    def effect_cells(self, effects, where):
        unknown = set(effects) - set(EFFECT_COLUMNS)
        if unknown:
            raise BuildError(f'{where}: unknown effect columns {sorted(unknown)}')
        return [effects.get(column, '') for column in EFFECT_COLUMNS]


def add_spellbooks(items, source, section, spells):
    """Copy the matching run of MM8 books and their random treasure weights."""
    spec = source.get(section)
    if not spec:
        raise BuildError(f'{SOURCE}: missing {section}')
    where = f'{SOURCE} {section}'
    base, like_first = spec.get('id_base'), spec.get('like_first')
    if not isinstance(base, int) or not isinstance(like_first, int):
        raise BuildError(f'{where}: id_base and like_first are numbers')
    weights = {}
    for row in xeenlib.engine_table('random_items.txt'):
        item_id = xeenlib.parse_int(xeenlib.cell(row, 0))
        if item_id is not None:
            weights[item_id] = row
    for like, spell in enumerate(spells, start=like_first):
        row = items.like_row(like, where)
        if row[4] != 'Book' or row[6] != f'S{spell}':
            raise BuildError(f'{where}: engine item {like} is not the book of spell {spell} ({row[4]} {row[6]})')
        if like not in weights:
            raise BuildError(f'{where}: engine item {like} has no random_items row')
        item_id = base + spell
        key = f'spellbook_{spell}'
        row[0] = str(item_id)
        row[17] = xeenlib.WORLD_ID
        row[18] = f'{xeenlib.WORLD_ID}:item/{key}'
        row[19] = str(item_id)
        row[20] = f'World:{xeenlib.WORLD_ID}'
        items.items.add(row, origin=key)
        items.ids[key] = item_id
        weight_row = list(weights[like])
        weight_row[0] = str(item_id)
        items.random.add(weight_row, origin=key)


ARMOUR_SLOTS = ('Armor', 'Helm', 'Boots', 'Cloak', 'Belt')
ARMOUR_ID_RANGE = range(12600, 12700)
# The second delivery (DECISIONS U-21, D-246): gauntlets, shields, cloaks, belts, rings, amulets, Wakazashi (Sword)
# and Nunchakas (Mace) with art of their own; its artifacts and relics (D-247) at 12800-12899 wear their own art too.
# The fourth delivery's two-handed maces (D-255) follow the Nunchakas in this block: Weapon2.
ACCESSORY_SLOTS = ('Gauntlets', 'Shield', 'Cloak', 'Belt', 'Ring', 'Amulet', 'Weapon', 'Weapon2')
ACCESSORY_ID_RANGE = range(12700, 12800)
# The third delivery (DECISIONS U-22, D-249): bardiches, flamberges, glaives, katanas, naginatas and staves in blocks
# of ten from 12830 (12890 the slings', not integrated yet); its artifacts and relics 12814-12829 wear their own art,
# and so does a row with `own_art: true` (the Xeen Slayer Sword 12500, whose id predates the range). The fourth
# delivery's (U-24, D-255) are 12550-12599, and Concordia takes over 12521 (`own_art: true`).
WEAPON_SLOTS = ('Weapon', 'Weapon2', 'Weapon1or2')
WEAPON_ID_RANGE = range(12830, 12900)
OWN_ART_ARTIFACT_RANGES = (range(12550, 12600), range(12800, 12830))
ENGINE_ICONS = xeenlib.ASSETS / 'engine' / 'icons_x2'


def png_size(path):
    with open(path, 'rb') as stream:
        head = stream.read(24)
    return struct.unpack('>II', head[16:24])


def scaled_grip(like_row, icon, where):
    """A held item's grip (Equip X/Y, logical icon pixels): the like-item's grip at the same place relative to the
    picture, so a shield's strap or a weapon's handle sits in the doll's hand as the like-item's does."""
    grip = xeenlib.parse_int(like_row[14]), xeenlib.parse_int(like_row[15])
    if not any(grip):
        return None
    like_icon = ENGINE_ICONS / f'{like_row[1].lower()}.png'
    if not like_icon.exists():
        raise BuildError(f'{where}: the like-item\'s icon {like_icon.name} is not in engine/icons_x2: give `grip`')
    like_size = png_size(like_icon)
    own_size = png_size(xeenlib.WORLD / 'icons_x2' / f'{icon}.png')
    return [round(grip[axis] * own_size[axis] / like_size[axis]) for axis in (0, 1)]


def own_art(items, spec, where, doll_points):
    """The icon (and, for a worn item, the doll offsets) tools/xeen/armour_art.py installed for an item of the
    contributed sets; a held item's grip scaled from its like-item's unless the row gives one."""
    item_id = spec['id']
    icon = f'xeen_item_{item_id}'
    if spec.get('icon', icon) != icon:
        raise BuildError(f'{where}: the icon is {icon} (tools/xeen/armour_art.py installs it)')
    if not (xeenlib.WORLD / 'icons_x2' / f'{icon}.png').exists():
        raise BuildError(f'{where}: icons_x2/{icon}.png is missing: run tools/xeen/armour_art.py')
    like_row = items.like_row(spec.get('like'), where)
    slot = xeenlib.cell(like_row, 4)
    points = None
    if slot in WORN_SLOTS:
        if item_id not in doll_points:
            raise BuildError(f'{where}: no paper-doll offsets in source/item_dolls.yml: run tools/xeen/armour_art.py')
        points = doll_points[item_id]
    spec = dict(spec, icon=icon)
    if (slot == 'Shield' or slot in WEAPON_SLOTS) and not spec.get('grip'):
        grip = scaled_grip(like_row, icon, where)
        if grip:
            spec['grip'] = grip
    return spec, slot, points


def load_doll_points():
    dolls = xeenlib.load_yaml(xeenlib.SOURCE / 'item_dolls.yml')
    return (dolls or {}).get('items') or {}


def add_armour(items, armour, section='armour', id_range=ARMOUR_ID_RANGE, slots=ARMOUR_SLOTS):
    """The contributed armour ladder (DECISIONS U-20) and accessories (U-21): new bases with icons and paper-doll art
    of their own, rolled and sold only in Xeen (World:xeen). `like` gives the engine columns the row does not set
    (equip slot, skill, material, unidentified name); damage/bonus are the armour value (Mod1 base, Mod2 bonus) or the
    weapon's dice and bonus; `weights` the random_items weights for treasure levels 1-6; `tier` the normalized tier;
    `shop: false` adds NoShop; `grip` overrides a held item's scaled Equip X/Y; `skill` a weapon's skill group (the
    two-handed maces on two-handed sword and axe peers, D-255)."""
    if not armour:
        return
    doll_points = load_doll_points()
    for key, spec in armour.items():
        where = f'{SOURCE} {section} {key}'
        item_id = spec.get('id')
        if item_id not in id_range:
            raise BuildError(f'{where}: {section} ids are {id_range.start}-{id_range.stop - 1}')
        weights = spec.get('weights')
        if not (isinstance(weights, list) and len(weights) == 6 and all(isinstance(w, int) and w >= 0 for w in weights)):
            raise BuildError(f'{where}: weights are six whole numbers (treasure levels 1-6)')
        tier = spec.get('tier')
        if tier not in range(1, 7):
            raise BuildError(f'{where}: tier is 1-6')
        spec, slot, points = own_art(items, spec, where, doll_points)
        if slot not in slots:
            raise BuildError(f"{where}: like {spec.get('like')} is a {slot}, not one of {slots}")
        flags = [f'World:{xeenlib.WORLD_ID}'] + ([] if spec.get('shop', True) else ['NoShop'])
        items.add(key, spec, flags, where, tier=tier, doll_points=points)
        items.random.add([str(item_id), spec['icon']] + [str(w) for w in weights] + [spec['name']], origin=key)


def raise_loot_share(items, spec):
    """Xeen's own equipment drops more often in Xeen (DECISIONS U-25). The rows' `weights` are those of an MM6-MM8
    item of the same family; per equip slot and treasure level they are multiplied so that Xeen's items hold `target`
    of the slot's weight in Xeen's pool (its own items and the merged base's), but by `max_factor` at most, as a level
    with one or two of them would otherwise drop little else. Weights are never lowered, and a 0 stays 0."""
    where = f'{SOURCE} loot_share'
    if not isinstance(spec, dict) or set(spec) != {'target', 'max_factor'}:
        raise BuildError(f'{where}: target and max_factor')
    target, max_factor = spec['target'], spec['max_factor']
    if not 0 < target < 1 or max_factor < 1:
        raise BuildError(f'{where}: target is between 0 and 1, max_factor 1 or more')

    engine_weights = {}
    for row in xeenlib.engine_table('random_items.txt'):
        item = items.engine.get(xeenlib.parse_int(xeenlib.cell(row, 0)))
        if item is None or xeenlib.cell(item, 8) in BORROWED_RARITIES:
            continue
        flags = xeenlib.cell(item, 20).split('|')
        worlds = [flag for flag in flags if flag.startswith('World:')]
        if 'NoRandom' in flags or (worlds and f'World:{xeenlib.WORLD_ID}' not in worlds):
            continue
        totals = engine_weights.setdefault(xeenlib.cell(item, 4), [0] * 6)
        for level in range(6):
            totals[level] += xeenlib.parse_int(xeenlib.cell(row, 2 + level)) or 0

    own_ranges = (ARMOUR_ID_RANGE, ACCESSORY_ID_RANGE, WEAPON_ID_RANGE)
    slots = {int(row[0]): row[4] for row in items.items.rows if any(int(row[0]) in ids for ids in own_ranges)}
    rows_by_slot = {}
    for row in items.random.rows:
        if int(row[0]) in slots:
            rows_by_slot.setdefault(slots[int(row[0])], []).append(row)
    for slot, rows in rows_by_slot.items():
        for level in range(6):
            own = sum(int(row[2 + level]) for row in rows)
            wanted = engine_weights.get(slot, [0] * 6)[level] * target / (1 - target)
            factor = min(max_factor, wanted / own) if own else 1
            if factor > 1:
                for row in rows:
                    row[2 + level] = str(round(int(row[2 + level]) * factor))


def build(ctx):
    source = ctx.load_source(SOURCE)
    items = Items(ctx)

    for key, spec in (source.get('quest_items') or {}).items():
        where = f'{SOURCE} quest_items {key}'
        # A worn quest item (Roxanne's tiara) may carry effects like an artifact.
        profile = f'{xeenlib.WORLD_ID}:item_effect/{key}' if spec.get('effects') else ''
        items.add(key, spec, ['Quest', 'NoRandom', 'NoShop'], where, effect_profile=profile)
        if profile:
            items.effects.add([spec['id'], profile] + items.effect_cells(spec['effects'], where), origin=key)

    for key, spec in (source.get('books') or {}).items():
        where = f'{SOURCE} books {key}'
        if spec.get('readable') != 'a3':
            raise BuildError(f'{where}: a book is readable: a3')
        items.add(key, spec, ['NoRandom', f'World:{xeenlib.WORLD_ID}'], where)

    # Gemsmith gear (Q-D7): named, made on demand, so neither unique nor random nor sold.
    for key, spec in (source.get('crafted') or {}).items():
        where = f'{SOURCE} crafted {key}'
        profile = f'{xeenlib.WORLD_ID}:item_effect/{key}' if spec.get('effects') else ''
        items.add(key, spec, ['NoRandom', 'NoShop', f'World:{xeenlib.WORLD_ID}'], where, tier=spec.get('tier', 0),
                  effect_profile=profile, borrowed_skin=True)
        if profile:
            items.effects.add([spec['id'], profile] + items.effect_cells(spec['effects'], where), origin=key)

    add_spellbooks(items, source, 'spellbooks', range(1, 100))
    add_spellbooks(items, source, 'arcane_spellbooks', range(133, 144))

    sets = source.get('sets') or {}
    doll_points = load_doll_points()
    for key, spec in (source.get('artifacts') or {}).items():
        where = f'{SOURCE} artifacts {key}'
        rarity = spec.get('rarity', 'Artifact')
        if rarity not in ('Artifact', 'Relic'):
            raise BuildError(f'{where}: rarity is Artifact or Relic')
        set_key = spec.get('set')
        if set_key and set_key not in sets:
            raise BuildError(f'{where}: no set {set_key!r}')
        profile = f'{xeenlib.WORLD_ID}:item_effect/{key}' if spec.get('effects') else ''
        flags = ['Unique', 'NoRandom', 'NoShop', f'World:{xeenlib.WORLD_ID}']
        if rarity == 'Relic' and spec.get('equip') == 'Misc':
            flags = ['Quest'] + flags
        # `keep: true` (the Xeen Slayer Sword, D-47 Q12): never dropped (the engine's NoDrop) and never sold (value 0:
        # shops refuse an item without a price).
        if spec.get('keep'):
            if spec.get('value', 0) != 0:
                raise BuildError(f'{where}: a kept item has value 0 (shops buy every item with a price)')
            flags = flags + ['NoDrop']
        # `any_class: true` (U-17, the Xeen Slayer Sword): every character may wield it without its weapon skill (the
        # engine's EquipWithoutSkill); the skill still adds its bonus for those who have it.
        if spec.get('any_class'):
            flags = flags + ['EquipWithoutSkill']
        # The contributed artifacts (D-247, D-249: 12800-12829; D-255: 12550-12599) wear the contributor's art; every
        # other one an engine item's skin (U-1).
        own = any(spec.get('id') in id_range for id_range in OWN_ART_ARTIFACT_RANGES) or spec.get('own_art', False)
        points = None
        if own:
            spec, _, points = own_art(items, spec, where, doll_points)
        items.add(key, spec, flags, where, rarity=rarity, tier=6,
                  set_id=f'{xeenlib.WORLD_ID}:set/{set_key}' if set_key else '', effect_profile=profile,
                  borrowed_skin=not own, doll_points=points)
        if profile:
            items.effects.add([spec['id'], profile] + items.effect_cells(spec['effects'], where), origin=key)

    for key, spec in sets.items():
        where = f'{SOURCE} sets {key}'
        set_id = f'{xeenlib.WORLD_ID}:set/{key}'
        members = [name for name, item in (source.get('artifacts') or {}).items() if item.get('set') == key]
        if len(members) != spec.get('pieces'):
            raise BuildError(f"{where}: {spec.get('pieces')} pieces declared, {len(members)} artifacts name the set")
        items.sets.add([set_id, spec['pieces'], f'{xeenlib.WORLD_ID}:set_effect/{key}_complete']
                       + items.effect_cells(spec.get('effects') or {}, where), origin=key)

    add_armour(items, source.get('armour') or {})
    add_armour(items, source.get('accessories') or {}, 'accessories', ACCESSORY_ID_RANGE, ACCESSORY_SLOTS)
    add_armour(items, source.get('weapons') or {}, 'weapons', WEAPON_ID_RANGE, WEAPON_SLOTS)
    raise_loot_share(items, source.get('loot_share'))

    if any(source.get(field) for field in ('bases', 'ladders', 'material_names', 'prices')):
        raise BuildError(f'{SOURCE}: the world adds no equipment bases beyond `armour` and `accessories` '
                         '(DECISIONS U-1, U-20, U-21)')

    ctx.shared['items'] = dict(items.ids)
    ctx.shared['icons_needed'] = list(items.icons_needed)
    ctx.shared['readable_items'] = dict(items.readable_ids)
