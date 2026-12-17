#!/usr/bin/env python3
"""One-off edit of the composite page (lane L8, 2026-12-10): a "reuse" status (a family bound to an installed model
as it is, the Dire Wolf Yearling) with its own label, colour and dot, and no Maestro card when a row has no Maestro
set. Atomic write."""
import os
from pathlib import Path

p = Path(__file__).resolve().parents[1] / 'viewer' / 'index.html'
t = p.read_text()
old = "r_in_progress:'R in progress (another lane); this T candidate is kept for reference'}"
assert old in t
t = t.replace(old, "r_in_progress:'R in progress (another lane); this T candidate is kept for reference', "
                   "reuse:'Reuses an installed model (no new model)'}", 1)
old = ".status.installed,.status.approved{"
assert old in t
t = t.replace(old, ".status.installed,.status.approved,.status.reuse{", 1)
old = "  if (f.status === 'approved' || state.verdicts[f.id] === 'ok') return 'ok';"
assert old in t
t = t.replace(old, "  if (f.status === 'approved' || f.status === 'reuse' || state.verdicts[f.id] === 'ok') return 'ok';", 1)
old = "  html += `<div class=\"card\"><h3 style=\"margin-top:0\">Maestro's tiers (the colour authority)</h3>${tiersHtml(f)}</div>`;"
assert old in t
t = t.replace(old, "  if (f.tiers.some(x => x.maestro))\n    html += `<div class=\"card\"><h3 style=\"margin-top:0\">Maestro's tiers "
                   "(the colour authority)</h3>${tiersHtml(f)}</div>`;", 1)
tmp = p.with_name('.index.html.tmp')
tmp.write_text(t)
os.replace(tmp, p)
print('ok')
