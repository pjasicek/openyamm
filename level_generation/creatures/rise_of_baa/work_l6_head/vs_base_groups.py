"""Group an l6_gate_vs_base.py report's extra rows by mesh (colour/shadow LOD), gate and region.
Usage: vs_base_groups.py <vs_base.txt>"""
import collections
import sys

rows = [x.split('|') for x in open(sys.argv[1]).read().splitlines()[1:] if x.count('|') >= 4]
c = collections.Counter()
for r in rows:
    mesh = r[2].strip().split('/')[-1]
    gate_region = r[3].strip() + ' ' + r[4].strip().split(' R ')[0]
    c[(mesh, gate_region)] += 1
for k, v in sorted(c.items()):
    print(f'{v:3d}  {k[0]:9s} {k[1]}')
