"""How often the Barbarian's and the Jarl's orders cast each ability on real groups (advanced_classes/RESULTS.md, "Cast
rates"): advfight.py's class fights for one difficulty, every stage and seed, sequentially, counting casts per minute
of fighting (whole groups, no potions, as realfight's first try).

    python3 -I cast_rates.py <work dir> pool_out_<dk>.jsonl
"""
import collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import advfight as af  # noqa: E402  (reads the work dir and the file from sys.argv)

rows = {}
for line in open(af.S + '/' + af.OUT):
    d = json.loads(line)
    rows[d['id']] = d

by_stage = collections.defaultdict(lambda: (collections.Counter(), collections.Counter()))
for cid, d in rows.items():
    m = af.rf.meta[cid]
    if m.get('party') or m['build'] not in af.BAR_BUILDS:
        continue
    for page in af.CLASS_BUILDS[m['build']]:
        af.CASTS.clear()
        af.FIGHT_SECONDS.clear()
        af._CARRY.clear()
        build = f"{m['build']}@{page}"
        af.evaluate(((build, m['Lc'], m['diff'], m['seed']), {'none': (d, dict(m, build=build))}))
        casts, seconds = by_stage[(m['build'], page, m['Lc'])]
        casts.update(af.CASTS)
        seconds.update(af.FIGHT_SECONDS)

print('| Build | Page | Stage | Fight minutes (5 seeds) | Casts a minute |')
print('| --- | --- | --- | --- | --- |')
for (build, page, lc), (casts, seconds) in sorted(by_stage.items()):
    minutes = sum(seconds.values())/60
    rates = ', '.join(f'{name} {count/minutes:.1f}' for (_, _, name), count in sorted(casts.items(), key=lambda x: -x[1]))
    print(f'| {build} | {page} | {lc} | {minutes:.0f} | {rates} |')
