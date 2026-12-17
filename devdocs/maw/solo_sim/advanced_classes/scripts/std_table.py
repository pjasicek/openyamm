"""The advanced classes under Standard's rules (advanced_classes/RESULTS.md, "Standard"): the harness's "standard
table" case (../harness/SoloHarness.cpp; it also prints the profile's melee recovery) for five Knight builds (sword and
shield, spear and shield, mace and shield, two swords, two-handed axe: the reference is the best of them), the Archer,
Barbarian, Jarl and Marksman lines at levels 10, 30 and 60, then the time each takes on three of Standard's median
monsters of the level, the class pages played by advfight.py's class model.

    python3 -I std_table.py spec <file.yml>          writes the cases
    SOLO_SPEC=<file.yml> SOLO_OUT=<out.jsonl> ./solo_harness --test-case="standard table"
    python3 -I std_table.py table <work dir> <out.jsonl>   prints the table

The harness gives each character's HP, armour, the median monster's hit chance on it and its damage a second
(`monster_dps`), the melee and bow damage a second (the attack profile's average blow, its hit chance against the
monster's armour, its recovery: Standard's pair share for the Barbarian's two two-handers included) and the anchor
monster's HP. The clock is continuous: the monsters' HP over the damage a second, divided for a class page by its
gain over the plain blow in stepped fights (fight()'s docstring). The Marksman's passives are not in the profile
(Standard resolves them on the shot): his bow is x 1.15 (Precision) x 1.20 (infusion, the median monster resisting
nothing; both read from class_weapons.yml). Standard holds every stun whole (no diminishing returns), and the Jarl's
stuns count as the time a monster deals nothing. Each class ability's cast recovery is its row's ticks / 60 (Standard
charges the table's recovery), the Runes page's a third of the swing's (melee_recovery_divisor). "HP lost meanwhile"
is what the monsters would take off in that time, as a share of the character's HP (the clock ignores it).
"""
import json, sys, os

LEVELS = {10: dict(stat=30, end=20, weapon=6, armour=4, body=3, page=4, mastery=2),
          30: dict(stat=40, end=30, weapon=10, armour=7, body=6, page=8, mastery=3),
          60: dict(stat=60, end=40, weapon=16, armour=10, body=10, page=12, mastery=4)}
