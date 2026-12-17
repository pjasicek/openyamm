"""The advanced classes' tables (advanced_classes/RESULTS.md) from advfight.py's outputs.

    python3 -I adv_tables.py <work dir> > adv_tables.md

Reads real_pool_out_<dk>.json and real_pool_out_<dk>_party.json (the fights) and kill_<dk>.json (kill-time and
single-target views). Every figure is the median over the five seeds of a per-seed value; ratios are taken per seed,
then the median. "late" is the level-500 stage where the run reaches it, else the end of the run.

The band (phase 7's deciders, 2026-12-12): damage a second = 1 / seconds per monster (agg_curve's `spm`: beaten groups,
whole where it can, else pulled in fours, potions allowed), against the better of the two Champions (sword and shield,
two-handed axe) at each seed, for the Barbarian the best of three (the two-handed sword too, 2026-12-12); the
Marksman against the Archer line's top step with a bow. Gated Hard to Road to Insanity at L50, L200 and L500 (late);
Beyond Madness reported.
"""
import json, glob, statistics, collections, sys, os

S = sys.argv[1] if len(sys.argv) > 1 else os.environ['SOLO_SIM_DIR']
DIFFS = ['normal', 'maw', 'hard', 'hell', 'nightmare', 'doom', 'insanity', 'madness']
GATED = ['hard', 'hell', 'nightmare', 'doom', 'insanity']
NAMES = {'normal': 'Normal', 'maw': 'MAW', 'hard': 'Hard', 'hell': 'Hell', 'nightmare': 'Nightmare', 'doom': 'Doom',
         'insanity': 'Road to Insanity', 'madness': 'Beyond Madness'}
STAGES = [10, 50, 200, 'late']
BAND = {'barbarian': {50: (1.10, 1.45), 200: (1.15, 1.60), 'late': (1.25, 1.75)},
        'jarl': {50: (1.05, 1.50), 200: (1.10, 1.60), 'late': (1.10, 1.60)},
        'marksman': {50: (1.05, 1.50), 200: (1.05, 1.50), 'late': (1.05, 1.50)}}
KNIGHTS = ('knight_sns', 'knight_2h')
# The Barbarian's reference since he swings two-handed swords (2026-12-12, three deciders: "fix the reference first"):
# the best of the three Champions, the two-handed sword (knight_2hs, adv_builds.py) included. The Jarl keeps KNIGHTS.
KNIGHTS_BARBARIAN = ('knight_sns', 'knight_2h', 'knight_2hs')


def knights_for(build):
    return KNIGHTS_BARBARIAN if build.startswith('barbarian') else KNIGHTS
NEW = ['barbarian@party', 'barbarian@solo', 'barbarian@plain', 'jarl@party', 'jarl@plain', 'marksman@bow',
       'marksman@blaster', 'marksman@rifle', 'marksman@blaster18']
# The Barbarian on two-handed axes, the comparison beside the gated two-handed swords (2026-12-12).
AXE = ['barbarian_axe@party', 'barbarian_axe@solo', 'barbarian_axe@plain']
CONTEXT = ['knight_sns', 'knight_2h', 'knight_2hs', 'troll', 'minotaur_dual', 'dk_minotaur', 'seraph', 'dragon', 'archer',
           'archer@resolver']
SPREAD = ['knight_sns', 'knight_2h', 'troll_knight', 'vamp_knight', 'minotaur_dual', 'minotaur_one', 'dk_minotaur',
          'dk_vampire', 'dk_minotaur_dual', 'minotaur_knight_dual', 'troll', 'troll_staff', 'nosferatu', 'dragon',
          'archer', 'seraph', 'assassin', 'monk', 'archmage', 'elementalist', 'shaman', 'priest']
med = statistics.median


def measures(r):
    groups = [g for m in r['maps'] for g in m['groups']]
    mons = sum(g['n'] for g in groups)
    if not mons:
        return None
    beaten = [g for g in groups if not g['deadp'] or not g['dead4p']]
    n_beaten = max(1, sum(g['n'] for g in beaten))
    return dict(level=r.get('level', r['Lc']), ok=sum(g['n'] for g in groups if not g['dead'])/mons,
                spm=sum(g['time'] if not g['deadp'] else g['time4'] for g in beaten)/n_beaten,
                drinks=100*sum(g['drinks'] if not g['deadp'] else g['drinks4'] for g in beaten)/n_beaten, hp=r['hp'])


