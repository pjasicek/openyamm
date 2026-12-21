#!/usr/bin/env python3
"""F95 (the player's pin 2026-11-30, FD-02 p1 "the dungeon is so bright"): rooms whose baked light sits on the bake's
ceiling and loses the texture's colour.

    python3 tools/xeen/check_bake_glare.py [stem ...] [--assets ROOT] [--lighting-dir DIR] [--verbose] [--check]
        (default: every installed xeen_*.blv with a lighting sidecar; --check exits 1 on a room over the limit)

A Xeen bake profile limits the map's mean (rendered_limit `mean` at most 90, D-100; under 90 only where this check or
a pin shows a room on the ceiling, today FD-02 and XD-15 at 80, D-236) and caps each texel's light per channel so
that the texture's mean colour times it stays at or under `ceiling` (0.85): tools/lighting/bake_indoor.py,
docs/INDOOR_BAKED_LIGHTING.md "Rendered limit". The mean is the whole map's, so a room with more light than the
rest of its map (a small hall with three lamps, a library under two shafts of daylight) stays far over the ceiling
after the map's exposure scale, and there the cap is all that is left of the light: red and green of a warm stone both
drawn at the ceiling, its blue under it. The Southern Sphinx's sandstone (texture mean 191/162/106) drew at
216/216/85 in its entrance hall, its library, both galleries and the stair: plain yellow, no shading, before any torch.
`tools/lighting/indoor_bake_brightness.py` did not see it: the map's mean was 90 as asked and its clipped share counts
texels at 1.0, which the ceiling never lets through.

Measured as that tool measures (each lightmapped face sampled by area: the texture's mean sRGB colour times its
lightmap, clamped at 1), per sector:
- **blown**: the share of the sector's lightmapped area where the texture's strongest channel sits at the ceiling
  (within EDGE) and its second channel is drawn nearer to it than in the texture's own colour (by PAST, 5 %): paler
  and yellower than white light would draw it, which no lamp does and only the cap can. Only textures with a hue
  count (their two strongest channels at least HUE, 10 %, apart): white marble, ice and snow at the ceiling are
  their own colour.
- `bake.blown` (error): a sector holding at least AREA of the map's lightmapped area whose blown share is over LIMIT.
Fix in the map: less light in that room (fewer or smaller lights in the generator, a rebuild) or on the whole map (the
profile's `rendered_limit.mean`, `direct_scale`, `bounce_scale`: a re-bake; `bake_indoor.py --recompose` tries a
profile in seconds from the saved passes). Deliberate bright places are kept with a reason in
`tools/xeen/check_bake_glare.yml` (`{map, sector_at: [x, y, z], reason}`: a point inside the sector's bounds; its
`pending` lines name an owner and do not fail the gate).
Gate in tools/xeen/regressions.sh.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools' / 'lighting')]
import indoor_bake_brightness as brightness  # noqa: E402
from tools.mm_export.map_export import parse_blv_file  # noqa: E402
from bake_assets import bake_texture_paths, liquid_face_colours  # noqa: E402

KEPT = ROOT / 'tools' / 'xeen' / 'check_bake_glare.yml'
EDGE = 0.02      # a channel within this of the ceiling is at it
HUE = 1.10       # the texture's two strongest channels this far apart: it has a hue the cap can change
PAST = 1.05      # the second channel drawn this much nearer the first than the texture's own colour has it
LIMIT = 15.0     # % of a sector's lightmapped area
AREA = 1.0       # % of the map's lightmapped area a sector must hold to count


def measure(assets, stem, texture_paths, liquids, lighting_dir=None):
    maps = assets / 'worlds' / 'xeen' / 'maps'
    source = (lighting_dir or maps)
    recipe = json.loads((source / f'{stem}.bake.json').read_text())
    ceiling = (recipe['profile'].get('rendered_limit') or {}).get('ceiling') or 1.0
    pages, lit = brightness.read_lighting(source / f'{stem}.lighting')
    blv = parse_blv_file(maps / f'{stem}.blv')['payload']
    vertices = np.array([[v['x'], v['y'], v['z']] for v in blv['vertices']], float)
    rng = np.random.default_rng(1)
    drawn, weights, sectors, blown_ok = [], [], [], []
    bounds = {}
    for face, entry in zip(blv['faces'], lit):
        if entry is None or face['is_portal']:
            continue
        name = face['texture_name'].lower()
        if name in texture_paths:
            colour = brightness.texture_colour(texture_paths[name])
        elif name in liquids:
            colour = np.clip(np.array(liquids[name], float), 0, 1) ** (1 / 2.2)
        else:
            continue
        page, u_axis, v_axis = entry
        points = vertices[face['vertex_indices'][:face['vertex_per_face_count']]]
        samples, w = brightness.face_samples(points, rng)
        if not len(w):
            continue
        height, width, _ = pages[page].shape
        x = np.clip(((samples @ u_axis[:3] + u_axis[3]) * width).astype(int), 0, width - 1)
        y = np.clip(((samples @ v_axis[:3] + v_axis[3]) * height).astype(int), 0, height - 1)
        rendered = np.minimum(colour * pages[page][y, x], 1.0)
        # the texture's strongest channel at the ceiling and its second drawn nearer to it than the texture's own
        # colour has it: paler than under white light, which only the cap does
        order = np.argsort(-colour)
        first, second = int(order[0]), int(order[1])
        blown = np.zeros(len(w), bool)
        if colour[first] >= HUE * max(float(colour[second]), 1e-3):
            own = float(colour[second] / colour[first])
            blown = (rendered[:, first] >= ceiling - EDGE) & (rendered[:, second] >= rendered[:, first] * own * PAST)
        sector = int(face['room_number'])
        drawn.append(rendered)
        weights.append(w)
        sectors.append(np.full(len(w), sector))
        blown_ok.append(blown)
        lo, hi = bounds.setdefault(sector, [points.min(0), points.max(0)])
        bounds[sector] = [np.minimum(lo, points.min(0)), np.maximum(hi, points.max(0))]
    drawn, weights = np.vstack(drawn), np.concatenate(weights)
    sectors, blown = np.concatenate(sectors), np.concatenate(blown_ok)
    total = weights.sum()
    rows = []
    for sector in np.unique(sectors):
        sel = sectors == sector
        area = weights[sel].sum()
        rows.append({'sector': int(sector), 'blown': float(weights[sel & blown].sum() / area * 100),
                     'area': float(area / total * 100),
                     'min': [float(c) for c in bounds[int(sector)][0]], 'max': [float(c) for c in bounds[int(sector)][1]]})
    rows.sort(key=lambda r: -r['blown'])
    return {'mean': float(np.average(drawn @ brightness.LUMA, weights=weights) * 255),
            'blown': float(weights[blown].sum() / total * 100), 'ceiling': ceiling, 'sectors': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('stems', nargs='*')
    parser.add_argument('--assets', type=Path, default=ROOT / 'assets_dev')
    parser.add_argument('--lighting-dir', type=Path, help='read <stem>.lighting and .bake.json from here (a scratch bake)')
    parser.add_argument('--verbose', action='store_true', help='every sector with a blown share')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--json')
    args = parser.parse_args()
    assets = args.assets.resolve()
    maps = assets / 'worlds' / 'xeen' / 'maps'
    stems = args.stems or sorted(p.stem for p in maps.glob('xeen_*.lighting') if p.with_suffix('.blv').exists())
    # a scratch root (a hard-link copy of assets_dev) has no assets_source beside it: the repository's is named
    sources = [] if (assets.parent / 'assets_source').is_dir() else [ROOT / 'assets_source']
    texture_paths, _ = bake_texture_paths(assets, 'xeen', sources)
    liquids, _ = liquid_face_colours(assets, 'xeen')
    lines = (yaml.safe_load(KEPT.read_text()) or {}) if KEPT.exists() else {}
    kept = list(lines.get('kept') or []) + [dict(line, pending=True) for line in lines.get('pending') or []]
    used = set()
    errors = pending = 0
    report = {}
    print('map\tmean\tblown%\trooms over the limit (sector: blown % of its area / its share of the map)')
    for stem in stems:
        if not ((args.lighting_dir or maps) / f'{stem}.lighting').exists():
            continue
        r = measure(assets, stem, texture_paths, liquids, args.lighting_dir)
        report[stem] = r
        over, kept_here = [], []
        for row in r['sectors']:
            if row['blown'] <= LIMIT or row['area'] < AREA:
                continue
            line = next((i for i, k in enumerate(kept) if k.get('map') == stem
                         and all(row['min'][c] - 1 <= k['sector_at'][c] <= row['max'][c] + 1 for c in range(3))), None)
            if line is None:
                over.append(row)
            else:
                used.add(line)
                row['how'] = 'PENDING(' + kept[line].get('owner', '?') + ')' if kept[line].get('pending') else 'KEPT'
                pending += bool(kept[line].get('pending'))
                kept_here.append(row)
        errors += len(over)
        text = ' '.join(f"s{row['sector']} {row['blown']:.0f}%/{row['area']:.1f}%" for row in over)
        text += ''.join(f" {row['how']} s{row['sector']} {row['blown']:.0f}%" for row in kept_here)
        print(f"{stem}\t{r['mean']:.0f}\t{r['blown']:.1f}\t{text}")
        for row in over:
            centre = [round((row['min'][c] + row['max'][c]) / 2) for c in range(3)]
            print(f"  bake.blown {stem} sector {row['sector']} (bounds {[round(c) for c in row['min']]} to "
                  f"{[round(c) for c in row['max']]}, middle {centre}): {row['blown']:.0f} % of its lit area at the "
                  f"ceiling {r['ceiling']} with its texture's hue lost")
        if args.verbose:
            for row in r['sectors']:
                if row['blown'] > 1:
                    print(f"    s{row['sector']}\t{row['blown']:.0f}%\tarea {row['area']:.1f}%")
    for index, line in enumerate(kept):
        if index not in used and line.get('map') in stems:
            print(f"note: kept line matches nothing now: {line.get('map')} at {line.get('sector_at')}")
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1))
    print(f'{len(report)} maps, {errors} room(s) over {LIMIT:.0f} % blown, {pending} pending with their owners')
    return 1 if args.check and errors else 0


if __name__ == '__main__':
    sys.exit(main())
