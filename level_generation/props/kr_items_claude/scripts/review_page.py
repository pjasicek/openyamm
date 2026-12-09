"""Lane GI review page: output/hesper_hive/GI/review/index.html with its images in img/.

Per Hesper item row (11000-11999): the inventory icon, the model's three-quarter render (review/final), and the
in-game captures on Kreegfall ground and on D11's floor (the centre of each item's tour shot, from
output/hesper_hive/GI/ingame/<place>/NN-item_<id>.png), plus the overview shots and the check results.
Usage: python3 -I scripts/review_page.py"""
import glob
import html
import json
import os
import re
import shutil

import yaml
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HIVE = os.path.join(REPO, 'level_generation', 'projects', 'hesper_hive')
INGAME = os.path.join(REPO, 'output', 'hesper_hive', 'GI', 'ingame')
OUT = os.path.join(REPO, 'output', 'hesper_hive', 'GI', 'review')
IMG = os.path.join(OUT, 'img')
PLACES = (('kreegfall', 'Kreegfall ground (Ashgate square)'), ('d11', 'Dungeon floor (D11 gate yard)'))
ICON_DIRS = [os.path.join(REPO, 'assets_dev', 'worlds', 'hesper', 'icons_x2'),
             os.path.join(REPO, 'assets_dev', 'engine', 'icons_x2')]


def find_icon(icon):
    for folder in ICON_DIRS:
        path = os.path.join(folder, f'{icon}.png')
        if os.path.exists(path):
            return path
    return None


