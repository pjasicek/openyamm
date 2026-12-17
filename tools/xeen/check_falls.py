#!/usr/bin/env python3
"""Waterfalls of the Xeen outdoor maps (the studio's `kind: waterfall`), as the game reads them (D-251, 2026-12-17).

The X4 falls (pins p088-p090, F103) showed pale panes of water beside the rocks, no cliff and nothing feeding the lip.
Each fall is found in the built map by its sheet (a face that flows down, is let through and is no liquid) and
judged in its own frame (out along the fall from the lip, across to its sides):

  falls.sheet_past_rocks  error  a sheet whose edge, at any height, lies more than COVER (32) past the inner face of
                                 its rock side at that height: on the sheet's plane where the crag crosses it, else
                                 the crag's nearest point (the sheet shows beside or behind the rock). The studio
                                 clamps the sheet to the gap between its rocks (openyamm-studio/core/OutdoorFalls.cpp);
                                 falls with no rock sides (`rocks: false`, the rim falls) have nothing to judge.
  falls.no_source         error  nothing feeds the lip: from the top water's upstream end (`back` up the stream from
                                 the lip) to a cell and a half beyond it there is no water at the lip's level (FED_BELOW
                                 under to FED_ABOVE over it): neither the land's water (a stream, a tarn, their shore
                                 tiles) nor another model's level water, and the top water does not spring from a rock
                                 face (the land right behind its end SPRING over the lip, D3's Wrath Spring). The six rim
                                 falls (D1, D2, D3, D4, X1) pass by their streams, which run on up from under the top
                                 water (shore tiles at the stream's level, D2's 34 over its lip).
  falls.slope_water       error  a water tile of the land within three cells of the sheet whose corners span more
                                 than SLOPE_SPAN (64): the land's water drawn down a slope, a pale pane beside the
                                 falls (X4's tarn over its one-cell step, the cause of p088-p090's panes).

Usage:
  tools/xeen/check_falls.py [--assets ROOT] [--maps xeen_x4,xeen_d3 | (every installed Xeen outdoor map)]
  tools/xeen/check_falls.py --file path/to/xeen_x4.odm

Reads `oymap export` (openyamm-studio/build-xeen/oymap). Exits 1 when any error is found.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OYMAP = ROOT / 'openyamm-studio' / 'build-xeen' / 'oymap'
TILE = 512

FLOW_DOWN = 0x4
FLUID = 0x10
UNTOUCHABLE = 0x20000000

COVER = 32.0         # a sheet's edge may lie this far inside its rock (the rock covers it)
TOLERANCE = 8.0      # the studio rounds the faces' corners to whole units
SAMPLE_STEP = 32.0   # heights sampled down the sheet
LEVEL = 16.0         # a face this near the lip's height is the top water
FED_BELOW = 64.0     # the stream by the top water's upstream end lies at most this under the lip
FED_ABOVE = 48.0     # and at most this over it (a stream's shore tiles stand a little over its water)
FED_REACH = 768.0    # how far beyond the top water's upstream end the stream is looked for
SPRING = 128.0       # land this far over the lip right behind the top water's end: it springs from the rock
BANK_DROP = 64.0     # the banks along the top water lie no lower than this under the lip, behind it
SLOPE_SPAN = 64.0    # a water tile whose corners span more than this is drawn down a slope
SLOPE_REACH = 3      # cells round the sheet judged for sloped water


def run_oymap(args: list[str]) -> None:
    subprocess.run([str(OYMAP)] + args, capture_output=True, text=True, timeout=600, check=False)


def export_map(path: Path, assets: Path, cache: Path) -> dict:
    out = cache / (path.name + '.json')
    if not out.exists() or out.stat().st_mtime < path.stat().st_mtime:
        run_oymap(['export', str(path), '--world', 'xeen', '--assets', str(assets), '--out', str(out)])
    return json.loads(out.read_text())['map']


def tile_flags(terrain: dict, lookup: list[int]) -> list[int]:
    """Each cell's tile flags (terrain_tile_data_2.txt): 0x2 water, 0x100 a shore tile (part water)."""
    rows = [line.split('\t') for line in (ROOT / 'assets_dev' / 'engine' / 'data_tables' / 'terrain_tile_data_2.txt')
            .read_text(encoding='latin-1').splitlines()[1:]]
    flags = {}
    found = []
    for tile in terrain['tile_map']:
        if tile not in flags:
            if tile >= 234:
                index = None
            elif tile >= 90:
                index = lookup[(tile - 90) // 36] + (tile - 90) % 36
            else:
                index = tile
            value = int(rows[index][6], 0) if index is not None and index < len(rows) else 0
            flags[tile] = value
        found.append(flags[tile])
    return found


class Fall:
    """One waterfall model in its own frame: `out` along the fall from the lip, `across` to its right as it falls."""

    def __init__(self, model: dict):
        self.name = model['name']
        vertices = model['vertices']
        faces = model['faces']

        def points(face):
            return [vertices[i] for i in face['vertices']]

        self.sheets = [f for f in faces if f['attributes'] & FLOW_DOWN and f['attributes'] & UNTOUCHABLE
                       and not f['attributes'] & FLUID]
        level = [f for f in faces if f['attributes'] & FLUID]
        top_face = max(self.sheets, key=lambda f: max(p[2] for p in points(f)))
        top_points = sorted(points(top_face), key=lambda p: -p[2])[:2]
        self.lip_z = float(top_points[0][2])
        a, b = top_points
        length = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        self.middle = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        across = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
        along = (-across[1], across[0])
        self.top_water = [f for f in level if all(abs(p[2] - self.lip_z) <= LEVEL for p in points(f))]
        # The way the water falls: away from the top water, else toward the sheet's foot.
        if self.top_water:
            cx = sum(p[0] for f in self.top_water for p in points(f)) / sum(len(f['vertices']) for f in self.top_water)
            cy = sum(p[1] for f in self.top_water for p in points(f)) / sum(len(f['vertices']) for f in self.top_water)
            sign = -1.0 if (cx - self.middle[0]) * along[0] + (cy - self.middle[1]) * along[1] > 0 else 1.0
        else:
            low = min(self.sheets, key=lambda f: min(p[2] for p in points(f)))
            foot = sorted(points(low), key=lambda p: p[2])[:2]
            fx, fy = (foot[0][0] + foot[1][0]) / 2.0, (foot[0][1] + foot[1][1]) / 2.0
            sign = 1.0 if (fx - self.middle[0]) * along[0] + (fy - self.middle[1]) * along[1] >= 0 else -1.0
        self.along = (along[0] * sign, along[1] * sign)
        self.across = (self.along[1], -self.along[0])
        # The free sheet: the lowest sheet face (after a chute, the second).
        free = min(self.sheets, key=lambda f: min(p[2] for p in points(f)))
        self.sheet = [self.frame(p) for p in points(free)]
        self.foot_z = min(p[2] for p in self.sheet)
        self.top_z = max(p[2] for p in self.sheet)
        self.back = -min((self.frame(p)[0] for f in self.top_water for p in points(f)), default=0.0)
        # The crags: triangles that are neither water, the sheet, nor the banks (behind the lip, near its height).
        self.crags = {-1: [], 1: []}
        for face in faces:
            if face['attributes'] & FLUID or face in self.sheets or len(face['vertices']) != 3:
                continue
            framed = [self.frame(p) for p in points(face)]
            if all(p[0] <= 1.0 and p[2] >= self.lip_z - BANK_DROP for p in framed):
                continue
            side = 1 if sum(p[1] for p in framed) >= 0 else -1
            self.crags[side].append(framed)

    def frame(self, p) -> tuple[float, float, float]:
        dx, dy = p[0] - self.middle[0], p[1] - self.middle[1]
        return (dx * self.along[0] + dy * self.along[1], dx * self.across[0] + dy * self.across[1], float(p[2]))

    def world(self, out: float, across: float) -> tuple[float, float]:
        return (self.middle[0] + self.along[0] * out + self.across[0] * across,
                self.middle[1] + self.along[1] * out + self.across[1] * across)

    def sheet_edge(self, side: int, z: float) -> tuple[float, float] | None:
        """(out, |across|) of the sheet's edge on a side at a height."""
        edge = sorted([p for p in self.sheet if (p[1] >= 0) == (side > 0)], key=lambda p: p[2])
        if len(edge) != 2 or not edge[0][2] - 0.5 <= z <= edge[1][2] + 0.5:
            return None
        low, high = edge
        t = (z - low[2]) / (high[2] - low[2]) if high[2] != low[2] else 0.0
        return low[0] + (high[0] - low[0]) * t, abs(low[1] + (high[1] - low[1]) * t)

    def crag_inner(self, side: int, z: float, out: float) -> float | None:
        """The crag's inner face (|across|) at a height: where it crosses the sheet's plane, else its nearest point."""
        segments = []
        for tri in self.crags[side]:
            cut = []
            for i in range(3):
                p, q = tri[i], tri[(i + 1) % 3]
                if (p[2] - z) * (q[2] - z) < 0 or (p[2] == z and q[2] != z):
                    t = (z - p[2]) / (q[2] - p[2])
                    cut.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            if len(cut) >= 2:
                segments.append((cut[0], cut[1]))
        if not segments:
            return None
        crossings = []
        for p, q in segments:
            if (p[0] - out) * (q[0] - out) <= 0 and p[0] != q[0]:
                t = (out - p[0]) / (q[0] - p[0])
                crossings.append(abs(p[1] + (q[1] - p[1]) * t))
        if crossings:
            return min(crossings)
        return min(abs(c[1]) for s in segments for c in s)


fall_sources: list[tuple[str, str, str | None]] = []


def check_map(path: Path, assets: Path, cache: Path) -> list[dict]:
    data = export_map(path, assets, cache)
    stem = path.stem
    findings = []
    terrain = data['terrain']
    side = terrain['width']
    half = side // 2
    heights = [h * terrain['height_scale'] for h in terrain['height_map']]
    flags = tile_flags(terrain, data['tile_set_lookup'])
    wet = [bool(f & 2) and not f & 0x100 for f in flags]
    watery = [bool(f & 2) or bool(f & 0x100) for f in flags]
    level_faces = []
    for model in data['bmodels']:
        for face in model['faces']:
            if face['attributes'] & FLUID:
                pts = [model['vertices'][i] for i in face['vertices']]
                level_faces.append((model['name'], pts))

    def node(c, r):
        return heights[r * side + c]

    def ground(x, y):
        """The land's height on the game's triangles."""
        gx, gy = x / TILE + half, half - y / TILE
        c, r = int(math.floor(gx)), int(math.floor(gy))
        if not (0 <= c < side - 1 and 0 <= r < side - 1):
            return None
        fx, fy = gx - c, gy - r
        z00, z10, z01, z11 = node(c, r), node(c + 1, r), node(c, r + 1), node(c + 1, r + 1)
        if fx >= fy:
            return z00 + (z10 - z00) * fx + (z11 - z10) * fy
        return z00 + (z11 - z01) * fx + (z01 - z00) * fy

    def cell_at(x, y):
        c, r = int(math.floor(x / TILE + half)), int(math.floor(half - y / TILE))
        if 0 <= c < side - 1 and 0 <= r < side - 1:
            return c, r
        return None

    def inside(pts, x, y):
        hit = False
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            if (a[1] > y) != (b[1] > y) and x < a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]):
                hit = not hit
        return hit

    for model in data['bmodels']:
        if not any(f['attributes'] & FLOW_DOWN and f['attributes'] & UNTOUCHABLE and not f['attributes'] & FLUID
                   for f in model['faces']):
            continue
        fall = Fall(model)
        where = [round(fall.middle[0]), round(fall.middle[1]), round(fall.lip_z)]

        def add(check, text):
            findings.append({'map': stem, 'level': 'error', 'check': check, 'fall': fall.name, 'at': where,
                             'text': f'{fall.name}: {text}'})

        # falls.sheet_past_rocks
        for s in (-1, 1):
            if not fall.crags[s] and not fall.crags[-s]:
                continue
            worst = None
            z = fall.foot_z
            while z <= fall.top_z + 0.5:
                edge = fall.sheet_edge(s, min(z, fall.top_z))
                inner = fall.crag_inner(s, min(z, fall.top_z), edge[0]) if edge else None
                if edge and inner is not None:
                    excess = edge[1] - inner - COVER
                    if excess > TOLERANCE and (worst is None or excess > worst[0]):
                        worst = (excess, z, edge[1], inner)
                z += SAMPLE_STEP
            if worst:
                add('falls.sheet_past_rocks', f"the sheet's {'right' if s > 0 else 'left'} edge lies {worst[0]:.0f} "
                    f'past its rock at z {worst[1]:.0f} (edge {worst[2]:.0f} from the middle, the rock\'s inner face '
                    f'{worst[3]:.0f}, cover {COVER:.0f}): it shows beside the rock')

        # falls.no_source
        if not fall.top_water:
            add('falls.no_source', 'no top water at the lip: nothing feeds the falls')
        else:
            fed = None
            width = max(abs(p[1]) for p in fall.sheet if abs(p[2] - fall.top_z) < 1.0)
            out = -fall.back - FED_REACH
            while out <= -fall.back + 256.0 and not fed:
                for across in (0.0, -width * 0.5, width * 0.5):
                    x, y = fall.world(out, across)
                    cell = cell_at(x, y)
                    if cell and watery[cell[1] * side + cell[0]]:
                        corners = [node(cell[0] + i, cell[1] + j) for i in (0, 1) for j in (0, 1)]
                        if fall.lip_z - FED_BELOW <= min(corners) <= fall.lip_z + FED_ABOVE:
                            fed = 'stream'
                out += 128.0
            for out in (-fall.back - 64.0, -fall.back - 160.0):
                x, y = fall.world(out, 0.0)
                if not fed and ground(x, y) is not None and ground(x, y) >= fall.lip_z + SPRING:
                    fed = 'spring'
            for out in (-fall.back + 32.0, -fall.back + 128.0, -fall.back + 256.0):
                for across in (0.0, -width * 0.5, width * 0.5):
                    x, y = fall.world(out, across)
                    for name, pts in level_faces:
                        if name == fall.name:
                            continue
                        zs = [p[2] for p in pts]
                        if (max(zs) - min(zs) <= 4 and fall.lip_z - FED_BELOW <= zs[0] <= fall.lip_z + FED_ABOVE
                                and inside(pts, x, y)):
                            fed = 'water'
            fall_sources.append((stem, fall.name, fed))
            if not fed:
                add('falls.no_source', f'the top water ends {fall.back:.0f} up from the lip on no water at the lip\'s '
                    f'level ({fall.lip_z:.0f}): nothing feeds the falls')

        # falls.slope_water
        foot_out = max(p[0] for p in fall.sheet)
        reach = max(abs(p[1]) for p in fall.sheet) + SLOPE_REACH * TILE
        sloped = []
        for r in range(side - 1):
            for c in range(side - 1):
                if not wet[r * side + c]:
                    continue
                x, y = (c + 0.5 - half) * TILE, (half - r - 0.5) * TILE
                out, across, _ = fall.frame((x, y, 0))
                if not (-SLOPE_REACH * TILE <= out <= foot_out + SLOPE_REACH * TILE and abs(across) <= reach):
                    continue
                corners = [node(c + i, r + j) for i in (0, 1) for j in (0, 1)]
                if max(corners) - min(corners) > SLOPE_SPAN:
                    sloped.append((c, r, min(corners), max(corners)))
        if sloped:
            cells = ', '.join(f'[{c}, {r}] {lo}-{hi}' for c, r, lo, hi in sloped[:6])
            add('falls.slope_water', f'{len(sloped)} water tiles of the land beside it run down a slope (corners '
                f'spanning more than {SLOPE_SPAN:.0f}), drawn as pale panes: {cells}'
                + (' ...' if len(sloped) > 6 else ''))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--assets', default=str(ROOT / 'assets_dev'))
    parser.add_argument('--maps', default='', help='comma-separated stems (default: every installed Xeen outdoor map)')
    parser.add_argument('--file', default='', help='one built .odm instead of installed stems')
    parser.add_argument('--cache', default=str(ROOT / 'output' / 'xeen_fb' / 'falls_cache'))
    args = parser.parse_args()

    assets = Path(args.assets)
    cache = Path(args.cache)
    cache.mkdir(parents=True, exist_ok=True)
    maps_dir = assets / 'worlds' / 'xeen' / 'maps'
    if args.file:
        paths = [Path(args.file)]
    elif args.maps:
        paths = [maps_dir / (stem.strip() + '.odm') for stem in args.maps.split(',') if stem.strip()]
    else:
        paths = sorted(maps_dir.glob('xeen_*.odm'))

    findings = []
    falls = 0
    for path in paths:
        if not path.exists():
            print(f'error   missing           {path}')
            return 1
        found = check_map(path, assets, cache)
        findings.extend(found)
    for path in paths:
        data = json.loads((cache / (path.name + '.json')).read_text())['map']
        falls += sum(1 for m in data['bmodels'] if any(
            f['attributes'] & FLOW_DOWN and f['attributes'] & UNTOUCHABLE and not f['attributes'] & FLUID
            for f in m['faces']))
    for finding in findings:
        print(f"{finding['level']:7s} {finding['check']:23s} {Path(finding['map']).stem:12s} {finding['at']}  "
              f"{finding['text']}")
    print('fed: ' + ', '.join(f'{stem} {name} {how or "nothing"}' for stem, name, how in fall_sources))
    print(f'check_falls: {len(paths)} maps, {falls} falls, {len(findings)} errors')
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())
