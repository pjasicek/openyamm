#!/usr/bin/env python3
"""Black open faces of an outdoor lighting bake: BModel faces open to the sky whose baked light is mostly black.

A face under a roof or inside a building is dark by right. One that sees the sky and still reads black from its
lightmap is a bake fault: pin 100 (MM8 out06, Mystical Mayhem), a 45-degree plinth strip whose chart no texel centre
fell inside, so Cycles baked none of its texels. The producer (bake_outdoor.py) writes these faces into report.json
(`black_open_faces`) and warns in its log; this script lists them for installed bakes:

    tools/lighting/black_faces.py                       # every installed MM6-MM8 outdoor bake
    tools/lighting/black_faces.py --map mm8/out06.odm   # one map
    tools/lighting/black_faces.py --json report.json    # also write the lists

It exits 1 while any map has such a face. A face is sampled as the game samples it (bilinear, at points inside its
triangles), sun plus sky; it counts when more than BLACK_SHARE of it is darker than BLACK and more than OPEN_SKY of
the rays from its middle into its front reach the sky: going up, with no BModel face and no terrain (the native
heights, bilinear) in the way. Faces of the scene's thin destructibles and faces hidden at load are left out.
"""
import argparse
import json
from pathlib import Path
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Sun plus sky light (the three channels summed) under which a sample is black.
BLACK = 0.01
# Share of a face's samples that must be black, and share of its rays that must reach the sky, for it to count.
BLACK_SHARE = 0.5
OPEN_SKY = 0.25
# Rays from a face's middle: this many over its front hemisphere, from this far off its plane.
RAY_COUNT = 32
RAY_OFFSET = 1.0
# Occluders farther than this from a ray's origin (each way) are left out.
RAY_REACH = 8192.0
INVISIBLE = 0x2000
# A texture this dark (mean linear-ish RGB in 0-1 over its opaque texels; MM8's solid01, the black of a doorway or a
# dungeon mouth) shows no light: its faces are not checked.
DARK_TEXTURE = 0.02
# Barycentric sample points strictly inside a triangle (bake_geometry.TRIANGLE_SAMPLES).
TRIANGLE_SAMPLES = ((1 / 3, 1 / 3, 1 / 3), (2 / 3, 1 / 6, 1 / 6), (1 / 6, 2 / 3, 1 / 6), (1 / 6, 1 / 6, 2 / 3),
                    (1 / 2, 1 / 2 - 1 / 12, 1 / 12), (1 / 12, 1 / 2, 1 / 2 - 1 / 12), (1 / 2 - 1 / 12, 1 / 12, 1 / 2))


def hemisphere_directions(count=RAY_COUNT):
    """Fixed, evenly spread unit directions over the +Z hemisphere, cosine-weighted (rows of a (count, 3) array)."""
    index = np.arange(count) + 0.5
    radius = np.sqrt(index / count)
    angle = index * np.pi * (3 - np.sqrt(5))
    return np.stack([radius * np.cos(angle), radius * np.sin(angle), np.sqrt(1 - radius ** 2)], axis=1)


def oriented_directions(normal, base):
    """The +Z hemisphere directions ``base`` turned to the hemisphere around ``normal``."""
    normal = np.asarray(normal, dtype=np.float64)
    normal = normal / np.linalg.norm(normal)
    helper = np.array((1.0, 0.0, 0.0)) if abs(normal[0]) < 0.9 else np.array((0.0, 1.0, 0.0))
    tangent = np.cross(helper, normal)
    tangent /= np.linalg.norm(tangent)
    bitangent = np.cross(normal, tangent)
    return base[:, :1] * tangent + base[:, 1:2] * bitangent + base[:, 2:3] * normal


def fan_triangles(points):
    """A face's native fan from its first corner, as corner index triples."""
    return [(0, index, index + 1) for index in range(1, len(points) - 1)]


def standing_triangles(bmodels, skip=()):
    """The fan triangles of every face standing at load (not invisible, three corners or more) as a (n, 3, 3) array:
    what blocks a face's view of the sky. ``skip``: (model, face) pairs left out."""
    triangles = []
    for model_index, model in enumerate(bmodels):
        for face_index, face in enumerate(model['faces']):
            if face['attributes'] & INVISIBLE or len(face['vertex_indices']) < 3 or (model_index, face_index) in skip:
                continue
            points = [tuple(model['vertices'][i][k] for k in 'xyz') for i in face['vertex_indices']]
            triangles.extend([points[a], points[b], points[c]] for a, b, c in fan_triangles(points))
    return np.array(triangles, dtype=np.float64).reshape(-1, 3, 3)


