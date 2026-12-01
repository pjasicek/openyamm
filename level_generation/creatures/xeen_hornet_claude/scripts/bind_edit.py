"""N7 Hell Hornet (as applied 2026-12-01; the descriptor height stays 220, see README): targeted edits of actors.yml (the three Xeen Hornet blocks) and source/monsters.yml (hornets family)."""
import re, sys
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM')
A = R / 'assets_dev/worlds/xeen/models/actors.yml'
M = R / 'assets_dev/worlds/xeen/source/monsters.yml'
new_blocks = (R / 'level_generation/creatures/xeen_hornet_claude/integration/actors.yml').read_text()
new_blocks = ''.join(l + '\n' for l in new_blocks.splitlines() if not l.startswith('#'))
s = A.read_text()
a = s.index('- descriptor: Xeen Hornet A\n')
b = s.index('\n- descriptor: ', s.index('- descriptor: Xeen Hornet C\n')) + 1
old = s[a:b]
assert old.count('- descriptor: ') == 3 and 'Xeen Hornet B' in old, old[:200]
s = s[:a] + new_blocks + s[b:]
note = ('# 2026-12-01 xn-hornet N7: Xeen Hornet A/B/C on xeen_hornet (new Hell Hornet model, Darkside image 20; '
        'level_generation/creatures/xeen_hornet_claude) skins hornet_a teal / hornet_b amber / hornet_c violet queen, '
        'scales 162/162/211, no sword or shield (replaces the xeen_m556 wasp warrior)\n')
k = s.index('\nactors:\n') + 1
if 'xn-hornet N7' not in s:
    s = s[:k] + note + s[k:]
A.write_text(s)
m = M.read_text()
fam_a = m.index('  hornets:\n'); fam_b = m.index('\n  giant_crawlers:', fam_a)
fam = m[fam_a:fam_b]
fam2 = fam.replace(
    '    model: worlds/xeen/models/xeen_m556.glb  # mm8_m556, sword and shield copies; Hell Hornet xwsp_a (S 12-13)\n',
    '    model: worlds/xeen/models/xeen_hornet.glb  # N7 Hell Hornet (Darkside image 20), xeen_hornet_claude\n')
fam2 = fam2.replace("A: {name: Hell Hornet, level: 35, skin: xwsp_a,", "A: {name: Hell Hornet, level: 35, skin: hornet_a,")
fam2 = fam2.replace("B: {name: Hornet Swarm, level: 42, skin: wasp_b,", "B: {name: Hornet Swarm, level: 42, skin: hornet_b,")
fam2 = fam2.replace("C: {sounds: xeen_hornet_c, name: Hornet Queen, level: 50, skin: wasp_c,",
                    "C: {sounds: xeen_hornet_c, name: Hornet Queen, level: 50, skin: hornet_c,")
assert fam2.count('hornet_') >= 3 and 'xeen_hornet.glb' in fam2, fam2
M.write_text(m[:fam_a] + fam2 + m[fam_b:])
print('EDITED')
