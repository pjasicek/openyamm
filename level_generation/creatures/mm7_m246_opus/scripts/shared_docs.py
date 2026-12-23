"""shared_docs.py: run through ../opus_wave/shared.sh. My lessons in ASTRA_TIPS.md, my row in astra_prompts/README.md, my row in REDUCTION_LEDGER.md. Reads fresh, writes by rename, safe to rerun."""
import os; from pathlib import Path
C = Path(__file__).resolve().parents[2]
def edit(f, fn):
    s = f.read_text(); n = fn(s)
    if n == s: print(f.name, 'unchanged'); return
    t = f.with_name(f'.{f.name}.{os.getpid()}.tmp'); t.write_text(n); os.chmod(t, f.stat().st_mode & 0o777); assert f.read_text() == s; os.replace(t, f); a, b = s.split('\n'), n.split('\n'); print(f.name, 'lines', len(a), '->', len(b), 'removed', [x[:60] for x in a if x not in b])
L = """- **Far sword** (goblin soldier): measure the drawn flat side per LOD and raise the count until 93 % is left; at 44 triangles only 35 % was, and the blade vanished.
- **Lining:** add the reversed twins after all reductions; the LOD tools weld and tear triangles that lie on each other. Skip faces already back to back.
- **Far LODs:** a triangle budget per garment and limb, free borders, spikes as three-sided cones; one collapse over everything eats hands, feet and plume.
- **Plates at the far LODs:** drop their inner shell before the collapse (the twins replace it), for shape and texture. With both shells the outer one tore open
  and shoulder plate and greaves showed black patches (`mm7_m246_opus/scripts/openness.py`, `inner()`).
- **Far feet:** weight the foot and build the sole as a wall from the boot's own lower outline (`feet_far.py`); a free sole left the toe open like a mouth.
- **Far textures:** read only the same part. Leave hidden faces out on hair or plume only; on plates that test also drops visible faces (`transfer_far.py`).
- After every far-LOD change look at **all** parts of LOD2 and LOD3 enlarged in the game: a fix for the plume had broken the shoulder, and no gate saw it.
"""
def tips(s):
    if '(goblin soldier): measure the drawn flat side' in s: return s
    if '## From the wave' not in s: return s.rstrip('\n') + '\n\n## From the wave\n\n' + L
    i = s.index('## From the wave'); j = s.find('\n## ', i + 5); j = len(s) if j < 0 else j; return s[:j].rstrip('\n') + '\n' + L + s[j:]
edit(C / 'opus_wave/ASTRA_TIPS.md', tips)
def row(s):
    k = [i for i, x in enumerate(s.split('\n')) if x.startswith('| [D01](mm7/D01_mm7_m246.md)')]; assert len(k) == 1; a = s.split('\n'); assert a[k[0]].rstrip().endswith('|'); c = a[k[0]].rstrip().rstrip('|').rstrip().rsplit('|', 1); a[k[0]] = c[0] + '| installed 2026-12-23 (`mm7_m246_opus`), made by Claude instead of Astra on the LoMM `ORC` rig clips; waiting for the user\'s verdict |'; return '\n'.join(a)
edit(C / 'astra_prompts/README.md', row)
def led(s):
    if 'mm7_m246_opus' in s: return s
    a = s.split('\n'); k = [i for i, x in enumerate(a) if 'rebuilt by Claude (`mm8_m412_opus`)' in x]; assert len(k) == 1
    a.insert(k[0] + 1, '| Goblin A/B/C, rebuilt by Claude (`mm7_m246_opus`) | `mm7_m246.glb`, `mm7_m246_sword.glb` | 2,137 -> 4,194 | 1,068 -> 1,884 | 22 %/10 % by garment, with plate lining; the lead accepted 4,203 / 1,832, LOD3 gained 52 since (closed plume and feet) | installed 2026-12-23, LOD0 11,960, LOD1 6,043, sword 506 | `mm7_m246_opus/work/before_install/` |'); return '\n'.join(a)
edit(C / 'REDUCTION_LEDGER.md', led)