class Occluders:
    """Ray tests against triangles (Moller-Trumbore), the ones near a ray's origin only, and the native terrain
    (heights: the ODM's height map, side x side samples, 512 units apart, 32 units a step; None: no terrain)."""

    def __init__(self, triangles, heights=None):
        self.heights = None
        if heights is not None:
            side = int(round(len(heights) ** 0.5))
            self.heights = np.asarray(heights, dtype=np.float64).reshape(side, side) * 32
        self.v0 = triangles[:, 0]
        self.e1 = triangles[:, 1] - self.v0
        self.e2 = triangles[:, 2] - self.v0
        self.low = triangles.min(axis=1)
        self.high = triangles.max(axis=1)

    def under_terrain(self, origin, directions, step=32.0):
        """Per direction, whether the ray from origin dips under the terrain (bilinear between the native heights)
        within RAY_REACH."""
        if self.heights is None:
            return np.zeros(len(directions), dtype=bool)
        side = self.heights.shape[0]
        half = side // 2
        distances = np.arange(step, RAY_REACH, step)
        points = origin[None, None, :] + directions[:, None, :] * distances[None, :, None]
        gx = np.clip(points[..., 0] / 512 + half, 0, side - 1.001)
        gy = np.clip(half - points[..., 1] / 512, 0, side - 1.001)
        x0, y0 = np.floor(gx).astype(int), np.floor(gy).astype(int)
        fx, fy = gx - x0, gy - y0
        h = self.heights
        ground = (h[y0, x0] * (1 - fx) * (1 - fy) + h[y0, x0 + 1] * fx * (1 - fy)
                  + h[y0 + 1, x0] * (1 - fx) * fy + h[y0 + 1, x0 + 1] * fx * fy)
        return (points[..., 2] < ground - 1.0).any(axis=1)

    def blocked(self, origin, directions):
        """Per direction, whether a triangle within RAY_REACH lies along the ray from origin, or the terrain."""
        return self.blocked_by_faces(origin, directions) | self.under_terrain(origin, directions)

    def blocked_by_faces(self, origin, directions):
        """Per direction, whether a triangle within RAY_REACH lies along the ray from origin."""
        near = np.all((self.high > origin - RAY_REACH) & (self.low < origin + RAY_REACH), axis=1)
        if not near.any():
            return np.zeros(len(directions), dtype=bool)
        v0, e1, e2 = self.v0[near], self.e1[near], self.e2[near]
        d = directions[:, None, :]
        p = np.cross(d, e2[None])
        det = (e1[None] * p).sum(axis=2)
        with np.errstate(divide='ignore', invalid='ignore'):
            inverse = 1.0 / det
            s = origin - v0
            u = (s[None] * p).sum(axis=2) * inverse
            q = np.cross(s, e1)
            v = (d * q[None]).sum(axis=2) * inverse
            t = (e2 * q).sum(axis=1)[None] * inverse
            hit = (np.abs(det) > 1e-9) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-3)
        return hit.any(axis=1)


def bilinear(light, x, y):
    """The light page (height, width) read as the game reads it: bilinear between texel centres, clamped at the
    edges; x, y in texels (u * width, v * height)."""
    height, width = light.shape
    x = np.clip(np.asarray(x, dtype=np.float64) - 0.5, 0, width - 1)
    y = np.clip(np.asarray(y, dtype=np.float64) - 0.5, 0, height - 1)
    x0 = np.minimum(np.floor(x).astype(int), width - 2) if width > 1 else np.zeros_like(x, dtype=int)
    y0 = np.minimum(np.floor(y).astype(int), height - 2) if height > 1 else np.zeros_like(y, dtype=int)
    fx, fy = x - x0, y - y0
    x1, y1 = np.minimum(x0 + 1, width - 1), np.minimum(y0 + 1, height - 1)
    top = light[y0, x0] * (1 - fx) + light[y0, x1] * fx
    bottom = light[y1, x0] * (1 - fx) + light[y1, x1] * fx
    return top * (1 - fy) + bottom * fy


def black_share(light, uvs, points):
    """The share of a face (by area) whose light reads black: samples inside each fan triangle with area."""
    height, width = light.shape
    texels = np.array([(u * width, v * height) for u, v in uvs], dtype=np.float64)
    world = np.asarray(points, dtype=np.float64)
    black = total = 0.0
    for a, b, c in fan_triangles(points):
        area = 0.5 * np.linalg.norm(np.cross(world[b] - world[a], world[c] - world[a]))
        if area <= 0:
            continue
        weights = np.array(TRIANGLE_SAMPLES)
        samples = weights @ texels[[a, b, c]]
        values = bilinear(light, samples[:, 0], samples[:, 1])
        black += area * float((values < BLACK).mean())
        total += area
    return black / total if total else 0.0


