"""FAIL counts of the named gate kinds per clip and LOD, ours against MM9's. Args: <ours> <mm9> <gate kind> ..."""
import json, sys, collections
def count(p):
    c = collections.Counter()
    for g in json.load(open(p))['gates']:
        k = g['gate'].split(' ')[0]
        if g['status'] == 'FAIL' and k in sys.argv[3:]:
            c[(k, g.get('clip'), g['gate'])] += 1
    return c
a, b = count(sys.argv[1]), count(sys.argv[2])
for k in sorted(set(a) | set(b), key=str):
    if a[k] != b[k]:
        print(k, 'ours', a[k], 'mm9', b[k])
