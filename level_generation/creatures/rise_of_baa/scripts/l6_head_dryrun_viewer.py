#!/usr/bin/env python3
"""Lane L6: a scratch review viewer for a head-set dry run, never the project's review/viewer/: the family's viewer
row (viewer/families.json or work/row.json) built by rob_review_viewer.py with its "dir" pointed at
<project>/work/head_dryrun, so the page is <project>/work/head_dryrun/review/viewer/ and the model
<project>/work/head_dryrun/export/<stem>.glb (l6_head_dryrun.sh writes it there).
A second argument names another work subdir (head_review: the real head paints, l6_head_dryrun.sh L6_HEAD_MODE=meshy).
Usage: l6_head_dryrun_viewer.py <family> [head_dryrun|head_review]"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rob_review_viewer as RRV  # noqa: E402

family = sys.argv[1]
sub = sys.argv[2] if len(sys.argv) > 2 else 'head_dryrun'
rows = {r['id']: r for r in json.loads((RRV.ROB / 'viewer/families.json').read_text())['families']}
row = rows.get(family) or json.loads((RRV.CREATURES / f'rob_{family}_claude' / 'work' / 'row.json').read_text())
row = dict(row, dir=f'rob_{family}_claude/work/{sub}', installed=False)
row['name'] = row['name'] + (' (head set dry run, stand-in head paint)' if sub == 'head_dryrun' else ' (head set review build)')
RRV.build(row)
# the tighter head camera of l6_repaint.sh
js_path = RRV.CREATURES / row['dir'] / 'review' / 'viewer' / 'review.js'
t = js_path.read_text()
t = re.sub(r'head: \[[-0-9.]+, ([0-9.]+), [-0-9.]+, [0-9.]+\]',
           lambda m: f'head: [0.0, {float(m.group(1)) + 0.01:.3f}, 0.05, 0.62]', t, count=1)
js_path.write_text(t)
# the page sits two folders deeper than a project's review/viewer/: its relative three.js vendor paths become
# server-absolute ones
html = js_path.parent / 'index.html'
html.write_text(html.read_text().replace('../../../mm6_goblin/', '/level_generation/creatures/mm6_goblin/'))
print('DRYRUN VIEWER', js_path.parent)
