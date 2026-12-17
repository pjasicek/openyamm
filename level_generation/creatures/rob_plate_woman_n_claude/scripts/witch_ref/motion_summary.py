"""Motion ratio against the MM9 biped melee-attack median (audit_mm678_20261111/score.py: mean of amp_p90, body_share
and peak_speed ratios; the median over 67 MM9 bipeds is amp_p90 .3434, body_share .874, peak_speed 6.57) and the worst
region beyond Standing, from a motion_audit.py json. Usage: motion_summary.py <audit json>"""
import json, sys
REF = {'amp_p90': 0.3434, 'body_share': 0.874, 'peak_speed': 6.57}
a = json.load(open(sys.argv[1]))['clips']
for c in ('AttackMelee', 'AttackRanged'):
    x = a[c]
    print('RATIO', c, round(sum(x[k] / REF[k] for k in REF) / 3, 2), {k: x[k] for k in REF})
st = a['Standing']['deform']
worst = []
for c, x in a.items():
    for r, v in x['deform'].items():
        worst.append((round(v['bad_pct'] - st.get(r, {}).get('bad_pct', 0), 1), c, r, v['bad_pct'], v['time']))
worst.sort(reverse=True)
for w in worst[:6]:
    print('BEYOND_STANDING %+.1f %% %s %s (%.1f %% at %.3f s)' % (w[0], w[1], w[2], w[3], w[4]))
