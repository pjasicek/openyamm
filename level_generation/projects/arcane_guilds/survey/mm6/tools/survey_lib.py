"""Shared readers for the MM6 Arcane guild survey (read-only on game assets)."""

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(REPO))
from tools.mm_export.map_export import parse_odm_file  # noqa: E402

TABLES = REPO / 'assets_dev' / 'engine' / 'data_tables'
MM6 = REPO / 'assets_dev' / 'worlds' / 'mm6'
TILE = 512

EVENT_START = re.compile(r'^(RegisterEvent|ReplaceMapEvent)\((\d+),\s*("([^"]*)"|nil)', re.M)


def table_rows(name):
    with open(TABLES / name, encoding='latin-1', newline='') as handle:
        rows = list(csv.reader(handle, delimiter='\t'))
    return [[cell.strip() for cell in row] for row in rows if row and row[0].strip().isdigit()]


def as_int(text, default=0):
    try:
        return int(text)
    except (TypeError, ValueError):
        return default


def load_houses():
    houses = {}
    for row in table_rows('house_data.txt'):
        row += [''] * (8 - len(row))
        houses[int(row[0])] = {'type': row[2], 'map': as_int(row[3]), 'picture': row[4], 'name': row[5],
                               'proprietor': row[6], 'title': row[7]}
    return houses


def load_maps():
    return {int(r[0]): r[2].lower() for r in table_rows('map_stats.txt')}


def load_residents():
    """house id -> set of npc ids, from npc.txt location and house_animations.txt NPC list."""
    residents = defaultdict(set)
    npcs = {}
    for row in table_rows('npc.txt'):
        row += [''] * (18 - len(row))
        npc = int(row[0])
        npcs[npc] = {'name': row[1], 'house': as_int(row[6]), 'profession': as_int(row[7]),
                     'topics': [as_int(c) for c in row[10:16]], 'notes': row[16]}
        if npcs[npc]['house']:
            residents[npcs[npc]['house']].add(npc)
    for row in table_rows('house_animations.txt'):
        row += [''] * (4 - len(row))
        for token in row[3].split(','):
            if token.strip().isdigit():
                residents[int(row[0])].add(int(token))
    return residents, npcs


def scripts_for(stem):
    base = MM6 / 'events' / 'maps'
    names = [f'{stem}.lua', f'{stem}_1.lua', f'{stem}_mmmerge.lua']
    return [base / n for n in names if (base / n).exists()]


def load_events(stem):
    """event id -> {'name', 'body', 'houses', 'source'}; later scripts replace earlier handlers."""
    events = {}
    for path in scripts_for(stem):
        source = path.read_text(errors='replace')
        starts = [(m.start(), int(m.group(2)), m.group(4)) for m in EVENT_START.finditer(source)]
        for index, (start, event, name) in enumerate(starts):
            end = starts[index + 1][0] if index + 1 < len(starts) else len(source)
            body = source[start:end]
            houses = [int(h) for h in re.findall(r'evt\.EnterHouse\((\d+)\)', body)]
            if event in events and not houses and 'function' not in body.split('\n')[0]:
                continue  # a hint-only registration does not replace the handler
            events[event] = {'name': name, 'body': body.strip(), 'houses': houses, 'source': path.name}
    return events


class MapData:
    def __init__(self, stem):
        self.stem = stem
        path = MM6 / 'maps' / f'{stem}.odm'
        self.payload = parse_odm_file(path)['payload']
        scene = yaml.load((MM6 / 'maps' / f'{stem}.scene.yml').read_text(), Loader=yaml.CSafeLoader)
        self.scene = scene
        interactive = ((scene.get('bmodel_faces') or {}).get('interactive_faces')) or []
        self.face_events = {(f['bmodel_index'], f['face_index']): f.get('cog_triggered_number') or 0
                            for f in interactive}
        self.face_attrs = {(f['bmodel_index'], f['face_index']): f.get('legacy_attributes') or 0
                           for f in interactive}
        self.entities = list(scene.get('entities') or [])
        for overlay in sorted((MM6 / 'maps').glob(f'{stem}_*.scene.yml')) + sorted(
                (MM6 / 'maps').glob(f'{stem}.scene.*.yml')):
            data = yaml.load(overlay.read_text(), Loader=yaml.CSafeLoader) or {}
            for entity in ((data.get('authored_content') or {}).get('entities') or []):
                entity = dict(entity)
                entity['overlay'] = overlay.name
                self.entities.append(entity)
        self.spawns = scene.get('spawns') or []
        state = scene.get('initial_state') or {}
        self.actors = state.get('actors') or []
        side = self.payload['terrain_side']
        self.heights = np.array(self.payload['height_map'], dtype=np.int32).reshape(side, side) * 32
        self.tiles = np.array(self.payload['tile_map'], dtype=np.int32).reshape(side, side)
        self.models = self.payload['bmodels']

    def model_faces(self, model):
        verts = model['vertices']
        for face in model['faces']:
            points = [verts[i] for i in face['vertex_indices'][:face['vertex_count']]]
            yield face, points

    def event_faces(self):
        """event -> [(model index, face index, centre xyz, normal sign info)]"""
        result = defaultdict(list)
        for model in self.models:
            for face, points in self.model_faces(model):
                event = self.face_events.get((model['index'], face['index']), 0)
                if event and points:
                    centre = tuple(sum(p[k] for p in points) / len(points) for k in 'xyz')
                    result[event].append((model['index'], face['index'], centre))
        return result

    def ground_z(self, x, y):
        """Bilinear terrain height at world x, y (vertex grid)."""
        col = x / TILE + 64
        row = 64 - y / TILE
        c0, r0 = int(np.floor(col)), int(np.floor(row))
        fc, fr = col - c0, row - r0
        h = self.heights
        c1, r1 = min(c0 + 1, 127), min(r0 + 1, 127)
        return float((h[r0, c0] * (1 - fc) + h[r0, c1] * fc) * (1 - fr)
                     + (h[r1, c0] * (1 - fc) + h[r1, c1] * fc) * fr)

    def height_range(self, x0, y0, x1, y1):
        """min/max of terrain vertex heights covering a world rectangle (inclusive of border vertices)."""
        c0, c1 = int(np.floor(x0 / TILE + 64)), int(np.ceil(x1 / TILE + 64))
        r0, r1 = int(np.floor(64 - y1 / TILE)), int(np.ceil(64 - y0 / TILE))
        block = self.heights[max(r0, 0):min(r1, 127) + 1, max(c0, 0):min(c1, 127) + 1]
        return int(block.min()), int(block.max())

    def tile_at(self, x, y):
        return int(self.tiles[int(64 - y / TILE), int(x / TILE + 64)])


def vertex_bounds(model):
    """(min dict, max dict) from the model's vertices (the header bounds are not world boxes)."""
    verts = model['vertices']
    if not verts:
        return None, None
    lo = {k: min(v[k] for v in verts) for k in 'xyz'}
    hi = {k: max(v[k] for v in verts) for k in 'xyz'}
    return lo, hi


def face_normal(points):
    a = np.array([[p['x'], p['y'], p['z']] for p in points], dtype=float)
    n = np.zeros(3)
    for i in range(len(a)):
        n += np.cross(a[i], a[(i + 1) % len(a)])
    length = np.linalg.norm(n)
    return n / length if length else n
