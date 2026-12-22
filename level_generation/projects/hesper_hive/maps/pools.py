"""The damaging pools of Hesper's dungeons (OY-917): one rule, and it asks only where the party is.

A pool burns by a 2 s timer. Its event used to run on a variable that step plates set and cleared, so a party that left
without crossing a plate (a jump, a flight, a teleport, the Town Portal, a load) went on burning, and one that came in
beside a plate, or hopped, did not burn at all. `guard` returns the first effect of such a timer: Lua that ends the
event unless the party's feet are on one of the map's pools. The variable stays, only to say the pool's line once per
bath; a step event on the pool's floor may set it and say the line at once.

The boxes come from the map's own rooms, so a moved pool moves its burn; `boxes` stops the build when a box also holds
a dry floor at the pool's height.
"""

TOLERANCE = 12      # map units between the party's feet and the pool's floor


def _inside(point, outline):
    x, y = point
    hit = False
    for (x0, y0), (x1, y1) in zip(outline, outline[1:] + outline[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def boxes(rooms, ids):
    """[x0, y0, x1, y1, floor] of each pool: a level (`level:...`) or a room whose own floor is the pool."""
    found = {}
    for room in rooms:
        for shape in [room, *room.get('levels', [])]:
            if shape.get('id') in ids:
                xs, ys = zip(*shape['outline'])
                found[shape['id']] = [min(xs), min(ys), max(xs), max(ys), shape['floor']]
    missing = [key for key in ids if key not in found]
    if missing:
        raise SystemExit(f'pools: no such level or room: {missing}')
    for key, (x0, y0, x1, y1, floor) in found.items():
        for x in range(int(x0) + 8, int(x1), 32):
            for y in range(int(y0) + 8, int(y1), 32):
                for room in rooms:
                    # (A path room, a corridor along a line, has no outline and never lies over a pool.)
                    if 'outline' not in room or not _inside((x, y), room['outline']):
                        continue
                    here = next((level for level in room.get('levels', []) if _inside((x, y), level['outline'])), room)
                    if abs(here['floor'] - floor) <= TOLERANCE and here.get('id') not in ids:
                        raise SystemExit(f'pools: {key}: the box holds the dry floor of {room["id"]} at {x}, {y}')
    return [found[key] for key in ids]


def guard(rooms, ids, var, text):
    """The timer's first effect: the event goes on (to its damage) only while the party stands in one of the pools."""
    zones = ', '.join('{' + ', '.join(str(value) for value in box) + '}' for box in boxes(rooms, ids))
    return {'lua': f'local x, y, z = evt.GetPartyPosition()\n'
                   f'local inside = false\n'
                   f'for _, p in ipairs({{{zones}}}) do\n'
                   f'    if x >= p[1] and x <= p[3] and y >= p[2] and y <= p[4] and math.abs(z - p[5]) <= {TOLERANCE} '
                   f'then inside = true end\n'
                   f'end\n'
                   f'if not inside then SetValue(MapVar("{var}"), 0) return end\n'
                   f'if not IsAtLeast(MapVar("{var}"), 1) then\n'
                   f'    SetValue(MapVar("{var}"), 1)\n'
                   f'    evt.StatusText("{text}")\n'
                   f'end'}
