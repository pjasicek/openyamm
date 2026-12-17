"""The Marksman calibration's fights (proposals/MARKSMAN_BLASTER_RESULTS.md): realfight.py's real groups with the
Marksman's shots added.

    python3 marksmanfight.py <work dir> pool_out_<dk>.jsonl

Every build is fought as realfight.py fights it (its bows and spells through power_unit.py; the run stops when the
rows' power unit disagrees with the attack resolver), and next to it:

  archer@resolver   the Archer reference with its bow measured through MAW's resolver (`mk_bow`) instead of
                    realfight's power-report bow (the two agree since the power-unit fix; the kill-time rows keep
                    realfight's bow a second, `rf_bow_raw`, to show it)
  marksman@<shot>   the Marksman, shooting only (no melee weapon; it shoots at melee range), Mana Shield at its
                    class's mastery as realfight models it, with one of the shots below
  marksman_bbe@bow, marksman_bbm@bow
                    the Body Building variants (marksman_builds.py), with the bow

Shots (each a list of parts [damage a shot, resistance]; damage = a projectile's mean x projectiles x hit chance):

  bow0       the bow as MAW resolves it: physical, a Grandmaster bow's fire arrows the lower of fire and physical
  bow        the same with the two passives: the roll x 1.15 (Precision), plus 25 % of that roll as a random element
             (fire, air, water, earth: the mean of the four resistance factors), both before MAW's crit, so the
             resolver's crit on the roll carries them; enchantments and auras are not multiplied
  bow_p15    the bow with Precision alone (no Infusion)
  b866, b867 today's ancient Blaster / Blaster Rifle in the main hand, when the case's probe lists them (the
             2026-12-11 rerun does not: the Marksman has no Blaster skill under MAW)
  prop       the proposed Marksman blaster at the first proposal's delay: a shot deals the bow's arrow (same rows,
             item power, skill and enchantment), delay = the bow's delay / the arrows the bow fires, energy resisted
             by the monster's lowest resistance, passives on
  prop17     the same at the bow's delay / 1.7 from Master (the first run's recommendation), / 1 below
  prop_unres the proposed blaster (/ arrows) with energy never resisted
  prop_bowres the proposed blaster (/ arrows) resisted as the bow's arrows: the part of the gap that comes from one
             stream of half-size bolts (less damage wasted on the last shot at a monster) rather than from resistances

The kill-time view (`killtime`): every group of the case's maps, each monster taking ceil(HP / landed) shots of the
shot's recovery, the character never hit: effective damage a second = total HP / total time (resistances and the
waste of the last shot included). Written to mk_<dk>.json beside realfight's real_pool_out_<dk>.json.
"""
import json, math, sys, os, collections, statistics, multiprocessing

S, OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], S, OUT]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import realfight as rf
import power_unit

ELEMENTS = ('Fire', 'Air', 'Water', 'Earth')
PRECISION, INFUSION = 1.15, 0.25
SHOTS = ['bow0', 'bow', 'bow_p15', 'b866', 'b867', 'prop_bowres', 'prop', 'prop17', 'prop_unres']
# The Marksman builds of marksman_builds.py and the shots each is fought with (the variants only with the bow).
MARKSMAN_BUILDS = {'marksman': SHOTS, 'marksman_bbe': ['bow'], 'marksman_bbm': ['bow']}
# The proposed blaster's delay divisor from Master, per shot (None: the arrows a volley fires).
PROPOSAL_DIVISOR = {'prop': None, 'prop_unres': None, 'prop_bowres': None, 'prop17': 1.7}


def land(actor, kind):
    """Share of a part's damage that lands on this monster."""
    if kind == 'none':
        return 1.0
    if kind == 'lowest':
        return 1/2**(min(min(max(0, r) % 1000, 200) for r in rf.MON[str(actor[0])]['res'])/100)
    if kind == 'fire_arrow':
        return 1/min(rf.resist_div(actor, 'Fire'), rf.resist_div(actor, 'Phys'))
    if kind == 'elem4':
        return statistics.mean(1/rf.resist_div(actor, t) for t in ELEMENTS)
    return 1/rf.resist_div(actor, kind)


def shot(d, m, name, divisor=None):
    """One of SHOTS for a harness row with the Marksman probe: dict(dmg, rec, parts) or None. `divisor` overrides a
    proposed blaster's delay divisor from Master (marksman_sweep.py)."""
    bow = d.get('mk_bow')
    if not bow:
        return None
    per, add, rec, n, hit = bow[:5]
    gm = m['skills'].get('Bow', [0, 0])[1] >= 4
    arrow = 'fire_arrow' if gm else 'Phys'
    roll, addon = (per - add)*n*hit, add*n*hit
    passive = name != 'bow0'
    infusion = name != 'bow_p15'
    if name in ('bow0', 'bow', 'bow_p15'):
        kinds = (arrow, arrow)
    elif name in ('b866', 'b867'):
        b = d.get('mk_' + name[1:])
        if not b:
            return None
        per, add, rec, n, hit = b[:5]
        roll, addon = (per - add)*n*hit, add*n*hit
        kinds = ('none', 'none')
    else:
        # The proposed blaster: a bolt deals one arrow, at the bow's delay divided by the arrows of a volley (or by
        # the shot's divisor from Master, where the volley has two arrows).
        div = divisor or PROPOSAL_DIVISOR[name]
        roll, addon = roll/n, addon/n
        rec = rec/(div if div and n >= 2 else n)
        kind = {'prop': 'lowest', 'prop17': 'lowest', 'prop_unres': 'none', 'prop_bowres': arrow}[name]
        kinds = (kind, kind)
    parts = [(roll*(PRECISION if passive else 1), kinds[0]), (addon, kinds[1])]
    if passive and infusion:
        parts.append((roll*PRECISION*INFUSION, 'elem4'))
    return dict(dmg=sum(p[0] for p in parts), rec=rec, parts=parts)


