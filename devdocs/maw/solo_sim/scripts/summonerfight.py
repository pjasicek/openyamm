"""Real-group fights with a Summoner's pets (SUMMONER_RESULTS.md): realfight.py's model with the pets as extra
attackers and extra targets.

    python3 summonerfight.py <work dir> <pool_out_<dk>[_party].jsonl>

writes real_<file>.json as realfight.py does. Solo builds without a Summoner are fought by realfight.py itself; a
Summoner solo build (summoner_*) and every party (the reference too, so the variants compare like with like) by
pet_fight below. Env: TUNE (a what-if, below), TALENTS=0, ONLY_PETS=1 (only the cases with pets), RESULT_TAG and
RESULT_DIR (where real_*.json go), JOBS.

The pets, from the game's rules (the harness's `summoner` rows give their numbers: pets.yml through computePetNumbers):
- Whom monsters fight (IndoorWorldRuntime::collectIndoorActorAiFacts and SummonerPetRules petTaunts): the nearest
  target, but a Beast (or a Beast's swarm minion or champion) within taunt reach draws a hostile monster from every
  other target. In a stand-and-trade fight the Beast keeps its guard spot ahead of the party, so while a taunting pet
  lives every monster fights the taunting pets (spread evenly over them); without one, the party as realfight.py
  spreads it. A Fiend keeps its spot behind the party and is never the nearest: monsters never fight it.
- A monster's hit on a pet (monster versus monster, MawCombatRules "monster-vs-monster"): a third of its attack 1 at
  MAW's sizing, whatever the attack, cut by the pet row's resistance (MAW: / 2^(res/100)); a melee blow also by its
  summoner's mastery bonus on that resistance (pets.yml mastery_resistance: the harness's `pet_res_bonus`; the game
  adds it where a monster's blow meets a pet, never to a missile, which no actor resists). It lands by the armour roll
  GameMechanics::monsterAttackHitsArmorClass(pet armour, the pet's summoner's level: petArmorRollLevel):
  (2 L + 5) / (AC + 2 L + 10). Each form's protection cuts incoming damage before Ward. Regeneration ticks during combat.
- A pet's hit on a monster: its blow (pets.yml damage; Empower's percent) cut by the monster's resistance to the
  pet's attack type. Beast melee always lands. Fiends roll at their row's level against the monster's MAW armour
  (MawMonsterRules). A pet strikes every recovery/60 x 1.05 s
  of its row (as monsters do in realfight.py); Empower's Haste and Feeding Frenzy x 1.5.
- The Summoner keeps up what a player keeps up: pets summoned (MAW: free, 20 % of maximum SP reserved per living
  called pet; a dead pet waits its cooldown, then is called again), Ward Ally, Empower Ally and Spirit Link cast
  before the pull (their SP paid, no time) and recast in the fight when they run out, Mend Ally on a pet under 65%
  health, Conjure Swarm at the start of the fight and whenever its cooldown allows, Greater Summoning once a map (on
  its largest group: once between rests). Otherwise it casts its best spell as realfight.py's casters do.
- The Command path (solo only; TALENTS=0 leaves it out): a point every 5 levels, spent as a solo player would
  (COMMAND_ORDER): Pack Leader, Mark Prey, Twin Bond, Feeding Frenzy, Last Stand, Kinship, Swift Return, Iron Hide,
  Bloodied Pact. Iron Hide and Bloodied Pact need Bulwark and Sacrifice Ally, which the model does not cast.
"""
import fileinput
import json
import math, sys, os, collections, statistics

import realfight as rf

S, OUT = rf.S, rf.OUT
DT = rf.DT
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
TALENTS = os.environ.get('TALENTS', '1') != '0'
# realfight.py's resistance order (monsters.json): fire, air, water, earth, spirit, mind, body, light, dark, phys.
RES_COLUMNS = ['Fire', 'Air', 'Water', 'Earth', 'Spirit', 'Mind', 'Body', 'Light', 'Dark', 'Phys']