TIER = {10: 0, 30: 1, 60: 2}
# Each build's gear by level (None: not at that level). The Knights' builds are the reference, the best of them at each
# level (phase 7's second ruling): sword and shield, spear and shield, mace and shield (the Jarl's maces), two swords
# from Sword Master, and the two-handed axe at the tiers the Barbarian's axes take.
SHIELD = [99, 102, 103]
GEAR = {
    'knight_sns': [dict(main_hand=11, off_hand=99, armor=94), dict(main_hand=14, off_hand=102, armor=95),
                   dict(main_hand=15, off_hand=103, armor=98)],
    # Hayfork (tier 2), Regnan Trident (11), Triton Trident (15).
    'knight_spear': [dict(main_hand=51, off_hand=99, armor=94), dict(main_hand=54, off_hand=102, armor=95),
                     dict(main_hand=55, off_hand=103, armor=98)],
    'knight_mace': [dict(main_hand=66, off_hand=99, armor=94), dict(main_hand=74, off_hand=102, armor=95),
                    dict(main_hand=75, off_hand=103, armor=98)],
    # Two Knightly Broadswords, two Archangel Broadswords: two swords need Sword Master (ItemRules::wield).
    'knight_dualsw': [None, dict(main_hand=14, off_hand=14, armor=95), dict(main_hand=15, off_hand=15, armor=98)],
    # Battle Axe, Elite Minotaur Axe (39), Minotaur Herdsman Axe (40).
    'knight_2h': [dict(main_hand=36, armor=94), dict(main_hand=39, armor=95), dict(main_hand=40, armor=98)],
    'archer': [dict(main_hand=11, bow=56, armor=89), dict(main_hand=14, bow=59, armor=90),
               dict(main_hand=15, bow=60, armor=92)],
    # Two-handed swords, one in each hand, at the two-handed Knight's axes' tiers (the gated build since 2026-12-12):
    # Iron Two-Handed Sword (4d4, against the Battle Axe's 3d6), Minotaur Battlesword (4d5+8; the Dragonning Blade,
    # item level 13, outranked every level-30 Knight weapon, 11-12: three deciders, 2026-12-12), Headsman's Reaver
    # (4d5+16, the Minotaur Herdsman Axe's 3d7+16). Leather, his usual armour (the user):
    # Leather Jerkin, Caravaner's Leather, Alvarian Leather at the chain's tiers.
    'barbarian': [dict(main_hand=6, off_hand=6, armor=84), dict(main_hand=8, off_hand=8, armor=86),
                  dict(main_hand=10, off_hand=10, armor=88)],
    # The comparison: the two-handed Knight's axes, one in each hand (the first calibration's build).
    'barbarian_axe': [dict(main_hand=36, off_hand=36, armor=84), dict(main_hand=39, off_hand=39, armor=86),
                      dict(main_hand=40, off_hand=40, armor=88)],
    # The maces at the Knights' weapons' tiers (phase 7's ruling): Sturdy Mace, Sun Hammer (12), Trollish Maul (15).
    'jarl': [dict(main_hand=66, off_hand=66, armor=94), dict(main_hand=74, off_hand=74, armor=95),
             dict(main_hand=75, off_hand=75, armor=98)],
    'marksman': [dict(bow=56, armor=89), dict(bow=59, armor=90), dict(bow=60, armor=92)],
}
KNIGHT = ['Knight', 'Cavalier', 'Champion']
CLASSES = {
    'knight_sns': KNIGHT, 'knight_spear': KNIGHT, 'knight_mace': KNIGHT, 'knight_dualsw': KNIGHT, 'knight_2h': KNIGHT,
    'archer': ['Archer', 'WarriorMage', 'MasterArcher'], 'barbarian': ['Barbarian', 'Warmonger', 'Chieftain'],
    'barbarian_axe': ['Barbarian', 'Warmonger', 'Chieftain'],
    'jarl': ['Jarl', 'Thane', 'Warlord'], 'marksman': ['Marksman', 'Sharpshooter', 'Deadeye'],
}
KNIGHT_WEAPON = {'knight_sns': 'Sword', 'knight_spear': 'Spear', 'knight_mace': 'Mace', 'knight_dualsw': 'Sword'}
# Standard's recovery of each ability row (spells.append.txt's recovery ticks / 60).
CAST_RECOVERY = {155: 1.0, 156: 80/60, 157: 1.0, 158: 80/60, 159: 80/60, 160: 2.0, 161: 80/60, 162: 1.0}


def case(kind, level):
    p = LEVELS[level]
    m = p['mastery']
    s = dict(might=p['stat'], intellect=15, personality=15, endurance=p['end'], accuracy=p['stat'] - 5, speed=20,
             luck=15)
    if kind in KNIGHT_WEAPON:
        weapon = KNIGHT_WEAPON[kind]
        # A Knight's Mace stops at Master.
        skills = {weapon: [p['weapon'], min(m, 3) if weapon == 'Mace' else m], 'PlateArmor': [p['armour'], m],
                  'Bodybuilding': [p['body'], m], 'Armsmaster': [p['body'], m]}
        if GEAR[kind][TIER[level]].get('off_hand') in SHIELD:
            skills['Shield'] = [p['armour'], m]
    elif kind == 'knight_2h':
        skills = dict(Axe=[p['weapon'], m], PlateArmor=[p['armour'], m], Bodybuilding=[p['body'], m],
                      Armsmaster=[p['body'], m])
    elif kind in ('barbarian', 'barbarian_axe'):
        skills = {'Sword' if kind == 'barbarian' else 'Axe': [p['weapon'], m], 'LeatherArmor': [p['armour'], m],
                  'Bodybuilding': [p['body'], m], 'Armsmaster': [p['body'], m], 'Fury': [p['page'], m]}
    elif kind == 'jarl':
        skills = dict(Mace=[p['weapon'], m], PlateArmor=[p['armour'], m], Bodybuilding=[p['body'], m],
                      Armsmaster=[p['body'], m], Runes=[p['page'], m])
    elif kind == 'archer':
        s.update(might=15, accuracy=p['stat'])
        skills = dict(Bow=[p['weapon'], m], Sword=[p['weapon'] - 2, m], ChainArmor=[p['armour'], m],
                      Bodybuilding=[p['body'], min(m, 2)])
    else:
        s.update(might=15, accuracy=p['stat'])
        skills = dict(Bow=[p['weapon'], m], ChainArmor=[p['armour'], m], Bodybuilding=[p['body'], min(m, 2)])
    return dict(id=f'{kind}_{level}', kind=kind, cls=CLASSES[kind][TIER[level]], level=level, stats=s, skills=skills,
                items=GEAR[kind][TIER[level]])


