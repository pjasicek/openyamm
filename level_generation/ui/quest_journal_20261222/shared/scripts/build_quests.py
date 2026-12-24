#!/usr/bin/env python3
"""Builds shared/data/quests.json for the quest journal mockups: every journal quest of MM6, MM7 and MM8 with the giver,
the hand-in and their places as the game's own data states them, plus the MM9 quests' titles, texts and givers.

    python3 -I level_generation/ui/quest_journal_20261222/shared/scripts/build_quests.py

Sources (nothing is authored here):
  quests.txt                 the quest texts, their continent (Owner), their QBit conditions
  Global.lua questHandIns    which topic hands a quest in and what it asks for (docs/QUEST_MARKERS.md)
  the event scripts          which topic or map event sets the quest's QBit (the giver), what the hand-in pays
  npc.txt + SetNPCTopic      which NPC shows a topic; npc.txt + MoveNPC: which house the NPC lives in
  tools/trainer_places.py    where a house is entered (door, or the dungeon's outdoor entrance)
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO))
from tools import trainer_places as tp  # noqa: E402
import yaml  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'data' / 'quests.json'
GLOBAL = REPO / 'assets_dev/engine/events/Global.lua'

START = re.compile(r'^(RegisterGlobalEvent|RegisterEvent|ReplaceMapEvent|ReplaceGlobalEvent|RegisterCanShowTopic)\((\d+)',
                   re.M)


def read_script(path):
    """The exported scripts keep the original games' Windows-1252 quotes and dashes."""
    data = path.read_bytes()
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        return data.decode('cp1252', errors='replace')


def words(text):
    return {w.rstrip('s') for w in re.findall(r'[a-z]{4,}', text.lower())} - {'with', 'from', 'leader', 'return', 'them'}


def bodies(source, kinds):
    marks = [(m.start(), m.group(1), int(m.group(2))) for m in START.finditer(source)]
    for i, (start, kind, event) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(source)
        if kind in kinds:
            yield event, source[start:end]


def read_quests(path):
    with open(path, encoding='utf-8', errors='replace', newline='') as handle:
        for row in csv.reader(handle, delimiter='\t'):
            # A text of '0' is a placeholder row, not a quest.
            if row and row[0].strip().isdigit() and len(row) > 1 and row[1].strip() not in ('', '0'):
                yield row + [''] * (7 - len(row))


def scene_actors(path):
    """[(npc id, MM9 RUDE id, name, x, y)] of a scene's actors, and its geometry file."""
    text = path.read_text()
    if 'npc_id' not in text and 'mm9_rude_id' not in text:
        return path, None, []
    scene = json.loads(text) if text.lstrip().startswith('{') else yaml.load(text, Loader=yaml.CSafeLoader)
    rows = []
    for actor in ((scene or {}).get('initial_state') or {}).get('actors') or []:
        position = actor.get('position') or {}
        if 'x' in position and (actor.get('npc_id') or actor.get('mm9_rude_id')):
            rows.append((actor.get('npc_id') or 0, actor.get('mm9_rude_id') or 0, actor.get('name'),
                         round(position['x']), round(position['y'])))
    return path, ((scene or {}).get('source') or {}).get('geometry_file'), rows


def place_index():
    """house id -> place, for every house of the tables (trainer_places.py does it for teachers only)."""
    houses = {}
    for row in tp.table_rows('house_data.txt'):
        row += [''] * (6 - len(row))
        houses[int(row[0])] = {'type': row[2], 'map': tp.as_int(row[3]), 'name': row[5]}
    maps, names = {}, {}
    for row in tp.table_rows('map_stats.txt'):
        maps[int(row[0])] = row[2].lower()
        names[row[2].lower()] = row[1]
    events = tp.load_script_events()
    doors, edges, moves = defaultdict(list), defaultdict(list), defaultdict(list)
    by_stem = {Path(f).stem: f for f in names}
    # A guild hall that is a map of its own (Merchant House of Alvar): the map move names the house as its 7th value.
    for world in ('mm6', 'mm7', 'mm8'):
        for path in sorted((REPO / 'assets_dev/worlds' / world / 'events/maps').glob('*.lua')):
            source = by_stem.get(tp.map_stem_of_script(path))
            for event, body in bodies(read_script(path), ('RegisterEvent', 'ReplaceMapEvent')):
                for house in re.findall(r'evt\.MoveToMap\((?:-?\d+, ){6}(\d+), \d+, "', body):
                    if source and int(house) and 'MoveToMap' in body:
                        moves[int(house)].append((source, event))
    for stem, stem_events in events.items():
        source = by_stem.get(stem)
        if source is None:
            continue
        for event, data in stem_events.items():
            for house in data['houses']:
                doors[house].append((source, event))
            for target in data['targets']:
                if target != source:
                    edges[target].append((source, event))
    for house, where in moves.items():
        if house not in doors:
            doors[house] = where
    return houses, maps, names, doors, edges


