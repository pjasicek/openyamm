"""ledger.py: our row in REDUCTION_LEDGER.md, behind the pirate's (own line only, temporary file and rename). Run through opus_wave/shared.sh, once."""
import os
from pathlib import Path
p = Path(__file__).resolve().parents[2] / 'REDUCTION_LEDGER.md'; s = p.read_text(); assert '`mm8_m464_opus`' not in s
a = [l for l in s.split('\n') if l.startswith('| Pirate Warrior Male, rebuilt by Claude (`mm8_m412_opus`)')]; assert len(a) == 1
row = '| Vampire Female Peasant A/B/C, rebuilt by Claude (`mm8_m464_opus`) | `mm8_m464.glb` | 2,107 -> 2,923 | 1,054 -> 1,743 | 23 %/14 % by part; closed far face with its own texture, hair kept to the temples | installed 2026-12-23, LOD0 11,990, LOD1 6,477 | `mm8_m464_opus/work/before_install/` |'
t = p.with_name(p.name + '.m464_new'); t.write_text(s.replace(a[0], a[0] + '\n' + row)); os.chmod(t, p.stat().st_mode & 0o777); os.replace(t, p); print('written', p)
