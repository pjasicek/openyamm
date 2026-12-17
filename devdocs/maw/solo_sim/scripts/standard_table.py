"""The Standard table (SUMMONER_RESULTS.md, "Standard"): Knight, Sorcerer, Archer, Cleric and Summoner lines at levels
10, 30 and 60 under Standard's rules, through solo_harness's "standard table" case (SoloHarness.cpp).

    python3 standard_table.py spec <file.yml>       writes the cases
    SOLO_SPEC=<file.yml> SOLO_OUT=<out.jsonl> ./solo_harness --test-case="standard table"
    python3 standard_table.py table <out.jsonl>     prints the table

Each class at a level has the skills, stats and plain shop gear a player of that level would have (no enchantments):
Expert by 10, Master by 30, Grandmaster by 60 where the class allows (the harness clamps to the cap and says so). The
Summoner's damage is its pets' (both pets at Grandmaster) and its best spell; its effective HP the summoner's own and
its Beast's, which takes the monsters' blows while it lives (the game's taunt)."""
import json, sys

LEVELS = {10: dict(stat=30, end=20, weapon=6, magic=6, armour=4, body=3, mastery=2),
          30: dict(stat=40, end=30, weapon=10, magic=10, armour=7, body=6, mastery=3),
          60: dict(stat=60, end=40, weapon=16, magic=16, armour=10, body=10, mastery=4)}
TIER = {10: 0, 30: 1, 60: 2}
# Plain shop gear by level (items.txt rows).
GEAR = {
    'knight': [dict(main_hand=11, off_hand=99, armor=94), dict(main_hand=14, off_hand=102, armor=95),
               dict(main_hand=15, off_hand=103, armor=98)],
    'sorcerer': [dict(main_hand=79, armor=84), dict(main_hand=82, armor=86), dict(main_hand=83, armor=88)],
    'archer': [dict(main_hand=11, bow=56, armor=89), dict(main_hand=14, bow=59, armor=90),
               dict(main_hand=15, bow=60, armor=92)],
    'cleric': [dict(main_hand=66, off_hand=99, armor=89), dict(main_hand=68, off_hand=102, armor=90),
               dict(main_hand=75, off_hand=103, armor=92)],
    'summoner': [dict(main_hand=79, armor=84), dict(main_hand=82, armor=86), dict(main_hand=83, armor=88)],
}
CLASSES = {
    'knight': ['Knight', 'Cavalier', 'Champion'],
    'sorcerer': ['Sorcerer', 'Wizard', 'ArchMage'],
    'archer': ['Archer', 'WarriorMage', 'MasterArcher'],
    'cleric': ['Cleric', 'Priest', 'PriestLight'],
    'summoner': ['Summoner', 'Conjurer', 'Archsummoner'],
}
SPELLS = {
    'knight': [],
    'sorcerer': ['Fire Bolt', 'Fireball', 'Lightning Bolt', 'Incinerate', 'Meteor Shower'],
    'archer': ['Fire Bolt', 'Lightning Bolt', 'Fireball'],
    'cleric': ['Spirit Lash', 'Mind Blast', 'Harm'],
    'summoner': ['Fire Bolt', 'Fireball', 'Lightning Bolt'],
}


