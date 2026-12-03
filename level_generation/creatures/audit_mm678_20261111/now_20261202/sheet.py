#!/usr/bin/env python3
"""Look sheets for the 2026-12-02 re-audit: per installed MM6-MM8 body, the native standing sprite (front, its own
palette) beside the in-game bestiary portrait (tools/mm678_site/capture_monsters.py, output/<world>_site_monsters/),
for every tier that has a portrait (up to three). Writes sheets/page_NN.jpg and sheets/index.json.

    python3 level_generation/creatures/audit_mm678_20261111/now_20261202/sheet.py
"""
import json
import pathlib
import yaml
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
LODS = REPO / 'reference/mmerge_data_forus/Data'
TILE = 300
TALL = 420


def rows(path):
    out = []
    for line in (REPO / path).read_text(encoding='utf-8', errors='replace').splitlines():
        cells = line.split('\t')
        if cells and cells[0].strip().isdigit():
            out.append(cells)
    return out


descriptors = {c[1]: c for c in rows('assets_dev/engine/data_tables/monster_descriptors.txt')}
ids = {}
for c in rows('assets_dev/engine/data_tables/monster_data.txt'):
    ids.setdefault(c[2].strip(), []).append(int(c[0]))
frames = {}
for f in (REPO / 'assets_dev/engine/rendering/sprite_frames/monsters').glob('*.yml'):
    for s in (yaml.safe_load(f.read_text()) or {}).get('sprites', []) or []:
        if s.get('frames'):
            frames[s['sprite_name'].lower()] = s['frames'][0]['texture_name'].lower()
bitmaps = {}
for lod in sorted(LODS.glob('*.sprites.lod')):
    for b in lod.glob('*.bmp'):
        bitmaps.setdefault(b.stem.lower(), b)

models = {}
for world in ('mm6', 'mm7', 'mm8'):
    for a in yaml.safe_load((REPO / f'assets_dev/worlds/{world}/models/actors.yml').read_text())['actors']:
        if a.get('model'):
            stem = pathlib.Path(a['model']).stem
            models.setdefault(stem, []).append((world, a['descriptor']))


CREATURES = REPO / 'level_generation/creatures'


def project_native(stem, names):
    """A direction-0 frame from the model's 2D restoration project (MM8 sprites are not extracted in reference/)."""
    for folder in ('native', 'native_variants'):
        d = CREATURES / stem / folder
        if not d.is_dir():
            continue
        files = sorted(d.glob('*.png'))
        for name in names:
            hit = [f for f in files if f.stem.lower().startswith(name)]
            if hit:
                return Image.open(hit[0]).convert('RGBA')
        hit = [f for f in files if f.stem[-1:] == '0' or '0_' in f.stem]
        if hit:
            return Image.open(hit[0]).convert('RGBA')
    return None


def native(descriptor, stem=None):
    d = descriptors.get(descriptor)
    if not d:
        return None
    group = d[11].strip().lower()
    tex = frames.get(group, group)
    cands = [tex + '0', tex, group + '0']
    cands += sorted(b for b in bitmaps if b.startswith(group) and b.endswith('0'))[:1]
    for name in cands:
        if name in bitmaps:
            return Image.open(bitmaps[name]).convert('RGBA')
    return project_native(stem, [tex + '0', group]) if stem else None


def portrait(world, descriptor):
    for i in ids.get(descriptor, []):
        p = REPO / f'output/{world}_site_monsters/{i}.png'
        if p.exists():
            im = Image.open(p).convert('RGB')
            w, h = im.size
            return im.crop((int(w * 0.32), int(h * 0.04), int(w * 0.68), int(h * 0.96))), i
    return None, None


SWEEP = HERE.parent / 'compare_viewer/sweep'


def sweep_shot(stem):
    p = SWEEP / f'{stem}_rest.png'
    return Image.open(p).convert('RGB') if p.exists() else None


def fit(img, w, h, bg):
    canvas = Image.new('RGB', (w, h), bg)
    if img is None:
        return canvas
    img = img.copy()
    if img.mode == 'RGBA':
        flat = Image.new('RGB', img.size, bg)
        # palette index 0 (cyan/teal key) is transparent in MM sprites
        px = img.load()
        key = px[0, 0]
        mask = Image.new('L', img.size, 255)
        mp = mask.load()
        for y in range(img.size[1]):
            for x in range(img.size[0]):
                if px[x, y][:3] == key[:3]:
                    mp[x, y] = 0
        flat.paste(img.convert('RGB'), (0, 0), mask)
        img = flat
    s = min(w / img.width, h / img.height)
    if img.width * s > 0:
        img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))),
                         Image.NEAREST if s > 1.5 else Image.LANCZOS)
    canvas.paste(img, ((w - img.width) // 2, (h - img.height) // 2))
    return canvas


font = ImageFont.load_default(size=16) if hasattr(ImageFont, 'load_default') else None
index = []
tiles = []
for stem in sorted(models):
    entries = models[stem]
    world = entries[0][0]
    shown = []
    for w, desc in entries:
        img, mid = portrait(w, desc)
        if img is not None:
            shown.append((w, desc, img, mid))
        if len(shown) == 3:
            break
    if not shown and sweep_shot(stem) is not None:
        shown.append((world, 'viewer shot 11-11', sweep_shot(stem), 'viewer'))
    nat = native(entries[0][1], stem)
    tile = Image.new('RGB', (TILE * (1 + max(1, len(shown))), TALL + 24), (40, 40, 40))
    tile.paste(fit(nat, TILE, TALL, (70, 70, 70)), (0, 24))
    for k, (w, desc, img, mid) in enumerate(shown):
        tile.paste(fit(img, TILE, TALL, (20, 20, 20)), (TILE * (k + 1), 24))
    d = ImageDraw.Draw(tile)
    d.text((4, 3), f"{stem}  |  " + ', '.join(f"{desc} ({mid})" for _, desc, _, mid in shown)[:120],
           fill=(255, 255, 120), font=font)
    tiles.append(tile)
    index.append({'stem': stem, 'descriptors': [e[1] for e in entries], 'native': nat is not None,
                  'portraits': [mid for *_, mid in shown]})

PER = 6
for p in range(0, len(tiles), PER):
    page = tiles[p:p + PER]
    W = max(t.width for t in page)
    sheet = Image.new('RGB', (W, sum(t.height + 6 for t in page)), (0, 0, 0))
    y = 0
    for t in page:
        sheet.paste(t, (0, y))
        y += t.height + 6
    sheet.save(HERE / f'sheets/page_{p // PER:02d}.jpg', quality=85)
(HERE / 'sheets/index.json').write_text(json.dumps(index, indent=1))
print(len(tiles), 'models;', sum(1 for i in index if not i['native']), 'without native;',
      sum(1 for i in index if not i['portraits']), 'without portrait')
