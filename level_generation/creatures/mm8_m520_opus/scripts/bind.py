"""bind.py <mm8|xeen> <actors.yml in> <out>: the cyclops rows of that world for the new model, as a proposal (text edit of those rows only; the input is only read): stride lengths, look limits, times of the blow. Also writes ready/actors_rows_<world>.yml, those rows alone."""
import os, re, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; w, src, dst = sys.argv[1:]; assert 'assets_dev' not in dst; s = open(src).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; rows = []
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: [^\n]*\n  model: worlds/mm8/models/mm8_m520\.glb\n', b): continue
    for a, c in ((r'(?m)^    stride_length: \S+', '    stride_length: 2.24'), (r'run_stride_length: \S+', 'run_stride_length: 4.1'), (r'sprint_stride_length: \S+', 'sprint_stride_length: 4.8166'), (r'max_yaw_degrees: \S+', 'max_yaw_degrees: 18'), (r'max_pitch_degrees: \S+', 'max_pitch_degrees: 6'), (r'impact: [0-9.]+', 'impact: 0.9667')):
        b, k = re.subn(a, c, b); assert k >= 1, (a, k)
    if os.environ.get('INSTALL'): b, k = re.subn(r'mm8_m520_boulder\.glb', 'mm8_m520_boulder_opus.glb', b); assert k == 1      # the old rock stays for Xeen Giant D (xeen_m520.glb)
    parts[i] = b; rows.append(re.split(r'(?m)^(?=#)', b)[0].rstrip() + '\n'); n += 1
assert n, 'no rows'; open(dst, 'w').write(''.join(parts)); (P / 'ready').mkdir(exist_ok=True); (P / f'ready/actors_rows_{w}.yml').write_text('\n'.join(rows)); print('bound', w, n)
