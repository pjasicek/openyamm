"""Task 2: free flat sites for a guild-sized building in a town, and the town's plan picture.

    python3 -I tools/site_finder.py oute3 outc2

Writes data/<stem>_sites.json (every scored candidate after spacing) and pictures/<stem>_plan.png. Ranked picks
are chosen by hand from these and recorded in sites.yml; `--mark name:x,y,w,d,yaw ...` draws them on the plan.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import MM6, TABLES, MapData, load_events, load_houses, table_rows, vertex_bounds  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
CELL = 32          # obstacle raster, world units per cell
SCALE = 16         # plan picture, world units per pixel
FOOT = 1024        # guild footprint (square), measured from the existing guilds
MARGIN = 256       # clear ring around the footprint
MAX_RISE = 128     # terrain height range allowed over footprint + margin
ROAD_REACH = 768   # the door side must be within this of a road tile
TREE_RADIUS = 128  # clearance kept from a tree trunk (canopy)
ROAD_CELLS_ALLOWED = 0  # 32-unit road cells allowed under the footprint

TOWNS = {
    'oute3': {'roi': (-16500, -11500, -2500, 2500), 'name': 'New Sorpigal', 'dirt_is_road': True},
    'outc2': {'roi': (-4500, -1500, 13500, 18500), 'name': 'Free Haven', 'dirt_is_road': False},
}
PLAIN = ('House',)


def decoration_radii():
    radii = {}
    for row in table_rows('decoration_data.txt'):
        row += [''] * (15 - len(row))
        try:
            radius = int(row[4] or 0)
        except ValueError:
            radius = 0
        for name in [row[1]] + [a for a in row[14].replace(';', ',').split(',') if a.strip()]:
            radii[name.strip().lower()] = radius
    return radii


class Raster:
    def __init__(self, roi):
        self.x0, self.y0, self.x1, self.y1 = roi
        self.w = (self.x1 - self.x0) // CELL
        self.h = (self.y1 - self.y0) // CELL

    def to_px(self, x, y, cell=CELL):
        return (x - self.x0) / cell, (self.y1 - y) / cell


def build(stem):
    town = TOWNS[stem]
    data = MapData(stem)
    houses = load_houses()
    events = load_events(stem)
    r = Raster(town['roi'])
    radii = decoration_radii()

    building = Image.new('L', (r.w, r.h), 0)
    draw = ImageDraw.Draw(building)
    model_polys = []
    for model in data.models:
        lo, hi = vertex_bounds(model)
        if lo is None:
            continue
        if hi['x'] < r.x0 or lo['x'] > r.x1 or hi['y'] < r.y0 or lo['y'] > r.y1:
            continue
        for face, points in data.model_faces(model):
            poly = [r.to_px(p['x'], p['y']) for p in points]
            if len(poly) >= 2:
                draw.polygon(poly, fill=255, outline=255) if len(poly) >= 3 else draw.line(poly, fill=255)
        model_polys.append(model)
    blocked = np.array(building) > 0

    deco = np.zeros_like(blocked)
    yy, xx = np.mgrid[0:r.h, 0:r.w]
    entities = []
    for e in data.entities:
        p = e.get('position') or {}
        if 'x' not in p or not (r.x0 <= p['x'] <= r.x1 and r.y0 <= p['y'] <= r.y1):
            continue
        name = (e.get('name') or '').lower()
        rad = max(radii.get(name, 64), TREE_RADIUS if "tree" in name else 64)
        px, py = r.to_px(p['x'], p['y'])
        deco |= (xx - px) ** 2 + (yy - py) ** 2 <= (rad / CELL) ** 2
        entities.append((p['x'], p['y'], rad, name, e.get('event_id_primary') or e.get('event_id_secondary')))
    spawn_mask = np.zeros_like(blocked)
    spawns = []
    for s in data.spawns:
        p = s['position']
        if r.x0 <= p['x'] <= r.x1 and r.y0 <= p['y'] <= r.y1:
            rad = (s.get('radius') or 0) + 384
            px, py = r.to_px(p['x'], p['y'])
            spawn_mask |= (xx - px) ** 2 + (yy - py) ** 2 <= (rad / CELL) ** 2
            spawns.append((p['x'], p['y'], rad, s.get('type_id')))
    actors = []
    for a in data.actors:
        p = a['position']
        if r.x0 <= p['x'] <= r.x1 and r.y0 <= p['y'] <= r.y1:
            actors.append((p['x'], p['y'], a.get('npc_id') or 0, a.get('monster_id')))

    # terrain classes per cell: water/shore tiles (126-161), road tiles (198-233)
    water = np.zeros_like(blocked)
    road = np.zeros_like(blocked)
    cx = r.x0 + (xx + 0.5) * CELL
    cy = r.y1 - (yy + 0.5) * CELL
    tcol = np.clip((cx / 512 + 64).astype(int), 0, 127)
    trow = np.clip((64 - cy / 512).astype(int), 0, 127)
    tiles = data.tiles[trow, tcol]
    water = (tiles >= 126) & (tiles <= 161)
    road = ((tiles >= 198) & (tiles <= 233)).astype(np.int8)
    if town["dirt_is_road"]:
        road[((tiles >= 1) & (tiles <= 89)) & (road == 0)] = 2

    doors = []
    faces = data.event_faces()
    for event, info in events.items():
        for house in info['houses']:
            for _, _, c in faces.get(event, []):
                doors.append((c[0], c[1], house, houses.get(house, {}).get('type', '?'),
                              houses.get(house, {}).get('name', '?')))
    return data, r, blocked, deco, spawn_mask, water, road, model_polys, entities, spawns, actors, doors


def search(stem, data, r, blocked, deco, spawn_mask, water, road, doors):
    core_doors = [d for d in doors if d[3] not in PLAIN]
    core = (np.mean([d[0] for d in core_doors]), np.mean([d[1] for d in core_doors]))
    obstacle = blocked | deco | spawn_mask
    hard = obstacle | water
    # summed-area tables for fast rectangle tests
    def sat(mask):
        return np.pad(mask.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))

    s_hard, s_road, s_dirt = sat(hard), sat(road == 1), sat(road == 2)
    road_cells = np.argwhere(road > 0)
    road_xy = np.stack([r.x0 + (road_cells[:, 1] + 0.5) * CELL, r.y1 - (road_cells[:, 0] + 0.5) * CELL], 1) \
        if len(road_cells) else np.zeros((0, 2))

    def box_sum(s, x0, y0, x1, y1):
        c0, c1 = int((x0 - r.x0) // CELL), int(math.ceil((x1 - r.x0) / CELL))
        r0, r1 = int((r.y1 - y1) // CELL), int(math.ceil((r.y1 - y0) / CELL))
        if c0 < 0 or r0 < 0 or c1 > r.w or r1 > r.h:
            return None
        return s[r1, c1] - s[r0, c1] - s[r1, c0] + s[r0, c0]

    half = FOOT / 2
    found = []
    diag = []
    for x in range(r.x0 + 1024, r.x1 - 1024, 128):
        for y in range(r.y0 + 1024, r.y1 - 1024, 128):
            outer = (x - half - MARGIN, y - half - MARGIN, x + half + MARGIN, y + half + MARGIN)
            if box_sum(s_hard, *outer) != 0:
                diag.append((x, y, 0))
                continue
            if box_sum(s_road, x - half, y - half, x + half, y + half) > ROAD_CELLS_ALLOWED:
                diag.append((x, y, 1))
                continue
            lo, hi = data.height_range(*outer)
            if hi - lo > MAX_RISE:
                diag.append((x, y, 2))
                continue
            diag.append((x, y, 3))
            # door side: the side whose midpoint is nearest a road cell
            best = None
            for yaw_deg, (dx, dy) in ((0, (1, 0)), (90, (0, 1)), (180, (-1, 0)), (270, (0, -1))):
                mx, my = x + dx * half, y + dy * half
                if len(road_xy):
                    d = np.hypot(road_xy[:, 0] - mx, road_xy[:, 1] - my)
                    # only roads in front of the side count
                    front = (road_xy[:, 0] - mx) * dx + (road_xy[:, 1] - my) * dy > 0
                    dist = float(d[front].min()) if front.any() else 1e9
                else:
                    dist = 1e9
                if best is None or dist < best[1]:
                    best = (yaw_deg, dist)
            core_dist = math.hypot(x - core[0], y - core[1])
            score = core_dist + (0 if best[1] <= ROAD_REACH else 4 * (best[1] - ROAD_REACH))
            found.append({'x': x, 'y': y, 'ground_z': round(data.ground_z(x, y)), 'z_min': lo, 'z_max': hi,
                          'door_yaw_deg': best[0], 'road_dist': round(best[1]), 'core_dist': round(core_dist),
                          'score': round(score), 'trail_cells_under': int(box_sum(s_dirt, x - half, y - half, x + half, y + half)),
                          'foot': FOOT})
    found.sort(key=lambda c: c['score'])
    picked = []
    for c in found:
        if all(math.hypot(c['x'] - p['x'], c['y'] - p['y']) >= 1200 for p in picked):
            picked.append(c)
    return core, picked, diag


def font(size):
    for path in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                 '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render(stem, r, blocked, deco, water, road, models, entities, spawns, actors, doors, core, cands, marks, data):
    automap = Image.open(MM6 / 'icons_x2' / f'{stem}.bmp').convert('RGB')
    s = automap.width / 65536
    crop = automap.crop((int((r.x0 + 32768) * s), int((32768 - r.y1) * s),
                         int((r.x1 + 32768) * s), int((32768 - r.y0) * s)))
    W, H = (r.x1 - r.x0) // SCALE, (r.y1 - r.y0) // SCALE
    base = crop.resize((W, H), Image.BICUBIC)
    base = Image.blend(base, Image.new('RGB', (W, H), (40, 40, 40)), 0.35).convert('RGBA')
    over = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)

    def px(x, y):
        return (x - r.x0) / SCALE, (r.y1 - y) / SCALE

    tint = np.zeros((r.h, r.w, 4), dtype=np.uint8)
    tint[road == 1] = (230, 190, 90, 110)
    tint[road == 2] = (230, 150, 120, 50)
    tint[water] = (60, 120, 230, 90)
    tint_img = Image.fromarray(tint, 'RGBA').resize((W, H), Image.NEAREST)
    over = Image.alpha_composite(over, tint_img)
    d = ImageDraw.Draw(over)
    # height contours every 64 units, faint
    for model in models:
        for face, points in data.model_faces(model):
            poly = [px(p['x'], p['y']) for p in points]
            if len(poly) >= 3:
                d.polygon(poly, fill=(150, 60, 60, 70), outline=(120, 30, 30, 160))
    for x, y, rad, name, ev in entities:
        cx, cy = px(x, y)
        rr = max(rad / SCALE, 2)
        colour = (40, 150, 40, 200) if 'tree' in name else (200, 120, 220, 220)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=colour, width=1)
    for x, y, rad, _ in spawns:
        cx, cy = px(x, y)
        rr = rad / SCALE
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 60, 60, 230), width=2)
    for x, y, npc, _ in actors:
        cx, cy = px(x, y)
        d.rectangle((cx - 3, cy - 3, cx + 3, cy + 3), fill=(255, 255, 0, 230) if npc else (255, 120, 0, 230))
    f_small, f_big = font(11), font(15)
    for x, y, house, typ, name in doors:
        cx, cy = px(x, y)
        guild = 'Guild' in typ
        colour = (80, 255, 255, 255) if guild else ((255, 255, 255, 200) if typ != 'House' else (200, 200, 200, 160))
        d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=colour)
        if typ != 'House':
            d.text((cx + 6, cy - 6), f'{name[:24]}', fill=colour, font=f_small)
        else:
            d.text((cx + 5, cy - 5), str(house), fill=(220, 220, 220, 170), font=f_small)
    cx, cy = px(*core)
    d.line((cx - 8, cy, cx + 8, cy), fill=(255, 255, 255, 255), width=2)
    d.line((cx, cy - 8, cx, cy + 8), fill=(255, 255, 255, 255), width=2)
    for c in cands[:12]:
        x0, y0 = px(c['x'] - FOOT / 2, c['y'] + FOOT / 2)
        x1, y1 = px(c['x'] + FOOT / 2, c['y'] - FOOT / 2)
        d.rectangle((x0, y0, x1, y1), outline=(255, 255, 255, 120), width=1)
    for label, (x, y, w, dpt, yaw) in marks.items():
        x0, y0 = px(x - w / 2, y + dpt / 2)
        x1, y1 = px(x + w / 2, y - dpt / 2)
        d.rectangle((x0, y0, x1, y1), outline=(255, 40, 200, 255), width=3)
        cx, cy = px(x, y)
        a = math.radians(yaw)
        ex, ey = px(x + math.cos(a) * (max(w, dpt) / 2 + 384), y + math.sin(a) * (max(w, dpt) / 2 + 384))
        d.line((cx, cy, ex, ey), fill=(255, 40, 200, 255), width=3)
        d.text((x1 + 4, y0), label, fill=(255, 80, 220, 255), font=f_big)
    out = Image.alpha_composite(base, over)
    d2 = ImageDraw.Draw(out)
    # scale bar and north arrow
    bar = 2048 / SCALE
    d2.rectangle((10, H - 24, 10 + bar, H - 18), fill=(255, 255, 255, 255))
    d2.text((10, H - 42), '2048 units (4 tiles)', fill=(255, 255, 255, 255), font=f_small)
    d2.text((W - 60, 10), 'N ^ +Y', fill=(255, 255, 255, 255), font=f_big)
    legend = ['red fill: BModel faces', 'yellow tint: road tiles (pink: dirt trails, New Sorpigal)', 'blue tint: water/shore tiles',
              'green rings: trees, violet: other decorations', 'red circles: spawn point + 384',
              'yellow squares: NPC actors, orange: monsters', 'cyan dots: guild doors, white: shops, grey: houses',
              'white +: town core (mean shop door)', f'thin white boxes: automatic candidates ({FOOT} sq, before review)',
              'magenta: proposed sites, line = door direction']
    for i, text in enumerate(legend):
        d2.text((10, 10 + i * 14), text, fill=(255, 255, 255, 255), font=f_small)
    d2.text((10, 10 + len(legend) * 14 + 4), f'{TOWNS[stem]["name"]} ({stem}) x {r.x0}..{r.x1} y {r.y0}..{r.y1}',
            fill=(255, 255, 255, 255), font=f_big)
    return out.convert('RGB')


def main():
    global FOOT, MARGIN, MAX_RISE, TREE_RADIUS, ROAD_CELLS_ALLOWED, SCALE
    parser = argparse.ArgumentParser()
    parser.add_argument('stems', nargs='+')
    parser.add_argument('--mark', nargs='*', default=[], help='stem/label:x,y,w,d,yawdeg')
    parser.add_argument('--foot', type=int, default=FOOT)
    parser.add_argument('--margin', type=int, default=MARGIN)
    parser.add_argument('--rise', type=int, default=MAX_RISE)
    parser.add_argument('--tree-radius', type=int, default=TREE_RADIUS)
    parser.add_argument('--road-cells', type=int, default=ROAD_CELLS_ALLOWED)
    parser.add_argument('--diag', action='store_true', help='dots: red blocked, orange road, blue slope, green ok')
    parser.add_argument('--suffix', default='')
    parser.add_argument('--roi', default='', help='x0,y0,x1,y1 (multiples of 32)')
    parser.add_argument('--scale', type=int, default=SCALE)
    args = parser.parse_args()
    FOOT, MARGIN, MAX_RISE = args.foot, args.margin, args.rise
    TREE_RADIUS, ROAD_CELLS_ALLOWED = args.tree_radius, args.road_cells
    SCALE = args.scale
    if args.roi:
        for stem in args.stems:
            TOWNS[stem]['roi'] = tuple(int(v) for v in args.roi.split(','))
    for stem in args.stems:
        data, r, blocked, deco, spawn_mask, water, road, models, entities, spawns, actors, doors = build(stem)
        core, cands, diag = search(stem, data, r, blocked, deco, spawn_mask, water, road, doors)
        marks = {}
        for m in args.mark:
            s, rest = m.split('/', 1)
            if s != stem:
                continue
            label, nums = rest.split(':')
            marks[label] = tuple(float(v) for v in nums.split(','))
        (HERE / 'data' / f'{stem}_sites{args.suffix}.json').write_text(
            json.dumps({'core': core, 'foot': FOOT, 'margin': MARGIN, 'rise': MAX_RISE, 'candidates': cands},
                       indent=1))
        image = render(stem, r, blocked, deco, water, road, models, entities, spawns, actors, doors, core, cands,
                       marks, data)
        if args.diag:
            draw = ImageDraw.Draw(image)
            colours = [(230, 40, 40), (240, 160, 40), (60, 120, 255), (40, 230, 60)]
            for x, y, kind in diag:
                if kind == 0:
                    continue
                px, py = (x - r.x0) / SCALE, (r.y1 - y) / SCALE
                draw.ellipse((px - 1.5, py - 1.5, px + 1.5, py + 1.5), fill=colours[kind])
        image.save(HERE / 'pictures' / f'{stem}_plan{args.suffix}.png')
        print(f'== {stem} core ({core[0]:.0f}, {core[1]:.0f}); {len(cands)} spaced candidates')
        for c in cands[:15]:
            print('  ', c)


if __name__ == '__main__':
    main()
