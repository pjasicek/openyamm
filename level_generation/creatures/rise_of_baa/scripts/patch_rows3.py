#!/usr/bin/env python3
"""One-off edit of rows_batch3.py (lane L8): flagged rows show their planned base in the viewer."""
from pathlib import Path

p = Path(__file__).resolve().parent / 'rows_batch3.py'
t = p.read_text()
old = "        r['look'] = [f'Waiting for your decision \"{title}\" (Decisions page).']\n"
new = old + ("        stem = base.split()[0]\n"
             "        short = Path(stem).stem.split('_', 1)[1]\n"
             "        r['viewer_source'] = 'assets_source/' + stem\n"
             "        r['viewer_models'] = [[f'{short}_{x}', f'{Path(stem).stem} skin {x.upper()} (the base, untiered)']\n"
             "                              for x in 'abc']\n"
             "        r['default_clip'] = None\n")
assert old in t
p.write_text(t.replace(old, new, 1))
print('ok')
