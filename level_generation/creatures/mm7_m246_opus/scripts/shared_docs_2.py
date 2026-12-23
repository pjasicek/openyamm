"""shared_docs_2.py: run through ../opus_wave/shared.sh. My ledger row after the bend repair and one lesson. Reads fresh, writes by rename, safe to rerun."""
import os; from pathlib import Path
C = Path(__file__).resolve().parents[2]
def edit(f, fn):
    s = f.read_text(); n = fn(s)
    if n == s: print(f.name, 'unchanged'); return
    t = f.with_name(f'.{f.name}.{os.getpid()}.tmp'); t.write_text(n); os.chmod(t, f.stat().st_mode & 0o777); assert f.read_text() == s; os.replace(t, f); print(f.name, 'written')
A = '2,137 -> 4,194 | 1,068 -> 1,884 | 22 %/10 % by garment, with plate lining; the lead accepted 4,203 / 1,832, LOD3 gained 52 since (closed plume and feet) |'
B = '2,137 -> 4,171 | 1,068 -> 1,841 | 22 %/10 % by garment, with plate lining; belt, baldric and boot tops rebuilt after the bend check (installed first with 4,194 / 1,884) |'
edit(C / 'REDUCTION_LEDGER.md', lambda s: s.replace(A, B) if s.count(A) == 1 else s)
L = """- **Look at the far LODs from behind too** (goblin soldier): the back of the belt was torn at LOD2 and LOD3, at rest as well, and no gate and no front view showed it. Build belt and
  strap from rows of LOD0 vertices, give them a back, and move the cloth below 5 to 9 mm in (`mm7_m246_opus/scripts/straps_far.py`, `tuck.py`; `bend.py` finds it).
"""
def tips(s):
    if 'Look at the far LODs from behind too' in s: return s
    i = s.index('## From the wave'); j = s.find('\n## ', i + 5); j = len(s) if j < 0 else j; return s[:j].rstrip('\n') + '\n' + L + s[j:]
edit(C / 'opus_wave/ASTRA_TIPS.md', tips)
