"""The advanced classes' fights (advanced_classes/RESULTS.md): ../../scripts/realfight.py's real groups, every build
fought as realfight fights it, with the Barbarian's and the Jarl's class bars and ability pages and the Marksman's
shots added.

    python3 -I advfight.py <work dir> pool_out_<dk>.jsonl

realfight.py is imported unchanged (its power unit checked by power_unit.check). The class numbers are read from the
layer's data (assets_dev/engine/layers/advanced_classes/class_resources.yml, class_abilities.yml, class_weapons.yml),
so a changed number there changes these fights without a harness run; what the harness measures (the blow, its
add-on part, recovery, the two-hander pair share, cast recoveries) needs one.

The class model (expected values in realfight's 0.1 s steps, as its fight()):

- Gains as ClassResources (WoW's rage rules, user 2026-12-12): a landed blow (the swing's hit chance) its recovery in
  seconds x per_recovery_second x (1 + off_hand_share) with a weapon in each hand (both builds); a kill per_kill (0
  now); a monster's landed hit per_hit_taken + per_health_percent_taken for each per cent of full HP it took, at most
  hit_taken_cap (each monster's mean hit; before 2026-12-12: per_hit_taken at most once in hit_taken_interval
  seconds, r / (1 + r) gains a second at r hits a second); x low_health.multiplier below its share of HP (the
  Barbarian), all at most limit_per_second in each second; nothing while Frenzy rages.
- The Barbarian's bonus: the blow's roll (the swing less its add-on part) x (1 + min(Enrage + Frenzy's 20, 60) %),
  Frenzy's recovery / 1.2. Enrage (the bar's `enrage:`, user 2026-12-12): each spend of the bar (Cleave, Frenzy,
  Second Wind, Whirlwind, Terrify) enrages him for `seconds`, max_percent x spent / (spent + half_at); a new spend
  takes the larger of the two or, with `stacks: true`, adds them up to max_percent; the time starts again.
  A bar with damage_percent_per_point (the held-bar bonus before 2026-12-12) reads it as before: x the bonus bar (the
  bar, Frenzy's start bar while it rages, the full bar while Whirlwind spins), recovery x 0.9 from a 50 bonus bar.
- Abilities by the Fury/Runes mastery (Novice, Expert, Master; Grandmaster's changes from class_abilities.yml), cast by
  the class's default orders (layer.yml), each cast taking its recovery as the rules charge it (harness `cp_ability`):
  party page Second Wind (HP below 40 %), Frenzy (bar 100), Cleave, the blow; solo page (`barbarian@solo`, the page a
  MAW solo run offers, played here without talents) Second Wind, Whirlwind (bar 100), Terrify (HP below 60 %), the
  blow; the Jarl Thunderclap (a full bar, or its cost), Thunder Rune, Thunder Bolt, the blow.
- Cleave: its 3 blows also strike the next 2 (Grandmaster 3) monsters of the kill order for the share of the blow.
  Thunder Rune: while it burns, each blow also strikes the next monster for its share, as Air. Thunder Bolt: the share
  of a blow on the target (physical), a 1 s stun. A lone target (no other monster): the rune strikes the target
  itself for its lone_share. The Runes casts recover in the swing's recovery / melee_recovery_divisor (a third).
  Thunderclap: 150 % of a blow as Air on CONE_SHARE of the living monsters (the target first; 90 degrees 0.5, 120 degrees 0.65), a 1.5 s stun. Whirlwind:
  each spin every monster in reach (realfight's area share, 0.75 of the living) for the share of a blow; no attacks
  while spinning. Terrify: every monster but the one being hit stops attacking for its seconds (the next target is freed
  when struck). Stuns and fear through MAW's diminishing returns (CrowdControlDiminishing.cpp: the last 20 s's share
  under control, multipliers 1/0.75/0.5/0.25/0; bosses hold half). A stunned or fleeing monster deals nothing.
- Knockback and the mace's paralysis roll are not modelled (both help the Jarl).

The Marksman (`marksman@bow`, `marksman@blaster`, `marksman@rifle`, `marksman@blaster18`): shots from the harness
probe (`mk_bow`, `mk_13004`, `mk_13009`), which already carry Precision (MAW resolves it); the infusion is the probe's
mean infusion damage, resisted by the mean of the four elements. The bow's arrows are physical (Grandmaster: the lower
of fire and physical); a blaster shot is energy, never resisted. `@blaster18` is the Blaster V shot at the delay of a
÷ 1.8 divisor (the probe's recovery x 1.7 / 1.8 from Bow Master).

The bar carries from group to group (CARRY=1, the default): a group starts with what the case's previous fight left
less CARRY_DRAIN (5: the 4 s hold and 4 s of the 1.25-a-second drain of a short walk), and its cooldowns where the
previous fight left them less WALK_SECONDS (8); CARRY=0 starts every group at START_BAR with every ability ready.

Writes real_<OUT>.json (realfight's format, so its aggregation serves) and kill_<dk>.json, the kill-time view: every
group of the case's maps, the character never hit, total HP over the time to kill (resistances and overkill counted);
and for the Barbarian and the Jarl the single-target view (`single_<page>`: 60 s on one monster that never dies, never
hits back and resists nothing, the bar from blows alone; `single_plain` the plain swing a second, for every melee
build with the class probe).
"""
import json, math, sys, os, collections, statistics, multiprocessing

