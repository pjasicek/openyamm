"""Door-textured faces that enter no house (no event, or an event without EnterHouse) on MM6 outdoor maps.

    python3 -I tools/dead_doors.py oute3 outc2 ...  -> data/dead_doors.json and a printed list
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import MapData, face_normal, load_events  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
DOOR = re.compile(r'(dr\d?$|dor|door|lgdr|smdr|drl|drr)', re.I)


def main():
    report = []
    for stem in sys.argv[1:]:
        data = MapData(stem)
        events = load_events(stem)
        door_textures = Counter()
        for model in data.models:
            for face, points in data.model_faces(model):
                tex = face['texture_name']
                if not DOOR.search(tex):
                    continue
                n = face_normal(points)
                if abs(n[2]) > 0.3:
                    continue  # floors and roofs
                event = data.face_events.get((model['index'], face['index']), 0)
                info = events.get(event) if event else None
                enters = bool(info and info['houses'])
                door_textures[(tex, enters)] += 1
                if enters:
                    continue
                c = [round(sum(p[k] for p in points) / len(points)) for k in 'xyz']
                zs = [p['z'] for p in points]
                report.append({'map': stem, 'bmodel': model['index'], 'bmodel_name': model['name'],
                               'face': face['index'], 'texture': tex, 'centre': c,
                               'height': max(zs) - min(zs), 'normal': [round(float(v), 2) for v in n],
                               'event': event, 'event_name': info['name'] if info else None,
                               'attributes': data.face_attrs.get((model['index'], face['index']), 0)})
        print(f'== {stem}: door textures (texture, enters a house): {dict(door_textures)}')
        for r in report:
            if r['map'] == stem:
                print(f"  bmodel {r['bmodel']:3d} {r['bmodel_name'][:18]:18s} face {r['face']:3d} {r['texture']:10s} "
                      f"{r['centre']} h {r['height']} n {r['normal']} ev {r['event']} {r['event_name']}")
    (HERE / 'data' / 'dead_doors.json').write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