def load_rows():
    """The monster table as the game has it now (assets_dev/engine/data_tables/monster_data.txt): per row its level,
    armour, recovery, attack types and missiles, spell chance and resistances; and each family's B row level."""
    rows = {}
    engine = os.path.join(REPO, 'assets_dev/engine')
    paths = [os.path.join(engine, 'data_tables/monster_data.txt'),
             os.path.join(engine, 'layers/summoner/monster_data.append.txt')]
    for line in fileinput.FileInput(paths, encoding='latin-1'):
        f = line.rstrip('\n').split('\t')
        if not f or not f[0].strip().isdigit() or len(f) < 38:
            continue
        num = lambda v: int(v) if v.strip().lstrip('-').isdigit() else 0
        res_of = lambda v: 200 if v.strip().lower().startswith('imm') else num(v)
        # Columns 29-38: Fire Air Water Earth Mind Spirit Body Light Dark Phys.
        res = dict(zip(['Fire', 'Air', 'Water', 'Earth', 'Mind', 'Spirit', 'Body', 'Light', 'Dark', 'Phys'],
                       [res_of(v) for v in f[28:38]]))
        rows[int(f[0])] = dict(name=f[1], picture=f[2].strip(), level=num(f[3]), ac=num(f[5]), rec=num(f[14]),
                               a1=f[17].strip() or 'Phys', a1missile=f[19].strip() not in ('', '0'),
                               a2chance=num(f[20]), a2=f[21].strip(), a2missile=f[23].strip() not in ('', '0'),
                               s1chance=num(f[24]), s1=f[25].strip().strip('"'), res=res)
    family_b = {}
    for mid, r in rows.items():
        if r['picture'].endswith(' B'):
            family_b[r['picture'][:-2]] = r['level']
    for mid, r in rows.items():
        r['b_level'] = family_b.get(r['picture'][:-2] if r['picture'][-2:] in (' A', ' B', ' C') else r['picture'],
                                    r['level'])
    return rows


ROWS = load_rows()
TYPE_OF = {'Phys': 'Phys', 'Fire': 'Fire', 'Air': 'Air', 'Water': 'Water', 'Earth': 'Earth', 'Mind': 'Mind',
           'Spirit': 'Spirit', 'Body': 'Body', 'Light': 'Light', 'Dark': 'Dark', 'Ener': 'Phys', 'Pois': 'Body'}
SPELL_SCHOOL = {'Fireball': 'Fire', 'Incinerate': 'Fire', 'Meteor Shower': 'Fire', 'Rock Blast': 'Earth',
                'Mass Distortion': 'Phys'}


def pet_attack_mix(mid, role):
    """[(share, damage type)] of a pet's hits: a Beast's blows (attack 1, no spells or missile: SummonerPetRules); a
    Fiend shoots its missile: attack 1 when it is one (with its spell at the spell's chance), else attack 2."""
    r = ROWS[mid]
    if role == 'beast':
        return [(1.0, TYPE_OF.get(r['a1'], 'Phys'))]
    if r['a1missile']:
        mix = [(1 - r['s1chance']/100, TYPE_OF.get(r['a1'], 'Phys'))]
        if r['s1chance']:
            mix.append((r['s1chance']/100, SPELL_SCHOOL.get(r['s1'].split(',')[0], 'Fire')))
        return mix
    return [(1.0, TYPE_OF.get(r['a2'] or r['a1'], 'Phys'))]


def pet_body_resistance(res, bonus):
    """SummonedPetTypes.h petBodyResistance: the row's resistance plus the mastery bonus, below immunity (200)."""
    return res if res >= 200 or bonus <= 0 else min(res + bonus, 199)


def armour_roll(ac, level):
    """GameMechanics::monsterAttackHitsArmorClass: roll 1..AC+2L+10 (plus a bonus of 0) above AC+5."""
    ac = max(0, ac); level = max(0, level)
    bound = max(1, ac + 2*level + 10)
    return max(0, bound - (ac + 5))/bound


def monster_armour(actor):
    """A hostile's armour under MAW: the current table's row armour x (level + 10) / (B row level + 10)."""
    r = ROWS.get(actor[0])
    if r is None:
        return 0
    return round(r['ac']*(actor[1] + 10)/(r['b_level'] + 10))


# --- the Command path ------------------------------------------------------------------------------------------
COMMAND_ORDER = [('pack_leader', 3, 0), ('mark_prey', 3, 0), ('twin_bond', 1, 3), ('feeding_frenzy', 3, 2),
                 ('last_stand', 3, 2), ('kinship', 3, 3), ('swift_return', 3, 0), ('iron_hide', 3, 3),
                 ('bloodied_pact', 1, 3)]


def command_talents(level, mastery):
    points = level//5
    ranks = {}
    for tid, top, need in COMMAND_ORDER:
        if mastery < need:
            continue
        take = min(top, points)
        if take:
            ranks[tid] = take
            points -= take
    return ranks