import yaml

S, OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], S, OUT]
HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.join(HERE, '..', '..', 'scripts')
sys.path.insert(0, SHARED)
import realfight as rf
import power_unit

REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
LAYER = os.path.join(REPO, 'assets_dev', 'engine', 'layers', 'advanced_classes')
# CLASS_RESOURCES, CLASS_ABILITIES, CLASS_WEAPONS: another file to fight with (a trial of the numbers without editing
# the layer).
RES = {r['id']: r for r in yaml.safe_load(open(os.environ.get(
    'CLASS_RESOURCES', os.path.join(LAYER, 'class_resources.yml'))))['resources']}
ABIL = {a['id']: a for a in yaml.safe_load(open(os.environ.get(
    'CLASS_ABILITIES', os.path.join(LAYER, 'class_abilities.yml'))))['abilities']}
WEAP = yaml.safe_load(open(os.environ.get('CLASS_WEAPONS', os.path.join(LAYER, 'class_weapons.yml'))))['classes']
START_BAR = float(os.environ.get('START_BAR', '0'))
CARRY = int(os.environ.get('CARRY', '1'))
CARRY_DRAIN = float(os.environ.get('CARRY_DRAIN', '5'))
INFUSION_NOW = float(next(c for c in WEAP if c.get("shot_passives"))["shot_passives"]["infusion_percent"])
PROBE_INFUSION = float(os.environ.get('PROBE_INFUSION', INFUSION_NOW))
WALK_SECONDS = float(os.environ.get('WALK_SECONDS', '8'))
# ramp.py: end a fight at the first Cleave (the Jarl: Thunder Rune), the plain page's at the first full bar.
RAMP_STOP = int(os.environ.get('RAMP_STOP', '0'))
CONE_SHARE = {90: 0.5, 120: 0.65}
ELEMENTS = ('Fire', 'Air', 'Water', 'Earth')
CLASS_BUILDS = {'barbarian': ['party', 'solo', 'plain'], 'barbarian_axe': ['party', 'solo', 'plain'],
                'jarl': ['party', 'plain'], 'marksman': ['bow', 'blaster', 'rifle', 'blaster18']}
# The builds with a class bar and page (class_fight): the Barbarian on two-handed swords (gated since 2026-12-12), the
# same Barbarian on two-handed axes (the comparison), the Jarl.
BAR_BUILDS = ('barbarian', 'barbarian_axe', 'jarl')


def number(ability, key, skill, gm):
    """An ability's number: the Grandmaster block's value when it has one, else the base."""
    a = ABIL[ability]
    if gm and key in a.get('grandmaster', {}):
        v = a['grandmaster'][key]
        if isinstance(v, dict) and isinstance(a.get(key), dict):
            return {**a[key], **v}
        return v
    return a.get(key)


def scaled(spec, skill):
    """cooldown / duration / share: a plain number, or {seconds|base, per_point, minimum|maximum|cap}."""
    if not isinstance(spec, dict):
        return float(spec)
    base = spec.get('seconds', spec.get('base', 0))
    v = base + spec.get('per_point', 0)*skill
    if 'minimum' in spec:
        v = max(v, spec['minimum'])
    if 'maximum' in spec:
        v = min(v, spec['maximum'])
    if 'cap' in spec:
        v = min(v, spec['cap'])
    return v


def dr_multiplier(share):
    return 0 if share >= 0.6 else 0.25 if share >= 0.45 else 0.5 if share >= 0.3 else 0.75 if share >= 0.15 else 1


