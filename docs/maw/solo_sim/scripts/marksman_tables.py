"""The Marksman calibration's tables (proposals/MARKSMAN_BLASTER_RESULTS.md) from marksmanfight.py's outputs.

    python3 marksman_tables.py <work dir> > marksman_tables.md

Reads mk_<dk>.json (kill-time view of the Marksman's shots and the Archer's bow) and real_pool_out_<dk>.json (the
fights of every build). Every figure is the median over the five seeds. "late" is the level-500 stage where the run
reaches it, else the end of the run (469-498). Ratios are taken per seed, then the median. The proposed blaster is
shown at the delay divisor 1.7 from Master (`prop17`, the first run's recommendation) and at the first proposal's
divisor 2 (`prop`).
"""
import json, glob, statistics, collections, sys, os

S = sys.argv[1] if len(sys.argv) > 1 else os.environ['SOLO_SIM_DIR']
DIFFS = ['normal', 'maw', 'hard', 'hell', 'nightmare', 'doom', 'insanity', 'madness']
NAMES = {'normal': 'Normal', 'maw': 'MAW', 'hard': 'Hard', 'hell': 'Hell', 'nightmare': 'Nightmare', 'doom': 'Doom',
         'insanity': 'Road to Insanity', 'madness': 'Beyond Madness'}
STAGES = [10, 50, 200, 'late']
MARKSMEN = ['marksman@bow', 'marksman@bow0', 'marksman@bow_p15', 'marksman@prop17', 'marksman_bbe@bow',
            'marksman_bbm@bow']
med = statistics.median


def pick(by_lc, stage):
    """The row of a stage for one seed: 500, else the end of the run, for 'late'."""
    if stage == 'late':
        return by_lc.get(500) or by_lc.get(9999)
    return by_lc.get(stage)


def fmt(v, digits=0):
    if v is None:
        return '–'
    if abs(v) >= 1000:
        return f'{v:,.0f}'.replace(',', ' ')
    return f'{v:.{digits}f}'


def stage_label(stage):
    return f'L{stage}' if stage != 'late' else 'late'


def load_kill():
    kill = collections.defaultdict(dict)   # (build, diff, seed) -> Lc -> row
    for f in glob.glob(S + '/mk_*.json'):
        for r in json.load(open(f)):
            kill[(r['build'], r['diff'], r['seed'])][r['Lc']] = r
    return kill


def seeds(kill, build, d, stage, need='bow'):
    per = [pick(kill.get((build, d, s), {}), stage) for s in range(1, 6)]
    return [r for r in per if r and r['shots'].get(need)]


def ratio(per, a, b, key='eff'):
    vals = [r['shots'][a][key]/r['shots'][b][key] for r in per
            if a in r['shots'] and b in r['shots'] and r['shots'][b][key]]
    return med(vals) if vals else None


