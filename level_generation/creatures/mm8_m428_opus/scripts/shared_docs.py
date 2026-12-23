"""shared_docs.py: run through ../opus_wave/shared.sh after the install. My lessons in ASTRA_TIPS.md, my row in astra_prompts/README.md, my row in REDUCTION_LEDGER.md. Reads fresh, writes by rename, safe to rerun."""
import os; from pathlib import Path
C = Path(__file__).resolve().parents[2]
def edit(f, fn):
    s = f.read_text(); n = fn(s)
    if n == s: print(f.name, 'unchanged'); return
    t = f.with_name(f'.{f.name}.{os.getpid()}.tmp'); t.write_text(n); os.chmod(t, f.stat().st_mode & 0o777); assert f.read_text() == s; os.replace(t, f); a, b = s.split('\n'), n.split('\n'); print(f.name, 'lines', len(a), '->', len(b), 'removed', [x[:60] for x in a if x not in b])
L = """- **Two skirts, one over the other, at LOD2 and LOD3** (dark elf woman): collapsed one by one they cut through each other in the attack (grey patches in the blue). Pushing the inner one in only trades grey for
  holes. Build both from chosen rings and columns of LOD0, at the same heights, and close them below with LOD0's own shelf (hidden behind the inner one), or one looks up between them (see-through times three). LOD1 takes all skirt
  layers unchanged from LOD0; add them to its `_Shadow` mesh too (`mm8_m428_opus/scripts/build_far.py` `cloth()` and `shelf()`, `lod1_lining.py`; `layers.sh` shows the levels side by side in bent poses).
- **Dark triangles and nicks on a far LOD are mostly normals, not colour:** the collapse keeps LOD0's vertex normals (lid, side of a lock, turned-in rim). Compute them anew from the coarse surface, let an outer face
  and its turned-round twin never share a vertex, and flatten the normal map where the bake looked into a rim or under the chin (`build_far.py` `own_normals()`, `apart()`; `far_chin.py`).
"""
def tips(s):
    if 'Two skirts, one over the other' in s: return s
    i = s.index('## From the wave'); j = s.find('\n## ', i + 5); j = len(s) if j < 0 else j; return s[:j].rstrip('\n') + '\n' + L + s[j:]
edit(C / 'opus_wave/ASTRA_TIPS.md', tips)
def row(s):
    a = s.split('\n'); k = [i for i, x in enumerate(a) if x.startswith('| [A02](mm8/A02_mm8_m428.md)')]; assert len(k) == 1; c = a[k[0]].rstrip().rstrip('|').rstrip().rsplit('|', 1); a[k[0]] = c[0] + '| installed 2026-12-23 (`mm8_m428_opus`), made by Claude instead of Astra; waiting for the user\'s look |'; return '\n'.join(a)
edit(C / 'astra_prompts/README.md', row)
def led(s):
    if 'mm8_m428_opus' in s: return s
    a = s.split('\n'); k = [i for i, x in enumerate(a) if x.startswith('| Dark Elf Pesant Female | `mm8_m428.glb`')]; assert len(k) == 1
    a.insert(k[0] + 1, '| Dark Elf Pesant Female, rebuilt by Claude (`mm8_m428_opus`) | `mm8_m428.glb` | 2,038 -> 3,007 | 1,019 -> 1,685 | budget per part; skirts, bands, cuffs, belt and sleeves from their own rings, with lining | installed 2026-12-23, LOD0 11,965, LOD1 6,535 | `mm8_m428_opus/work/before_install/` |'); return '\n'.join(a)
edit(C / 'REDUCTION_LEDGER.md', led)
