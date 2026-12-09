"""Print the empty houses of data/empty_houses.json with door, facing and picture.

    python3 -I tools/print_empty.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import load_houses  # noqa: E402

HERE = Path(__file__).resolve().parents[1]


def main():
    houses = load_houses()
    for r in json.loads((HERE / 'data' / 'empty_houses.json').read_text()):
        if r['occupants'] or r['moved_in'] or r['maw_extra']:
            continue
        print(r['map'], r['house'], 'ev', r['event'], 'door', r['door'], 'normal', r['door_normal'], 'bmodel',
              r['bmodel'], r['bmodel_name'], 'picture', houses[r['house']]['picture'], 'map col',
              r['house_map_column'], 'script', r['script'], 'extra', r['handler_extra'][:2])


if __name__ == '__main__':
    main()