def blaster_tables(kill):
    print('## Bow and proposed blaster per second (the Marksman, kill-time view)\n')
    print('Damage a second against the real groups of the ten maps around the stage, the character never hit (each '
          'monster takes ceil(HP / landed) shots). Passives on unless said. "÷ 1.7" = the proposed blaster at the bow\'s '
          'delay / 1.7 from Master (/ 1 below), energy at the lowest resistance; "÷ 2" = the first proposal (delay / '
          'arrows); "as bow" = ÷ 2 resisted as the arrows (the single-stream effect alone); "unresisted" = ÷ 2, energy '
          'never resisted. Raw = per second before resistances and overkill.\n')
    for d in DIFFS:
        rows = []
        for stage in STAGES:
            per = seeds(kill, 'marksman', d, stage)
            if not per:
                continue
            sh = lambda r, n, k='eff': r['shots'][n][k] if n in r['shots'] else None
            res_share = med([r['hp_resistant']/max(1, r['hp']) for r in per])
            res_ratio = [sh(r, 'prop17', 'eff_res')/sh(r, 'bow', 'eff_res') for r in per if sh(r, 'bow', 'eff_res')]
            label = stage if stage != 'late' else ('500' if all(r['Lc'] == 500 for r in per) else 'end')
            rows.append([label, fmt(med([r['level'] for r in per])), per[0]['cls'],
                         '{} {}'.format(*per[0]['skills']['Bow']), str(per[0]['mk_bow'][3]),
                         fmt(med([sh(r, 'bow0', 'raw') for r in per])), fmt(med([sh(r, 'bow0') for r in per])),
                         fmt(med([sh(r, 'bow') for r in per])), fmt(med([sh(r, 'prop17') for r in per])),
                         fmt(ratio(per, 'prop17', 'bow'), 2), fmt(ratio(per, 'prop', 'bow'), 2),
                         fmt(ratio(per, 'prop_bowres', 'bow'), 2), fmt(ratio(per, 'prop_unres', 'bow'), 2),
                         fmt(100*res_share), fmt(med(res_ratio), 2) if res_ratio else '–'])
        if not rows:
            continue
        print(f'### {NAMES[d]}\n')
        print('| Stage | Level | Class | Bow skill, mastery | Arrows | Bow raw, no passives | Bow vs groups, no passives | '
              'Bow vs groups | ÷ 1.7 vs groups | ÷ 1.7 ÷ bow | ÷ 2 ÷ bow | ÷ 2 as bow ÷ bow | ÷ 2 unresisted ÷ bow | '
              'HP resisting the bow, % | ÷ 1.7 ÷ bow on those |')
        print('|' + ' --- |'*15)
        for row in rows:
            print('| ' + ' | '.join(str(x) for x in row) + ' |')
        print()


def compact_ratio_table(kill, a, b, title, note):
    print(f'## {title}\n')
    print(note + '\n')
    print('| Difficulty | ' + ' | '.join(stage_label(s) for s in STAGES) + ' |')
    print('|' + ' --- |'*(len(STAGES) + 1))
    for d in DIFFS:
        cells = []
        for stage in STAGES:
            per = seeds(kill, 'marksman', d, stage)
            cells.append(fmt(ratio(per, a, b), 2) if per else '–')
        print(f'| {NAMES[d]} | ' + ' | '.join(cells) + ' |')
    print()


def archer_table(kill):
    print('## The Archer reference: realfight\'s bow against the resolver\'s\n')
    print('realfight.py counts a bow volley as the power report\'s rate x the bow\'s delay in ticks / the report\'s unit '
          '(power_unit.py, since the 2026-12-11 fix). Against the resolver\'s arrow x arrows x hit chance (the Archer, no '
          'passives, raw a second); before the fix this was 1.56-1.81.\n')
    print('| Difficulty | ' + ' | '.join(stage_label(s) for s in STAGES) + ' |')
    print('|' + ' --- |'*(len(STAGES) + 1))
    for d in DIFFS:
        cells = []
        for stage in STAGES:
            per = seeds(kill, 'archer', d, stage, 'bow0')
            per = [r for r in per if r.get('rf_bow_raw')]
            cells.append(fmt(med([r['rf_bow_raw']/r['shots']['bow0']['raw'] for r in per]), 2) if per else '–')
        print(f'| {NAMES[d]} | ' + ' | '.join(cells) + ' |')
    print()


