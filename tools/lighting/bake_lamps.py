#!/usr/bin/env python3
"""The lamps of an outdoor lighting bake (<map>.lamps beside <map>.lighting, baked_outdoors/FORMAT.md): the decoration
lights that never change, summed for every lightmap texel so that the terrain and the buildings take them from their
lightmaps instead of looping over them as dynamic lights.

The sum is the one the shaders made of those lights while they were dynamic: each light's surface light times
(1 - d^2 / r^2)^2, with no surface angle and no shadows, so the ground keeps its look (without the flicker). The lights
come from the game (openyamm --headless-export-decoration-lights), at the mean of their flicker. Left out, to stay
dynamic lights: a decoration that starts hidden or that the map's script hides or changes (bake_decorations.py
changing_models), and a light too small for the lamp pages' texels (MIN_RADIUS_TEXELS).

The lamps are a file of their own, so the bake itself (sun, sky, probes) stays as it is, a map's files stay within the
repository's size limit, and renewing the lamps after a decoration moved takes seconds, with system Python:

    tools/lighting/bake_lamps.py --installed assets_dev/worlds/<world>/maps/<map>.lighting --output <directory>

Install the <map>.lamps it writes beside the bake. It lies over that bake's lightmap pages: bake the sun and sky
again and the lamps must follow (the game leaves lamps of other lighting unused; stale_bakes.py lists them).
"""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake_geometry import rgbm, rle_bgra  # noqa: E402

# The shaders cap the point lights' sum on a surface at this (getFxLighting).
LIGHT_LIMIT = 2.0
# A building lamp page holds one texel for this many of its sun page's, each way: the lamps' light is smooth, and a
# full-size page of it per sun/sky pair would double a map's lightmap memory. The terrain's one page keeps its size:
# its texels are the coarsest (64 to 80 units), and they decide which lights are large enough to bake.
PAGE_SCALE = 2
# A lamp reaching fewer texels of the terrain's lamp page than this stays a dynamic light: its pool would blur (the
# falloff read through such texels is within 3 % of the light's strength from four texels of radius on).
MIN_RADIUS_TEXELS = 4
# Texels beyond a face's own: a sample at its very edge may read one further out.
FACE_MARGIN = 1
# The direction a texel holds (Lamps.light): lamps weigh by light over squared distance plus this squared, and the
# light counted as coming that way falls off as the cosine of the angle to it to this power.
DIRECTION_SOFTENING = 32.0
DIRECTION_LOBE = 8
# Points times lamps handled at once.
BLOCK = 1 << 20
LAMP_MAGIC = b'OYMLMP1\0'
# After the magic: version, header length, the bake's geometry hash and byte length, pair count, lamp count.
LAMP_HEADER = struct.Struct('<IIQQII')
LAMP_RECORD = struct.Struct('<I7f')


