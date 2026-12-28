#!/usr/bin/env python3
"""leadh_table.py [<model> "<state>"]: lead H's own table in HANDOFF.md. Re-reads the file, changes only the lines of lead H, writes by rename. Run through shared.sh.
Without arguments: puts the section in if it is missing."""
import os
import sys
from pathlib import Path
F = Path(__file__).resolve().parent / 'HANDOFF.md'
FIVE = ['mm8_ratman', 'mm8_m604', 'mm7_m254', 'mm8_m612', 'mm8_m520']
HEAD = ('**Lead H, started 2026-12-26 14:00 (Claude workers; rules: [waves/RULES.md](waves/RULES.md), [REVIEW_PANEL.md](REVIEW_PANEL.md); tasks and reviews: '
        '`lead_messages/<model>.md`).** CLAIMED: ' + ', '.join(f'`{m}`' for m in FIVE) + ', projects `<model>_opus/`.\n'
        'One Claude subagent per character, resumed for every round. Heavy jobs: `wave_heavy.sh h`. Nothing is installed or committed until the user says so. '
        'Own scripts: `leadh_*.{py,sh}`.\n\n| Project | State (lead H) |\n|---|---|\n')
text = F.read_text()
if 'State (lead H)' not in text:
    mark = '**Lead E, started 2026-12-26'
    assert text.count(mark) == 1
    text = text.replace(mark, HEAD + ''.join(f'| `{m}_opus` | task being written |\n' for m in FIVE) + '\n' + mark)
if len(sys.argv) == 3:
    model, state = sys.argv[1:]
    assert model in FIVE and '\n' not in state
    lines = text.split('\n')
    start = next(i for i, l in enumerate(lines) if 'State (lead H)' in l)
    k = next(i for i in range(start, start + 9) if lines[i].startswith(f'| `{model}_opus` |'))
    lines[k] = f'| `{model}_opus` | {state} |'
    text = '\n'.join(lines)
tmp = F.with_suffix('.tmp_h')
tmp.write_text(text)
os.replace(tmp, F)