class Control:
    """MAW's diminishing returns for one monster and group (CrowdControlDiminishingReturns::apply); Standard holds
    every stun whole (diminishing=False)."""

    def __init__(self, diminishing=True):
        self.history = []
        self.diminishing = diminishing

    def apply(self, now, seconds, boss):
        if not self.diminishing:
            return seconds
        start = now - 20.0
        self.history = [h for h in self.history if h[1] > start]
        recent = sum(max(0.0, min(e, now) - max(s, start)) for s, e in self.history)
        m = dr_multiplier(recent/20.0)
        if m <= 0:
            return 0.0
        seconds *= m
        self.history.append((now, now + seconds))
        return seconds*(0.5 if boss else 1)


def hits_per_second(actor, d):
    """Expected landed hits a second of this monster on the character (realfight's monster_dps without damage)."""
    m = rf.MON[str(actor[0])]
    grid = d['grid'].get(str(max(1, actor[1])))
    if grid is None:
        grid = d['grid'][min(d['grid'], key=lambda k: abs(int(k) - actor[1]))]
    hit = grid[0]
    n = 0.0
    for p, dmg, t, missile in rf.monster_actions(actor):
        if dmg > 0:
            n += p*(hit*hit if missile else hit)*(1 - d['dodge'])
    return n/(max(m['rec'], 10)/60*1.05)


_CARRY = {}
# Casts by (build, page, choice), for the cast-rate report (cast_rates.py).
CASTS = collections.Counter()
_CD = {}
FIGHT_SECONDS = collections.Counter()


