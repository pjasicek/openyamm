"""Read the mounted native faces and check Hesper's door paintings, wall fixtures and ship overgrowth."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
import math
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import yaml


PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
# Kreegfall's dungeon doors (K8's landmark GLBs; the old slice map hh_cinder is retired, lane V-Q): the outside door
# leaf (the face its `evt:thing:` event clicks) shows the whole door picture once; `inside` also checks the dungeon's
# exit face. D01's Crucible mouth is the tiling 128 grate: its leaf shows 2 x 2 whole repeats (256 texels; H-97).
DOORS = {
    'd01': ('thing:lm_ashgate_crucible', 'hh_grate', 256, False),
    'd02': ('thing:lm_ashgate_kennels', 'hh_jawdoor', 256, True),
    'd03': ('thing:lm_derelict', 'hh_hatch', 256, True),
    'd04': ('thing:lm_spawning_pits', 'hh_iris', 256, False),
    'd05': ('thing:lm_hall_of_sins', 'hh_jawdoor', 256, True),
    'd06': ('thing:lm_gullet', 'hh_iris', 256, False),
    'd07': ('thing:lm_fossil_skull', 'hh_jawdoor', 256, False),
}


def native_corners(mesh, face):
    return [(mesh['vertices'][index], u + face['texture_delta_u'], v + face['texture_delta_v'])
            for index, u, v in zip(face['vertices'], face['texture_us'], face['texture_vs'], strict=True)]


def fitted_image(mesh, face, size, physical=None, origin=(0, 0)):
    width, height = size
    corners = [(p, u - origin[0], v - origin[1]) for p, u, v in native_corners(mesh, face)]
    assert {(u, v) for _, u, v in corners} == {(0, 0), (width, 0), (width, height), (0, height)}, corners
    top = [p for p, _, v in corners if v == 0]
    bottom = [p for p, _, v in corners if v == height]
    assert len(top) == len(bottom) == 2 and min(p[2] for p in top) > max(p[2] for p in bottom)
    if physical:
        # Rotating the ship's hatch in whole native units can move a corner by one unit.
        assert abs(math.dist(top[0][:2], top[1][:2]) - physical[0]) <= 1.5, corners
        assert top[0][2] - bottom[0][2] == physical[1], corners


def check_graft(mesh, sectors):
    # Intersect vertical wall edges; adjoining faces may split the same jamb at different heights.
    lines = defaultdict(list)
    rooms = set()
    for face in mesh['faces']:
        key = face['texture']
        if key not in ('hh_graft', 'hh_fleshwl', 'hh_alloywl'):
            continue
        if key == 'hh_graft':
            rooms.add(face['room'])
        columns = defaultdict(list)
        for (x, y, z), u, v in native_corners(mesh, face):
            columns[x, y].append((z, u, v))
        for point, ends in columns.items():
            low, high = min(ends), max(ends)
            if low[0] < high[0]:
                if key != 'hh_graft' and not (low[1] == high[1] and low[2] - high[2] == high[0] - low[0]):
                    continue        # a hull or flesh wall laid at another scale by the seam pass: no graft beside it
                assert low[1] == high[1] and low[2] - high[2] == high[0] - low[0], (key, point)
                # Faces of one plane only: two walls meeting at a room's corner are a structural line.
                lines[face['room'], point, tuple(face['plane_normal'])].append(
                    (key, low[0], high[0], low[1], low[2] + low[0]))

    # The Spine is a tunnel since KD2's revision (no wall panels, so no graft there).
    expected_rooms = {'hold', 'cryo', 'engine', 'junction', 'medbay', 'command'}
    assert rooms == {sectors['room:' + name] for name in expected_rooms}, rooms
    counts = Counter()
    for position, edges in lines.items():
        for a, b in combinations(edges, 2):
            if max(a[1], b[1]) >= min(a[2], b[2]):
                continue
            assert {a[0], b[0]} != {'hh_fleshwl', 'hh_alloywl'}, ('ungrafted seam', position)
            if a[0] != 'hh_graft':
                a, b = b, a
            if a[0] != 'hh_graft':
                continue
            other = b[0]
            period_u = 512 if other == 'hh_graft' else 256
            for difference, period in ((a[3] - b[3], period_u), (a[4] - b[4], 256)):
                assert min(difference % period, -difference % period) <= 1, (position, a, b)
            if other != 'hh_graft':
                # Steel touches the U=0/512 end. Flesh touches the U=256 middle of the two-way atlas.
                end = a[3] - (256 if other == 'hh_fleshwl' else 0)
                assert min(end % 512, -end % 512) <= 1, (position, a, b)
            counts[other] += 1
    assert all(counts[key] for key in ('hh_graft', 'hh_fleshwl', 'hh_alloywl')), counts
    print(f'Derelict: {len(rooms)} overgrown rooms, {sum(counts.values())} coincident vertical edges agree', dict(counts))


def check_cooked_edges(world, cooker):
    with tempfile.TemporaryDirectory() as directory:
        rgba = Path(directory) / 'layer.rgba'
        for label, folder, suffix, scale in [('colour', 'textures_x4', '', 4),
                ('normal and glow', 'surface_materials_x4', '_n', 2),
                ('material and height', 'surface_materials_x4', '_d', 2)]:
            def decode(name):
                file = world / folder / (name + suffix + '.oytex')
                size = subprocess.check_output([cooker, '--preview', file, rgba], text=True)
                width, height = map(int, size.split())
                assert height == 256 * scale and width == (512 if name == 'hh_graft' else 256) * scale
                return np.fromfile(rgba, np.uint8).reshape(height, width, 4)

            hull, flesh, graft, lamp = map(decode, ('hh_alloywl', 'hh_fleshwl', 'hh_graft', 'hh_alloylt'))
            for lo, hi, base in [(0, 16, hull), (240, 272, flesh), (496, 512, hull)]:
                columns = np.arange(lo * scale, hi * scale)
                assert np.array_equal(graft[:, columns], base[:, columns % (256 * scale)]), (label, lo, hi)
            v, u = np.indices(hull.shape[:2]) // scale
            mount = (64 <= u) & (u < 160) & (48 <= v) & (v < 240)
            rim = mount & ((u < 72) | (u >= 152) | (v < 56) | (v >= 232))
            assert np.array_equal(lamp[rim], hull[rim]) and np.any(lamp[mount] != hull[mount]), label
            print(f'Cooked {label}: all three graft joins and the lamp perimeter match their adjoining tiles exactly')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=REPO / 'output/hesper_hive/root')
    parser.add_argument('--studio', type=Path, default=REPO / 'openyamm-studio/build-hesper/oymap')
    parser.add_argument('--cooker', type=Path, default=REPO / 'build/game/openyamm_model_texture_cook')
    args = parser.parse_args()

    def native(filename):
        path = args.root / 'worlds/hesper/maps' / filename
        return json.loads(subprocess.check_output([args.studio, 'export', path]))['map']

    outside = native('hh_kreegfall.odm')
    outer_events = yaml.safe_load((PROJECT / 'maps/kreegfall/ids.lock.yml').read_text())['events']
    for stem, (model, texture, period, inside_too) in DOORS.items():
        locks = yaml.safe_load((PROJECT / 'maps' / stem / 'ids.lock.yml').read_text())
        outer_event = outer_events['evt:' + model]
        leaf, front = next((f, m) for m in outside['bmodels'] if m['name'] == model for f in m['faces']
                           if f['texture'] == texture and f['cog_triggered'] == outer_event)
        # K8's door leaves are drawn at their GLB size; the picture is whole when its corners are the texture's.
        fitted_image(front, leaf, (period, period))
        inside = native('hh_' + stem + '.blv')
        if inside_too:
            event = locks['events']['evt:exit']
            door, = [f for f in inside['faces'] if f['cog_triggered'] == event and f['texture'] == texture]
            shape = {'hh_jawdoor': (256, 256), 'hh_hatch': (192, 256)}.get(texture)
            fitted_image(inside, door, (period, period), shape)
        print(f'{stem}: the door {"faces fit" if inside_too else "leaf fits"} the complete {period} x {period} '
              f'{texture} painting')
        if stem == 'd03':
            # The wall mounts (96 x 192 panels; the spine's lamp columns are blocks, judged by tests/seams_blv.py).
            def width(face):
                xy = [inside['vertices'][i][:2] for i in face['vertices']]
                return max(math.dist(a, b) for a in xy for b in xy)
            lights = [f for f in inside['faces'] if f['texture'] == 'hh_alloylt' and f['plane_normal'][2] == 0
                      and abs(width(f) - 96) <= 1.5]
            assert len(lights) >= 2, len(lights)
            for light in lights:
                # The mount's picture (u 64-160, v 48-240) exactly over the panel; a band line may add corners on
                # its sides.
                corners = native_corners(inside, light)
                assert {u - 64 for _, u, _ in corners} == {0, 96} and min(v for _, _, v in corners) == 48 \
                    and max(v for _, _, v in corners) == 240, corners
                adjoining = {tuple(p): (u % 256, v % 256) for f in inside['faces']
                             if f['room'] == light['room'] and f['texture'] == 'hh_alloywl'
                             for p, u, v in native_corners(inside, f)}
                shared = [(adjoining[tuple(p)], (u % 256, v % 256)) for p, u, v in native_corners(inside, light)
                          if tuple(p) in adjoining]
                assert len(shared) >= 2 and all(a == b for a, b in shared), (light['room'], shared)
            print(f'Derelict: all {len(lights)} 96 x 192 lamp mounts match the hull at every corner they share with it')
            check_graft(inside, locks['sectors'])
    check_cooked_edges(args.root / 'worlds/hesper', args.cooker)


if __name__ == '__main__':
    main()
