"""The Summoner's tables (SUMMONER_RESULTS.md) from the work directory's real-group fights (summonerfight.py's
real_pool_out_*.json, aggregated by agg_curve.py into data_curve.json).

    python3 summoner_tables.py [solo|party|json <file>]

solo: per difficulty and stage, the share of monsters beaten in whole groups without potions (ok), pulled four at a
time (ok4), and the seconds of fighting per monster on the best effort (spm), for the Summoner builds (with and without
the Command path) against today's classes: their median, weakest and strongest, and the Dragon and the Seraph.
party: the party of five with one or more members swapped for Summoners against the reference party: seconds per
monster, the members' damage taken per monster, deaths.
json: both as one JSON file for the results page."""
import json, glob, statistics, collections, sys

from simdir import S

END = 9999
DIFFS = ['normal', 'maw', 'hard', 'hell', 'nightmare', 'doom', 'insanity', 'madness']
STAGES = [10, 50, 200, 500, END]
SUMMONERS = ['summoner_beast', 'summoner_fiend', 'summoner_mixed']
TOP = ['dragon', 'seraph']


def curve():
    return {(r['b'], r['L'], r['d']): r for r in json.load(open(S + '/data_curve.json'))}


def classes(at, L, d):
    return {b: r for (b, L2, d2), r in at.items()
            if L2 == L and d2 == d and not b.startswith('summoner') and not b.startswith('party')}


def solo_rows(at):
    out = []
    for d in DIFFS:
        for L in STAGES:
            cl = classes(at, L, d)
            if not cl:
                continue
            row = dict(d=d, L=L)
            for key in ('ok', 'ok4', 'spm'):
                v = [r[key] for r in cl.values()]
                row[key] = dict(median=statistics.median(v), low=min(v), high=max(v),
                                **{b: cl[b][key] for b in TOP if b in cl},
                                **{b: at[(b, L, d)][key] for b in SUMMONERS + [s + '_notal' for s in SUMMONERS]
                                   if (b, L, d) in at})
            out.append(row)
    return out


def party_rows():
    """Per variant, difficulty and stage: seconds per monster, member damage taken per monster (share of the party's
    HP), member deaths per 100 monsters; medians over the seeds."""
    by = collections.defaultdict(list)
    for f in glob.glob(S + '/real_pool_out_*_party*.json'):
        for r in json.load(open(f)):
            groups = [g for m in r['maps'] for g in m['groups']]
            n = sum(g['n'] for g in groups)
            if not n or 'taken' not in groups[0]:
                continue
            beaten = [g for g in groups if not g['deadp'] or not g['dead4p']]
            whole = lambda g: not g['deadp']
            nb = max(1, sum(g['n'] for g in beaten))
            by[(r['build'], r['Lc'], r['diff'])].append(dict(
                spm=sum(g['time'] if whole(g) else g['time4'] for g in beaten)/nb,
                taken=sum(g['taken'] if whole(g) else g['taken4'] for g in beaten)/nb/r['hp'],
                deaths=100*sum(g['deaths'] if whole(g) else g['deaths4'] for g in beaten)/nb,
                ok=sum(g['n'] for g in groups if not g['dead'])/n,
                pet_deaths=100*sum(g.get('pet_deaths', 0) for g in groups)/n))
    out = {}
    for k, v in by.items():
        if len(v) >= 3:
            out[k] = {key: statistics.median(x[key] for x in v) for key in v[0]}
    return out


def print_solo(at):
    name = lambda L: 'end' if L == END else str(L)
    for row in solo_rows(at):
        cells = []
        for key in ('ok', 'ok4', 'spm'):
            c = row[key]
            sm = ' / '.join(f"{c[b]:g}" if b in c else '-' for b in SUMMONERS)
            cells.append(f"{c['median']:g} ({c['low']:g}-{c['high']:g}; D {c.get('dragon', '-')}, "
                         f"S {c.get('seraph', '-')}) | {sm}")
        print(f"| {row['d']} | {name(row['L'])} | " + ' | '.join(cells) + ' |')


def print_party():
    rows = party_rows()
    variants = sorted({k[0] for k in rows})
    for d in DIFFS:
        for L in STAGES:
            base = rows.get(('party', L, d))
            if not base:
                continue
            cells = []
            for v in variants:
                r = rows.get((v, L, d))
                if r and v != 'party':
                    cells.append(f"{v[6:]} {r['spm']/max(base['spm'], 1e-9):.2f}/{r['taken']/max(base['taken'], 1e-9):.2f}")
            print(f"{d} {L}: base spm {base['spm']:.2f} taken {base['taken']:.3f} | " + ' | '.join(cells))


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'solo'
    if what == 'solo':
        print_solo(curve())
    elif what == 'party':
        print_party()
    else:
        json.dump(dict(solo=solo_rows(curve()), party=[dict(b=k[0], L=k[1], d=k[2], **v)
                                                        for k, v in party_rows().items()]),
                  open(sys.argv[2], 'w'))