# --- a what-if: the pets' numbers from other pets.yml knobs (TUNE=<file.json>) ----------------------------------------
# The harness gives each pet's numbers from today's pets.yml; with TUNE they are worked out again here from the same
# inputs (the anchor, Summoning, Intellect, Personality) as computePetNumbers does (SummonerPets.cpp), so a knob can be
# tried without a harness run. Keys as pets.yml's (mastery_step a list of four, kinds.<kind>.hp_share ...), plus
# swarm_share and champion_share (SummoningSpellRules.h), ward_share and mend_share (MAW's), and pets.yml
# rulesets.maw's: maw_scale {hp, damage, armor}, maw_level_scale (a list of [level, factor]), maw_skill_percent and
# maw_extra_summoner_share (with the party's Summoners counted from the fight's members). The fights are MAW's, so
# kinds.<kind>.damage_share stands for MAW's own share where pets.yml sets one (rulesets.maw.kind_damage_share).
# The harness run after a change checks the same numbers.
TUNE = json.load(open(os.environ['TUNE'])) if os.environ.get('TUNE') else None


def level_scale(level):
    """rulesets.maw level_scale at the summoner's level: log-log between the points, flat past the ends."""
    points = (TUNE or {}).get('maw_level_scale')
    if not points:
        return 1.0
    if level <= points[0][0]:
        return points[0][1]
    for (l0, f0), (l1, f1) in zip(points, points[1:]):
        if level <= l1:
            t = math.log(level/l0)/math.log(l1/l0)
            return math.exp(math.log(f0) + t*(math.log(f1) - math.log(f0)))
    return points[-1][1]


def skill_percent():
    return TUNE.get('maw_skill_percent', TUNE['skill_percent'])


def stat_factor(d):
    total = max(0, d['intellect']) + max(0, d['personality'])
    return (1 + 0.01*min(total, 50) + 0.003*min(100, max(0, total - 50))
            + max(0, total - 150)/TUNE['stat_divisor'])


def tuned_numbers(d0, kind, what, summoners=1):
    """[monster id, HP, damage, armour] of a pet ('', '_pair', 'swarm', 'champion') under TUNE; `summoners` the
    party's Summoners (SummonerPetRulesetRow::summonerShare)."""
    key = {'': kind, '_pair': kind + '_pair', 'swarm': 'swarm_' + kind, 'champion': 'champion_' + kind}[what]
    mid = d0[key][0]
    if TUNE is None or not d0[key][1]:
        return d0[key]
    k = TUNE['kinds'][kind]
    mastery = {'swarm': 1, 'champion': 4}.get(what, d0['mastery'])
    steps = TUNE.get('maw_mastery_step', TUNE['mastery_step'])
    # The level scale is on the step: HP, damage and armour (computePetNumbers).
    step = steps[mastery - 1]*(TUNE['grandmaster_pair_share'] if what == '_pair' else 1.0)*level_scale(d0['level'])
    share = {'swarm': TUNE['swarm_share'], 'champion': TUNE['champion_share']}.get(what, 1.0)
    skill = 1 + skill_percent()/100*d0['skill']
    stats = stat_factor(d0)
    hp = k['hp_share']*d0['anchor_hp']*step*skill*stats*share
    dmg = k['damage_share']*d0['anchor_dmg']*step*skill*stats*share
    ac = k['armor_share']*d0['anchor_ac']*step*skill*stats
    scale = TUNE.get('maw_scale', {})
    hp, dmg, ac = hp*scale.get('hp', 1.0), dmg*scale.get('damage', 1.0), ac*scale.get('armor', 1.0)
    stack = (1 + (summoners - 1)*TUNE.get('maw_extra_summoner_share', 1.0))/max(1, summoners)
    hp, dmg = hp*stack, dmg*stack
    return [mid, max(1, round(hp)), max(1, round(dmg)), max(0, round(ac))]