def class_fight(group, actors, potions, page, dummy_seconds=None, prebuilt=None, diminishing=True):
    """A Barbarian or Jarl fight with the class bar and page (see the module's docstring)."""
    d0, m0 = next(iter(group.values()))
    base = m0['build'].split('@')[0]
    jarl = base == 'jarl'
    res = RES['runic_power' if jarl else 'rage']
    gain = res['gain']
    skill_name = 'Runes' if jarl else 'Fury'
    s, mastery = m0['skills'].get(skill_name, [0, 0])
    gm = mastery >= 4
    if page == 'plain':
        mastery = 0
    full = d0['hp']; hp = full
    # The HP a hit taken is a share of (std_table.py's immortal character gives its real HP as bar_hp).
    bar_full = d0.get('bar_hp', full)
    regen = d0['regen_full']; gmr = regen > 0 and d0['regen_half']/regen > 1.2
    regen_pot = d0['regen_potion']
    swing, addon, rec0 = d0['cp_melee']
    roll = max(0.0, swing - addon)
    hit = d0['my_hit_melee']
    cast_rec = {int(k): v for k, v in d0.get('cp_ability', {}).items()}
    # Both builds hold a weapon in each hand that fills the bar (two maces; two two-handers).
    hands = (1 + gain.get('off_hand_share', 1.0)) if gain.get('per_hand') else 1
    leech = d0['leech_melee']
    if prebuilt is not None:
        # Monsters made by the caller (std_table.py: Standard's median monster), resisting nothing.
        mons = [dict(x, max=x['hp'], a=None, until={'stun': 0.0, 'fear': 0.0},
                     cc={'stun': Control(diminishing), 'fear': Control(diminishing)}) for x in prebuilt]
    elif dummy_seconds:
        # The single-target view: one monster that never dies and never hits back, no resistances.
        mons = [dict(hp=1e18, max=1e18, dps=0.0, hps=0.0, a=None, boss=False, until={'stun': 0.0, 'fear': 0.0},
                     cc={'stun': Control(), 'fear': Control()})]
    else:
        mons = [dict(hp=a[2], max=a[2], dps=rf.monster_dps(a, d0), hps=hits_per_second(a, d0), a=a,
                     boss=bool(a[5]), until={'stun': 0.0, 'fear': 0.0}, cc={'stun': Control(), 'fear': Control()})
                for a in actors]
    mons.sort(key=lambda x: -x['dps']/max(1, x['hp']))
    ref_hp = statistics.median(x['max'] for x in mons)
    # The bar a group starts with: START_BAR, or with CARRY (the default) what the previous group of this case left,
    # less CARRY_DRAIN (the walk to the next group: the bar holds 4 s, then drains 1.25 a second).
    carry_key = id(group)
    bar = START_BAR if CARRY == 0 or dummy_seconds else max(START_BAR, _CARRY.get(carry_key, 0.0) - CARRY_DRAIN)
    total_dealt = 0.0
    second_gained = 0.0; second_left = 1.0
    cd = collections.defaultdict(float)     # ability -> ready time
    if CARRY and not dummy_seconds and prebuilt is None:
        # Cooldowns run on through the walk to this group (WALK_SECONDS) from where the case's previous fight left them.
        for name, left in _CD.get(carry_key, {}).items():
            cd[name] = max(0.0, left - WALK_SECONDS)
    frenzy_end = -1.0; frenzy_bar = 0.0; frenzy_kills = 0.0
    enrage = res.get('enrage')
    enrage_end = -1.0; enrage_percent = 0.0
    spin_left = 0; spin_next = 0.0; spin_share = 0.0
    cleave_blows = 0
    rune_end = -1.0
    t = 0.0; nxt = 0.0; minhp = hp; drinks = 0; dead = False
    first_cast = None   # the first Cleave (the Jarl: Thunder Rune), for the ramp (ramp.py)
    full_at = None      # the first full bar (ramp.py's plain page: no casts spend it)

    def add_bar(points):
        nonlocal bar, second_gained
        if points <= 0 or t < frenzy_end:
            return
        if 'low_health' in gain and hp < gain['low_health']['below']*full:
            points *= gain['low_health']['multiplier']
        points = min(points, max(0.0, gain['limit_per_second'] - second_gained))
        second_gained += points
        bar = min(res['maximum'], bar + points)

    def bonus_bar():
        if spin_left > 0:
            return res['maximum']
        return frenzy_bar if t < frenzy_end else bar

    def enraged(spent):
        """Enrage from a spend of the bar: max_percent x spent / (spent + half_at), for `seconds`."""
        nonlocal enrage_end, enrage_percent
        if not enrage or spent <= 0:
            return
        new = enrage['max_percent']*spent/(spent + enrage['half_at'])
        held = enrage_percent if t < enrage_end else 0.0
        adds = enrage.get('stacks') or enrage.get('stack') == 'add'
        enrage_percent = min(enrage['max_percent'], held + new) if adds else max(held, new)
        enrage_end = t + enrage['seconds']

    def scale():
        if jarl:
            return 1.0
        b = res.get('damage_percent_per_point', 0)*bonus_bar() + (enrage_percent if t < enrage_end else 0) \
            + (20 if t < frenzy_end else 0)
        return 1 + min(b, res.get('damage_cap_percent', b))/100

    def recovery():
        r = rec0
        fr = res.get('faster_recovery')
        if fr and bonus_bar() >= fr['from']:
            r *= 1 - fr['percent']/100
        if t < frenzy_end:
            r /= 1 + number('frenzy', 'speed_percent', s, gm)/100
        return r

    def blow():
        return roll*scale() + addon

    def cast_recovery(ability, spell, swing):
        """A cast's recovery: the melee recovery / melee_recovery_divisor, else the row's (the harness's)."""
        divisor = number(ability, 'melee_recovery_divisor', s, gm)
        return swing/divisor if divisor else cast_rec.get(spell, swing)

    # Thunderclap fires from a full bar (full_bar), else from its cost (whole_bar spends the bar, cost its points).
    clap_spend = number('thunderclap', 'spend', s, gm)
    clap_from = res['maximum'] if clap_spend == 'full_bar' else number('thunderclap', 'cost', s, gm)

    def strike(x, dmg, kind):
        """dmg on monster x of damage type kind; returns HP taken."""
        landed = dmg/rf.resist_div(x['a'], kind) if x['a'] is not None else dmg
        taken = min(landed, x['hp']); x['hp'] -= landed
        x['until']['fear'] = min(x['until']['fear'], t)   # damage from the party frees a fleeing monster
        return taken

    def hold(x, seconds, kind):
        x['until'][kind] = max(x['until'][kind], t + x['cc'][kind].apply(t, seconds, x['boss']))

    while mons and t < (dummy_seconds or 1800):
        alive = len(mons)
        second_left -= rf.DT
        if second_left <= 0:
            second_left = 1.0; second_gained = 0.0
        active = [x for x in mons if max(x['until'].values()) <= t]
        dmg = sum(x['dps'] for x in active)*rf.DT
        hits = sum(x['hps'] for x in active)*rf.DT
        hp -= dmg
        if hits > 0 and gain.get('per_health_percent_taken'):
            # Every hit: per_hit_taken + per_health_percent_taken a per cent of full HP it took, at most hit_taken_cap
            # (each monster's mean landed hit: its damage a second over its hits a second).
            for x in active:
                if x['hps'] > 0:
                    per_hit = gain.get('per_hit_taken', 0) \
                        + gain['per_health_percent_taken']*100*x['dps']/x['hps']/bar_full
                    add_bar(min(per_hit, gain.get('hit_taken_cap', per_hit))*x['hps']*rf.DT)
        elif hits > 0 and gain.get('per_hit_taken'):
            rate = hits/rf.DT
            interval = gain.get('hit_taken_interval', 0)
            add_bar(gain['per_hit_taken']*(rate/(1 + rate*interval) if interval else rate)*rf.DT)
        r = regen*(1 + (1 - max(hp/full, -1))**2) if gmr else regen
        hp = min(full, hp + (r + regen_pot)*rf.DT)
        if potions and hp < 0.35*full and nxt <= t:
            hp = min(full, hp + d0['pot_heal_large']); drinks += 1; nxt = t + 1.0
        if hp <= 0:
            dead = True; minhp = min(minhp, hp); break
        minhp = min(minhp, hp)
        if t >= frenzy_end > 0 and frenzy_bar > 0:
            frenzy_bar = 0.0; bar = 0.0
        dealt = 0.0
        acted = False
        if spin_left > 0 and t >= spin_next:
            # Whirlwind's spin: every monster in reach (realfight's area share of the living).
            n = max(1, math.ceil(rf.AOE_SHARE*alive))
            for x in mons[:n]:
                dealt += strike(x, (roll*scale() + addon)*spin_share*hit, 'Phys')
            spin_left -= 1; spin_next = t + number('whirlwind', 'spin_interval', s, gm)
            if spin_left == 0:
                nxt = max(nxt, t + rec0)
            acted = True
        elif spin_left <= 0 and nxt <= t:
            choice = 'melee'
            if mastery >= 2 and hp < 0.4*full and t >= cd['second_wind'] and \
                    bar >= number('second_wind', 'cost', s, gm) and t >= frenzy_end and not jarl:
                choice = 'second_wind'
            elif not jarl and page == 'solo' and mastery >= 3 and bar >= res['maximum'] and t >= cd['whirlwind']:
                choice = 'whirlwind'
            elif not jarl and page == 'party' and mastery >= 3 and bar >= res['maximum'] and t >= cd['frenzy'] \
                    and t >= frenzy_end:
                choice = 'frenzy'
            elif not jarl and page == 'solo' and mastery >= 1 and hp < 0.6*full and t >= cd['terrify'] \
                    and bar >= number('terrify', 'cost', s, gm) and alive > 1:
                choice = 'terrify'
            elif not jarl and page == 'party' and mastery >= 1 and t >= cd['cleave'] and t >= frenzy_end \
                    and bar >= number('cleave', 'cost', s, gm) and cleave_blows == 0:
                choice = 'cleave'
            elif jarl and mastery >= 3 and bar >= clap_from and t >= cd['thunderclap']:
                choice = 'thunderclap'
            elif jarl and mastery >= 1 and t >= rune_end and t >= cd['thunder_rune'] \
                    and bar >= number('thunder_rune', 'cost', s, gm):
                choice = 'thunder_rune'
            elif jarl and mastery >= 2 and t >= cd['thunder_bolt'] and bar >= number('thunder_bolt', 'cost', s, gm):
                choice = 'thunder_bolt'
            target = mons[0]
            rec = recovery()
            CASTS[(m0['build'].split('@')[0], page, choice)] += 1
            if first_cast is None and choice == ('thunder_rune' if jarl else 'cleave'):
                first_cast = t
                if RAMP_STOP:
                    break
            if choice == 'melee':
                b = blow()
                dealt += strike(target, b, 'Phys')
                landed_share = hit
                if cleave_blows > 0:
                    k = number('cleave', 'targets', s, gm)
                    share = scaled(number('cleave', 'share', s, gm), s)/100
                    for x in mons[1:1 + k]:
                        dealt += strike(x, b*share, 'Phys')
                    cleave_blows -= 1
                if jarl and t < rune_end and len(mons) > 1:
                    share = scaled(number('thunder_rune', 'share', s, gm), s)/100
                    dealt += strike(mons[1], b*share, 'Air')
                elif jarl and t < rune_end and number('thunder_rune', 'lone_share', s, gm) and target['hp'] > 0:
                    # A lone target: the lightning strikes the struck monster itself.
                    share = scaled(number('thunder_rune', 'lone_share', s, gm), s)/100
                    dealt += strike(target, b*share, 'Air')
                # A killing blow's gain times kill_multiplier (the Jarl's Runic Power: 2; the user, 2026-12-12).
                kill_scale = gain.get('kill_multiplier', 1) if target['hp'] <= 1e-9 else 1
                add_bar(landed_share*gain['per_recovery_second']*rec*hands*kill_scale)
            elif choice == 'second_wind':
                spent = bar
                enraged(spent)
                hp = min(full, hp + full*number('second_wind', 'heal_percent_per_bar_point', s, gm)/100*spent)
                bar = 0.0
                cd['second_wind'] = t + scaled(number('second_wind', 'cooldown', s, gm), s)
                rec = cast_rec.get(156, rec)
            elif choice == 'frenzy':
                enraged(bar)
                frenzy_bar = bar
                factor = min(1 + number('frenzy', 'skill_percent', s, gm)/100*s,
                             number('frenzy', 'maximum_skill_scale', s, gm))
                frenzy_end = t + bar*number('frenzy', 'seconds_per_bar_point', s, gm)*factor
                frenzy_kills = 0.0
                cd['frenzy'] = t + scaled(number('frenzy', 'cooldown', s, gm), s)
                rec = cast_rec.get(157, rec)
            elif choice == 'cleave':
                bar -= number('cleave', 'cost', s, gm)
                enraged(number('cleave', 'cost', s, gm))
                cleave_blows = number('cleave', 'blows', s, gm)
                cd['cleave'] = t + scaled(number('cleave', 'cooldown', s, gm), s)
                rec = cast_rec.get(155, rec)
            elif choice == 'whirlwind':
                enraged(bar)
                bar = 0.0
                spin_left = number('whirlwind', 'spins', s, gm)
                spin_share = scaled(number('whirlwind', 'share', s, gm), s)/100
                spin_next = t
                cd['whirlwind'] = t + scaled(number('whirlwind', 'cooldown', s, gm), s)
                rec = 0.0
            elif choice == 'terrify':
                bar -= number('terrify', 'cost', s, gm)
                enraged(number('terrify', 'cost', s, gm))
                seconds = scaled(number('terrify', 'duration', s, gm), s)
                for x in mons[1:]:
                    hold(x, seconds, 'fear')
                cd['terrify'] = t + scaled(number('terrify', 'cooldown', s, gm), s)
                rec = cast_rec.get(161, rec)
            elif choice == 'thunderclap':
                bar = bar - clap_from if clap_spend == 'cost' else 0.0
                cone = number('thunderclap', 'cone_degrees', s, gm)
                n = max(1, math.ceil(CONE_SHARE.get(cone, 0.5)*alive))
                b = blow()*number('thunderclap', 'blow_percent', s, gm)/100
                for x in mons[:n]:
                    dealt += strike(x, b, 'Air')
                    hold(x, number('thunderclap', 'stun_seconds', s, gm), 'stun')
                cd['thunderclap'] = t + scaled(number('thunderclap', 'cooldown', s, gm), s)
                rec = cast_recovery('thunderclap', 160, rec)
            elif choice == 'thunder_rune':
                bar -= number('thunder_rune', 'cost', s, gm)
                rune_end = t + scaled(number('thunder_rune', 'duration', s, gm), s)
                cd['thunder_rune'] = t + scaled(number('thunder_rune', 'cooldown', s, gm), s)
                rec = cast_recovery('thunder_rune', 158, rec)
            elif choice == 'thunder_bolt':
                bar -= number('thunder_bolt', 'cost', s, gm)
                share = scaled(number('thunder_bolt', 'share', s, gm), s)/100
                dealt += strike(target, blow()*share, 'Phys')
                hold(target, number('thunder_bolt', 'stun_seconds', s, gm), 'stun')
                cd['thunder_bolt'] = t + scaled(number('thunder_bolt', 'cooldown', s, gm), s)
                rec = cast_recovery('thunder_bolt', 159, rec)
            nxt = t + rec
            acted = True
        if acted:
            if leech > 0 and dealt > 0:
                hp = min(full, hp + max(dealt/ref_hp*leech*full, full*leech/5*max(rec0, 0.1)*60/100))
            kills = sum(1 for x in mons if x['hp'] <= 1e-9)
            if kills:
                if t < frenzy_end:
                    extra = min(kills*number('frenzy', 'kill_seconds', s, gm),
                                number('frenzy', 'kill_seconds_maximum', s, gm) - frenzy_kills)
                    if extra > 0:
                        frenzy_kills += extra; frenzy_end += extra
                for _ in range(kills):
                    add_bar(gain.get('per_kill', 0))
            mons = [x for x in mons if x['hp'] > 1e-9]
        total_dealt += dealt
        if full_at is None and bar >= res['maximum']:
            full_at = t
            if RAMP_STOP and page == 'plain':
                break
        t += rf.DT
    if dummy_seconds:
        return total_dealt/t
    _CARRY[carry_key] = bar if t >= frenzy_end else 0.0
    FIGHT_SECONDS[(base, page)] += t
    _CD[carry_key] = {name: ready - t for name, ready in cd.items() if ready > t}
    return dict(dead=dead, minhp=max(minhp, 0)/full, time=t, drinks=drinks, first_cast=first_cast,
                full_at=full_at)


