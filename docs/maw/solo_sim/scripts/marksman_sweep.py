"""The proposed Marksman blaster's knobs (proposals/MARKSMAN_BLASTER_RESULTS.md, "Which knob").

    python3 marksman_sweep.py <work dir>

From the Marksman's rows of mk_<dk>.json (the bow probe) and the groups of fights.json, the proposed blaster against
the bow (both with the passives, kill-time view as marksmanfight.py) where the bow fires two arrows (Master and
above, any stage), for
  - the delay divisor D: a bolt deals an arrow at the bow's delay / D (the first proposal: D = 2),
  - a damage share s: a bolt deals s x an arrow at the bow's delay / 2,
each with the lowest-resistance rule and with energy never resisted. Prints, per knob value, the median of the per
(difficulty, stage) medians, their range, and how many of them fall within +-10 % of the bow; then the divisor that
centres the median on the bow (bisection), overall and from Hard up.
"""
import json, glob, math, statistics, sys, os, collections

S = sys.argv[1]
sys.argv = [sys.argv[0], S, 'pool_out_maw.jsonl']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marksmanfight as mf

rows = [r for f in glob.glob(S + '/mk_*.json') for r in json.load(open(f)) if r['build'] == 'marksman']
EASY = ('normal', 'maw')


def eff(s, actors):
    hp = sum(a[2] for a in actors)
    t = sum(math.ceil(a[2]/max(1e-9, sum(x*mf.land(a, k) for x, k in s['parts'])))*s['rec'] for a in actors)
    return hp/t


def variant(c, rule, D=2.0, share=1.0):
    s = mf.shot(c['d'], c['m'], 'prop' if rule == 'lowest' else 'prop_unres', divisor=D)
    parts = [(x*share, k) for x, k in s['parts']]
    return dict(parts=parts, rec=s['rec'], dmg=sum(p[0] for p in parts))


cases = []
for r in rows:
    if r['mk_bow'][3] < 2:
        continue
    if r['Lc'] == 9999 and any(x['Lc'] == 500 and x['diff'] == r['diff'] and x['seed'] == r['seed'] for x in rows):
        continue
    d, m = {'mk_bow': r['mk_bow']}, {'skills': r['skills']}
    actors = [a for mp in mf.rf.FIGHTS.get(f"{r['diff']}|{r['seed']}|{r['Lc']}", []) for a in mp['actors']]
    if not actors:
        continue
    cases.append(dict(diff=r['diff'], stage='late' if r['Lc'] in (500, 9999) else r['Lc'], d=d, m=m, actors=actors,
                      bow=eff(mf.shot(d, m, 'bow'), actors)))


def cells_for(rule, D=2.0, share=1.0, only=None):
    cells = collections.defaultdict(list)
    for c in cases:
        if only and not only(c):
            continue
        cells[(c['diff'], c['stage'])].append(eff(variant(c, rule, D, share), c['actors'])/c['bow'])
    return {k: statistics.median(v) for k, v in cells.items()}


knobs = [('D', v) for v in (2.0, 1.9, 1.8, 1.75, 1.7, 1.65, 1.6, 1.55, 1.5)] + \
        [('share', v) for v in (0.9, 0.85, 0.8)]
print(f'{len(cases)} (difficulty, stage, seed) cases with a Master or Grandmaster bow\n')
print('| Knob | Energy | Median ÷ bow | Range of (difficulty, stage) medians | Within ±10 % | Cells outside |')
print('| --- | --- | --- | --- | --- | --- |')
for rule in ('lowest', 'none'):
    for name, v in knobs:
        if rule == 'none' and name == 'share':
            continue
        cells = cells_for(rule, D=v if name == 'D' else 2.0, share=v if name == 'share' else 1.0)
        meds = list(cells.values())
        outside = sorted(f'{k[0]} {k[1]} {x:.2f}' for k, x in cells.items() if not 0.9 <= x <= 1.1)
        label = f'delay ÷ {v}' if name == 'D' else f'damage × {v}, delay ÷ 2'
        print(f"| {label} | {'lowest resistance' if rule == 'lowest' else 'unresisted'} | "
              f"{statistics.median(meds):.2f} | {min(meds):.2f}–{max(meds):.2f} | "
              f"{len(meds) - len(outside)} / {len(meds)} | {', '.join(outside)} |")


def centre(only=None):
    lo, hi = 1.2, 2.4
    for _ in range(30):
        mid = (lo + hi)/2
        if statistics.median(cells_for('lowest', D=mid, only=only).values()) > 1:
            hi = mid
        else:
            lo = mid
    return (lo + hi)/2


print()
print(f'Divisor centring the median of the cells on the bow: {centre():.3f} (all cells), '
      f'{centre(lambda c: c["diff"] not in EASY):.3f} (Hard and harder)')
