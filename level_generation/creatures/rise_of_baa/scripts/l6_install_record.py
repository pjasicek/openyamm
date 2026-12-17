#!/usr/bin/env python3
"""Lane L6: record a family's install in rise_of_baa/work_l6_head/installed.json (read by l6_readme.py, l6_row_fill.py
and l6_bindings.py): date, sha256 of the installed rob_<family>.glb and the installed source paths. Also patches the
family's review viewer head focus as l6_reshoot.sh does (head: [0, y + 0.01, 0.05, 0.62]) when given --focus.
Usage: l6_install_record.py <family> <date> <installed glb> [<other installed glb> ...] | --focus <family>"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

C = Path(__file__).resolve().parents[2]
REPO = C.parents[1]
if sys.argv[1] == '--focus':
    p = C / f'rob_{sys.argv[2]}_claude' / 'review' / 'viewer' / 'review.js'
    t = p.read_text()
    t = re.sub(r'head: \[[-0-9.]+, ([0-9.]+), [-0-9.]+, [0-9.]+\]',
               lambda m: f'head: [0.0, {float(m.group(1)) + 0.01:.3f}, 0.05, 0.62]', t, count=1)
    p.write_text(t)
    print('FOCUS', p)
    raise SystemExit
fam, date, files = sys.argv[1], sys.argv[2], [Path(x) for x in sys.argv[3:]]
path = C / 'rise_of_baa' / 'work_l6_head' / 'installed.json'
data = json.loads(path.read_text()) if path.exists() else {}
data[fam] = {'date': date, 'sha256': hashlib.sha256(files[0].read_bytes()).hexdigest(),
             'files': [str(f.resolve().relative_to(REPO)) for f in files]}
tmp = path.with_name('.installed.json.tmp')
tmp.write_text(json.dumps(data, indent=1) + '\n')
os.replace(tmp, path)
print('RECORDED', fam, data[fam])