def land(actor, kind):
    if kind == 'none':
        return 1.0
    if kind == 'fire_arrow':
        return 1/min(rf.resist_div(actor, 'Fire'), rf.resist_div(actor, 'Phys'))
    if kind == 'elem4':
        return statistics.mean(1/rf.resist_div(actor, t) for t in ELEMENTS)
    return 1/rf.resist_div(actor, kind)


def shot(d, m, name):
    """The Marksman's shot: dict(dmg, rec, parts) or None. Probe fields: [per projectile (Precision in), add-on part,
    recovery, projectiles, hit chance, min, max, skill, mean infusion a projectile]."""
    key = {'bow': 'mk_bow', 'blaster': 'mk_13004', 'blaster18': 'mk_13004', 'rifle': 'mk_13009'}[name]
    p = d.get(key)
    if not p:
        return None
    per, add, rec, n, hitc = p[:5]
    # The probe's infusion at the layer's infusion_percent when the harness ran (PROBE_INFUSION, default the layer's
    # now), rescaled to the layer's number now: a trial of another infusion needs no harness run.
    infusion = (p[8] if len(p) > 8 else 0.0)*INFUSION_NOW/PROBE_INFUSION
    gm = m['skills'].get('Bow', [0, 0])[1] >= 4
    master = m['skills'].get('Bow', [0, 0])[1] >= 3
    kind = ('fire_arrow' if gm else 'Phys') if name == 'bow' else 'none'
    if name == 'blaster18' and master:
        rec *= 1.7/1.8
    parts = [((per - add)*n*hitc, kind), (add*n*hitc, kind), (infusion*n*hitc, 'elem4')]
    return dict(dmg=sum(x for x, _ in parts), rec=rec, parts=parts)


