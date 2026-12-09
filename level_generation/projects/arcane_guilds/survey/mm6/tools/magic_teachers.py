"""Task 4: where the MM6 magic teachers live (npc.txt rows whose topics teach skills 12-20 at MM6 topic ids, and the
Global_mm6_mmmerge.lua grandmaster topics), with house rows and map.

    python3 -I tools/magic_teachers.py  -> data/magic_teachers.json and a printed table
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import MM6, load_houses, load_maps, load_residents, table_rows  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
SKILLS = {12: 'Fire', 13: 'Air', 14: 'Water', 15: 'Earth', 16: 'Spirit', 17: 'Mind', 18: 'Body', 19: 'Light',
          20: 'Dark'}


def main():
    houses = load_houses()
    maps = load_maps()
    _, npcs = load_residents()
    topics = {}
    for row in table_rows('teacher_topics.txt'):
        row += [''] * 6
        topics[int(row[0])] = (int(row[2] or -1), int(row[3] or 0))
    source = (MM6 / 'events' / 'Global_mm6_mmmerge.lua').read_text()
    gm = {int(n): (int(s), int(t)) for n, s, t in
          re.findall(r'\{npc = (\d+), slot = (\d+), topic = (\d+)', source)}
    animations = {int(r[0]): r for r in table_rows('house_animations.txt')}
    rows = []
    for npc_id, npc in npcs.items():
        teach = []
        for slot, topic in enumerate(npc['topics'], 1):
            if topic in topics and topics[topic][0] in SKILLS and topic >= 1500:
                teach.append((slot, topic, SKILLS[topics[topic][0]], topics[topic][1]))
        if npc_id in gm and topics.get(gm[npc_id][1], (-1,))[0] in SKILLS:
            slot, topic = gm[npc_id]
            teach.append((slot, topic, SKILLS[topics[topic][0]], topics[topic][1]))
        if not teach:
            continue
        house = npc['house']
        h = houses.get(house, {})
        anim = animations.get(house, [])
        rows.append({'npc': npc_id, 'name': npc['name'], 'profession': npc['profession'], 'house': house,
                     'house_type': h.get('type'), 'house_picture': h.get('picture'),
                     'map': maps.get(h.get('map')), 'topic_slots': npc['topics'],
                     'teaches': [{'slot': s, 'topic': t, 'skill': k, 'mastery': m} for s, t, k, m in teach],
                     'gm_by_script': npc_id in gm, 'in_house_animations': str(npc_id) in (anim[3] if len(anim) > 3
                                                                                           else ''),
                     'notes': npc['notes']})
    rows.sort(key=lambda r: (r['teaches'][0]['skill'], r['teaches'][0]['mastery']))
    (HERE / 'data' / 'magic_teachers.json').write_text(json.dumps(rows, indent=1))
    names = {1: 'E', 2: 'M', 3: 'GM'}
    for r in rows:
        what = ', '.join(f"{t['skill']} {names[t['mastery']]} (slot {t['slot']}, topic {t['topic']})"
                         for t in r['teaches'])
        print(f"{r['npc']:5d} {r['name'][:20]:20s} prof {r['profession']:2d} house {r['house']:5d} "
              f"{r['house_type']} pic {r['house_picture']} {r['map']} anim={r['in_house_animations']} | {what} | "
              f"slots {r['topic_slots']}")


if __name__ == '__main__':
    main()