# --- one fighter with its pets -------------------------------------------------------------------------------------
def make_member(group, solo, summoners=1):
    d0, m0 = next(iter(group.values()))
    ms = None
    sk = m0['skills'].get('ManaShield')
    if sk:
        ms = (rf.MS_FRAC[sk[1]], 5 if sk[0] >= 50 else 1 + min(sk[0], 50)**1.4/60)
    regen = d0['regen_full']
    m = dict(d=d0, m=m0, full=d0['hp'], hp=d0['hp'], sp=d0['sp'], sp_full=d0['sp'], nxt=0.0, attacks=rf.player_attacks(group),
             alive=True, regen=regen, gm=regen > 0 and d0['regen_half']/regen > 1.2, ms=ms,
             heals=d0.get('heals') or [[0, 0, 0], [0, 0, 0]], summoner=bool(m0.get('pets')) and 'beast' in d0,
             pets=[], last_hit=-99.0)
    if not m['summoner']:
        return m
    mastery = d0['mastery']
    talents = command_talents(int(d0['level']), mastery) if solo and TALENTS else {}
    m['talents'] = talents
    leader = 1 + 0.05*talents.get('pack_leader', 0)
    twins = mastery >= 4 or (mastery >= 3 and talents.get('twin_bond'))
    pair = mastery >= 2 and len(m0['pets']) >= 2 and (twins or m0['pets'][0] != m0['pets'][1])
    kinds = list(m0['pets'][:2] if pair else m0['pets'][:1])
    kinds = [k if (k != 'fiend' or mastery >= 2) else 'beast' for k in kinds]
    m['called'] = []
    # Every pet's body: its summoner's level for the monsters' armour roll, its mastery's resistance bonus.
    def body(key):
        return dict(lv=int(d0['level']), res_bonus=d0['pet_res_bonus'],
                    protection=d0[key + '_protection']/100, regen=d0[key + '_regen']*leader)
    for k in kinds:
        mid, hp, dmg, ac = tuned_numbers(d0, k, '_pair' if pair else '', summoners)
        m['called'].append(dict(kind=k, mid=mid, max=hp*leader, dmg=dmg*leader, ac=ac, **body(k + ('_pair' if pair else ''))))
    last = kinds[-1]
    m['last_kind'] = last
    sw = tuned_numbers(d0, last, 'swarm', summoners)
    m['swarm'] = dict(kind=last, mid=sw[0], max=sw[1]*leader, dmg=sw[2]*leader, ac=sw[3], **body('swarm_' + last)) if sw[1] else None
    ch = tuned_numbers(d0, last, 'champion', summoners)
    m['champion'] = dict(kind=last, mid=ch[0], max=ch[1]*leader, dmg=ch[2]*leader, ac=ch[3], **body('champion_' + last)) if ch[1] else None
    m['spells'] = {int(k): v for k, v in d0['spells'].items()}
    m['reserve'] = d0['reserve_pct']/100
    m['cooldown'] = d0['pet_cooldown_s']*(1 - {0: 0, 1: 0.2, 2: 0.35, 3: 0.5}[talents.get('swift_return', 0)])
    m['link_pct'] = (d0['link_pct'] + {0: 0, 1: 10, 2: 15, 3: 20}[talents.get('kinship', 0)])/100 if mastery >= 3 else 0
    m['empower'] = d0['empower_pct']/100 if mastery >= 2 else 0
    m['mark'] = 0.1*talents.get('mark_prey', 0)
    m['frenzy_s'] = {0: 0, 1: 6, 2: 8, 3: 10}[talents.get('feeding_frenzy', 0)]
    m['last_stand'] = talents.get('last_stand', 0) > 0
    # Ward Ally's shield and Mend Ally's heal (SummoningSpell::anchoredAmount: a share of the anchor's HP by the skill,
    # the mastery's step and the combined stat factor), worked out again under TUNE.
    m['ward'], m['mend'] = d0['ward'], d0['mend']
    if TUNE is not None:
        grow = (d0['anchor_hp']*level_scale(d0['level'])*(1 + skill_percent()/100*d0['skill'])
                *stat_factor(d0))
        # As SummoningSpellRules anchoredAmount: rounded, at least 1 (the harness's integers).
        step = TUNE['mastery_step'][max(1, mastery) - 1]
        m['ward'] = max(1, math.floor(TUNE.get('ward_share', 0.85)*step*grow + 0.5))
        m['mend'] = max(1, math.floor(TUNE.get('mend_share', 1.6)*step*grow + 0.5))
    return m


def new_pet(owner, spec, timed=0.0, called=True):
    return dict(spec, owner=owner, hp=spec['max'], ward=0.0, timed=timed, called=called, taunt=spec['kind'] == 'beast',
                mix=pet_attack_mix(spec['mid'], spec['kind']), row=ROWS[spec['mid']], dealt=0.0, alive=True, nxt=-1.0)