_UPLIFT = {}
_player_attacks = rf.player_attacks
_divisor = rf.divisor
_fight = rf.fight


def player_attacks(group):
    d0, m0 = next(iter(group.values()))
    base, _, variant = m0['build'].partition('@')
    if base == 'marksman':
        s = shot(d0, m0, variant)
        return [dict(kind=variant, dmg=s['dmg'], rec=s['rec'], cost=0, aoe=False, leech=d0['leech_ranged'],
                     type='Phys', parts=s['parts'])]
    if base in BAR_BUILDS and d0.get('cp_melee'):
        # In a party fight (realfight's party_fight) the class plays its plain blow scaled by its page's single-target
        # gain (class_fight on a monster that never dies; no Cleave, Rune or Thunderclap splash: conservative).
        key = id(group)
        if key not in _UPLIFT:
            sw, add, rec = d0['cp_melee']
            _UPLIFT[key] = class_fight(group, [], False, variant or 'party', dummy_seconds=60)/max(1e-9, sw/rec)
        attacks = _player_attacks(group)
        for a in attacks:
            if a['kind'] == 'melee':
                a['dmg'] *= _UPLIFT[key]
        return attacks
    if base == 'archer' and variant == 'resolver':
        s = shot(d0, m0, 'bow')   # the Archer's bow through the resolver: no passives on an Archer
        return [dict(kind='bow', dmg=s['dmg'], rec=s['rec'], cost=0, aoe=False, leech=d0['leech_ranged'],
                     type='Phys', parts=s['parts'][:2])] + _player_attacks(group)
    return _player_attacks(group)


