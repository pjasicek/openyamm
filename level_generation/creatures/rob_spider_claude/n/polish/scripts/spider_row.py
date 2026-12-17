#!/usr/bin/env python3
"""The spiders' composite row after the texture polish (rob_POLISH, 2026-12-11): the published row of
rise_of_baa/viewer/families.json with the polish in its summary and numbers and the before/after sheets first among
its pictures, written to rob_spider_claude/work/row.json for publish_row.py.
Usage: spider_row.py <rob_spider sha256> <rob_spider_widow sha256>"""
import json
import sys
from pathlib import Path

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
sha_a, sha_w = sys.argv[1], sys.argv[2]
fam = json.loads((C / 'rise_of_baa/viewer/families.json').read_text())
row = next(r for r in fam['families'] if r['id'] == 'spider')
polish = (' Texture polish installed the same day (rob_spider ' + sha_a[:8] + '..., rob_spider_widow ' + sha_w[:8] +
          '...): the compose keeps Meshy\'s fine detail whole (r5 kept 0.64 of it, now about 1.4), uses its normal map '
          'unfiltered and tames the masters\' baked gloss streaks with roughness instead of blur; the Wolf Spider\'s '
          'abdomen reads violet between its cream plates.')
if 'Texture polish' not in row['summary']:
    row['summary'] = row['summary'] + polish
if 'texture polish' not in row['numbers']:
    row['numbers'] = row['numbers'] + (' After the texture polish: fine detail 1.36 of the paint\'s (r5 0.64), form '
                                       '1.26; meshes, clips and LODs unchanged.')
pics = [['review/polish_before_after.png', 'texture polish: installed r5 and polish per tier, Maestro below'],
        ['review/polish_close.png', 'texture polish: close crops (abdomen, head, legs)']]
row['pics'] = pics + [p for p in row['pics'] if p[0] not in {q[0] for q in pics}]
out = C / 'rob_spider_claude/work/row.json'
out.write_text(json.dumps(row, indent=1, ensure_ascii=False) + '\n')
print('ROW', out)