def pet_fight(groups, actors, potions, champion_ok=False, solo=True):
    """The fight of one fighter (solo) or a party (one harness group per member), with every Summoner's pets."""
    summoners = sum(1 for g in groups for d, m in [next(iter(g.values()))] if m.get('pets') and 'beast' in d)
    st = [make_member(g, solo, max(1, summoners)) for g in groups]
    pets = []
    for i, m in enumerate(st):
        if not m['summoner']:
            continue
        m['dead_since'] = {}
        for spec in m['called']:
            pets.append(new_pet(i, spec))
        m['ward_t'] = m['emp_t'] = m['link_t'] = -1.0
        m['swarm_cd'] = 0.0
        m['champion_ok'] = champion_ok and m['champion'] is not None
        m['bond'] = 0.0; m['frenzy'] = 0.0; m['stand_used'] = False
        m['sp_cap'] = m['sp_full']*(1 - m['reserve']*len(m['called']))
        m['sp'] = m['sp_cap']
        # Before the pull: Ward Ally (145), Empower Ally (148, Expert) and Spirit Link (150, Master).
        for sid, key, dur in ((145, 'ward_t', m['d']['ward_s']), (148, 'emp_t', m['d']['empower_s']),
                              (150, 'link_t', m['d']['link_s'])):
            cost, rec, known = m['spells'][sid]
            if known and m['sp'] >= cost:
                m['sp'] -= cost; m[key] = dur
                if sid == 145:
                    for p in pets:
                        if p['owner'] == i:
                            p['ward'] = m['ward']
    mons = [dict(hp=a[2], max=a[2], dps=[rf.monster_dps(a, m['d']) for m in st], a=a, ac=monster_armour(a),
                 acts=rf.monster_actions(a), interval=max(rf.MON[str(a[0])]['rec'], 10)/60*1.05)
            for a in actors]
    mons.sort(key=lambda x: -sum(x['dps'])/max(1, x['hp']))
    ref_hp = statistics.median(x['max'] for x in mons)
    cache = {}

    def dps_on_pet(x, p):
        key = (id(x), id(p['row']), p['ac'], p['lv'], p['res_bonus'])
        if key not in cache:
            v = 0.0
            for prob, dmg, t, missile in x['acts']:
                if dmg <= 0:
                    continue
                res = p['row']['res'].get(t if t in p['row']['res'] else 'Phys', 0)
                if not missile:
                    res = pet_body_resistance(res, p['res_bonus'])
                v += prob*(x['a'][3]/3)/2**(min(max(0, res), 200)/100)*armour_roll(p['ac'], p['lv'])
            cache[key] = v/x['interval']
        return cache[key]*(1 - p['protection'])

    def pet_blow(p, x, m):
        """A pet's next blow on monster x: its hit chance, the expected damage and the seconds to its next blow."""
        key = ('out', id(x), id(p['row']), p['kind'], p['dmg'])
        if key not in cache:
            hit = 1.0 if p['kind'] == 'beast' else armour_roll(x['ac'], p['row']['level'])
            cache[key] = (hit, sum(share*p['dmg']/rf.resist_div(x['a'], t_) for share, t_ in p['mix'])*hit)
        hit, per = cache[key]
        speed = 1.0
        if m['emp_t'] > 0 and m['empower']:
            speed *= 1.5
        if m.get('frenzy', 0) > 0:
            speed *= 1.5
        bonus = (1 + m['empower'] if m['emp_t'] > 0 else 1)*(1 + m['mark'] if t - m['last_hit'] < 5 else 1)
        return hit, per*bonus, max(p['row']['rec'], 10)/60*1.05/speed

    t = 0.0; drinks = 0; deaths = 0; minshare = 1.0; pet_deaths = 0; pet_dealt = 0.0; hero_dealt = 0.0; taken = 0.0
    total_full = sum(m['full'] for m in st)
    while mons and t < 1800:
        living = [i for i, m in enumerate(st) if m['alive']]
        if not living:
            break
        alive = len(mons)
        taunters = [p for p in pets if p['alive'] and p['taunt']]
        # Monsters' damage: on the taunting pets while one lives, else spread over the living members.
        incoming = {i: 0.0 for i in living}
        if taunters:
            for x in mons:
                for p in taunters:
                    dmg = dps_on_pet(x, p)/len(taunters)*DT
                    if p['ward'] > 0:
                        absorbed = min(p['ward'], dmg); p['ward'] -= absorbed; dmg -= absorbed
                    p['hp'] -= dmg
                    m = st[p['owner']]
                    if m['summoner'] and m['frenzy_s']:
                        m['bond'] += 5*sum(pr for pr, d, *_ in x['acts'] if d > 0)/x['interval']*armour_roll(p['ac'], p['lv'])*DT/len(taunters)
        else:
            for i in living:
                incoming[i] = sum(x['dps'][i] for x in mons)/len(living)*DT
        for i in living:
            m = st[i]
            dmg = incoming[i]
            if m['summoner'] and dmg > 0 and m['link_t'] > 0 and m['link_pct']:
                own = [p for p in pets if p['alive'] and p['owner'] == i]
                if own:
                    p = max(own, key=lambda p: p['hp'] + p['ward'])
                    moved = min(dmg*m['link_pct'], max(0.0, p['hp'] - 1) + p['ward'])
                    w = min(p['ward'], moved); p['ward'] -= w; p['hp'] -= moved - w
                    dmg -= moved
            if m['ms'] and m['sp'] > 0:
                absorb = dmg*m['ms'][0]; cost = absorb/m['ms'][1]
                if cost > m['sp']:
                    absorb = m['sp']*m['ms'][1]; cost = m['sp']
                m['sp'] -= cost; dmg -= absorb
            before = m['hp']
            m['hp'] -= dmg
            taken += max(0.0, dmg)
            r = m['regen']*(1 + (1 - max(m['hp']/m['full'], -1))**2) if m['gm'] else m['regen']
            m['hp'] = min(m['full'], m['hp'] + (r + m['d']['regen_potion'])*DT)
            cap = m.get('sp_cap', m['sp_full'])
            m['sp'] = min(cap, m['sp'] + m['d']['sp_per_s']*DT)
            if potions and m['hp'] < 0.35*m['full'] and m['nxt'] <= t:
                m['hp'] = min(m['full'], m['hp'] + m['d']['pot_heal_large']); drinks += 1; m['nxt'] = t + 1.0
            if m['hp'] <= 0 and m['summoner'] and m['last_stand'] and not m['stand_used']:
                own = [p for p in pets if p['alive'] and p['owner'] == i]
                if own:
                    p = min(own, key=lambda p: p['hp']); p['hp'] = 0
                    m['hp'] = max(1.0, before); m['stand_used'] = True
            if m['hp'] <= 0:
                m['alive'] = False; deaths += 1
        # Pets that fell; timed ones that ran out.
        for p in pets:
            if p['alive'] and (p['hp'] <= 0 or (p['timed'] and p['timed'] <= t)):
                p['alive'] = False
                if p['hp'] <= 0:
                    pet_deaths += 1
                m = st[p['owner']]
                if p['called']:
                    m['dead_since'][id(p)] = (t, p)
                    m['sp_cap'] = m['sp_full']*(1 - m['reserve']*sum(1 for q in pets if q['alive'] and q['called'] and q['owner'] == p['owner']))
        living = [i for i in living if st[i]['alive']]
        if not living:
            break
        minshare = min(minshare, sum(st[i]['hp'] for i in living)/total_full)
        # Timers.
        for m in st:
            if m['summoner']:
                for key in ('ward_t', 'emp_t', 'link_t', 'frenzy'):
                    m[key] -= DT
                m['swarm_cd'] -= DT
                if m['frenzy_s'] and m['frenzy'] <= 0 and m['bond'] >= 100:
                    m['bond'] = 0; m['frenzy'] = m['frenzy_s']
        # The pets strike the party's focus (the first monster of the kill order), a blow each recovery: its expected
        # damage (hit chance x blow), without spilling past a kill, as the members' own attacks.
        for p in pets:
            if not p['alive'] or not mons:
                continue
            m = st[p['owner']]
            p['hp'] = min(p['max'], p['hp'] + p['regen']*DT)
            if p['nxt'] < 0:
                p['nxt'] = t
            if p['nxt'] > t:
                continue
            x = next((x for x in mons if x['hp'] > 0), None)
            if x is None:
                break
            hit, per, interval = pet_blow(p, x, m)
            landed = min(per, x['hp']); x['hp'] -= per; p['dealt'] += landed; pet_dealt += landed
            p['nxt'] = t + interval
            if m['frenzy_s'] and m['frenzy'] <= 0:
                m['bond'] = min(100.0, m['bond'] + 8*hit)
        mons = [x for x in mons if x['hp'] > 1e-9]
        # Members act.
        for i in living:
            m = st[i]
            if m['nxt'] > t or not mons:
                continue
            if m['summoner'] and summoner_upkeep(m, i, pets, t):
                continue
            hurt = sorted(living, key=lambda j: st[j]['hp']/st[j]['full'])
            low = st[hurt[0]]
            heal, cure = m['heals'][0], m['heals'][1]
            if low['hp'] < 0.6*low['full']:
                several = sum(1 for j in living if st[j]['hp'] < 0.75*st[j]['full']) >= 2
                if cure[0] > 0 and several and m['sp'] >= cure[1]:
                    for j in living:
                        st[j]['hp'] = min(st[j]['full'], st[j]['hp'] + cure[0])
                    m['sp'] -= cure[1]; m['nxt'] = t + max(cure[2], 0.3)
                    continue
                if heal[0] > 0 and m['sp'] >= heal[1]:
                    low['hp'] = min(low['full'], low['hp'] + heal[0])
                    m['sp'] -= heal[1]; m['nxt'] = t + max(heal[2], 0.3)
                    continue
            usable = [a for a in m['attacks'] if a['cost'] <= m['sp']]
            cap = m.get('sp_cap', m['sp_full'])

            def value(a):
                hits = max(1, math.ceil(rf.AOE_SHARE*len(mons))) if a['aoe'] and len(mons) > 1 else 1
                v = sum(a['dmg']/rf.divisor(x['a'], a) for x in mons[:hits])/a['rec']
                if a['cost'] and m['sp'] < 0.5*cap:
                    v *= min(1.0, m['d']['sp_per_s']*a['rec']/a['cost'])
                return v
            a = max(usable, key=value)
            if a['cost']:
                m['sp'] -= a['cost']
            hits = min(len(mons), max(1, math.ceil(rf.AOE_SHARE*len(mons)))) if a['aoe'] else 1
            dealt = 0.0
            for x in mons[:hits]:
                landed = a['dmg']/rf.divisor(x['a'], a)
                dealt += min(landed, x['hp']); x['hp'] -= landed
            hero_dealt += dealt
            if a['leech'] > 0:
                m['hp'] = min(m['full'], m['hp'] + max(dealt/ref_hp*a['leech']*m['full'],
                              m['full']*a['leech']/5*a['rec']*60/100/(2.5 if a['aoe'] else 1)))
            m['last_hit'] = t
            mons = [x for x in mons if x['hp'] > 1e-9]
            m['nxt'] = t + a['rec']
        t += DT
    wiped = not any(m['alive'] for m in st)
    return dict(dead=wiped, minhp=0.0 if wiped else minshare, time=t, drinks=drinks, deaths=deaths,
                pet_deaths=pet_deaths, pet_share=pet_dealt/max(1e-9, pet_dealt + hero_dealt), taken=taken)


