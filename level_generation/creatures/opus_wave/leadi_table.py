#!/usr/bin/env python3
"""leadi_table.py [<model> "<state>"]: lead I's own table in HANDOFF.md. Re-reads the file, changes only the lines of lead I, writes by rename. Run through shared.sh.
Without arguments: puts the section in if it is missing."""
import os
import sys
from pathlib import Path
F = Path(__file__).resolve().parent / 'HANDOFF.md'
FIVE = ['mm6_ogr', 'mm8_m540', 'mm8_m436', 'mm8_m480', 'mm8_m476']
HEAD = ('**Lead I, started 2026-12-28 14:20 (Claude workers; rules: [waves/RULES.md](waves/RULES.md), [REVIEW_PANEL.md](REVIEW_PANEL.md); tasks and reviews: '
        '`lead_messages/<model>.md`).** CLAIMED: ' + ', '.join(f'`{m}`' for m in FIVE) + ', projects `<model>_opus/`.\n'
        'One Claude subagent per character, resumed for every round. Heavy jobs: `wave_heavy.sh i`. Nothing is installed or committed until the user says so. '
        'Own scripts: `leadi_*.{py,sh}`.\n\n| Project | State (lead I) |\n|---|---|\n')
text = F.read_text()
if 'State (lead I)' not in text:
    mark = '**Lead G, started 2026-12-26'
    assert text.count(mark) == 1
    text = text.replace(mark, HEAD + ''.join(f'| `{m}_opus` | task being written |\n' for m in FIVE) + '\n' + mark)
if len(sys.argv) == 3:
    model, state = sys.argv[1:]
    assert model in FIVE and '\n' not in state
    lines = text.split('\n')
    start = next(i for i, l in enumerate(lines) if 'State (lead I)' in l)
    k = next(i for i in range(start, start + 9) if lines[i].startswith(f'| `{model}_opus` |'))
    lines[k] = f'| `{model}_opus` | {state} |'
    text = '\n'.join(lines)
tmp = F.with_suffix('.tmp_i')
tmp.write_text(text)
os.replace(tmp, F)