def face_middle(points):
    """The area-weighted centre of a face's fan triangles and its unit normal (Newell), or None if it has no area."""
    world = np.asarray(points, dtype=np.float64)
    normal = np.zeros(3)
    for index in range(len(world)):
        current, following = world[index], world[(index + 1) % len(world)]
        normal += np.cross(current, following)
    length = np.linalg.norm(normal)
    if length < 1e-6:
        return None
    centre = np.zeros(3)
    total = 0.0
    for a, b, c in fan_triangles(points):
        area = 0.5 * np.linalg.norm(np.cross(world[b] - world[a], world[c] - world[a]))
        centre += area * (world[a] + world[b] + world[c]) / 3
        total += area
    return (centre / total if total else world.mean(axis=0)), normal / length


def open_sky_share(occluders, points, base=None):
    """The share of the rays from a face's middle into its front that go up without meeting a BModel face."""
    middle = face_middle(points)
    if middle is None:
        return 0.0
    centre, normal = middle
    directions = oriented_directions(normal, hemisphere_directions() if base is None else base)
    up = directions[:, 2] > 0
    if not up.any():
        return 0.0
    blocked = occluders.blocked(centre + normal * RAY_OFFSET, directions[up])
    return float((~blocked).sum()) / len(directions)


def texture_darkness(pixels):
    """The mean RGB (0-1) of an image's opaque texels ((height, width, 3 or 4) floats in 0-1; MM magenta is a cut-out)."""
    pixels = np.asarray(pixels, dtype=np.float64).reshape(-1, pixels.shape[-1])
    rgb = pixels[:, :3]
    cutout = (rgb[:, 0] >= 248 / 255) & (rgb[:, 1] <= 8 / 255) & (rgb[:, 2] >= 248 / 255)
    if pixels.shape[1] > 3:
        cutout |= pixels[:, 3] < 0.5
    opaque = rgb[~cutout]
    return float(opaque.mean()) if len(opaque) else 1.0


def black_open_faces(faces, lights, occluders, dark_textures=()):
    """faces: (model, face, points, uvs, page, texture) of the lightmapped faces; lights: page -> (height, width) sun
    plus sky (channels summed); occluders: Occluders; dark_textures: lower-case names of textures that show no light
    (texture_darkness under DARK_TEXTURE). Returns the black open faces, darkest-and-most-open first, as dicts."""
    base = hemisphere_directions()
    found = []
    for model, face, points, uvs, page, texture in faces:
        light = lights.get(page)
        if light is None or len(points) < 3 or texture.lower() in dark_textures:
            continue
        share = black_share(light, uvs, points)
        if share <= BLACK_SHARE:
            continue
        sky = open_sky_share(occluders, points, base)
        if sky > OPEN_SKY:
            found.append({'model': model, 'face': face, 'black_share': round(float(share), 3), 'open_sky': round(sky, 3)})
    found.sort(key=lambda entry: (-entry['black_share'] * entry['open_sky'], entry['model'], entry['face']))
    return found


def rle_decode(buffer, count):
    """The BGRM texels of a page payload (FORMAT.md, version-3 spans) as a (count, 4) uint8 array."""
    texels = np.empty((count, 4), dtype=np.uint8)
    index = position = 0
    while position < len(buffer):
        tag = buffer[position]
        position += 1
        run = (tag & 127) + 1
        if tag & 128:
            texels[index:index + run] = np.frombuffer(buffer[position:position + 4], dtype=np.uint8)
            position += 4
        else:
            texels[index:index + run] = np.frombuffer(buffer[position:position + 4 * run], dtype=np.uint8).reshape(-1, 4)
            position += 4 * run
        index += run
    if index != count:
        raise ValueError('Lighting page payload does not match its size')
    return texels


def read_lighting(data):
    """An installed paired sun/sky bake: (pages as linear RGB (height, width, 3) arrays, {(model, face): (page, first
    lighting vertex)} of its lightmapped faces, the vertex records' offset)."""
    if data[:8] != b'OYMLIT1\0' or not struct.unpack_from('<I', data, 76)[0] & 1:
        raise ValueError('Not a paired sun/sky outdoor lighting bake')
    page_count, face_count = struct.unpack_from('<II', data, 32)
    page_offset, face_offset, vertex_offset = struct.unpack_from('<3I', data, 48)
    pages = []
    for index in range(page_count):
        width, height, offset, length = struct.unpack_from('<4I', data, page_offset + 16 * index)
        texels = rle_decode(data[offset:offset + length], width * height).reshape(height, width, 4)
        texels = texels.astype(np.float32) / 255
        pages.append(texels[:, :, [2, 1, 0]] * texels[:, :, 3:4] * 4)
    faces = {}
    for index in range(face_count):
        _, model, face, page, flags, first = struct.unpack_from('<QIIHHI', data, face_offset + 24 * index)
        if flags & 1 and page != 0xffff:
            faces[(model, face)] = (page, first)
    return pages, faces, vertex_offset