def summoner_upkeep(m, i, pets, t):
    """The Summoner's action when one is due (True when it took it): a fallen pet called again, the champion, the
    swarm, Mend, then Ward, Empower and Spirit Link as they run out."""
    sp = m['spells']
    own = [p for p in pets if p['alive'] and p['owner'] == i]

    def cast(sid):
        cost, rec, known = sp[sid]
        if not known or m['sp'] < cost:
            return False
        m['sp'] -= cost; m['nxt'] = t + rec
        return True
    for key, (since, dead) in list(m['dead_since'].items()):
        if t - since >= m['cooldown'] and cast(144 if dead['kind'] == 'beast' else 147):
            del m['dead_since'][key]
            spec = next(s for s in m['called'] if s['kind'] == dead['kind'])
            pets.append(new_pet(i, spec))
            m['sp_cap'] = m['sp_full']*(1 - m['reserve']*sum(1 for q in pets if q['alive'] and q['called'] and q['owner'] == i))
            m['sp'] = min(m['sp'], m['sp_cap'])
            return True
    if m['champion_ok'] and cast(154):
        m['champion_ok'] = False
        pets.append(new_pet(i, m['champion'], timed=t + m['d']['champion_s'], called=False))
        return True
    if m['swarm'] and m['swarm_cd'] <= 0 and cast(153):
        m['swarm_cd'] = 60.0
        for _ in range(int(m['d']['swarm_n'])):
            pets.append(new_pet(i, m['swarm'], timed=t + m['d']['swarm_s'], called=False))
        return True
    if any(p['hp'] < 0.65*p['max'] for p in own) and cast(146):
        for p in own:
            p['hp'] = min(p['max'], p['hp'] + m['mend'])
        return True
    if own and (m['ward_t'] <= 0 or any(p['ward'] <= 0 for p in own)) and cast(145):
        m['ward_t'] = m['d']['ward_s']
        for p in own:
            p['ward'] = max(p['ward'], m['ward'])
        return True
    if m['emp_t'] <= 0 and m['empower'] and own and cast(148):
        m['emp_t'] = m['d']['empower_s']
        return True
    if m['link_t'] <= 0 and m['link_pct'] and own and cast(150):
        m['link_t'] = m['d']['link_s']
        return True
    return False