def spec(path):
    lines = ['cases:']
    for level in LEVELS:
        for kind in CLASSES:
            if GEAR[kind][TIER[level]] is None:
                continue
            c = case(kind, level)
            lines.append(f"  - id: {c['id']}")
            lines.append(f"    class: {c['cls']}")
            lines.append(f"    level: {level}")
            lines.append('    stats: ' + json.dumps(c['stats']))
            lines.append('    skills: ' + json.dumps(c['skills']))
            lines.append('    items: ' + json.dumps(c['items']))
            lines.append('    spells: []')
    open(path, 'w').write('\n'.join(lines) + '\n')


HP_SCALES = (1.0, 1.2, 1.4, 1.6, 1.8)


def swing(r, kind, af):
    """The damage a second of the build's attack (the Marksman's bow with his passives, as the layer has them)."""
    if kind == 'marksman':
        sp = next(c for c in af.WEAP if c.get('shot_passives'))['shot_passives']
        return r['bow_dps']*(1 + sp['precision_percent']/100)*(1 + sp['infusion_percent']/100)
    return max(r['melee_dps'], r['bow_dps'])


def stepped(af, r, kind, level, page, scale, monsters=3):
    """advfight's class model (or a plain blow) against `monsters` median monsters, their HP x scale: the seconds."""
    c = case(kind, level)
    recovery = r.get('melee_recovery', 1.0) or 1.0
    d0 = dict(hp=1e12, regen_full=0.0, regen_half=0.0, regen_potion=0.0,
              cp_melee=[r['melee_dps']*recovery, 0.0, recovery], my_hit_melee=1.0,
              cp_ability={str(k): v for k, v in CAST_RECOVERY.items()}, leech_melee=0.0, pot_heal_large=0.0,
              bar_hp=r['hp'])
    # Immortal for the clock (Standard's median monsters, three at once, kill any lone character of these levels): the
    # time is the damage measure, the HP the monsters took off is reported apart. A median monster attacks once per
    # 100 recovery ticks (0.6 a second) and lands by the armour roll.
    mons = [dict(hp=r['anchor'][0]*scale, dps=r['monster_dps'], hps=r['hit_on_me']*0.6, boss=False)
            for _ in range(monsters)]
    if page == 'plain':
        return plain_fight(d0, mons)['time']
    group = {'none': (d0, dict(build=kind + '@' + page, skills=dict(c['skills'])))}
    return af.class_fight(group, [], False, page, prebuilt=mons, diminishing=False)['time']


