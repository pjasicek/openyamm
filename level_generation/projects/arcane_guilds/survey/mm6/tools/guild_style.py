"""Task 1: the magic guild buildings of New Sorpigal and Free Haven: door BModels, size, faces, textures.

    python3 -I tools/guild_style.py  -> data/guild_style.json and a printed summary
"""

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import MapData, face_normal, load_events, load_houses, vertex_bounds  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'data'
GUILD_TYPES = {'Fire Guild', 'Air Guild', 'Water Guild', 'Earth Guild', 'Spirit Guild', 'Mind Guild',
               'Body Guild', 'Light Guild', 'Dark Guild', 'Elemental Guild', 'Self Guild'}


def role(face, normal, points, model):
    tex = face['texture_name'].lower()
    zs = [p['z'] for p in points]
    if abs(normal[2]) < 0.2:
        return 'wall'
    if normal[2] > 0.2 and min(zs) > vertex_bounds(model)[0]["z"] + 200:
        return 'roof'
    if normal[2] > 0.2:
        return 'floor/step'
    return 'underside'


def survey(stem):
    houses = load_houses()
    events = load_events(stem)
    data = MapData(stem)
    event_faces = data.event_faces()
    result = []
    all_textures = Counter()
    for model in data.models:
        for face in model['faces']:
            all_textures[face['texture_name']] += 1
    guild_events = {e: v for e, v in events.items()
                    if any(houses.get(h, {}).get('type') in GUILD_TYPES for h in v['houses'])}
    for event, info in sorted(guild_events.items()):
        house = info['houses'][0]
        hits = event_faces.get(event, [])
        for model_index in sorted({m for m, _, _ in hits}):
            model = data.models[model_index]
            roles = {}
            for face, points in data.model_faces(model):
                n = face_normal(points)
                r = role(face, n, points, model)
                if (model_index, face['index']) in {(m, f) for m, f, _ in hits}:
                    r = 'door'
                roles.setdefault(r, Counter())[face['texture_name']] += 1
            bmin, bmax = vertex_bounds(model)
            door_centres = [c for m, _, c in hits if m == model_index]
            door_faces = [f for m, f, _ in hits if m == model_index]
            door_normals = []
            for fi in door_faces:
                face = model['faces'][fi]
                pts = [model['vertices'][i] for i in face['vertex_indices'][:face['vertex_count']]]
                door_normals.append([round(float(v), 2) for v in face_normal(pts)])
            cx, cy = (bmin['x'] + bmax['x']) / 2, (bmin['y'] + bmax['y']) / 2
            result.append({
                'map': stem, 'event': event, 'house': house, 'house_name': houses[house]['name'],
                'house_type': houses[house]['type'], 'bmodel': model_index, 'bmodel_name': model['name'],
                'bounds_min': bmin, 'bounds_max': bmax,
                'footprint': [bmax['x'] - bmin['x'], bmax['y'] - bmin['y']],
                'height': bmax['z'] - bmin['z'],
                'ground_z_at_centre': round(data.ground_z(cx, cy)),
                'face_count': model['face_count'], 'vertex_count': model['vertex_count'],
                'door_faces': door_faces, 'door_centres': [[round(v) for v in c] for c in door_centres],
                'door_normals': door_normals,
                'textures_by_role': {r: dict(c.most_common()) for r, c in roles.items()},
            })
    return result, all_textures


def main():
    OUT.mkdir(exist_ok=True)
    report = {}
    for stem in ('oute3', 'outc2'):
        guilds, textures = survey(stem)
        report[stem] = {'guilds': guilds, 'map_textures_top': dict(textures.most_common(60)),
                        'bmodel_count': None}
        print(f'== {stem}')
        for g in guilds:
            print(f"event {g['event']} house {g['house']} {g['house_name']}: bmodel {g['bmodel']} "
                  f"'{g['bmodel_name']}' footprint {g['footprint']} h {g['height']} faces {g['face_count']} "
                  f"z {g['bounds_min']['z']}..{g['bounds_max']['z']} ground {g['ground_z_at_centre']} "
                  f"door {g['door_centres']} n {g['door_normals']}")
            for r, c in g['textures_by_role'].items():
                print(f'    {r}: {c}')
        print('  map textures:', dict(textures.most_common(40)))
    (OUT / 'guild_style.json').write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
