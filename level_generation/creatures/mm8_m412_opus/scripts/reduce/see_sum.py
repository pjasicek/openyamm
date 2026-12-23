#!/usr/bin/env python3
"""see_sum.py <log tag> [...] : see-through holes per bone summed over the four logs of a run."""
import collections, glob, re, sys
for t in sys.argv[1:]:
    c = collections.Counter(); r = h = 0; pl = {}
    for f in glob.glob(f'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus/work/reduce/see/{t}_?.log'):
        for l in open(f):
            if m := re.match(r'SEE (\S+) rays (\d+) holes (\d+)', l): r += int(m[2]); h += int(m[3]); n = m[1]
            elif m := re.match(r'SEE\s+(\S+)\s+(\d+) rest place \[([^\]]*)\]', l): c[m[1]] += int(m[2]); pl.setdefault(m[1], m[3])
    print(t, n if r else '-', 'rays', r, 'holes', h, f'{100 * h / max(r, 1):.3f} %'); print('   ', ', '.join(f'{k} {v} ({pl[k]})' for k, v in c.most_common(12)))
