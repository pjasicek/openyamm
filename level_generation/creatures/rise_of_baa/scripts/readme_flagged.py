#!/usr/bin/env python3
"""Lane L8 batch 3: README of a family flagged before tiering (silhouette far from Maestro's), from its row in
viewer/families.json and its work/base_sha256.txt.

    readme_flagged.py <family> [...]"""
import json
import sys
from pathlib import Path

ROB = Path(__file__).resolve().parents[1]
rows = {r['id']: r for r in json.loads((ROB / 'viewer/families.json').read_text())['families']}
decisions = {d['who']: d for d in json.loads((ROB / 'viewer/families.json').read_text())['decisions']}
for fam in sys.argv[1:]:
    r = rows[fam]
    p = ROB.parent / r['dir']
    d = decisions[r['name']]
    sha = (p / 'work/base_sha256.txt').read_text().strip().splitlines()
    tiers = '\n'.join(f'| {t["skin"]} | {t["label"]} | `{t["maestro"]}` |' for t in r['tiers'])
    opts = '\n'.join(f'- {o[1]}{" (recommended)" if len(o) > 2 else ""}' for o in d['opts'])
    pics = '\n'.join(f'- `{a}`: {b}' for a, b in r['pics'])
    text = f"""# rob_{fam}: Rise of Baa {r['name']}, flagged before tiering (lane L8)

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §5 (wave 2, T); lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md). Status 2026-12-10: **not tiered**, waiting for the decision
"{d['title']}" (composite viewer `rise_of_baa/viewer/index.html#decisions`). The lease is released.

## Planned base

`{r['base']}`; {'; '.join(sha)}.

| Planned skin | Monster | Maestro |
|---|---|---|
{tiers}

## Why it stopped

{r['summary']}

{d['text']}

Options offered:

{opts}

## Pictures

{pics}

The family's page in the composite viewer shows the planned base with its own skins (`review/viewer/`, built by
`rise_of_baa/scripts/rob_review_viewer.py {fam}` from the row's `viewer_source`).
"""
    (p / 'README.md').write_text(text)
    print('README', p / 'README.md')