def evaluate(key_group):
    key, group = key_group
    party = key[0] == 'party'
    variant = key[1] if party else None
    members = list(group.values()) if party else None
    has_pets = any(next(iter(g.values()))[1].get('pets') for g in members) if party else \
        bool(next(iter(group.values()))[1].get('pets'))
    # A build without pets is realfight.py's; every party (the reference too) is fought here, so the parties with
    # Summoners compare with the reference in one model, with the damage the members take.
    if not has_pets and not party:
        return rf.evaluate((key, group))
    d0, m0 = next(iter((members[0] if party else group).values()))
    run = lambda actors, potions, champ: pet_fight(members if party else [group], actors, potions, champ, not party)
    full = sum(next(iter(g.values()))[0]['hp'] for g in members) if party else d0['hp']
    maps = rf.FIGHTS.get(f"{m0.get('tag', m0['diff'])}|{m0['seed']}|{m0['Lc']}", [])
    res = []
    for mp in maps:
        groups = collections.defaultdict(list)
        for a in mp['actors']:
            groups[a[4]].append(a)
        biggest = max(groups, key=lambda g: sum(a[2] for a in groups[g])) if groups else None
        per = []
        for gi, actors in groups.items():
            champ = gi == biggest
            f = run(actors, False, champ)
            fp = run(actors, True, champ) if f['dead'] or f.get('deaths') else f
            chunks = [actors[i:i + 4] for i in range(0, len(actors), 4)]
            pulls = [run(c, False, champ and n == 0) for n, c in enumerate(chunks)]
            pulls_p = [run(c, True, champ and n == 0) if x['dead'] or x.get('deaths') else x
                       for n, (c, x) in enumerate(zip(chunks, pulls))]
            incoming = sum(sum(rf.monster_dps(a, next(iter(g.values()))[0]) for g in members)/len(members)
                           if party else rf.monster_dps(a, d0) for a in actors)
            per.append(dict(n=len(actors), dead=f['dead'], deadp=fp['dead'], time=fp['time'], drinks=fp['drinks'],
                            dead4=any(x['dead'] for x in pulls), dead4p=any(x['dead'] for x in pulls_p),
                            time4=sum(x['time'] for x in pulls_p), drinks4=sum(x['drinks'] for x in pulls_p),
                            deaths=fp.get('deaths', 0) if party else int(fp['dead']),
                            deaths4=sum(x.get('deaths', 0) if party else int(x['dead']) for x in pulls_p),
                            minhp=f['minhp'], pet_deaths=fp['pet_deaths'], pet_share=fp['pet_share'],
                            taken=fp['taken'], taken4=sum(x['taken'] for x in pulls_p),
                            lv=max(a[1] for a in actors), dps=incoming/full))
        res.append(dict(file=mp['file'], next=mp.get('next', 0), level=mp['level'], monsters=len(mp['actors']),
                        groups=per))
    build = ('party' if variant == 'base' else 'party_' + variant) if party else m0['build'] + ('' if TALENTS else '_notal')
    return dict(build=build, label=build if party else m0['label'], cls=m0.get('cls'), promoted=m0.get('promoted'),
                Lc=m0['Lc'], diff=m0['diff'], seed=m0['seed'], party=party, level=m0.get('actual_level', m0['Lc']),
                hp=full, maps=res, talents=TALENTS and not party)