def load():
    solo = collections.defaultdict(dict)     # (build, diff, seed) -> Lc -> measures
    party = collections.defaultdict(dict)    # (variant, diff, seed) -> Lc -> measures
    for f in glob.glob(S + '/real_pool_out_*.json'):
        for r in json.load(open(f)):
            m = measures(r)
            if m is None:
                continue
            if r.get('party'):
                party[(r.get('variant', 'base'), r['diff'], r['seed'])][r['Lc']] = m
            else:
                solo[(r['build'], r['diff'], r['seed'])][r['Lc']] = m
    kill = collections.defaultdict(dict)
    for f in glob.glob(S + '/kill_*.json'):
        for r in json.load(open(f)):
            kill[(r['build'], r['diff'], r['seed'])][r['Lc']] = r
    return solo, party, kill


def pick(by_lc, stage):
    if stage == 'late':
        return by_lc.get(500) or by_lc.get(9999)
    return by_lc.get(stage)


def per_seed(table, build, d, stage):
    return {s: pick(table.get((build, d, s), {}), stage) for s in range(1, 6)}


def ref_spm(solo, d, stage, seed, knights=KNIGHTS):
    vals = [pick(solo.get((k, d, seed), {}), stage) for k in knights]
    vals = [v['spm'] for v in vals if v]
    return min(vals) if vals else None


def ratio_vs(solo, build, ref, d, stage):
    """Median over seeds of ref spm / build spm (> 1: faster than the reference)."""
    out = []
    for s in range(1, 6):
        b = pick(solo.get((build, d, s), {}), stage)
        r = ref_spm(solo, d, stage, s, knights_for(build)) if ref == 'knight' else (pick(solo.get((ref, d, s), {}), stage) or {}).get('spm')
        if b and r and b['spm'] > 0:
            out.append(r/b['spm'])
    return med(out) if out else None


def value(solo, build, d, stage, key):
    v = [x[key] for x in per_seed(solo, build, d, stage).values() if x]
    return med(v) if v else None


def rank(solo, build, d, stage, key, better_low=False):
    """The build's rank among the 22 builds of the spread and itself (ties share the better rank)."""
    mine = value(solo, build, d, stage, key)
    if mine is None:
        return None
    others = [value(solo, b, d, stage, key) for b in SPREAD]
    others = [o for o in others if o is not None]
    if better_low:
        return 1 + sum(1 for o in others if o < mine - 1e-9), len(others) + 1
    return 1 + sum(1 for o in others if o > mine + 1e-9), len(others) + 1


def fmt(v, digits=2):
    return '–' if v is None else f'{v:.{digits}f}'


def label(stage):
    return f'L{stage}' if stage != 'late' else 'late'


def band_tables(solo, kill):
    print('## The band: damage a second against the reference (1 / seconds per monster, real groups)\n')
    print('Reference 1.0: the better Champion (sword and shield or two-handed axe; for the Barbarian also the '
          'two-handed sword) per seed; the Marksman against the '
          'Archer line\'s top step with a bow, gated against `archer@resolver` (the Archer\'s arrows from the same '
          'harness probe and shot model as the Marksman\'s; `archer` is realfight\'s own model of him, shown below). '
          'In brackets the band (floor-ceiling) where it is gated; ** marks a cell outside it. The last row, the median '
          'of the gated difficulties (Hard to Road to Insanity), is the cell the tuning reads: a single difficulty\'s '
          'cell moves by 0.1-0.3 between seeds and difficulties, more than the band is wide.\n')
    for build, ref, band in (('barbarian@party', 'knight', 'barbarian'), ('barbarian@solo', 'knight', 'barbarian'),
                             ('barbarian@plain', 'knight', None), ('barbarian_axe@party', 'knight', 'barbarian'),
                             ('barbarian_axe@solo', 'knight', 'barbarian'), ('barbarian_axe@plain', 'knight', None),
                             ('jarl@party', 'knight', 'jarl'),
                             ('jarl@plain', 'knight', None), ('marksman@bow', 'archer@resolver', 'marksman'),
                             ('marksman@bow', 'archer', None)):
        print(f'### {build} against the {"Champion" if ref == "knight" else ref}\n')
        print('| Difficulty | ' + ' | '.join(label(s) for s in STAGES) + ' |')
        print('| --- |' + ' --- |'*len(STAGES))
        for d in DIFFS:
            cells = []
            for stage in STAGES:
                v = ratio_vs(solo, build, ref, d, stage)
                b = BAND.get(band, {}).get(stage) if band else None
                gated = b and d in GATED
                mark = '**' if gated and v is not None and not (b[0] <= v <= b[1]) else ''
                cells.append(f'{mark}{fmt(v)}{mark}' + (f' ({b[0]:.2f}-{b[1]:.2f})' if gated else ''))
            print(f'| {NAMES[d]} | ' + ' | '.join(cells) + ' |')
        # The cell the tuning reads (phase 7's choice): the median of the gated difficulties' medians at each level.
        cells = []
        for stage in STAGES:
            vals = [ratio_vs(solo, build, ref, d, stage) for d in GATED]
            vals = [v for v in vals if v is not None]
            v = med(vals) if vals else None
            b = BAND.get(band, {}).get(stage) if band else None
            mark = '**' if b and v is not None and not (b[0] <= v <= b[1]) else ''
            cells.append(f'{mark}{fmt(v)}{mark}')
        print('| **Gated median** | ' + ' | '.join(cells) + ' |')
        print()


