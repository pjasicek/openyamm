"""BModels without any event (from data/<stem>_inventory.json), largest first, to spot houses nobody can enter.

    python3 -I tools/silent_models.py oute3
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def main():
    for stem in sys.argv[1:]:
        inv = json.loads((HERE / 'data' / f'{stem}_inventory.json').read_text())
        print('==', stem)
        for m in sorted(inv['models'], key=lambda m: -(m['max']['x'] - m['min']['x']) * (m['max']['y'] - m['min']['y'])):
            if m['events']:
                continue
            w, d, h = (m['max'][k] - m['min'][k] for k in 'xyz')
            print(f"  {m['index']:3d} {m['name'][:22]:22s} {w}x{d} h {h} faces {m['faces']} at "
                  f"({(m['min']['x'] + m['max']['x']) // 2}, {(m['min']['y'] + m['max']['y']) // 2})")


if __name__ == '__main__':
    main()
