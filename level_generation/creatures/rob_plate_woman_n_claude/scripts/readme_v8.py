"""One-off README update for the v8 build: status line, checks table v7 -> v8, the handoff's "Next" paragraph and the
Open list."""
from pathlib import Path

p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/README.md')
s = p.read_text()

def sub(old, new):
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)

sub('Status: candidate v7 reviewed; v8 (new head set, C neck, LOD1) prepared, waiting for the head_v8 masters; not installed.',
    'Status: candidate v8 built and reviewed (head set from the cleared head_v8 masters, C neck, LOD1); not installed.')
sub('## Checks (v7)', '## Checks (v8)')
sub('| LOD0 / LOD1 / LOD2 / LOD3 tris | 10,644 / 5,767 / 2,678 / 1,087 | 10,231 / 5,610 / 2,698 / 1,103 | 10,199 / 5,586 / 2,644 / 1,083 |',
    '| LOD0 / LOD1 / LOD2 / LOD3 tris | 10,644 / 5,767 / 2,678 / 1,087 | 10,231 / 5,609 / 2,698 / 1,103 | 10,199 / 5,586 / 2,639 / 1,080 |')
sub('| Body atlas, stretch p90 (2K) | 68.6 %, 1.16 | 67.0 %, 1.17 | 69.1 %, 1.19 |',
    '| Body atlas, stretch p90 (2K) | 68.6 %, 1.16 | 67.0 %, 1.17 | 69.1 %, 1.20 |')
sub('| Motion ratio, worst region beyond Standing | 1.21; Death spine +11.2 % | 1.22; Fidget hand +8.6 % | 1.18; attack spine +11.1 % (12.1 %) |\n',
    '| Motion ratio, worst region beyond Standing (v7; clips unchanged in v8) | 1.21; Death spine +11.2 % | 1.22; Fidget hand +8.6 % | 1.18; attack spine +11.1 % (12.1 %) |\n')
sub('| Reduction UV audit, LOD0 / LOD1 body escaping | 0 / 5 faces (colour err 118) | 0 / 6 faces (28) | 0 / 2 faces (2) |',
    '| Reduction UV audit, LOD0 / LOD1 body escaping | 0 / 0 (loop 3, `lod1_uv_fix.py` 3) | 0 / 0 (loop 2, fix 2) | 0 / 0 (loop 2, fix 2) |\n'
    '| C neck (`neck_tuck_c.py`) | - | - | 124 vertices pulled in, mean 1.9 cm; `sheet_v8_c_neck.png` clean |')
sub('| run_gates | FAIL rows as other EBORA models | same | same |',
    '| run_gates | FAIL rows as other EBORA models (1648) | same (1587) | same (1601) |')
sub('Viewer (`check_viewer.mjs` exit 0, 27 switches, no console errors):\n`review/viewer/index.html?model=pw_<t>_v7`. Sheets: `review/sheet_v7_<t>.png`, `_close.png`, `review/sheet_v7_death.png`\n(`death_shots_pw.sh`), grip close-ups',
    'Viewer (`check_viewer.mjs` exit 0 per tier, 27 switches, no console errors; `scripts/check_viewer_pw.sh v8`):\n'
    '`review/viewer/index.html?model=pw_<t>_v8`. Sheets: `review/sheet_v8_<t>.png`, `_close.png`, `review/sheet_v8_death.png`\n'
    '(`death_shots_pw.sh`), `review/sheet_v8_c_neck.png` (`neck_shots_pw.sh`), grip close-ups')
sub('Next, after the orchestrator\'s "plate woman head_v8 cleared" (check the hashes): per tier\n',
    'Built as v8 after the orchestrator\'s "plate woman head_v8 cleared" (full hashes in\n'
    '`creature_3d_progress.json` references_hd.head_v8, `scripts/record_head_v8.py`; textures by `scripts/prep_v8.sh`): per tier\n')
sub('- Faces: v8 head set from L1\'s head_v8 masters (above), waiting for their clearance.\n',
    '- Faces (v8): in the viewer\'s light A and B still show a dark notch under the nose and a hard jaw edge, and C\'s lower\n'
    '  visor plates carry the masters\' mouth colour seen from above: mesh shape, not paint (masters clean; skin metal\n'
    '  0.08, rough 0.53). Waiting for the orchestrator\'s review of the v8 sheets.\n')
sub('- LOD1 body faces off their charts after the fix: A 2, B 2 (colour error <= 23, faces spanning two charts).\n', '')
p.write_text(s)
print('README v8 updated')