def crop_centre(source, target, fraction=0.5, baseline=None):
    """The item's part of a tour shot. With the same camera's shot of the empty floor (baseline), the crop follows
    what changed (the item and its glints: the component with the most change near the middle, padded to 16:9);
    without one, the middle `fraction` of the frame."""
    import numpy as np
    from scipy import ndimage
    with Image.open(source) as image:
        image = image.convert('RGB')
        w, h = image.size
        box = None
        if baseline and os.path.exists(baseline):
            a = np.asarray(image, np.float32)
            b = np.asarray(Image.open(baseline).convert('RGB'), np.float32)
            change = ndimage.uniform_filter(np.abs(a - b).sum(-1), 5) > 40
            change = ndimage.binary_opening(change, iterations=2)
            labels, count = ndimage.label(change)
            best, score = None, 0.0
            yy, xx = np.mgrid[0:h, 0:w]
            for index, region in enumerate(ndimage.find_objects(labels), 1):
                mask = labels[region] == index
                area = float(mask.sum())
                cy = (region[0].start + region[0].stop) / 2
                cx = (region[1].start + region[1].stop) / 2
                distance = np.hypot((cx - w / 2) / w, (cy - h / 2) / h)
                value = area ** 0.5 / (1 + 25 * distance)
                if area > 150 and value > score:
                    best, score = region, value
            if best is not None:
                y0, y1, x0, x1 = best[0].start, best[0].stop, best[1].start, best[1].stop
                bw = max((x1 - x0) * 1.5, (y1 - y0) * 1.5 * 16 / 9, 320)
                bh = bw * 9 / 16
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                bw, bh = min(bw, w), min(bh, h)
                left = min(max(cx - bw / 2, 0), w - bw)
                top = min(max(cy - bh / 2, 0), h - bh)
                box = (int(left), int(top), int(left + bw), int(top + bh))
        if box is None:
            cw, ch = int(w * fraction), int(h * fraction)
            box = ((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2)
        image.crop(box).resize((640, 360), Image.LANCZOS).save(target, quality=88)


def triangles(glb):
    import struct
    data = open(glb, 'rb').read()
    length = struct.unpack_from('<I', data, 12)[0]
    document = json.loads(data[20:20 + length])
    count = 0
    for mesh in document.get('meshes', []):
        for primitive in mesh['primitives']:
            if 'indices' in primitive:
                count += document['accessors'][primitive['indices']]['count'] // 3
    return count


def main():
    os.makedirs(IMG, exist_ok=True)
    designs = json.load(open(os.path.join(HERE, 'designs.json')))
    rows = yaml.safe_load(open(os.path.join(HIVE, 'world', 'source', 'items.yml')))['items']
    installed = {}
    for line in open(os.path.join(REPO, 'assets_dev', 'worlds', 'hesper', 'data_tables', 'items.txt')).readlines()[2:]:
        cells = line.split('\t')
        installed[int(cells[0])] = cells[1]
    bindings = open(os.path.join(REPO, 'assets_dev', 'worlds', 'hesper', 'world_items', 'items.yml')).read()
    bindings += open(os.path.join(REPO, 'assets_dev', 'engine', 'world_items', 'items.yml')).read()
    models = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(
        r'icon: ([^,]+), model: ([^,]+), length: ([0-9.]+)', bindings)}
    checks = {}
    for place, _ in PLACES:
        for log in sorted(glob.glob(os.path.join(INGAME, f'run_check_{place}*.log'))):
            for match in re.finditer(r'GI \w+ (\d+) .*?: hover at (\d+) degrees, picked up', open(log).read()):
                checks.setdefault(int(match.group(1)), set()).add(place)
    groups = {'implant': 'Implants (13, lane GI)', 'kl': 'Kreegan loot (23, lane GI)',
              'earlier': 'Earlier Hesper items (own models before lane GI)', 'relic': 'Relics on engine icons'}
    cards = {key: [] for key in groups}
    for row in sorted(rows.values(), key=lambda r: r['id']):
        item_id, name = row['id'], row['name']
        icon = row.get('icon') or installed[item_id]
        group = ('implant' if icon.startswith('hh_implant_') else 'kl' if icon.startswith('hh_kl_')
                 else 'earlier' if icon.startswith('hh_') else 'relic')
        model, length = models.get(icon, ('(none)', '?'))
        cells = []
        icon_path = find_icon(icon)
        if icon_path:
            shutil.copyfile(icon_path, os.path.join(IMG, f'icon_{icon}.png'))
            cells.append(f'<figure class="icon"><img src="img/icon_{icon}.png" alt=""><figcaption>Icon</figcaption>'
                         '</figure>')
        render = os.path.join(HERE, 'review', 'final', f'{icon}_three_quarter.png')
        if os.path.exists(render):
            target = os.path.join(IMG, f'model_{icon}.jpg')
            Image.open(render).convert('RGB').save(target, quality=86)
            cells.append(f'<figure class="model"><img src="img/model_{icon}.jpg" alt=""><figcaption>Model</figcaption>'
                         '</figure>')
        for place, title in PLACES:
            shots = glob.glob(os.path.join(INGAME, place, f'*-item_{item_id}.png'))
            if shots:
                target = os.path.join(IMG, f'{place}_{item_id}.jpg')
                crop_centre(shots[0], target, baseline=os.path.join(INGAME, f'{place}_empty',
                                                                    os.path.basename(shots[0])))
                cells.append(f'<figure><img src="img/{place}_{item_id}.jpg" alt="" loading="lazy">'
                             f'<figcaption>{html.escape(title.split(" (")[0])}</figcaption></figure>')
        glb = os.path.join(REPO, 'assets_dev', model)
        tris = f'{triangles(glb):,} triangles' if os.path.exists(glb) else ''
        passed = checks.get(item_id, set())
        badge = ('<span class="ok">hover + pick-up: ' + ', '.join(sorted(passed)) + '</span>') if passed else \
            '<span class="warn">no check result</span>'
        cards[group].append(
            f'<article><header><h3>{html.escape(name)}</h3><p>{item_id} · <code>{html.escape(icon)}</code> · '
            f'length {length} · {tris}</p>{badge}</header><div class="row">{"".join(cells)}</div></article>')
    overview = []
    for place, title in PLACES:
        shot = glob.glob(os.path.join(INGAME, place, '*-overview.png'))
        if shot:
            target = os.path.join(IMG, f'overview_{place}.jpg')
            Image.open(shot[0]).convert('RGB').save(target, quality=86)
            overview.append(f'<figure class="wide"><img src="img/overview_{place}.jpg" alt=""><figcaption>'
                            f'{html.escape(title)}: every Hesper item</figcaption></figure>')
    sections = ''.join(f'<section><h2>{html.escape(groups[key])}</h2>{"".join(cards[key])}</section>'
                       for key in groups if cards[key])
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hesper Ground Items</title>
<style>
:root {{ --bg: #f6f4f1; --card: #ffffff; --text: #1d1b19; --muted: #6b655f; --line: #e2ddd6; --ok: #1d7a3e;
  --warn: #a8550c; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg: #161413; --card: #211e1c;
  --text: #eeeae6; --muted: #a39b93; --line: #34302c; --ok: #6fcf8f; --warn: #f0a35e; }} }}
:root[data-theme="dark"] {{ --bg: #161413; --card: #211e1c; --text: #eeeae6; --muted: #a39b93; --line: #34302c;
  --ok: #6fcf8f; --warn: #f0a35e; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--text); font: 15px/1.5 system-ui, sans-serif; }}
main {{ max-width: 1200px; margin: 0 auto; padding: 24px 16px 64px; }}
h1 {{ font-size: 26px; margin: 0 0 6px; }} h2 {{ font-size: 19px; margin: 36px 0 12px; }}
h3 {{ font-size: 16px; margin: 0; }} p {{ margin: 4px 0; color: var(--muted); }}
code {{ font-size: 13px; }}
article {{ background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 12px;
  margin: 0 0 12px; }}
article header {{ display: flex; flex-wrap: wrap; gap: 4px 14px; align-items: baseline; margin-bottom: 8px; }}
.row {{ display: grid; grid-template-columns: 110px repeat(3, minmax(0, 1fr)); gap: 8px; }}
figure {{ margin: 0; }} figure img {{ width: 100%; display: block; border-radius: 6px; background: #2a2725;
  aspect-ratio: 16 / 9; object-fit: cover; }}
figure.model img {{ object-fit: contain; background: #6e7079; }}
figure.icon img {{ object-fit: contain; aspect-ratio: auto; height: 150px; padding: 6px; }}
figcaption {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
.overview {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
.ok {{ color: var(--ok); font-size: 13px; }} .warn {{ color: var(--warn); font-size: 13px; }}
@media (max-width: 760px) {{ .row {{ grid-template-columns: 1fr 1fr; }} .overview {{ grid-template-columns: 1fr; }} }}
</style></head><body><main>
<h1>Hesper items on the ground</h1>
<p>Lane GI, 2026-11-27. Every Hesper item row (11000-11999) dropped on Kreegfall ground and on a dungeon floor
(D11's gate yard), each checked in a headless scenario: hover names the item without the missing-model text, and
interact picks it up. Captures are cut from each item's close shot (HUD off) around what differs from the same shot of the empty floor. Models: Meshy Smart Topology from
the icon's Codex master, Codex paint + material mask over five guide views, PBR bake with a glow map
(level_generation/props/items_hesper_hh_claude).</p>
<div class="overview">{''.join(overview)}</div>
{sections}
</main></body></html>
"""
    with open(os.path.join(OUT, 'index.html'), 'w') as handle:
        handle.write(page)
    print(os.path.join(OUT, 'index.html'), sum(len(c) for c in cards.values()), 'items')


if __name__ == '__main__':
    main()