def case(kind, level):
    p = LEVELS[level]
    t = TIER[level]
    s = dict(might=15, intellect=15, personality=15, endurance=p['end'], accuracy=15, speed=20, luck=15)
    mastery = p['mastery']
    if kind == 'knight':
        s.update(might=p['stat'], accuracy=p['stat'] - 5)
        skills = dict(Sword=[p['weapon'], mastery], Shield=[p['armour'], mastery], PlateArmor=[p['armour'], mastery],
                      Bodybuilding=[p['body'], mastery], Armsmaster=[p['body'], mastery])
    elif kind == 'sorcerer':
        s.update(intellect=p['stat'])
        skills = dict(FireMagic=[p['magic'], mastery], AirMagic=[p['magic'] - 2, mastery], Staff=[p['armour'], 2],
                      LeatherArmor=[p['armour'], 2], Meditation=[p['body'], mastery])
    elif kind == 'archer':
        s.update(accuracy=p['stat'], intellect=p['stat'] - 10)
        skills = dict(Bow=[p['weapon'], mastery], Sword=[p['weapon'] - 2, mastery], ChainArmor=[p['armour'], mastery],
                      FireMagic=[p['magic'] - 2, mastery], AirMagic=[p['magic'] - 2, mastery])
    elif kind == 'cleric':
        s.update(personality=p['stat'])
        skills = dict(Mace=[p['weapon'] - 2, mastery], Shield=[p['armour'], mastery], ChainArmor=[p['armour'], mastery],
                      SpiritMagic=[p['magic'], mastery], MindMagic=[p['magic'] - 2, mastery],
                      BodyMagic=[p['magic'], mastery], Meditation=[p['body'], mastery])
    else:
        s.update(intellect=p['stat'], personality=p['stat'] - 5)
        # The Summoner line's caps: Fire Expert until Archsummoner (Master), Meditation Master.
        skills = dict(Summoning=[p['magic'], mastery], FireMagic=[p['magic'] - 2, min(mastery, 2 if level < 60 else 3)],
                      Staff=[p['armour'], 2], LeatherArmor=[p['armour'], 2], Meditation=[p['body'], min(mastery, 3)])
    return dict(id=f'{kind}_{level}', kind=kind, cls=CLASSES[kind][t], level=level, stats=s, skills=skills,
                items=GEAR[kind][t], spells=SPELLS[kind])


def spec(path):
    lines = ['cases:']
    for level in LEVELS:
        for kind in CLASSES:
            c = case(kind, level)
            lines.append(f"  - id: {c['id']}")
            lines.append(f"    class: {c['cls']}")
            lines.append(f"    level: {level}")
            lines.append('    stats: ' + json.dumps(c['stats']))
            lines.append('    skills: ' + json.dumps(c['skills']))
            lines.append('    items: ' + json.dumps(c['items']))
            lines.append('    spells: ' + json.dumps(c['spells']))
    open(path, 'w').write('\n'.join(lines) + '\n')


def rows(path):
    return [json.loads(line) for line in open(path)]


def summary(r):
    """Damage a second against the median monster of the level and effective HP (HP over the monster's hit chance);
    a Summoner's both pets and its best spell, and the Beast's effective HP before the summoner's own."""
    own = max(r['melee_dps'], r['bow_dps'], r['spell_dps'])
    if 'beast' not in r:
        return dict(dps=own, ehp=r['ehp'], pets=0.0)
    pair = r['mastery'] >= 4
    if pair:
        pets = [r['beast_pair'], r['fiend_pair']]
    else:
        pets = [r['beast'] if r['mastery'] < 2 or not r['fiend'] else r['fiend']]
    pet_dps = sum(p[4] for p in pets if p)
    beast = r['beast_pair'] if pair else r['beast']
    tank = beast[5] if beast and (pair or not r['fiend'] or r['mastery'] < 2) else 0
    return dict(dps=pet_dps + r['spell_dps'], ehp=r['ehp'] + tank, pets=pet_dps)


def table(path):
    data = rows(path)
    print('| Level | Class | HP | AC | Effective HP | Melee /s | Bow /s | Spell /s (best) | Pets /s | Damage /s | '
          'Effective HP with the Beast |')
    print('| --- |' + ' --- |'*10)
    for r in data:
        s = summary(r)
        print(f"| {r['level']} | {r['class']} | {r['hp']} | {r['ac']} | {r['ehp']:.0f} | {r['melee_dps']:.1f} | "
              f"{r['bow_dps']:.1f} | {r['spell_dps']:.1f} ({r['spell'] or '-'}) | {s['pets']:.1f} | {s['dps']:.1f} | "
              f"{s['ehp']:.0f} |" + (f" {r['warnings']}" if r['warnings'] else ''))
    print()
    for r in data:
        if 'beast' in r:
            print(r['id'], 'beast', r['beast'], 'fiend', r['fiend'], 'pair', r['beast_pair'], r['fiend_pair'],
                  'anchor', r['anchor'])


if __name__ == '__main__':
    {'spec': spec, 'table': table}[sys.argv[1]](sys.argv[2])