def single_tables(kill):
    print('## Single target (60 s on one monster that never dies or hits back; the bar from blows alone)\n')
    print('Damage a second of the class page against the better Champion\'s plain swing a second, median over seeds.\n')
    print('| Difficulty | Stage | Barbarian party page | Barbarian solo page | Axes: party page | Axes: solo page | '
          'Jarl Runes page | Jarl, plain | Jarl page ÷ Jarl plain |')
    print('| --- |' + ' --- |'*8)
    for d in DIFFS:
        for stage in STAGES:
            row = []
            for build, shot in (('barbarian', 'single_party'), ('barbarian', 'single_solo'),
                                ('barbarian_axe', 'single_party'), ('barbarian_axe', 'single_solo'),
                                ('jarl', 'single_party'), ('jarl', 'single_plain'), ('jarl', 'page_gain')):
                vals = []
                for s in range(1, 6):
                    k = pick(kill.get((build, d, s), {}), stage)
                    refs = [pick(kill.get((kn, d, s), {}), stage) for kn in knights_for(build)]
                    refv = [x['shots']['single_plain']['eff'] for x in refs if x and 'single_plain' in x['shots']]
                    if not k or not refv:
                        continue
                    if shot == 'page_gain':
                        a, b = k['shots'].get('single_party'), k['shots'].get('single_plain')
                        if a and b:
                            vals.append(a['eff']/b['eff'])
                        continue
                    if shot in k['shots']:
                        vals.append(k['shots'][shot]['eff']/max(refv))
                row.append(fmt(med(vals)) if vals else '–')
            print(f'| {NAMES[d]} | {label(stage)} | ' + ' | '.join(row) + ' |')
    print()