def scene_overrides(native, scene):
    """The scene's interactive_faces attribute overrides applied to the native map, as the producer applies them;
    returns the (model, face) pairs of thin destructibles (lit, but they cast nothing)."""
    import land_shade
    for override in (scene.get('bmodel_faces') or {}).get('interactive_faces', []):
        native['bmodels'][override['bmodel_index']]['faces'][override['face_index']]['attributes'] = \
            override['legacy_attributes']
    return land_shade.destructible_runs(native['bmodels'], scene.get('destructibles') or [])[1]


def check_map(assets, world, map_name):
    """The black open faces of an installed bake, with the model names."""
    sys.path.insert(0, str(ROOT / 'tools/mm_export'))
    from map_export import parse_odm_file
    import yaml
    source = assets / 'worlds' / world / 'maps' / map_name
    native = parse_odm_file(source)['payload']
    scene_path = source.with_suffix('.scene.yml')
    scene = yaml.safe_load(scene_path.read_text()) if scene_path.exists() else {}
    thin = scene_overrides(native, scene or {})
    data = source.with_suffix('.lighting').read_bytes()
    pages, faces, vertex_offset = read_lighting(data)
    lights = {}
    entries = []
    for (model, face), (page, first) in faces.items():
        record = native['bmodels'][model]['faces'][face]
        if record['attributes'] & INVISIBLE or (model, face) in thin:
            continue
        if page not in lights:
            lights[page] = (pages[page] + pages[page + 1]).sum(axis=2)
        points = [tuple(native['bmodels'][model]['vertices'][i][k] for k in 'xyz') for i in record['vertex_indices']]
        uvs = [struct.unpack_from('<ff', data, vertex_offset + 12 * (first + k)) for k in range(len(points))]
        entries.append((model, face, points, uvs, page, record['texture_name']))
    found = black_open_faces(entries, lights,
                             Occluders(standing_triangles(native['bmodels'], thin), native['height_map']),
                             dark_texture_names(assets, world, {entry[5].lower() for entry in entries}))
    for entry in found:
        model = native['bmodels'][entry['model']]
        entry['name'] = model['name']
        entry['texture'] = model['faces'][entry['face']]['texture_name']
    return found


def dark_texture_names(assets, world, names):
    """Of the face texture names, those whose image (as the producer resolves it) is darker than DARK_TEXTURE."""
    from bake_assets import bake_texture_paths
    from PIL import Image
    paths = bake_texture_paths(assets, world)[0]
    dark = set()
    for name in names:
        path = paths.get(name)
        if path is None:
            continue
        with Image.open(path) as image:
            pixels = np.asarray(image.convert('RGBA'), dtype=np.float64) / 255
        if texture_darkness(pixels) < DARK_TEXTURE:
            dark.add(name)
    return dark


def installed_maps(assets, worlds=('mm6', 'mm7', 'mm8')):
    for world in worlds:
        for path in sorted((assets / 'worlds' / world / 'maps').glob('*.lighting')):
            if path.with_suffix('.odm').exists():
                yield world, path.with_suffix('.odm').name


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--assets', type=Path, default=ROOT / 'assets_dev')
    parser.add_argument('--map', action='append', help='world/map.odm (repeatable); default: every MM6-MM8 bake')
    parser.add_argument('--json', type=Path, help='write {world/map: [faces]} here')
    parser.add_argument('--verbose', action='store_true', help='list each face')
    args = parser.parse_args()
    maps = [tuple(entry.split('/', 1)) for entry in args.map] if args.map else list(installed_maps(args.assets))
    results = {}
    for world, map_name in maps:
        found = check_map(args.assets, world, map_name)
        results[f'{world}/{map_name}'] = found
        print(f'{world}/{map_name}: {len(found)} black open faces', flush=True)
        if args.verbose:
            for entry in found:
                print('   ', entry)
    if args.json:
        args.json.write_text(json.dumps(results, indent=2) + '\n')
    flagged = [name for name, found in results.items() if found]
    print('FLAGGED', len(flagged), 'of', len(results), flagged)
    return 1 if flagged else 0


if __name__ == '__main__':
    sys.exit(main())