def divisor(actor, a):
    if 'parts' not in a:
        return _divisor(actor, a)
    landed = sum(x*land(actor, k) for x, k in a['parts'])
    return a['dmg']/landed if landed > 0 else 1e12


def fight(group, actors, potions, maw_flat=False):
    d0, m0 = next(iter(group.values()))
    base, _, variant = m0['build'].partition('@')
    if base in BAR_BUILDS:
        return class_fight(group, actors, potions, variant or 'party')
    return _fight(group, actors, potions, maw_flat)


rf.player_attacks = player_attacks
rf.divisor = divisor
rf.fight = fight


def killtime(key_group):
    """Effective damage a second against the case's groups, the character never hit, for the plain blow (every melee
    build), the Marksman's shots and the Archer's bow."""
    key, group = key_group
    d0, m0 = next(iter(group.values()))
    maps = rf.FIGHTS.get(f"{m0.get('tag', m0['diff'])}|{m0['seed']}|{m0['Lc']}", [])
    actors = [a for mp in maps for a in mp['actors']]
    hp = sum(a[2] for a in actors)
    out = dict(build=m0['build'], Lc=m0['Lc'], diff=m0['diff'], seed=m0['seed'], level=m0.get('actual_level'),
               cls=m0.get('cls'), skills=m0['skills'], hpmax=d0.get('hp'), shots={})
    attacks = []
    if m0['build'] == 'marksman':
        attacks = [(n, shot(d0, m0, n)) for n in CLASS_BUILDS['marksman']]
    elif m0['build'] == 'archer' and d0.get('mk_bow'):
        s = shot(d0, m0, 'bow')
        attacks = [('bow', dict(dmg=sum(x for x, _ in s['parts'][:2]), rec=s['rec'], parts=s['parts'][:2]))]
    if d0.get('cp_melee'):
        sw, add, rec = d0['cp_melee']
        attacks.append(('melee', dict(dmg=sw, rec=rec, parts=[(sw, 'Phys')])))
    # The single-target view of the class pages: damage a second over 60 s on one monster that never dies, never
    # hits back and resists nothing (the bar from blows alone); the plain blow beside it.
    if m0['build'] in BAR_BUILDS and d0.get('cp_melee'):
        for page in CLASS_BUILDS[m0['build']]:
            out['shots']['single_' + page] = dict(eff=class_fight(group, [], False, page, dummy_seconds=60))
    if d0.get('cp_melee'):
        out['shots']['single_plain'] = dict(eff=d0['cp_melee'][0]/d0['cp_melee'][2])
    for name, s in attacks:
        if not s:
            continue
        tm = sum(math.ceil(a[2]/max(1e-9, sum(x*land(a, k) for x, k in s['parts'])))*s['rec'] for a in actors)
        out['shots'][name] = dict(raw=s['dmg']/s['rec'], eff=hp/tm if tm > 0 else 0, rec=s['rec'], dmg=s['dmg'])
    return out