def resolver_bow(d, m):
    """The Archer's bow through the resolver, as realfight's attack dict (physical, fire arrows at Grandmaster)."""
    s = shot(d, m, 'bow0')
    return dict(kind='bow', dmg=s['dmg'], rec=s['rec'], cost=0, aoe=False, leech=d['leech_ranged'], type='Phys',
                parts=s['parts'])


_player_attacks = rf.player_attacks
_divisor = rf.divisor


def player_attacks(group):
    d0, m0 = next(iter(group.values()))
    base, _, variant = m0['build'].partition('@')
    if base == 'archer' and variant == 'resolver':
        # realfight adds the bow for the build named "archer" only, so here it gives the melee alone.
        return [resolver_bow(d0, m0)] + _player_attacks(group)
    if base in MARKSMAN_BUILDS:
        s = shot(d0, m0, variant)
        return [dict(kind=variant, dmg=s['dmg'], rec=s['rec'], cost=0, aoe=False, leech=d0['leech_ranged'],
                     type='Phys', parts=s['parts'])]
    return _player_attacks(group)


def divisor(actor, a):
    if 'parts' not in a:
        return _divisor(actor, a)
    landed = sum(x*land(actor, k) for x, k in a['parts'])
    return a['dmg']/landed if landed > 0 else 1e12


rf.player_attacks = player_attacks
rf.divisor = divisor


def killtime(key_group):
    """Effective damage a second of every shot against the case's groups, the character never hit."""
    key, group = key_group
    d0, m0 = next(iter(group.values()))
    maps = rf.FIGHTS.get(f"{m0.get('tag', m0['diff'])}|{m0['seed']}|{m0['Lc']}", [])
    actors = [a for mp in maps for a in mp['actors']]
    hp = sum(a[2] for a in actors)
    out = dict(build=m0['build'], Lc=m0['Lc'], diff=m0['diff'], seed=m0['seed'], level=m0.get('actual_level'),
               monsters=len(actors), hp=hp, skills=m0['skills'], cls=m0.get('cls'), shots={},
               sp=d0.get('sp'), hpmax=d0.get('hp'))
    # The Archer's bow as realfight counts it (a volley = the power-report rate x its ticks / the unit), raw a second,
    # for the comparison with the resolver.
    if m0['build'] == 'archer':
        out['rf_bow_raw'] = power_unit.per_attack(d0['ranged_dps'], d0['bow_delay_ticks'], d0)/d0['bow_delay_s']
    # Monsters that resist the bow: physical (and below Grandmaster) or the lower of fire and physical at 100 or more,
    # where the lowest-resistance rule matters.
    gm = m0['skills'].get('Bow', [0, 0])[1] >= 4
    resistant = [a for a in actors if land(a, 'fire_arrow' if gm else 'Phys') <= 0.5]
    out['hp_resistant'] = sum(a[2] for a in resistant)
    for name in SHOTS:
        s = shot(d0, m0, name)
        if s is None:
            continue
        time = lambda group: sum(math.ceil(a[2]/max(1e-9, sum(x*land(a, k) for x, k in s['parts'])))*s['rec']
                                 for a in group)
        t, tr = time(actors), time(resistant)
        out['shots'][name] = dict(raw=s['dmg']/s['rec'], eff=hp/t if t > 0 else 0, rec=s['rec'], dmg=s['dmg'],
                                  eff_res=out['hp_resistant']/tr if tr > 0 else None)
    for name in ('mk_bow', 'mk_866', 'mk_867'):
        if d0.get(name):
            out[name] = d0[name]
    return out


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
            continue
        if m['build'] not in MARKSMAN_BUILDS:
            groups[(m['build'], m['Lc'], m['diff'], m['seed'])][m['spell'] or 'none'] = (d, m)
        if m['build'] == 'archer' and d.get('mk_bow'):
            groups[('archer@resolver', m['Lc'], m['diff'], m['seed'])]['none'] = (d, dict(m, build='archer@resolver'))
        if m['build'] in MARKSMAN_BUILDS:
            for name in MARKSMAN_BUILDS[m['build']]:
                if shot(d, m, name):
                    groups[(f"{m['build']}@{name}", m['Lc'], m['diff'], m['seed'])]['none'] = \
                        (d, dict(m, build=f"{m['build']}@{name}"))
        if m['build'] in ('marksman', 'archer') and d.get('mk_bow'):
            probes.append(((m['build'],), {'none': (d, m)}))
    multiprocessing.set_start_method('fork')
    with multiprocessing.Pool(int(os.environ.get('JOBS', '8'))) as pool:
        results = pool.map(rf.evaluate, list(groups.items()), chunksize=4)
        kills = pool.map(killtime, probes, chunksize=4)
    json.dump(results, open(S + '/real_' + OUT.replace('.jsonl', '.json'), 'w'))
    json.dump(kills, open(S + '/mk_' + OUT.replace('pool_out_', '').replace('.jsonl', '.json'), 'w'))
    print(len(results), 'fight cases,', len(kills), 'kill-time cases')