def entrance(indoor, edges):
    seen, frontier = {indoor}, [indoor]
    while frontier:
        found = sorted((s, e) for n in frontier for s, e in edges.get(n, []) if s.endswith('.odm'))
        if found:
            outdoor = found[0][0]
            return outdoor, sorted(e for s, e in found if s == outdoor)
        following = []
        for node in frontier:
            for source, _ in edges.get(node, []):
                if source not in seen:
                    seen.add(source)
                    following.append(source)
        frontier = following
    return None


def main():
    houses, maps, names, doors, edges = place_index()

    def map_place(map_file):
        if map_file.endswith('.odm'):
            return {'map': map_file, 'mapName': names.get(map_file, map_file), 'kind': 'map'}
        place = {'map': map_file, 'mapName': names.get(map_file, map_file), 'kind': 'indoor'}
        found = entrance(map_file, edges)
        if found:
            marker = tp.event_marker(found[0], found[1])
            if marker:
                place.update(kind='entrance', markerMap=found[0], markerMapName=names.get(found[0]),
                             x=marker[0], y=marker[1])
        return place

    def house_place(house_id):
        house = houses.get(house_id)
        if house is None:
            return None
        door_maps = sorted({m for m, _ in doors.get(house_id, [])})
        table_map = maps.get(house['map'])
        map_file = table_map if table_map in door_maps else (door_maps[0] if door_maps else table_map)
        if map_file is None:
            return {'house': house['name'], 'kind': 'unknown'}
        if map_file.endswith('.odm'):
            place = {'map': map_file, 'mapName': names.get(map_file), 'kind': 'house'}
            marker = tp.event_marker(map_file, sorted(e for m, e in doors.get(house_id, []) if m == map_file))
            if marker:
                place.update(kind='door', markerMap=map_file, markerMapName=names.get(map_file),
                             x=marker[0], y=marker[1])
        else:
            place = map_place(map_file)
        place['house'] = house['name']
        place['houseId'] = house_id
        return place

    # NPCs: their topics (table slots and scripted ones) and homes.
    npcs, topic_npcs, scripted_topic_npcs = {}, defaultdict(list), defaultdict(list)
    for row in tp.table_rows('npc.txt'):
        row += [''] * (17 - len(row))
        npcs[int(row[0])] = {'name': row[1], 'pic': tp.as_int(row[2]), 'house': tp.as_int(row[6])}
        for cell in row[10:16]:
            if tp.as_int(cell):
                topic_npcs[tp.as_int(cell)].append(int(row[0]))
    sources = [(None, read_script(GLOBAL))]
    overlay_sources = []
    for world in ('mm6', 'mm7', 'mm8'):
        for path in sorted((REPO / 'assets_dev/worlds' / world / 'events').glob('Global*.lua')):
            overlay_sources.append((None, read_script(path)))
        for path in sorted((REPO / 'assets_dev/worlds' / world / 'events' / 'maps').glob('*.lua')):
            sources.append((tp.map_stem_of_script(path), read_script(path)))
    moved = defaultdict(list)
    for _, source in sources + overlay_sources:
        for npc, topic in re.findall(r'evt\.SetNPCTopic\((\d+), \d+, (\d+)\)', source):
            if int(topic) and int(npc) not in scripted_topic_npcs[int(topic)]:
                scripted_topic_npcs[int(topic)].append(int(npc))
        for npc, house in re.findall(r'evt\.MoveNPC\((\d+), (\d+)\)', source):
            if int(house):
                moved[int(npc)].append(int(house))
    # NPCs placed on a map as actors (no house).
    placed, actors = {}, {}
    paths = [p for w in ('mm6', 'mm7', 'mm8', 'mm9')
             for p in sorted((REPO / 'assets_dev/worlds' / w / 'maps').glob('*.scene.yml'))]
    with ProcessPoolExecutor(8) as pool:
        for path, geometry, rows in pool.map(scene_actors, paths, chunksize=4):
            stem = path.name.split('.')[0]
            file = next((f for f in names if Path(f).stem == stem), None)
            for npc, rude, name, x, y in rows:
                if rude and rude not in actors:
                    actors[rude] = {'name': name, 'map': geometry, 'x': x, 'y': y}
                elif npc and file and npc not in placed:
                    placed[npc] = (file, x, y)

    def person(npc_id):
        npc = npcs.get(npc_id)
        if npc is None:
            return None
        result = {'npc': npc_id, 'name': npc['name'], 'portrait': npc['pic']}
        house = npc['house'] or (moved[npc_id][0] if moved.get(npc_id) else 0)
        place = house_place(house) if house else None
        if place is None and npc_id in placed:
            file, x, y = placed[npc_id]
            place = map_place(file)
            if file.endswith('.odm'):
                place.update(kind='actor', markerMap=file, markerMapName=names.get(file), x=x, y=y)
        if place:
            place['scriptedHome'] = not npc['house'] and bool(house)
            result['place'] = place
        return result

    def people(event):
        ids = topic_npcs.get(event) or scripted_topic_npcs.get(event) or []
        return [p for p in (person(i) for i in ids) if p]

    # Who sets which QBit; what each topic says and pays.
    givers, map_givers, topic = defaultdict(list), defaultdict(list), {}
    for stem, source in sources:
        for event, body in bodies(source, ('RegisterGlobalEvent', 'RegisterEvent', 'ReplaceMapEvent')):
            set_bits = {int(b) for b in re.findall(r'\bSetQBit\(QBit\((\d+)\)\)', body)}
            if stem is None:
                topic[event] = body
            for bit in set_bits:
                if stem is None:
                    givers[bit].append(event)
                else:
                    map_givers[bit].append(stem)

    def says_before(event, needle):
        body = topic.get(event, '')
        at = body.find(needle)
        messages = [m for m in re.finditer(r'evt\.SetMessage\("((?:[^"\\]|\\.)*)"\)', body)]
        before = [m for m in messages if at < 0 or m.start() < at]
        pick = before[-1] if before else (messages[0] if messages else None)
        return pick.group(1).replace('\\n', ' ').replace('\\"', '"') if pick else ''

    def pays(event, bit):
        body = topic.get(event, '')
        at = body.find(f'ClearQBit(QBit({bit}))')
        begin = body.rfind(' then', 0, at)
        stop = body.find('return', at)
        block = body[max(begin, 0):stop if stop > 0 else len(body)]
        result = {}
        for key, name in (('gold', 'Gold'), ('experience', 'Experience')):
            values = [int(v) for v in re.findall(rf'AddValue\({name}, (\d+)\)', block)]
            if values:
                result[key] = max(values)
        awards = re.findall(r'SetAward\(Award\((\d+)\)\) -- (.*)', block)
        if awards:
            result['award'] = awards[-1][1].strip()
        return result

    item_names = {}
    for row in tp.table_rows('items.txt'):
        item_names[int(row[0])] = row[2] if len(row) > 2 else ''

    hand_ins = defaultdict(list)
    block = re.search(r'questHandIns = \{\n(.*?)\n    \},', read_script(GLOBAL), re.S).group(1)
    for event, body in re.findall(r'^\s*\[(\d+)\] = \{(.*)\},', block, re.M):
        for path in re.findall(r'\{ (clears = .*?) \}(?=,)', body):
            clears = [int(v) for v in re.search(r'clears = \{([^}]*)\}', path).group(1).split(',')]
            items = [int(v) for v in re.findall(r'\d+', (re.search(r'(?<![a-zA-Z])items = \{([^}]*)\}', path)
                                                         or re.match(r'()', '')).group(1))]
            needs_bits = re.search(r'(?<![a-zA-Z])qbits = \{([^}]*)\}', path)
            needs_bits = [int(v) for v in needs_bits.group(1).split(',')] if needs_bits else []
            for bit in clears:
                hand_ins[bit].append({'event': int(event), 'items': items, 'unknown': 'unknown' in path,
                                      'several': len(clears) > 1, 'asked': bit in needs_bits})

    map_takers, dropped = defaultdict(set), []
    for stem, source in sources:
        if stem is not None:
            for bit in re.findall(r'\bClearQBit\(QBit\((\d+)\)\)', source):
                map_takers[int(bit)].add(stem)

    result = []
    for row in read_quests(REPO / 'assets_dev/engine/data_tables/english/quests.txt'):
        bit = int(row[0])
        quest = {'id': bit, 'text': row[1].strip(), 'notes': row[2].strip(), 'continent': row[3].strip(),
                 'requires': row[4].strip(), 'forbids': row[5].strip()}
        gives = []
        for event in sorted(set(givers.get(bit, []))):
            for who in people(event):
                gives.append({'event': event, 'says': says_before(event, f'SetQBit(QBit({bit}))'), **who})
        quest['givers'] = gives
        quest['giverMaps'] = sorted(set(names.get(next((f for f in names if Path(f).stem == s), ''), s)
                                        for s in map_givers.get(bit, [])))
        quest['giverEventsWithoutNpc'] = [e for e in sorted(set(givers.get(bit, []))) if not people(e)]
        ends = []
        for event in sorted({h['event'] for h in hand_ins.get(bit, [])}):
            paths = [h for h in hand_ins[bit] if h['event'] == event]
            needs = sorted({i for h in paths for i in h['items']})
            for who in people(event):
                # An event that clears several quests completes some and drops the rest (the side not chosen): it is
                # this quest's hand-in when its own giver runs it, it asks for this quest, or the text names the place.
                place = who.get('place') or {}
                score = 4 * any(g['npc'] == who['npc'] for g in gives) + 2 * any(h['asked'] for h in paths) + len(
                    words(quest['text']) & words(f"{who['name']} {place.get('house', '')} {place.get('mapName', '')}"))
                if all(h['several'] for h in paths) and score == 0:
                    dropped.append((bit, who['name']))
                    continue
                ends.append({'score': score, 'event': event, 'needsItems': [item_names.get(i, str(i)) for i in needs],
                             'unknownChecks': any(h['unknown'] for h in paths), **pays(event, bit), **who})
        ends.sort(key=lambda e: -e['score'])
        if not any(e['score'] >= 4 for e in ends):
            # Handed in by a map event (Sandro's throne room door): to the giver, when they live on that map.
            ends = [{'score': 5, **{k: v for k, v in g.items() if k != 'says'}} for g in gives
                    if Path((g.get('place') or {}).get('map', '')).stem in map_takers.get(bit, [])
                    and not any((e.get('place') or {}).get('map') == g['place']['map'] for e in ends)][:1] or ends
        quest['handIns'] = ends
        quest['handInTopics'] = sorted({h['event'] for h in hand_ins.get(bit, [])})
        result.append(quest)

    print('side not chosen, not a hand-in:', dropped)
    # MM9: title and body are in the text; who offers and takes a quest is in the data of its quest markers.
    table = yaml.load((REPO / 'assets_dev/worlds/mm9/state/quest_interactions.yml').read_text(),
                      Loader=yaml.CSafeLoader)
    mm9 = defaultdict(dict)
    stems = {Path(f).stem: name for f, name in names.items()}
    for row in table['interactions']:
        # Many people have a second copy in the Afterworld: name the place they live in instead.
        where = [m['map_id'] for m in row.get('bindings') or []]
        stem = next((m for m in where if m != 'afterworld'), None)
        if stem is None:
            continue
        who = {'name': (actors.get(row['rude_id']) or {}).get('name') or '', 'place': {'mapName': stems.get(stem, stem)}}
        for key, group, field in (('givers', 'available', 'activates_journal_entries'),
                                  ('handIns', 'ready', 'active_journal_entries')):
            for bit in (row['conditions'].get(group) or {}).get(field) or []:
                if who['name'] and not mm9[bit].get(key):
                    mm9[bit][key] = [who]
    for row in read_quests(REPO / 'assets_dev/worlds/mm9/data_tables/english/quests_overlay.txt'):
        title, _, body = row[1].partition('\n')
        result.append({'id': int(row[0]), 'title': title.strip(), 'text': body.strip() or title.strip(),
                       'notes': row[2], 'continent': 'Chedian', 'requires': row[4], 'forbids': row[5],
                       'givers': mm9[int(row[0])].get('givers', []), 'handIns': mm9[int(row[0])].get('handIns', [])})
    for row in read_quests(REPO / 'assets_dev/worlds/xeen/data_tables/english/quests.txt'):
        result.append({'id': int(row[0]), 'text': row[1].strip(), 'notes': row[2], 'continent': 'Xeen',
                       'requires': row[4], 'forbids': row[5], 'givers': [], 'handIns': []})

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1))

    for continent in ('Jadame', 'Antagarich', 'Enroth', 'Shared', 'Chedian', 'Xeen'):
        group = [q for q in result if q['continent'] == continent]
        placed_giver = [q for q in group if any('x' in g.get('place', {}) for g in q['givers'])]
        placed_end = [q for q in group if any('x' in g.get('place', {}) for g in q['handIns'])]
        print(continent, 'quests', len(group),
              '| giver NPC', sum(bool(q['givers']) for q in group), 'on a map', len(placed_giver),
              '| giver only a map script', sum(bool(q.get('giverMaps')) and not q['givers'] for q in group),
              '| hand-in topic', sum(bool(q.get('handInTopics')) for q in group),
              'NPC', sum(bool(q['handIns']) for q in group), 'on a map', len(placed_end),
              '| neither', sum(not q['givers'] and not q['handIns'] and not q.get('giverMaps') for q in group),
              '| broken characters', sum('\ufffd' in json.dumps(q, ensure_ascii=False) for q in group))
        texts = Counter(q['text'] for q in group)
        print('   distinct texts', len(texts), 'most repeated', texts.most_common(3))


if __name__ == '__main__':
    main()