def spread():
    """Per build, difficulty and stage: the curve run's measures from the real-group fights."""
    by = collections.defaultdict(dict)   # (build, diff, seed) -> Lc -> measures
    labels = {}
    for f in glob.glob(S + '/real_pool_out_*.json'):
        for r in json.load(open(f)):
            groups = [g for m in r['maps'] for g in m['groups']]
            mons = sum(g['n'] for g in groups)
            if not mons:
                continue
            maps = [m for m in r['maps'] if m['groups']]
            beaten = [g for g in groups if not g['deadp'] or not g['dead4p']]
            whole = lambda g: not g['deadp']
            labels[r['build']] = r['label']
            by[(r['build'], r['diff'], r['seed'])][r['Lc']] = dict(
                Lc=r['Lc'], level=r.get('level'), hp=r['hp'],
                ok=100*sum(g['n'] for g in groups if not g['dead'])/mons,
                ok4p=100*sum(g['n'] for g in groups if not g['dead4p'])/mons,
                maps=100*sum(1 for m in maps if all(not g['deadp'] or not g['dead4p'] for g in m['groups']))/len(maps),
                drinks=100*sum(g['drinks'] if whole(g) else g['drinks4'] for g in beaten)/max(1, sum(g['n'] for g in beaten)),
                spm=sum(g['time'] if whole(g) else g['time4'] for g in beaten)/max(1, sum(g['n'] for g in beaten)),
                taken=100*sum(g['dps']*g['n'] for g in groups)/mons)
    return by, labels


def stage_values(by, builds, d, stage, keys):
    vals = {}
    for b in builds:
        per = [pick(by.get((b, d, s), {}), stage) for s in range(1, 6)]
        per = [p for p in per if p]
        if len(per) >= 3:
            vals[b] = {k: med([p[k] for p in per]) for k in keys}
    return vals


def rank_of(vals, base, mk):
    """Rank of the Marksman variant `mk` among the base builds and it: by whole groups, by seconds per monster."""
    r_ok = 1 + sum(1 for b in base if b in vals and vals[b]['ok'] > mk['ok'])
    r_spm = 1 + sum(1 for b in base if b in vals and vals[b]['spm'] < mk['spm'])
    return r_ok, r_spm, 1 + sum(1 for b in base if b in vals)


def ranking(by, labels, variant, title):
    """The Marksman variant's place by whole groups and by clear time, every difficulty and stage."""
    print(f'### {title}\n')
    print('| Difficulty | ' + ' | '.join(stage_label(s) for s in STAGES) + ' |')
    print('|' + ' --- |'*(len(STAGES) + 1))
    builds = sorted({b for b, _, _ in by})
    base = [b for b in builds if '@' not in b]
    for d in DIFFS:
        cells = []
        for stage in STAGES:
            vals = stage_values(by, base + [variant], d, stage, ('ok', 'spm'))
            if variant not in vals:
                cells.append('–')
                continue
            mk = vals[variant]
            r_ok, r_spm, n = rank_of(vals, base, mk)
            above = [labels[b].split(',')[0].split(' (')[0] for b in ('dragon', 'seraph')
                     if b in vals and (mk['ok'] > vals[b]['ok'] or (mk['ok'] == vals[b]['ok'] and mk['spm'] < vals[b]['spm']))]
            cells.append(f"{r_ok} / {r_spm}" + (f" (above {', '.join(above)})" if above else ''))
        print(f'| {NAMES[d]} | ' + ' | '.join(cells) + ' |')
    print()


