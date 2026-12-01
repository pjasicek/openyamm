#!/usr/bin/env python3
"""Build binding entries for bind_entries.py from a recipe: each new entry copies an existing binding of
actors.yml (`copy_from`, aliases resolved), renames it to `descriptor`, sets fields and drops others.

    make_entries.py <recipe.yml> <out entries.yml>

recipe.yml: {"entries": [{"descriptor": "Xeen Coven A", "copy_from": "Xeen Witch A",
                          "set": {"skin": "xcov_a", "scale": 99.0}, "drop": ["scale_reference"]}, ...]}
"""
import copy
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[4]
ACTORS = REPO / 'assets_dev/worlds/xeen/models/actors.yml'


def main():
    recipe = yaml.safe_load(open(sys.argv[1]))
    by = {e['descriptor']: e for e in yaml.safe_load(ACTORS.read_text())['actors']}
    out = []
    for r in recipe['entries']:
        base = copy.deepcopy(by[r['copy_from']])
        entry = {'descriptor': r['descriptor']}
        for k, v in base.items():
            if k != 'descriptor':
                entry[k] = v
        for k in r.get('drop', []):
            entry.pop(k, None)
        for k, v in (r.get('set') or {}).items():
            entry[k] = v
        # put scale_reference right after scale as the file does
        out.append(entry)
    yaml.safe_dump({'actors': out}, open(sys.argv[2], 'w'), sort_keys=False, width=120)
    print('wrote', len(out), 'entries to', sys.argv[2])


if __name__ == '__main__':
    main()