def evaluate(key_group):
    """realfight's evaluate, with a party's variant kept on its result."""
    result = rf.evaluate(key_group)
    if key_group[0][0] == 'party':
        result['variant'] = key_group[0][1]
    return result


if __name__ == '__main__':
    rows = {}
    for line in open(S + '/' + OUT):
        d = json.loads(line); rows[d['id']] = d
    power_unit.check(rows.values(), OUT)
    groups = collections.defaultdict(dict)
    probes = []
    for cid, d in rows.items():
        m = rf.meta[cid]
        if m.get('party'):
            groups[('party', m.get('variant') or 'base', m['Lc'], m['diff'], m['seed'])].setdefault(
                m['build'] + ('@party' if m['build'] in BAR_BUILDS else '@bow' if m['build'] == 'marksman'
                              else ''), {})[m['spell'] or 'none'] = (d, dict(m, build=m['build'] + (
                    '@party' if m['build'] in BAR_BUILDS else '@bow' if m['build'] == 'marksman' else '')))
            continue
        if m['build'] in CLASS_BUILDS:
            for v in CLASS_BUILDS[m['build']]:
                if m['build'] == 'marksman' and not shot(d, m, v):
                    continue
                groups[(f"{m['build']}@{v}", m['Lc'], m['diff'], m['seed'])]['none'] = (d, dict(m, build=f"{m['build']}@{v}"))
        else:
            groups[(m['build'], m['Lc'], m['diff'], m['seed'])][m['spell'] or 'none'] = (d, m)
        if m['build'] == 'archer' and d.get('mk_bow'):
            groups[('archer@resolver', m['Lc'], m['diff'], m['seed'])]['none'] = (d, dict(m, build='archer@resolver'))
        if not m['spell'] or m['spell'] == 'none':
            probes.append(((m['build'],), {'none': (d, m)}))
    multiprocessing.set_start_method('fork')
    with multiprocessing.Pool(int(os.environ.get('JOBS', '8'))) as pool:
        results = pool.map(evaluate, list(groups.items()), chunksize=4)
        kills = pool.map(killtime, probes, chunksize=8)
    json.dump(results, open(S + '/real_' + OUT.replace('.jsonl', '.json'), 'w'))
    json.dump(kills, open(S + '/kill_' + OUT.replace('pool_out_', '').replace('.jsonl', '.json'), 'w'))
    print(len(results), 'fight cases,', len(kills), 'kill-time cases')