if __name__ == '__main__':
    rows = {}
    for line in open(S + '/' + OUT):
        d = json.loads(line); rows[d['id']] = d
    rf.power_unit.check(rows.values(), OUT)
    groups = collections.defaultdict(dict)
    for cid, d in rows.items():
        m = rf.meta[cid]
        if m.get('party'):
            v = m.get('variant') or 'base'
            groups[('party', v, m['Lc'], m['diff'], m['seed'])].setdefault((m.get('slot'), m['build']), {})[m['spell'] or 'none'] = (d, m)
        else:
            groups[(m['build'], m['Lc'], m['diff'], m['seed'])][m['spell'] or 'none'] = (d, m)
    # ONLY_PETS=1: only the cases with pets (the run without the Command path, RESULT_TAG=_notal).
    items = [(k, g) for k, g in groups.items()
             if os.environ.get('ONLY_PETS', '0') == '0' or any(m.get('pets') for v in g.values()
                                                             for _, m in (v.values() if k[0] == 'party' else [v]))]
    import multiprocessing
    multiprocessing.set_start_method('fork')
    with multiprocessing.Pool(int(os.environ.get('JOBS', '12'))) as pool:
        results = pool.map(evaluate, items, chunksize=2)
    suffix = os.environ.get('RESULT_TAG', '')
    # RESULT_DIR: another folder for the results (a what-if run beside the real ones).
    json.dump(results, open(os.environ.get('RESULT_DIR', S) + '/real_' + OUT.replace('.jsonl', suffix + '.json'), 'w'))
    print(len(results), 'cases')
