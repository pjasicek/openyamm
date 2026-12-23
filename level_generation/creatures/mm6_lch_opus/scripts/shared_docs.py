"""shared_docs.py: run through ../opus_wave/shared.sh. My lessons in ASTRA_TIPS.md, my row in astra_prompts/README.md, my row in REDUCTION_LEDGER.md. Reads fresh, writes by rename, safe to rerun."""
import os; from pathlib import Path
C = Path(__file__).resolve().parents[2]
def edit(f, fn):
    s = f.read_text(); n = fn(s)
    if n == s: print(f.name, 'unchanged'); return
    t = f.with_name(f'.{f.name}.{os.getpid()}.tmp'); t.write_text(n); os.chmod(t, f.stat().st_mode & 0o777); assert f.read_text() == s; os.replace(t, f); a, b = s.split('\n'), n.split('\n'); print(f.name, 'lines', len(a), '->', len(b), 'removed', [x[:60] for x in a if x not in b])
L = """- **Relief missing on one side after a bake** (lich): a sculpt kept for one side only has to be mirrored before it is baked for the other; unmirrored, the rays miss it and the map comes out flat,
  without any error. Look at the normal map of both sides before painting.
- **Two opposite faces in exactly the same place** lose one of the two in ray tests and in Cycles. Offset lining twins and dark closing discs by .7 to 1.6 mm (`mm6_lch_opus/scripts/line.py`, `roots.py`).
- **Skull, teeth, neck and leg bones at LOD2 and LOD3:** no collapse keeps them closed. Lay them by hand from LOD0 vertices: two tooth strips on a smooth arch, a dark sheet 1 cm behind them, closed
  bars for neck and bones, the LOD3 bones a third thicker than real (`mm6_lch_opus/scripts/far_parts.py`, `line.py`).
- **Falling bodies:** set the root on every frame from the lowest body point, let the knees land before the hips, and cap the kick of the shins; else the figure hangs on its toe tips (`mm6_lch_opus/scripts/clips.py`, `fall()`).
"""
def tips(s):
    if 'Relief missing on one side after a bake' in s: return s
    i = s.index('## From the wave'); j = s.find('\n## ', i + 5); j = len(s) if j < 0 else j; return s[:j].rstrip('\n') + '\n' + L + s[j:]
edit(C / 'opus_wave/ASTRA_TIPS.md', tips)
A = """- **Xeen's `actors.yml` has YAML aliases** (`animation: *id037`): changing one row changes every row that points at it, and a text diff does not show it. Xeen Lich E, on another model, lost its run clip
  this way. Compare the parsed rows with the backup (`mm6_lch_opus/scripts/alias_check.py`) and run `--headless-validate-actor-models --all-worlds` before and after.
"""
def alias(s):
    if "has YAML aliases" in s: return s
    k = s.index('- **Falling bodies:**'); k = s.index('\n', k) + 1; return s[:k] + A + s[k:]
edit(C / 'opus_wave/ASTRA_TIPS.md', alias)
N = """- **Look at the raised arm on LOD3** (lich): the inner shells dropped for the budget also close the arm holes; without them grass shows through the trunk. 21 triangles of dark niche took see-through
  from .33 to .18 % (`mm6_lch_opus/review/lod_fix_before_after.png`; `froz.py` there films one frozen frame per LOD, front, side and back at once).
"""
def arm(s):
    if 'Look at the raised arm on LOD3' in s: return s
    k = s.index("- **Xeen's `actors.yml` has YAML aliases**"); return s[:k] + N + s[k:]
edit(C / 'opus_wave/ASTRA_TIPS.md', arm)
def row(s):
    a = s.split('\n'); k = [i for i, x in enumerate(a) if x.startswith('| [D01](mm6/D01_mm6_lch.md)')]; assert len(k) == 1; c = a[k[0]].rstrip().rstrip('|').rstrip().rsplit('|', 1); a[k[0]] = c[0] + "| installed 2026-12-23 (`mm6_lch_opus`), made by Claude instead of Astra, also on the three Xeen liches; waiting for the user's verdict |"; return '\n'.join(a)
edit(C / 'astra_prompts/README.md', row)
def led(s):
    if 'mm6_lch_opus' in s: return s.replace('| 1,526 -> 1,687 | budget per part; mouth, neck and leg bones laid by hand', '| 1,526 -> 1,708 | budget per part; mouth, neck and leg bones laid by hand')
    a = s.split('\n'); k = [i for i, x in enumerate(a) if 'rebuilt by Claude (`mm7_m246_opus`)' in x]; assert len(k) == 1
    a.insert(k[0] + 1, '| Lich A/B/C, rebuilt by Claude (`mm6_lch_opus`) | `mm6_lch.glb` | 2,445 -> 2,764 | 1,526 -> 1,708 | budget per part; mouth, neck and leg bones laid by hand, with lining | installed 2026-12-23, LOD0 11,851, LOD1 6,910 | `mm6_lch_opus/work/before_install/` |'); return '\n'.join(a)
edit(C / 'REDUCTION_LEDGER.md', led)
