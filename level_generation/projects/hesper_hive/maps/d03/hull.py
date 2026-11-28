"""Lay the ship's plating, advancing rot and command-deck cornice on the native wall plane."""
import math


# The Spine is a tunnel (a path room with a section): its sides take no wall panels, so it has no growth here.
GROWTH = {'hold': {2}, 'cryo': {3}, 'engine': {1, 2},
          'junction': {1, 2}, 'medbay': {0, 1, 2}, 'command': {0, 1, 2}}


def edges(room):
    outline = room['outline']
    return [(a, b, math.dist(a, b)) for a, b in zip(outline, outline[1:] + outline[:1])]


def opening_cuts(rooms, openings):
    """Physical edges shared by these planar D03 openings. Project their source overlap into each wall."""
    cuts = {}
    for opening in openings:
        # The Spine tunnel's square ends are all doorway (`full`): 256 wide, the tunnel's 288 high.
        hole = opening['width'] if opening['width'] != 'full' else 256
        height = opening['height'] if opening['height'] != 'full' else 288
        left, right = (rooms[opening[k].removeprefix('room:')] for k in ('from', 'to'))
        choices = []
        for i, (a, b, length) in enumerate(edges(left)):
            ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
            for j, (c, d, width) in enumerate(edges(right)):
                vx, vy = (d[0] - c[0]) / width, (d[1] - c[1]) / width
                if ux * vx + uy * vy > -0.999:
                    continue
                project = lambda xy: (xy[0] - a[0]) * ux + (xy[1] - a[1]) * uy
                low, high = max(0, project(d)), min(length, project(c))
                if high - low < hole - 1:
                    continue
                separation = abs((c[0] - a[0]) * uy - (c[1] - a[1]) * ux)
                centre = (low + high) / 2
                # The second wall's axis runs back from its own start corner.
                choices.append((separation, i, j, centre, project(c) - centre))
        _, i, j, s, t = min(choices)
        for room, edge, mid in ((left, i, s), (right, j, t)):
            half = hole / 2
            cuts.setdefault((room['id'], edge), []).append((round(mid - half), round(mid + half), height))
    return cuts


def finish_walls(room, growth, cuts, surfaces):
    all_edges = edges(room)
    count = len(all_edges)
    # Put the texture's single circular wrap under a narrow actual structural seam in a uniform part of the hull.
    start = next((i for i in range(count) if i not in growth and (i - 1) % count not in growth),
                 next(i for i in range(count) if (i in growth) == ((i - 1) % count in growth)))
    order = [(start + i) % count for i in range(count)]
    lengths = [round(all_edges[i][2]) for i in order]
    distances = [0]
    for length in lengths:
        distances.append(distances[-1] + length)
    changes = []
    for index in range(1, count):
        was, now = order[index - 1] in growth, order[index] in growth
        if was != now:
            low = (distances[index] // 256) * 256
            # Increasing outline distance travels right-to-left across an inward facing wall.
            changes.append((low, low + 256, 256 if now else 0))
    bottom = 32 if room['theme'] == 'theme:ship' else 0
    top = room['ceiling'] - (32 if room['id'] == 'room:command' else 0)
    walls = []
    for i, edge in enumerate(order):
        first, last = distances[i:i + 2]
        default = 'flesh' if edge in growth else 'alloy'
        wall = {'wall': edge, 'surface': {**surfaces[default], 'offset': [(-last) % 256, 0]}}
        panels = []
        def panel(lo, hi, low_z, high_z, material, phase_u, phase_v):
            if hi - lo < 1 or high_z - low_z < 1:
                return
            panels.append({'offset': lo, 'length': hi - lo, 'bottom': low_z, 'height': high_z - low_z,
                           'surface': {**material, 'offset': [phase_u, phase_v]}})
        # The room-side wall and each flush inset share U around the perimeter and V down from the ceiling.
        boundaries = sorted({first, last, *[p for a, b, _ in changes for p in (a, b) if first < p < last]})
        for lo, hi in zip(boundaries, boundaries[1:]):
            mid = (lo + hi) / 2
            changing = next(((b, half) for a, b, half in changes if a <= mid < b), None)
            if changing is not None:
                end, half = changing
                material, phase = surfaces['growth'], half + end - hi
            else:
                continue
            local_lo, local_hi = lo - first, hi - first
            holes = cuts.get((room['id'], edge), [])
            # The Studio cuts the original wall around the hole. Fit the inset to the two jambs and its header.
            stops = sorted({local_lo, local_hi, *[x for a, b, _ in holes for x in (a,b) if local_lo < x < local_hi]})
            for a, b in zip(stops, stops[1:]):
                z = max([bottom] + [h for p, q, h in holes if p <= (a + b) / 2 < q])
                panel(a, b, z, top, material, phase + local_hi - b, room['ceiling'] - top)
        if top < room['ceiling']:
            panel(0, last - first, top, room['ceiling'], surfaces['girder'], (-last) % 256, -16)
        if i in (0, count - 1):
            lo, hi = ((0, 16) if i == 0 else (last - first - 16, last - first))
            panel(lo, hi, bottom, top, surfaces['alloy_machine'], (16 if i == 0 else 0), room['ceiling'] - top)
        if panels:
            wall['panels'] = panels
        walls.append(wall)
    room['walls'] = sorted(walls, key=lambda w: w['wall'])


def dress_hull(room_list, openings, surfaces, proxies=None):
    """`proxies`: outlines standing in for rooms drawn as a path (the Spine tunnel), so the openings into them still
    cut their neighbours' plating."""
    rooms = {room['id'].removeprefix('room:'): room for room in room_list}
    breach = rooms['breach']
    # The two short torn edges beside the exit share the same growth phase as the flat central threshold.
    # The room's north opening interrupts the single wrap in the perimeter.
    indices = list(range(7, len(breach['outline']))) + list(range(7))
    lengths = edges(breach)
    distance = 0
    breach['walls'] = []
    for index in indices:
        distance += round(lengths[index][2])
        breach['walls'].append({'wall': index, 'surface': {**surfaces['flesh'], 'offset': [(-distance) % 256, 0]}})
    cut_rooms = {**rooms, **{k: {'id': 'room:' + k, 'outline': v} for k, v in (proxies or {}).items()}}
    cuts = opening_cuts(cut_rooms, openings)
    for name, growth in GROWTH.items():
        finish_walls(rooms[name], growth, cuts, surfaces)
    # One cast grille occupies the lower-left quadrant of the Ancient deck atlas.
    # The engine's south wall carries three complete inspection panels between the hull joints.
    south = next(wall for wall in rooms['engine']['walls'] if wall['wall'] == 0)
    for offset in (336, 496, 656):
        south.setdefault('panels', []).append({'offset': offset, 'length': 128, 'bottom': 64, 'height': 128,
                                              'surface': {**surfaces['alloy_grille'], 'offset': [0, 128]}})
