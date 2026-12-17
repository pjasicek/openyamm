"""run_gates.py FAIL counts per gate kind, ours against MM9 GEZZAMPT's with the same config (the humanoid gates on a
digitigrade MM9 rig flag MM9's own clips too). Args: <ours gates.json> <mm9 gates.json>"""
import json, sys, collections
def count(p):
    c = collections.Counter()
    for g in json.load(open(p))['gates']:
        if g['status'] in ('FAIL', 'UNVERIFIED'):
            c[(g['status'], g['gate'].split(' ')[0])] += 1
    return c
a, b = count(sys.argv[1]), count(sys.argv[2])
for k in sorted(set(a) | set(b), key=lambda k: -(a[k] - b[k])):
    flag = 'WORSE' if a[k] > b[k] else ''
    print('%-11s %-28s ours %4d  mm9 %4d %s' % (k[0], k[1], a[k], b[k], flag))