def spread_tables(by, labels):
    builds = sorted({b for b, _, _ in by})
    base = [b for b in builds if '@' not in b]
    print('## The Marksman against today\'s classes (real-group fights)\n')
    print('Per stage: share of monsters in groups beaten whole without potions ("whole", %), the same pulled four at a '
          'time with potions ("pulls", %), maps fully cleared (best effort, %), potions per 100 monsters, seconds per '
          'monster (clear time), the damage coming in at the start of a fight (% of the character\'s HP a second, '
          'mean over monsters) and HP. "Today" is the median of the 22 builds, with the weakest and best; rank 1 is the '
          'best of the 23 (the 22 and the Marksman with a bow and the passives).\n')
    keys = [('ok', 'whole', True), ('ok4p', 'pulls', True), ('maps', 'maps', True), ('drinks', 'potions', False),
            ('spm', 's/monster', False), ('taken', 'incoming %HP/s', False), ('hp', 'HP', True)]
    show = ['marksman@bow', 'marksman@bow0', 'marksman@prop17', 'marksman_bbe@bow', 'marksman_bbm@bow', 'archer',
            'archer@resolver', 'dragon', 'seraph']
    for d in DIFFS:
        lines = []
        for stage in STAGES:
            vals = stage_values(by, builds, d, stage, [k for k, _, _ in keys])
            if 'marksman@bow' not in vals:
                continue
            today = [vals[b] for b in base if b in vals]
            for k, name, higher in keys:
                digits = 1 if k in ('drinks', 'spm', 'taken') else 0
                v = [t[k] for t in today]
                mk = vals['marksman@bow'][k]
                rank = 1 + sum(1 for x in v if (x > mk if higher else x < mk))
                cells = [fmt(vals[b][k], digits) if b in vals else '–' for b in show]
                lines.append(f"| {stage_label(stage)} | {name} | {fmt(med(v), digits)} ({fmt(min(v), digits)}–"
                             f"{fmt(max(v), digits)}) | {rank} / {len(v) + 1} | " + ' | '.join(cells) + ' |')
        if not lines:
            continue
        print(f'### {NAMES[d]}\n')
        print('| Stage | Measure | Today: median (range) | Marksman rank | Marksman, bow | no passives | proposed ÷ 1.7 | '
              'Bodybuilding Expert | Bodybuilding Master | Archer (realfight) | Archer (resolver) | Dragon | Seraph |')
        print('|' + ' --- |'*13)
        for line in lines:
            print(line)
        print()


def passives_table(kill, by):
    print('## The passives\' worth\n')
    print('Kill-time view: the bow with both passives, and with Precision alone, over the bow without them (median of '
          'the per-seed ratios). Fights: whole groups (points) and seconds per monster with both passives against '
          'without (medians over seeds).\n')
    print('| Difficulty | ' + ' | '.join(stage_label(s) for s in STAGES) + ' |')
    print('|' + ' --- |'*(len(STAGES) + 1))
    for d in DIFFS:
        cells = []
        for stage in STAGES:
            per = seeds(kill, 'marksman', d, stage)
            vals = stage_values(by, ['marksman@bow', 'marksman@bow0'], d, stage, ('ok', 'spm'))
            if not per or len(vals) < 2:
                cells.append('–')
                continue
            both, prec = ratio(per, 'bow', 'bow0'), ratio(per, 'bow_p15', 'bow0')
            dok = vals['marksman@bow']['ok'] - vals['marksman@bow0']['ok']
            spm = vals['marksman@bow']['spm']/vals['marksman@bow0']['spm'] if vals['marksman@bow0']['spm'] else None
            cells.append(f"{fmt(both, 2)} ({fmt(prec, 2)}); {dok:+.0f} pts, s/mon × {fmt(spm, 2)}")
        print(f'| {NAMES[d]} | ' + ' | '.join(cells) + ' |')
    print()


if __name__ == '__main__':
    kill = load_kill()
    compact_ratio_table(kill, 'prop17', 'bow', 'Proposed blaster ÷ 1.7 against the bow',
                        'Kill-time view, both with the passives, median of the per-seed ratios. Below Master the '
                        'blaster is the bow\'s single arrow at its delay (1.00).')
    compact_ratio_table(kill, 'prop', 'bow', 'First proposal (delay ÷ arrows) against the bow', 'As above.')
    blaster_tables(kill)
    archer_table(kill)
    by, labels = spread()
    print('## Where the Marksman falls (rank among 23, by whole groups beaten / by seconds per monster)\n')
    print('Ties share the better rank (at 100 % every build is first). "above X": at least as many whole groups as X '
          'and faster. Each variant is ranked against the 22 builds alone.\n')
    for variant, title in (('marksman@bow', 'Bow with the passives'), ('marksman@prop17', 'Proposed blaster ÷ 1.7'),
                           ('marksman@bow0', 'Bow without the passives'),
                           ('marksman_bbe@bow', 'Bow, Bodybuilding held at Expert'),
                           ('marksman_bbm@bow', 'Bow, Bodybuilding held at Master')):
        ranking(by, labels, variant, title)
    passives_table(kill, by)
    spread_tables(by, labels)
