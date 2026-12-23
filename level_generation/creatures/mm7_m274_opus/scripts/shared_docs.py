"""shared_docs.py: run through ../opus_wave/shared.sh. My lessons in ASTRA_TIPS.md, my rows in astra_prompts/README.md and REDUCTION_LEDGER.md. Reads fresh, writes by rename, safe to rerun."""
import os; from pathlib import Path
C = Path(__file__).resolve().parents[2]; N = '1,798'
def edit(f, fn):
    s = f.read_text(); n = fn(s)
    if n == s: print(f.name, 'unchanged'); return
    t = f.with_name(f'.{f.name}.{os.getpid()}.tmp'); t.write_text(n); os.chmod(t, f.stat().st_mode & 0o777); assert f.read_text() == s; os.replace(t, f); a, b = s.split('\n'), n.split('\n'); print(f.name, 'lines', len(a), '->', len(b), 'removed', [x[:60] for x in a if x not in b])
L = """- **Black slits in cloth, in Blender only** (sorcerer): the coarse lining stood out through the fold troughs. The game culls those back faces, but Cycles lets them cast
  shadows and the occlusion bake keeps them as dark streaks. Pull the lining in (`mm7_m274_opus/scripts/lining_in.py`), then bake.
- **Far head:** the shared LOD unwrap sizes a texture by surface, so the LOD3 head got 64 px and lost its eyes; give it 256 (`unwrap_far.py`). Weight the front of the
  face up to under the hairline and out to the ears, or a gap opens there, and never leave the dark eye sockets out of the colour transfer: they then read the brows.
- **Far robes:** first a free reduction to about 1.4 times the budget, which takes the folds out, then the real one with held borders (`build_far.py`, `FAR`). Held borders
  alone eat the budget and tear the arms. Search sleeve and lining budgets as a pair for the least lining outside the sleeve (`work/nick.py`).
"""
def tips(s):
    if '(sorcerer): the coarse lining stood out' in s: return s
    if '## From the wave' not in s: return s.rstrip('\n') + '\n\n## From the wave\n\n' + L
    i = s.index('## From the wave'); j = s.find('\n## ', i + 5); j = len(s) if j < 0 else j; return s[:j].rstrip('\n') + '\n' + L + s[j:]
edit(C / 'opus_wave/ASTRA_TIPS.md', tips)
def row(s):
    a = s.split('\n'); k = [i for i, x in enumerate(a) if x.startswith('| [B02](mm7/B02_mm7_m274.md)')]; assert len(k) == 1; assert a[k[0]].rstrip().endswith('|'); c = a[k[0]].rstrip().rstrip('|').rstrip().rsplit('|', 1)
    a[k[0]] = c[0] + "| installed 2026-12-23 (`mm7_m274_opus`), made by Claude instead of Astra, new staff `mm7_m274_staff_opus`; waiting for the user's verdict |"; return '\n'.join(a)
edit(C / 'astra_prompts/README.md', row)
def led(s):
    if 'mm7_m274_opus' in s: return s
    a = s.split('\n'); k = [i for i, x in enumerate(a) if x.startswith('| Mage | `mm7_m274.glb` | 1,480 -> 2,057')]; assert len(k) == 1; e = k[0]
    a.insert(e + 1, f'| Mage A/B/C, rebuilt by Claude (`mm7_m274_opus`) | `mm7_m274.glb`, `mm7_m274_staff_opus.glb` | 2,057 -> 2,054 | 1,027 -> {N} | LOD3 by garment with held borders | installed 2026-12-23, LOD0 11,929, LOD1 5,946, staff 1,048 | `mm7_m274_opus/work/before_install/` |'); return '\n'.join(a)
edit(C / 'REDUCTION_LEDGER.md', led)
