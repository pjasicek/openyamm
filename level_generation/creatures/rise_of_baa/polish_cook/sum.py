import json, sys
O = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/polish_cook/'
for tag in ('before', 'after'):
    d = json.load(open(O + tag + '.json'))
    tot = {'desktop': 0, 'android': 0}
    for m in d.values():
        for r in m['normals']:
            w, h = r['source']
            for p in tot:
                s = r[p]; big = max(w, h)
                k = min(1.0, s / big)
                tot[p] += w * k * h * k * 4 / 3
    print(tag, {p: round(v / 1e6, 1) for p, v in tot.items()}, 'MB of BC5/EAC normal maps (1 B/texel, mips)')
