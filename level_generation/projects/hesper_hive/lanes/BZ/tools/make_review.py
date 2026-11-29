#!/usr/bin/env python3
"""Lane BZ: lanes/BZ/review/index.html, the before/after pairs at each moved light (JPEGs in review/img/)."""
import html
import json
from pathlib import Path
import sys

from PIL import Image

LANE = Path(__file__).resolve().parents[1]
REVIEW = LANE / 'review'
sys.path.insert(0, str(LANE.parents[1] / 'tests'))
import deco_clearance as dc  # noqa: E402

before = {(r['map'], r['name']): r for r in json.loads((LANE / 'before/records.json').read_text())}
moves = json.loads((LANE / 'try/moves.json').read_text())
poses = json.loads((REVIEW / 'poses.json').read_text())
(REVIEW / 'img').mkdir(exist_ok=True)
sections = []
total = 0
for stem in sorted(poses):
    key = stem.removeprefix('hh_')
    cards = []
    for i, shot in enumerate(poses[stem], 1):
        name = shot['name']
        rec = before[(stem, name)]
        pair = []
        for which in ('before', 'after'):
            src = Path(__import__("os").environ.get("BZ_RAW") or REVIEW) / which / key / f'{i:02d}-{name}.png'
            if not src.exists():
                break
            out = REVIEW / 'img' / f'{key}_{name}_{which}.jpg'
            Image.open(src).convert('RGB').resize((960, 540), Image.Resampling.LANCZOS).save(out, quality=80)
            pair.append(out.name)
        if len(pair) < 2:
            continue
        total += 1
        why = '; '.join(x.split(': ', 1)[1] for x in rec['reasons'])
        to = moves.get(stem, {}).get(name)
        if (stem, name) in dc.ACCEPTED:
            fate = 'Kept: ' + dc.ACCEPTED[(stem, name)].removesuffix(' (BZ)').removesuffix(' (lane BZ)')
        else:
            fate = f"Moved from {rec['at'][0]}, {rec['at'][1]} to {to[0]}, {to[1]}" + (
                f' (z {to[2]})' if to and len(to) > 2 else '')
        badge = rec['verdict']
        cards.append(f'''<article class="pair">
  <header><h3>{html.escape(name)}</h3><span class="tag {badge}">{badge}</span>
  <span class="room">{html.escape(rec['room'].removeprefix('room:').replace('_', ' '))}</span></header>
  <p class="why">{html.escape(why)}</p>
  <div class="shots"><figure><img src="img/{pair[0]}" alt="{html.escape(name)} before" loading="lazy" width="960" height="540"><figcaption>Before</figcaption></figure>
  <figure><img src="img/{pair[1]}" alt="{html.escape(name)} after" loading="lazy" width="960" height="540"><figcaption>After</figcaption></figure></div>
  <p class="fate">{html.escape(fate)}</p>
</article>''')
    sections.append(f'<section id="{key}"><h2>{key.upper()}</h2>{"".join(cards)}</section>')
nav = ' '.join(f'<a href="#{s.removeprefix("hh_")}">{s.removeprefix("hh_").upper()}</a>' for s in sorted(poses))
page = f'''<title>Hesper Brazier Clearance</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&display=swap">
<style>
/* Layout: one column of before/after pairs per dungeon, the pair side by side, stacked on phones. */
:root {{ --bg: #f6f3f1; --panel: #ffffff; --fg: #221c1b; --muted: #6d625f; --line: #e2dad6; --ember: #b4471c;
  --crowds: #a8610a; --blocks: #b3261e; --fine: #3d7a3a;
  --display: "Space Grotesk", "Segoe UI", system-ui, sans-serif; --body: "Inter", system-ui, sans-serif; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg: #171211; --panel: #211a18; --fg: #efe7e3;
  --muted: #a99c97; --line: #3a2f2c; --ember: #f08a4b; --crowds: #f0a640; --blocks: #ff7b6e; --fine: #8fcf86; color-scheme: dark; }} }}
:root[data-theme="dark"] {{ --bg: #171211; --panel: #211a18; --fg: #efe7e3; --muted: #a99c97; --line: #3a2f2c;
  --ember: #f08a4b; --crowds: #f0a640; --blocks: #ff7b6e; --fine: #8fcf86; color-scheme: dark; }}
body {{ background: var(--bg); color: var(--fg); font-family: var(--body); line-height: 1.5;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  padding-block: 24px 48px; }}
main {{ max-width: 1180px; margin: 0 auto; display: flex; flex-direction: column; gap: 32px; }}
h1, h2, h3 {{ font-family: var(--display); text-wrap: balance; margin: 0; }}
h1 {{ font-size: 1.9rem; }} h2 {{ font-size: 1.35rem; color: var(--ember); letter-spacing: .04em; }}
h3 {{ font-size: 1rem; font-variant-numeric: tabular-nums; }}
.intro p {{ max-width: 68ch; color: var(--muted); margin: 8px 0 0; }}
nav {{ display: flex; flex-wrap: wrap; gap: 8px; }}
nav a {{ color: var(--fg); border: 1px solid var(--line); border-radius: 4px; padding: 2px 8px; text-decoration: none; font-family: var(--display); }}
nav a:hover, nav a:focus-visible {{ border-color: var(--ember); outline: none; }}
section {{ display: flex; flex-direction: column; gap: 16px; }}
.pair {{ background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 14px; display: flex; flex-direction: column; gap: 8px; min-width: 0; }}
.pair header {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 10px; }}
.room {{ color: var(--muted); font-size: .9rem; }}
.tag {{ font-size: .72rem; text-transform: uppercase; letter-spacing: .08em; font-weight: 600; padding: 1px 7px; border-radius: 3px; border: 1px solid currentColor; }}
.tag.crowds {{ color: var(--crowds); }} .tag.blocks {{ color: var(--blocks); }}
.why {{ margin: 0; font-size: .92rem; }}
.fate {{ margin: 0; font-size: .92rem; color: var(--fine); font-variant-numeric: tabular-nums; }}
.shots {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
@media (max-width: 700px) {{ .shots {{ grid-template-columns: 1fr; }} }}
figure {{ margin: 0; min-width: 0; }} figure img {{ width: 100%; height: auto; display: block; border-radius: 3px; }}
figcaption {{ font-size: .75rem; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); margin-top: 4px; }}
</style>
<main>
<div class="intro"><h1>Hesper brazier clearance</h1>
<p>Lane BZ, 2026-11-28. Every fire bowl, brazier, hot scoria heap and fount in the fourteen Hesper dungeons was checked against
doorways, stair ends, chests and corridors (465 placements: 377 fine, 68 crowding, 20 blocking). 83 were moved in the map sources;
6 stay, each with its reason. Each pair is the same pose at the party's eye height, before and after the rebuild. Monsters are
shown as they stand.</p></div>
<nav>{nav}</nav>
{"".join(sections)}
</main>
'''
(REVIEW / 'index.html').write_text(page)
print(total, 'pairs')