def fight(af, r, kind, level, page, monsters=3):
    """Seconds to kill `monsters` median monsters on a continuous clock: their HP over the build's damage a second
    (no whole-blow steps), and for a class page that time over the page's gain. The gain is the stepped plain fight's
    time over the stepped page fight's, both with the build's real blow and recovery, averaged over the monsters' HP x
    HP_SCALES so that where the last blow falls does not decide it."""
    plain = monsters*r['anchor'][0]/max(1e-9, swing(r, kind, af))
    if page == 'plain' or kind not in ('barbarian', 'barbarian_axe', 'jarl'):
        return dict(time=plain, gain=1.0)
    gains = [stepped(af, r, kind, level, 'plain', k)/stepped(af, r, kind, level, page, k) for k in HP_SCALES]
    gain = sum(gains)/len(gains)
    return dict(time=plain/gain, gain=gain)


def plain_fight(d0, mons):
    """A class with no bar: the same loop with no bonus (realfight's single blow, no resistances)."""
    hp = d0['hp']; t = 0.0; nxt = 0.0
    mons = [dict(x) for x in mons]
    while mons and t < 1800:
        hp -= sum(x['dps'] for x in mons)*0.1
        if hp <= 0:
            return dict(dead=True, time=t, minhp=0.0)
        if nxt <= t:
            mons[0]['hp'] -= d0['cp_melee'][0]
            mons = [x for x in mons if x['hp'] > 1e-9]
            nxt = t + d0['cp_melee'][2]
        t += 0.1
    return dict(dead=False, time=t, minhp=hp/d0['hp'])


def taken(r, seconds, monsters=3):
    """HP the monsters take off in that time, as a share of the character's HP (the killing order ignored)."""
    return r['monster_dps']*monsters*seconds/2/max(1, r['hp'])


BAND = {'barbarian': (1.10, 1.45), 'barbarian_axe': (1.10, 1.45), 'jarl': (1.05, 1.50), 'marksman': (1.05, 1.50)}


def table(work, path):
    sys.argv = [sys.argv[0], work, 'pool_out_nightmare.jsonl']
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import advfight as af
    af.CARRY = 0
    rows = {json.loads(line)['id']: json.loads(line) for line in open(path)}
    print('| Level | Build | Class | HP | AC | Monster hits | Damage /s (profile) | Recovery s | Three monsters: '
          'seconds (plain / page) | Page gain | HP lost meanwhile (page) | ÷ best Knight (plain / page) | ÷ Archer '
          '| Band |')
    print('| --- |' + ' --- |'*13)
    for level in LEVELS:
        res = {}
        for kind in CLASSES:
            r = rows.get(f'{kind}_{level}')
            if r is None:
                continue
            plain = fight(af, r, kind, level, 'plain')
            page = fight(af, r, kind, level, 'party')
            res[kind] = (r, plain, page)
        knights = {k: v[1]['time'] for k, v in res.items() if k.startswith('knight')}
        best = min(knights.values())
        best_kind = min(knights, key=knights.get)
        for kind, (r, plain, page) in res.items():
            ratio = best/page['time']
            ref = res['archer'][1]['time']/page['time'] if kind in ('archer', 'marksman') else None
            band = BAND.get(kind)
            value = ref if kind == 'marksman' else ratio
            flag = '' if band is None else \
                ('in' if band[0] <= value <= band[1] else '**out**') + f' ({band[0]}-{band[1]})'
            name = kind + (' (best)' if kind == best_kind else '')
            print(f"| {level} | {name} | {r['class']} | {r['hp']} | {r['ac']} | "
                  f"{r['hit_on_me']:.2f} | {swing(r, kind, af):.1f} | {r.get('melee_recovery', 0):.2f} | "
                  f"{plain['time']:.1f} / {page['time']:.1f} | {page['gain']:.2f} | "
                  f"{100*taken(r, page['time']):.0f} % | "
                  f"{best/plain['time']:.2f} / {ratio:.2f} | {'' if ref is None else f'{ref:.2f}'} | {flag} |"
                  + (f" {r['warnings']}" if r.get('warnings') else ''))
    print()


if __name__ == '__main__':
    if sys.argv[1] == 'spec':
        spec(sys.argv[2])
    else:
        table(sys.argv[2], sys.argv[3])
