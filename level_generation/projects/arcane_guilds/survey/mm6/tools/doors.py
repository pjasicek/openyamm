"""Print every door (face or entity carrying an event that enters a house) of the given MM6 outdoor maps.

    python3 -I tools/doors.py oute3 outc2
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import MapData, load_events, load_houses  # noqa: E402


def doors(stem):
    data = MapData(stem)
    events = load_events(stem)
    houses = load_houses()
    faces = data.event_faces()
    rows = []
    for event, info in sorted(events.items()):
        for house in info['houses']:
            hits = faces.get(event, [])
            ents = [e for e in data.entities if event in (e.get('event_id_primary'), e.get('event_id_secondary'))]
            points = [c for _, _, c in hits] + [(e['position']['x'], e['position']['y'], e['position']['z'])
                                                 for e in ents]
            if not points:
                rows.append((event, house, houses.get(house, {}), None, []))
                continue
            centre = tuple(round(sum(p[k] for p in points) / len(points)) for k in range(3))
            rows.append((event, house, houses.get(house, {}), centre, sorted({m for m, _, _ in hits})))
    return rows


def main():
    for stem in sys.argv[1:]:
        print('==', stem)
        for event, house, info, centre, models in doors(stem):
            print(f"  ev {event:4d} house {house:5d} {info.get('type', '?'):16s} {info.get('name', '?')[:30]:30s} "
                  f"{centre} bmodels {models}")


if __name__ == '__main__':
    main()
