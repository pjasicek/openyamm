"""see_sum.py <tag> <tag> <level ...>: rays that look through the model, summed over all frames of all clips, per bone, one column per tag"""
import re, sys; from pathlib import Path
S = Path(__file__).resolve().parents[2] / 'work/reduce/see'; tags = sys.argv[1:3]
for l in sys.argv[3:]:
    T = []; C = []
    for t in tags:
        r = {}; c = {}
        for f in sorted(S.glob(f'{t}_{l}_*.log')):
            x = f.read_text(); h = re.search(r'rays (\d+) holes (\d+)', x); c[f.stem.split('_')[-1]] = (int(h[2]), int(h[1])) if h else 'NO RESULT'
            for b, n in re.findall(r'^SEE\s{4}(\S+)\s+(\d+)', x, re.M): r[b] = r.get(b, 0) + int(n)
        T.append(r); C.append(c)
    print(l, *[f'{t}: {sum(r.values())} of {sum(v[1] for v in c.values())}' for t, r, c in zip(tags, T, C)], '| clips', {k: (C[0].get(k, ('-',))[0], v[0]) for k, v in C[1].items()}); print('   ', ', '.join('%s %d>%d' % (b, T[0].get(b, 0), T[1].get(b, 0)) for b in sorted(set(T[0]) | set(T[1]), key=lambda b: -max(T[0].get(b, 0), T[1].get(b, 0)))[:16]))
