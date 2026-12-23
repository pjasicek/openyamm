"""shared_docs.py: run through ../opus_wave/shared.sh. My lessons in ASTRA_TIPS.md, my rows in astra_prompts/README.md and REDUCTION_LEDGER.md. Reads fresh, writes by rename, safe to rerun."""
import os
from pathlib import Path
C = Path(__file__).resolve().parents[2]
def edit(f, fn):
    s = f.read_text(); n = fn(s)
    if n == s: print(f.name, 'unchanged'); return
    t = f.with_name(f'.{f.name}.{os.getpid()}.tmp'); t.write_text(n); os.chmod(t, f.stat().st_mode & 0o777); assert f.read_text() == s; os.replace(t, f); a, b = s.split('\n'), n.split('\n'); print(f.name, 'lines', len(a), '->', len(b), 'removed', [x[:70] for x in a if x not in b])
L = """- **Frills and collars** (dwarf woman): sew the foot of a frill to the cloth it sits on, with the weights of the nearest point of that cloth (`mm7_m312_opus/scripts/rig.py`, `Frill`), and sink it
  2 mm further under the edge. Plain trunk weights let tabs through the edge as soon as a collar bone moves. Where the frill lies on skin, keep the skin's weights instead.
- **Brows in a hair region:** full hair dye looks like a painted strip on blonde and lilac tiers. Take the painted hairs to the skin's hue, darken them by a fifth and give the region mask only
  about 0.4 there, with soft ends (`compose.py`, `brow`).
- **Corkscrew curls** at LOD2 and LOD3: any collapse leaves shards; build each as a tapered tube from its own outer vertices (`build_far.py`, `tubes()`), and leave out only the insides of
  mouth, nose and lids when dropping hidden skin.
- **Console tours on a loaded PC:** at 3 FPS `text` steps failed with 'requires active SDL text input' (cause not found). Use the tour's `console:` step instead of `text` and Return (`mm7_m312_opus/scripts/ingame.py`).
"""
def tips(s):
    if '(dwarf woman): sew the foot' in s: return s
    i = s.index('## From the wave'); j = s.find('\n## ', i + 5); j = len(s) if j < 0 else j; return s[:j].rstrip('\n') + '\n' + L + s[j:]
def row(s):
    a = s.split('\n'); k = [i for i, x in enumerate(a) if x.startswith('| [B03](mm7/B03_mm7_m312.md)')]; assert len(k) == 1; c = a[k[0]].rstrip().rstrip('|').rstrip().rsplit('|', 1)
    a[k[0]] = c[0] + "| installed 2026-12-23 (`mm7_m312_opus`), made by Claude instead of Astra; new scissors attack, also on the nine Rise of Baa rows; waiting for the user's verdict |"; return '\n'.join(a)
def led(s):
    if 'mm7_m312_opus' in s: return s
    a = s.split('\n'); k = [i for i, x in enumerate(a) if 'rebuilt by Claude (`mm7_m274_opus`)' in x]; assert len(k) == 1; a.insert(k[0] + 1, "| Peasant Dwarf FemaleA/B/C, rebuilt by Claude (`mm7_m312_opus`) | `mm7_m312.glb` | 2,128 -> 2,328 | 1,065 -> 1,401 | budgets per garment and limb, curls as tubes | installed 2026-12-23, LOD0 11,843, LOD1 5,918 | `mm7_m312_opus/work/before_install/` |"); return '\n'.join(a)
if __name__ == '__main__': edit(C / 'opus_wave/ASTRA_TIPS.md', tips); edit(C / 'astra_prompts/README.md', row); edit(C / 'REDUCTION_LEDGER.md', led)