class Lamps:
    """The lamps as arrays: what they add at points."""

    def __init__(self, lamps):
        self.entities = [lamp['entity'] for lamp in lamps]
        self.positions = np.array([lamp['position'] for lamp in lamps], dtype=np.float64).reshape(-1, 3)
        self.radii = np.array([lamp['radius'] for lamp in lamps], dtype=np.float64)
        self.lights = np.array([lamp['light'] for lamp in lamps], dtype=np.float64).reshape(-1, 3)

    def __len__(self):
        return len(self.entities)

    def reaching(self, low, high):
        """Indices of the lamps whose spheres touch the box."""
        nearest = np.clip(self.positions, low, high)
        return np.nonzero(((self.positions - nearest) ** 2).sum(axis=1) < self.radii ** 2)[0]

    def light(self, points):
        """For points (n, 3): the lamps' summed light (n, 3), unit vectors toward the lamp that shows in a surface
        there (n, 3) and the share of the light that comes from about that way (n).

        A surface's highlight and relief need a direction, and the pages hold one per texel. The highlight that
        reads is the nearest lamp's (a streak on the ground toward it), so the direction is the lamps' weighted by
        light over squared distance, and the share counts the light within a lobe around it: the shaders give the
        highlight that share of the summed light, and relight only that share for a detailed normal."""
        points = np.asarray(points, dtype=np.float64)
        light = np.zeros((len(points), 3))
        toward = np.tile((0.0, 0.0, 1.0), (len(points), 1))
        directed = np.zeros(len(points))
        if not len(points):
            return light, toward, directed
        lamps = self.reaching(points.min(axis=0), points.max(axis=0))
        if not len(lamps):
            return light, toward, directed
        step = max(1, BLOCK // len(lamps))
        for start in range(0, len(points), step):
            block = slice(start, start + step)
            delta = self.positions[lamps][None, :, :] - points[block, None, :]
            squared = (delta ** 2).sum(axis=2)
            falloff = np.clip(1 - squared / self.radii[lamps] ** 2, 0, None) ** 2
            light[block] = falloff @ self.lights[lamps]
            strength = falloff * self.lights[lamps].mean(axis=1)
            unit = delta / np.sqrt(np.maximum(squared, 1e-6))[:, :, None]
            vector = (unit * (strength / (squared + DIRECTION_SOFTENING ** 2))[:, :, None]).sum(axis=1)
            length = np.sqrt((vector ** 2).sum(axis=1))
            lit = length > 0
            toward[block][lit] = vector[lit] / length[lit, None]
            lobe = np.clip((unit * toward[block][:, None, :]).sum(axis=2), 0, 1) ** DIRECTION_LOBE
            directed[block] = (strength * lobe).sum(axis=1) / np.maximum(strength.sum(axis=1), 1e-12)
        return light, toward, np.clip(directed, 0, 1)


def lamp_page_size(pair, width, height):
    """A lamp page's size for its sun page's (pair 0 is the terrain's)."""
    return (width, height) if pair == 0 else (-(-width // PAGE_SCALE), -(-height // PAGE_SCALE))


def terrain_points(heights, side, bounds, sun_size, size):
    """World positions (height, width, 3) of the texel centres of the terrain's lamp page (size) laid over its sun
    page (sun_size, whose first and last texel centres are the terrain's first and last samples): bounds is the
    header's first sample X/Y and sample-to-sample extent; the height follows the native cell triangles
    (bake_geometry TERRAIN_CELL_TRIANGLES: the diagonal from a cell's first corner to its last)."""
    grid = np.asarray(heights, dtype=np.float64).reshape(side, side) * 32
    # A texel centre's place in the sun page's texels, then in the terrain's samples.
    column = ((np.arange(size[0]) + 0.5) / size[0] * sun_size[0] - 0.5) / max(sun_size[0] - 1, 1) * (side - 1)
    row = ((np.arange(size[1]) + 0.5) / size[1] * sun_size[1] - 0.5) / max(sun_size[1] - 1, 1) * (side - 1)
    column, row = np.clip(column, 0, side - 1), np.clip(row, 0, side - 1)
    gx, gy = np.meshgrid(column, row)
    ix = np.minimum(gx.astype(int), side - 2)
    iy = np.minimum(gy.astype(int), side - 2)
    fx, fy = gx - ix, gy - iy
    first, right = grid[iy, ix], grid[iy, ix + 1]
    below, last = grid[iy + 1, ix], grid[iy + 1, ix + 1]
    z = np.where(fy <= fx, first + (right - first) * fx + (last - right) * fy,
                 first + (below - first) * fy + (last - below) * fx)
    x = bounds[0] + column / (side - 1) * bounds[2]
    y = bounds[1] + row / (side - 1) * bounds[3]
    return np.stack([np.broadcast_to(x[None, :], z.shape), np.broadcast_to(y[:, None], z.shape), z], axis=2)


def face_texels(uvs, points, width, height):
    """The page texels of a face's chart (with FACE_MARGIN around) and their world positions on the face's plane:
    (first column, first row, positions (rows, columns, 3)), or None for a face without area in the page. uvs: the
    face's lightmap coordinates per vertex; points: the vertices."""
    texel = np.array([(u * width - 0.5, v * height - 0.5) for u, v in uvs])
    corners = np.column_stack([texel, np.ones(len(texel))])
    if np.linalg.matrix_rank(corners, tol=1e-6) < 3:
        return None
    # The affine map from page texels to the face's plane (exact for a planar face).
    plane = np.linalg.lstsq(corners, np.asarray(points, dtype=np.float64), rcond=None)[0]
    first_column = max(int(np.floor(texel[:, 0].min() + 1e-4)) - FACE_MARGIN, 0)
    last_column = min(int(np.ceil(texel[:, 0].max() - 1e-4)) + FACE_MARGIN, width - 1)
    first_row = max(int(np.floor(texel[:, 1].min() + 1e-4)) - FACE_MARGIN, 0)
    last_row = min(int(np.ceil(texel[:, 1].max() - 1e-4)) + FACE_MARGIN, height - 1)
    if last_column < first_column or last_row < first_row:
        return None
    columns, rows = np.meshgrid(np.arange(first_column, last_column + 1), np.arange(first_row, last_row + 1))
    positions = np.stack([columns, rows, np.ones_like(columns)], axis=2) @ plane
    return first_column, first_row, positions


def lamp_pages(lamps, page_sizes, terrain, faces):
    """The lamps' light for every sun/sky pair: a list with, per pair, None (no lamp reaches it) or (light
    (height, width, 3), toward (height, width, 3), share (height, width)) as Lamps.light gives them, rows from the
    first lightmap row. page_sizes: (width, height) per pair; terrain: positions (terrain_points) of the first pair;
    faces: (pair, lightmap uvs, vertices) of every face with a lightmap. page_sizes are the lamp pages' own
    (lamp_page_size)."""
    pages = [None] * len(page_sizes)

    def page(index):
        if pages[index] is None:
            width, height = page_sizes[index]
            pages[index] = (np.zeros((height, width, 3)), np.tile((0.0, 0.0, 1.0), (height, width, 1)),
                            np.zeros((height, width)))
        return pages[index]

    def write(index, first_column, first_row, positions):
        rows, columns = positions.shape[:2]
        low, high = positions.reshape(-1, 3).min(axis=0), positions.reshape(-1, 3).max(axis=0)
        if not len(lamps.reaching(low, high)):
            return
        light, toward, share = lamps.light(positions.reshape(-1, 3))
        if not light.any():
            return
        target = page(index)
        area = (slice(first_row, first_row + rows), slice(first_column, first_column + columns))
        target[0][area] = light.reshape(rows, columns, 3)
        target[1][area] = toward.reshape(rows, columns, 3)
        target[2][area] = share.reshape(rows, columns)

    # The terrain page in strips, so a strip's box holds few lamps.
    for first_row in range(0, terrain.shape[0], 16):
        write(0, 0, first_row, terrain[first_row:first_row + 16])
    for index, uvs, points in faces:
        chart = face_texels(uvs, points, *page_sizes[index])
        if chart is not None:
            write(index, *chart)
    return pages


def encode_pages(pages, lamps):
    """The lamp pages and the lamps as the file holds them: per pair the lamp page's width and height and the byte
    counts of its light (BGRM, RLE) and direction (BGRA, RLE: xyz * 0.5 + 0.5 in rgb, the share in a) payloads, then
    the payloads (all zero for a pair without lamps); then each lamp (entity, position, radius, light)."""
    section = bytearray()
    for page in pages:
        if page is None:
            section += struct.pack('<4I', 0, 0, 0, 0)
            continue
        light, toward, share = page
        height, width = share.shape
        lit = np.concatenate([np.minimum(light, LIGHT_LIMIT), np.ones((height, width, 1))], axis=2)
        direction = np.empty((height, width, 4), dtype=np.uint8)
        # Stored blue, green, red, alpha: the shader reads x, y, z from red, green, blue.
        direction[:, :, :3] = np.rint((toward[:, :, ::-1] * 0.5 + 0.5) * 255)
        direction[:, :, 3] = np.rint(share * 255)
        # Unlit texels one value, for the run-length encoding.
        direction[~light.any(axis=2)] = (128, 128, 128, 0)
        light_bytes = rle_bgra(rgbm(lit.astype(np.float32)))
        direction_bytes = rle_bgra(direction.tobytes())
        section += struct.pack('<4I', width, height, len(light_bytes), len(direction_bytes))
        section += light_bytes + direction_bytes
    for entity, position, radius, light in zip(lamps.entities, lamps.positions, lamps.radii, lamps.lights):
        section += LAMP_RECORD.pack(entity, *position, radius, *light)
    return bytes(section)


def read_bake(data):
    """The parts of a paired sun/sky bake (version 5) the lamps lie over: its geometry hash, page sizes per pair,
    terrain bounds, the lightmapped faces as (pair, model, face, first lighting vertex) and the vertex records'
    offset."""
    if data[:8] != b'OYMLIT1\0':
        raise ValueError('Not an outdoor lighting bake')
    version, header = struct.unpack_from('<II', data, 8)
    flags = struct.unpack_from('<I', data, 76)[0]
    if version != 5 or header != 96 or not flags & 1 or struct.unpack_from('<I', data, 68)[0] != len(data):
        raise ValueError('The lamps need a version-5 paired sun/sky bake')
    page_count, face_count = struct.unpack_from('<II', data, 32)
    page_offset, face_offset, vertex_offset = struct.unpack_from('<3I', data, 48)
    sizes = [struct.unpack_from('<II', data, page_offset + index * 16) for index in range(0, page_count, 2)]
    faces = []
    for index in range(face_count):
        _, model, face, page, face_flags, first = struct.unpack_from('<QIIHHI', data, face_offset + index * 24)
        if face_flags & 1 and page != 0xffff:
            faces.append((page // 2, model, face, first))
    return dict(geometry=struct.unpack_from('<Q', data, 16)[0], sizes=sizes, bounds=struct.unpack_from('<4f', data, 80),
                faces=faces, vertex_offset=vertex_offset)


def lamp_file(data, native, lights, changing=(), dependencies=None):
    """The <map>.lamps of a bake (data: its <map>.lighting bytes) holding the lamps among these lights, and how many
    it holds and leaves out. native: the map's parsed ODM payload (tools/mm_export/map_export.py); lights: the game's decoration
    lights (exported_lights); changing: the entities of decorations that do not stand as placed for good
    (bake_decorations.py changing_models); dependencies: {name: hash} of the sources to record (stale_bakes.py).

    The file: magic OYMLMP1, version 1, header length 40; the bake's geometry hash and byte length (the lamps lie
    over that bake's pages) as u64; its pair count and the lamp count; then the pages and lamps (encode_pages) and
    the dependencies (count; per entry path length u32, FNV-1a u64, path)."""
    bake = read_bake(data)
    sizes = [lamp_page_size(pair, *size) for pair, size in enumerate(bake['sizes'])]
    # The terrain's lamp texels are the coarsest: world units between two of them.
    texel = abs(bake['bounds'][2]) / max(bake['sizes'][0][0] - 1, 1) * bake['sizes'][0][0] / sizes[0][0]
    changing = set(changing)
    lamps = Lamps([light for light in lights if not light['hidden'] and light['entity'] not in changing
                   and light['radius'] >= MIN_RADIUS_TEXELS * texel])
    side = native.get('terrain_side', 128)
    terrain = terrain_points(native['height_map'], side, bake['bounds'], bake['sizes'][0], sizes[0])

    def faces():
        for pair, model, face, first in bake['faces']:
            source = native['bmodels'][model]
            indices = source['faces'][face]['vertex_indices']
            uvs = [struct.unpack_from('<ff', data, bake['vertex_offset'] + (first + corner) * 12)
                   for corner in range(len(indices))]
            yield pair, uvs, [[source['vertices'][i][axis] for axis in 'xyz'] for i in indices]

    pages = lamp_pages(lamps, sizes, terrain, faces())
    recorded = sorted((dependencies or {}).items())
    output = LAMP_MAGIC + struct.pack('<IIQQII', 1, LAMP_HEADER.size + 8, bake['geometry'], len(data), len(sizes),
                                      len(lamps))
    output += encode_pages(pages, lamps) + struct.pack('<I', len(recorded))
    output += b''.join(struct.pack('<IQ', len(name.encode()), digest) + name.encode() for name, digest in recorded)
    return output, {'baked': len(lamps), 'left_dynamic': len(lights) - len(lamps),
                    'lit_page_pairs': sum(page is not None for page in pages), 'page_pairs': len(pages),
                    'smallest_baked_radius': MIN_RADIUS_TEXELS * texel}


def read_lamps(data):
    """A <map>.lamps file's parts: the geometry hash and byte length of the bake it lies over, its pages (per pair
    None or (width, height, light payload, direction payload)), its lamps ((entity, x, y, z, radius, red, green,
    blue)) and its dependencies ((name, hash))."""
    if data[:8] != LAMP_MAGIC:
        raise ValueError('Not an outdoor lamp file')
    version, header, geometry, lighting_bytes, pairs, lamp_count = LAMP_HEADER.unpack_from(data, 8)
    if version != 1 or header != LAMP_HEADER.size + 8:
        raise ValueError('Unsupported outdoor lamp file')
    cursor = header
    pages = []
    for _ in range(pairs):
        width, height, light_bytes, direction_bytes = struct.unpack_from('<4I', data, cursor)
        cursor += 16
        pages.append((width, height, data[cursor:cursor + light_bytes],
                      data[cursor + light_bytes:cursor + light_bytes + direction_bytes]) if width else None)
        cursor += light_bytes + direction_bytes
    lamps = [LAMP_RECORD.unpack_from(data, cursor + index * LAMP_RECORD.size) for index in range(lamp_count)]
    cursor += lamp_count * LAMP_RECORD.size
    dependencies = []
    count = struct.unpack_from('<I', data, cursor)[0]
    cursor += 4
    for _ in range(count):
        length, digest = struct.unpack_from('<IQ', data, cursor)
        dependencies.append((data[cursor + 12:cursor + 12 + length].decode(), digest))
        cursor += 12 + length
    if cursor != len(data):
        raise ValueError('Invalid outdoor lamp file length')
    return dict(geometry=geometry, lighting_bytes=lighting_bytes, pages=pages, lamps=lamps, dependencies=dependencies)


def lamp_dependencies(path):
    """(asset path, FNV-1a 64 content hash) of each source an installed <map>.lamps was baked from."""
    return read_lamps(Path(path).read_bytes())['dependencies']


def exported_lights(game_binary, assets, world, map_name, work):
    """The light of every decoration of the map that gives one off, from the game (at the mean of its flicker)."""
    export = work / 'decoration_lights.json'
    result = subprocess.run([str(game_binary), '--asset-root', str(assets), '--world', world,
                             '--headless-export-decoration-lights', map_name, str(export)], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if result.returncode:
        older = 'Unknown headless command' in result.stderr
        raise RuntimeError(f'{game_binary} did not export the decoration lights'
                           + (': the build is older than this export, rebuild it' if older
                              else ': ' + result.stderr.strip()[-400:]))
    return json.loads(export.read_text())['lights']


def main():
    from bake_assets import dependency_file
    from bake_decorations import export_cards
    from stale_bakes import CACHE, source_hash
    sys.path.insert(0, str(ROOT / 'tools/mm_export'))
    from map_export import parse_odm_file

    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--installed', required=True, type=Path, help='the installed <map>.lighting the lamps are for')
    parser.add_argument('--output', required=True, type=Path, help='directory for <map>.lamps')
    parser.add_argument('--assets', type=Path, default=ROOT / 'assets_dev')
    parser.add_argument('--game-binary', type=Path, default=ROOT / 'build/game/openyamm')
    args = parser.parse_args()
    assets = args.assets.resolve()
    installed = args.installed.resolve()
    data = installed.read_bytes()
    profile = json.loads(installed.with_suffix('.bake.json').read_text())['profile']
    source = assets / 'worlds' / profile['world'] / 'maps' / profile['map']
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'effective_profile.json').write_text(json.dumps(profile, indent=2) + '\n')
    report = export_cards(profile, args.output / 'decoration_masks', assets)
    lights = exported_lights(args.game_binary, assets, profile['world'], profile['map'], args.output)
    # The sources: the bake the pages lie over, the map and the tables that place and light its decorations (not the
    # sprites the shadow cards were cut from). Hashes by size and modification time, shared with stale_bakes.py
    # (FNV-1a in Python is slow).
    try:
        cache = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        cache = {}
    names = [name for name in report['dependencies'] if name.endswith(('.odm', '.yml', '.txt'))]
    names.append(installed.relative_to(assets).as_posix())
    dependencies = {name: source_hash(dependency_file(assets, name), cache) for name in names}
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache))
    output, counts = lamp_file(data, parse_odm_file(source)['payload'], lights, report['changing_models'],
                               dependencies)
    target = args.output / installed.with_suffix('.lamps').name
    target.write_bytes(output)
    print(f"{target.name}: {counts['baked']} lamps baked, {counts['left_dynamic']} left dynamic (changing, or under "
          f"{counts['smallest_baked_radius']:.0f} units of radius), {counts['lit_page_pairs']} of "
          f"{counts['page_pairs']} page pairs lit, {len(output)} bytes")


if __name__ == '__main__':
    main()