def marksman_tables(solo, kill):
    print('## The Marksman\n')
    print('### Blaster ÷ bow (kill-time view, the character never hit; passives in both, as MAW resolves them)\n')
    print('Blaster V and Blaster Rifle V at the worn bow\'s item power and enchantments, energy never resisted; "÷ 1.8": '
          'Blaster V at a ÷ 1.8 delay from Bow Master. Cells below Bow Master fire one arrow (the divisor does not apply). '
          'Band 0.90-1.10.\n')
    print('| Difficulty | ' + ' | '.join(f'{label(s)} blaster / rifle / ÷ 1.8' for s in STAGES) + ' |')
    print('| --- |' + ' --- |'*len(STAGES))
    for d in DIFFS:
        cells = []
        for stage in STAGES:
            parts = []
            for name in ('blaster', 'rifle', 'blaster18'):
                vals = []
                for s in range(1, 6):
                    k = pick(kill.get(('marksman', d, s), {}), stage)
                    if k and name in k['shots'] and k['shots'].get('bow'):
                        vals.append(k['shots'][name]['eff']/k['shots']['bow']['eff'])
                parts.append(fmt(med(vals)) if vals else '–')
            master = []
            for s in range(1, 6):
                k = pick(kill.get(('marksman', d, s), {}), stage)
                if k:
                    master.append(k['skills'].get('Bow', [0, 0])[1])
            tag = '' if master and min(master) >= 3 else ' (Expert)'
            cells.append(' / '.join(parts) + tag)
        print(f'| {NAMES[d]} | ' + ' | '.join(cells) + ' |')
    print()
    print('### Survival: whole groups beaten without potions, rank among the 22 builds and the Marksman (bottom third: '
          '16 or worse)\n')
    print('| Difficulty | ' + ' | '.join(f'{label(s)} bow' for s in STAGES) + ' | ' +
          ' | '.join(f'{label(s)} blaster' for s in STAGES) + ' |')
    print('| --- |' + ' --- |'*(2*len(STAGES)))
    for d in DIFFS:
        cells = []
        for build in ('marksman@bow', 'marksman@blaster'):
            for stage in STAGES:
                v = value(solo, build, d, stage, 'ok')
                rk = rank(solo, build, d, stage, 'ok')
                mark = '**' if rk and rk[0] >= 16 and DIFFS.index(d) >= DIFFS.index('hell') else ''
                cells.append(f'{mark}{fmt(100*v, 0) if v is not None else "–"} % ({rk[0] if rk else "–"}){mark}')
        print(f'| {NAMES[d]} | ' + ' | '.join(cells) + ' |')
    print()


def context_tables(solo):
    print('## Context: seconds per monster and whole groups beaten (no potions), median over seeds\n')
    builds = NEW[:6] + AXE + CONTEXT
    for d in DIFFS:
        print(f'### {NAMES[d]}\n')
        print('| Build | ' + ' | '.join(f'{label(s)} s/monster' for s in STAGES) + ' | ' +
              ' | '.join(f'{label(s)} whole %' for s in STAGES) + ' | late HP | late rank by s/monster |')
        print('| --- |' + ' --- |'*(2*len(STAGES) + 2))
        for b in builds:
            spm = [value(solo, b, d, s, 'spm') for s in STAGES]
            ok = [value(solo, b, d, s, 'ok') for s in STAGES]
            hp = value(solo, b, d, 'late', 'hp')
            rk = rank(solo, b, d, 'late', 'spm', better_low=True)
            print(f'| {b} | ' + ' | '.join(fmt(v) for v in spm) + ' | ' +
                  ' | '.join(fmt(100*v, 0) if v is not None else '–' for v in ok) +
                  f' | {fmt(hp, 0)} | {rk[0] if rk else "–"} of {rk[1] if rk else "–"} |')
        print()


def party_tables(party):
    print('## Party of five: a new class in a reference member\'s place\n')
    print('Seconds per monster of the variant ÷ the reference party\'s (below 1: faster; the deciders allow down to '
          '0.75 and flag above 1.05) and whole groups beaten (reference / variant), median over seeds. The Barbarian '
          '(two-handed swords) and the Jarl replace the Champion with the two-handed axe, the Marksman the Archer. In a party fight a '
          'Barbarian or Jarl plays its plain swing scaled by its page\'s single-target gain (no splash: conservative).\n')
    print('| Difficulty | Stage | Barbarian | Jarl | Marksman |')
    print('| --- | --- | --- | --- | --- |')
    for d in DIFFS:
        for stage in STAGES:
            cells = []
            for v in ('barb', 'jarl', 'mk'):
                rs, ok = [], []
                for s in range(1, 6):
                    a = pick(party.get(('base', d, s), {}), stage)
                    b = pick(party.get((v, d, s), {}), stage)
                    if a and b and a['spm'] > 0:
                        rs.append(b['spm']/a['spm'])
                        ok.append((a['ok'], b['ok']))
                if rs:
                    cells.append(f"{fmt(med(rs))} ({100*med(o[0] for o in ok):.0f} / {100*med(o[1] for o in ok):.0f} %)")
                else:
                    cells.append('–')
            print(f'| {NAMES[d]} | {label(stage)} | ' + ' | '.join(cells) + ' |')
    print()


if __name__ == '__main__':
    solo, party, kill = load()
    band_tables(solo, kill)
    single_tables(kill)
    marksman_tables(solo, kill)
    party_tables(party)
    context_tables(solo)
