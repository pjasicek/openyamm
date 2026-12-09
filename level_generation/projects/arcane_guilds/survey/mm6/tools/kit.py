"""The town building kit: face textures of the buildings (BModels carrying a house door event) inside the town area,
with how many buildings use each, plus the textures only the magic guilds use.

    python3 -I tools/kit.py  -> data/kit.json and a printed summary
"""

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import MapData, load_events, load_houses, vertex_bounds  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
ROI = {'oute3': (-16500, -11500, -2500, 2500), 'outc2': (-4500, -1500, 13500, 18500)}
GUILD = {'Fire Guild', 'Air Guild', 'Water Guild', 'Earth Guild', 'Spirit Guild', 'Mind Guild', 'Body Guild',
         'Elemental Guild', 'Self Guild'}


def main():
    houses = load_houses()
    report = {}
    for stem, (x0, y0, x1, y1) in ROI.items():
        data = MapData(stem)
        events = load_events(stem)
        faces_by_tex = Counter()
        buildings_by_tex = Counter()
        guild_tex = Counter()
        other_tex = Counter()
        count = 0
        for model in data.models:
            lo, hi = vertex_bounds(model)
            if lo is None or hi['x'] < x0 or lo['x'] > x1 or hi['y'] < y0 or lo['y'] > y1:
                continue
            evs = {data.face_events.get((model['index'], f['index']), 0) for f in model['faces']} - {0}
            types = {houses.get(h, {}).get('type') for e in evs for h in (events.get(e) or {}).get('houses', [])}
            if not types:
                continue
            count += 1
            texes = Counter(f['texture_name'] for f in model['faces'])
            faces_by_tex.update(texes)
            buildings_by_tex.update(set(texes))
            (guild_tex if types & GUILD else other_tex).update(set(texes))
        only_guild = sorted(t for t in guild_tex if t not in other_tex)
        report[stem] = {'buildings': count,
                        'textures_by_buildings': dict(buildings_by_tex.most_common(40)),
                        'faces_by_texture': dict(faces_by_tex.most_common(40)),
                        'guild_only_textures': only_guild}
        print(f'== {stem}: {count} door-carrying buildings in the town area')
        print('  most shared (texture: buildings/faces):',
              ', '.join(f'{t}: {n}/{faces_by_tex[t]}' for t, n in buildings_by_tex.most_common(30)))
        print('  used only by magic guild buildings:', ', '.join(only_guild))
    (HERE / 'data' / 'kit.json').write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
