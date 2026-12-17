"""One-off README update for the C visor fix and the install (2026-12-11)."""
from pathlib import Path

p = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/README.md')
s = p.read_text()

def sub(old, new):
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)

sub('R version once approved. Status: candidate v8 built and reviewed (head set from the cleared head_v8 masters, C neck, LOD1); not installed.',
    'R version (L7\'s `rob_plate_woman_claude`, superseded). Status: v8 INSTALLED 2026-12-11 (orchestrator: "install\n'
    'rob_plate_woman"): `assets_source/engine/models/rob_plate_woman.glb`, `_b`, `_c` and `_sword`, `_b_sword`, `_c_sword`,\n'
    'cooked; binding block `# >>> L10 plate_woman` in `rise_of_baa/bindings_draft.yml` (replaces L7\'s R block); composite\n'
    'row `plate_woman_n` (L7\'s row `plate_woman` marked superseded). Receipts in `work/install/` (`install_pw.sh`).')
sub('Built as v8 after the orchestrator\'s',
    '- **C visor** (after the orchestrator\'s v8 review: the lower visor plates and cheek plates carried face and mouth\n'
    '  colour, the lower face read torn): `head_set_pw.py` C SPLIT (V8, tier C). C\'s head set is two meshes, the\n'
    '  closed helm with every visor plate (886 triangles) and the inner head with the face (800); the masters paint a\n'
    '  neat visor and the face where the mesh has its lower plates. The masters\' skin pixels now paint only the inner\n'
    '  head, their gold, steel and dark slit pixels only the helm, each side filled from its own seen texels (wider\n'
    '  passes, then its median), and the inner head\'s ORM is skin (rough 0.53, metal 0.08). The nose-bridge gap under\n'
    '  the V shows the nose tip now. Shots `review/c_visor_fix/c_head_{front,quarter,left}.png`; the pre-split C head\n'
    '  set kept in `work/probe/pw_head_c_*_v8nosplit.png`; C rebuilt as v8 (`scripts/rebuild_c_v8.sh`).\n\n'
    'Built as v8 after the orchestrator\'s')
sub('- Faces (v8): in the viewer\'s light A and B still show a dark notch under the nose and a hard jaw edge, and C\'s lower\n'
    '  visor plates carry the masters\' mouth colour seen from above: mesh shape, not paint (masters clean; skin metal\n'
    '  0.08, rough 0.53). Waiting for the orchestrator\'s review of the v8 sheets.\n',
    '- Faces (accepted): A and B a small notch under the nose and the jaw edge in close light (mesh shape); C a dark\n'
    '  line at the nostrils under the visor.\n')
sub('- A\'s skirt: Walking 2.9 cm', '- A\'s skirt (accepted): Walking 2.9 cm')
sub('- Install handles three GLBs (A, B, C) and three sword attachments.\n',
    '- Scale 77.4 for the three (142 / tier B\'s 1.834 m), strides the witch\'s (same EBORA clips), sword sockets at the\n'
    '  blade tips: a game tour should confirm size, strides and facing.\n')
p.write_text(s)
print('README install updated')
