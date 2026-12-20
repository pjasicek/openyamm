#!/usr/bin/env python3
"""Lead: record the m342 stage 6 reduction in REDUCTION_LEDGER.md (first table) and the project README."""
import os

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
LEDGER = f'{R}/REDUCTION_LEDGER.md'
README = f'{R}/mm7_m342_astra/README.md'

row = ('| MM7 peasant woman in a laced dress (Peasant Human1 FemaleA/B/C A/B/C; Xeen Alicia, Camilla, Aretha, Isabella) '
       '| `mm7_m342.glb` | 11,996 | 10,152 | 5,200 / 2,400 / 1,218 (kept) | pose-aware half-edge collapse (Highwayman '
       '`mpqem.py` + Imp chart guard), exact vertices; face, lacing, eyelets, belt, dagger, slit, hem returns, fingers kept; '
       'hair 1,712 -> 1,026; 9.9k and lower pinched a sleeve; 0 LOD0 chart escapes; no retexture '
       '| 0 | installed 2026-12-19 (user asked "ok try") | `mm7_m342_astra/` (stage 6) '
       '| `mm7_m342_astra/work/before_reduce/mm7_m342.glb` |')
s = open(LEDGER).read()
marker = '|---|---|---:|---:|---|---|---:|---|---|---|\n'
if 'mm7_m342.glb' not in s:
    i = s.index(marker) + len(marker)
    s = s[:i] + row + '\n' + s[i:]
    tmp = LEDGER + '.tmp'
    open(tmp, 'w').write(s)
    os.replace(tmp, LEDGER)

s = open(README).read()
old = s[s.index('| Astra stage 6 (LOD0 reduction'):]
old = old[:old.index('\n')]
new = ('| Astra stage 6 (LOD0 reduction, user asked; fresh Astra session, the main thread was held by the Codex app) '
       '| **installed** 2026-12-19 (SHA-256 `ab889017...`): LOD0 11,996 -> 10,152 (-15.4 %), LODs 1-3 kept; '
       'Highwayman pose-aware `mpqem.py` + chart guard, exact vertices, no repaint; 9.9k pinched a sleeve; '
       'UV audit 0 LOD0 escapes, winding 0, validate 0 refused, binding case passed; lead pre-screen: same at game '
       'size, slightly more angular lower sleeve edge up close. Rollback `work/before_reduce/mm7_m342.glb` '
       '| `review/STAGE6_REPORT.md`, `review/s6/`, ledger `../REDUCTION_LEDGER.md` |')
s = s.replace(old, new)
s += ('\n\n**LOD0 reduced on 2026-12-19 (stage 6).** A rebuild from `work/uv.blend` restores the 11,996-triangle mesh: '
      're-run the stage 6 reduction (`review/STAGE6_REPORT.md`, `NOTES.md`).\n')
tmp = README + '.tmp'
open(tmp, 'w').write(s)
os.replace(tmp, README)
print('ok')
