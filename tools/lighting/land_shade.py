"""Land-shade states of an outdoor bake (D-241): the shade the faces an event hides leave on the land, per hide group.

The bake (bake_outdoor.py) bakes the terrain page and the probes once with every face that stands at load (the base,
the bytes of a bake without states) and again with each hide group left out. The texels and probes that change go
into `<map>.landshade` beside `<map>.lighting` (FORMAT.md, "Land-shade states"); the game composes the terrain pages
from the base and the states of the groups whose faces are hidden. This module holds what needs no Blender: reading
the groups from the map's scripts, cutting a state's patch, grouping overlapping states and the file itself.
"""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import re
import struct

import numpy as np

# An event that hides faces by their cog: evt.SetFacetBit(<cog>, FacetBits.Invisible, 1) (FaceAttribute in some
# exports, `true` in hand-written scripts). A cog computed at run time (a variable) is not read.
HIDE_COG = re.compile(r'evt\.SetFacetBit\(\s*(\d+)\s*,\s*(?:FacetBits|FaceAttribute)\.Invisible\s*,\s*(?:1|true)\s*\)')
# Comments and one-line strings of a Lua script, the earlier of the two first: neither holds a statement.
CODE_NOISE = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|--[^\n]*')
# The words that end a straight run of statements.
FLOW = re.compile(r'\b(?:if|then|elseif|else|end|return|for|while|do|repeat|until|function)\b')

# A texel belongs to a state's patch where its sun, sky or direct-sun light moves by more than THRESHOLD (linear light,
# the pages' values before RGBM; the sun page of a Xeen bake reaches about 0.7) on average over the 3 x 3 texels round
# it (a lone texel's path-tracing noise is no shade), within REACH world units of the group's faces (a long shadow, the
# sky they hid); the average already takes in the texel round a changed one, and PATCH_MARGIN more keep the bilinear
# filter whole (4 until 2026-12-01 10:20: X4's eight pedestals, 512 apart, then overlapped in one chain). Outside, a
# state differs from the base by noise: D2's forts, 2026-12-01, under 0.003 on the patch's edge.
THRESHOLD = 0.01
REACH = 8192
PATCH_MARGIN = 1
# A probe in a patch's rectangle is swapped when any of its values moves by more than this.
PROBE_THRESHOLD = 1e-5
# Groups whose patches overlap bake every combination of their states; more than this many in one cluster is an error.
MAX_CLUSTER_GROUPS = 4

MAGIC = b'OYMLSH1\0'
HEADER = struct.Struct('<IIQQIIII')
PROBE = struct.Struct('<I10f')


def hide_runs(text):
    """The cogs each straight run of statements of a map script hides together: the script without its comments and
    strings, cut at every control-flow word."""
    code = CODE_NOISE.sub(lambda match: '' if match.group().startswith('--') else '""', text)
    runs = []
    for run in FLOW.split(code):
        cogs = {int(cog) for cog in HIDE_COG.findall(run)} - {0}
        if cogs:
            runs.append(frozenset(cogs))
    return runs


def script_hide_runs(asset_root, world, map_name):
    """hide_runs of an outdoor map's scripts: its <stem>.lua and an MMerge supplement <stem>_mmmerge.lua beside it.
    The scripts are not bake dependencies (map scripts were removed from them, 2026-10-08); the recipe records the
    groups instead."""
    scripts = Path(asset_root) / 'worlds' / world / 'events' / 'maps'
    stem = Path(map_name).stem
    runs = []
    for script in (scripts / f'{stem}.lua', scripts / f'{stem}_mmmerge.lua'):
        if script.is_file():
            runs += hide_runs(script.read_text(encoding='utf-8', errors='replace'))
    return runs


def hide_groups(runs, standing_cogs):
    """The hide groups: the cogs that stand at load, grouped by the runs that hide them (two cogs are in one group when
    every run that hides one hides the other). Sorted tuples of sorted cogs."""
    hiding = defaultdict(set)
    for index, run in enumerate(runs):
        for cog in run & set(standing_cogs):
            hiding[cog].add(index)
    groups = defaultdict(list)
    for cog, indices in hiding.items():
        groups[frozenset(indices)].append(cog)
    return sorted(tuple(sorted(cogs)) for cogs in groups.values())


def destructible_runs(bmodels, destructibles):
    """Kore W-9, an outdoor scene's `destructibles` for the bake: (runs, thin faces). A destructible that is not `thin`
    hides every face of its models when it breaks, so the cogs of its standing faces are a run of their own (as a
    script's run: hide_groups then makes them a land-shade state that leaves with it). A thin one (a pane, a hedge
    panel) casts no shadow: its faces are returned as (model, face) pairs, lit but left out of what occludes. A
    breakable whose standing faces lack a cog, or share one with a face of another model, is refused: the game applies a
    state when all the faces of its cogs are hidden, which a break must do alone."""
    models_of_cog = defaultdict(set)
    for index, model in enumerate(bmodels):
        for face in model['faces']:
            if face['cog_number']:
                models_of_cog[face['cog_number']].add(index)
    runs, thin = [], set()
    for entry in destructibles:
        binding = entry.get('binding') or {}
        name = entry.get('source_name') or 'destructible %s' % entry.get('source_object_index')
        models = [binding.get('bmodel_index')] + list(binding.get('auxiliary_bmodel_indices') or [])
        if any(not isinstance(index, int) or not 0 <= index < len(bmodels) for index in models):
            raise ValueError('Destructible %s is bound to a model the map does not have: %s' % (name, models))
        if entry.get('thin'):
            thin.update((index, face) for index in models for face in range(len(bmodels[index]['faces'])))
            continue
        cogs = {face['cog_number'] for index in models for face in bmodels[index]['faces']
                if not face['attributes'] & 0x2000}
        if not cogs:
            continue
        if 0 in cogs:
            raise ValueError('Destructible %s has standing faces without a cog: its land-shade state needs a number on '
                             'every face (Map Studio gives a structure\'s `destructible` its own), or mark it `thin`'
                             % name)
        shared = sorted(cog for cog in cogs if models_of_cog[cog] - set(models))
        if shared:
            raise ValueError('Destructible %s shares cogs %s with other models: its faces need cogs of their own'
                             % (name, shared))
        runs.append(frozenset(cogs))
    return runs, thin


class TerrainGrid:
    """World coordinates of the terrain page's texels: row 0 is the north edge, as the page's rows are stored."""

    def __init__(self, terrain_side, size):
        self.first = (-(terrain_side // 2) * 512, (terrain_side // 2) * 512)
        self.extent = (terrain_side - 1) * 512
        self.size = size

    def texel(self, x, y):
        step = self.extent / (self.size - 1)
        return (x - self.first[0]) / step, (self.first[1] - y) / step

    def world(self, column, row):
        step = self.extent / (self.size - 1)
        return self.first[0] + column * step, self.first[1] - row * step

    def window(self, box, reach=REACH):
        """Texel box (x0, y0, x1, y1), end exclusive, of a world box (min x, min y, max x, max y) grown by reach."""
        x0, y1 = self.texel(box[0] - reach, box[1] - reach)
        x1, y0 = self.texel(box[2] + reach, box[3] + reach)
        clip = lambda value: min(max(int(value), 0), self.size)  # noqa: E731
        return clip(np.floor(x0)), clip(np.floor(y0)), clip(np.ceil(x1) + 1), clip(np.ceil(y1) + 1)

    def contains(self, rect, x, y):
        """Whether a world point lies over a patch rectangle (x, y, width, height), half a texel round it."""
        column, row = self.texel(x, y)
        return rect[0] - .5 <= column <= rect[0] + rect[2] - .5 and rect[1] - .5 <= row <= rect[1] + rect[3] - .5


def changed_rect(base, state, window, threshold=THRESHOLD, margin=PATCH_MARGIN):
    """The rectangle (x, y, width, height) round the texels of the window whose light moves by more than threshold on
    average over 3 x 3 texels, in any of the terms (base and state: {term: (height, width, 3+) float pages}), grown by
    margin; None if none moves."""
    x0, y0, x1, y1 = window
    moved = np.zeros((y1 - y0, x1 - x0), dtype=np.float32)
    for term, page in base.items():
        moved = np.maximum(moved, np.abs(state[term][y0:y1, x0:x1, :3] - page[y0:y1, x0:x1, :3]).max(axis=2))
    padded = np.pad(moved, 1)
    mean = sum(padded[dy:dy + moved.shape[0], dx:dx + moved.shape[1]] for dy in range(3) for dx in range(3)) / 9
    rows, columns = np.nonzero(mean > threshold)
    if not len(rows):
        return None
    height, width = next(iter(base.values())).shape[:2]
    left, top = max(x0 + int(columns.min()) - margin, 0), max(y0 + int(rows.min()) - margin, 0)
    right, bottom = min(x0 + int(columns.max()) + 1 + margin, width), min(y0 + int(rows.max()) + 1 + margin, height)
    return left, top, right - left, bottom - top


def union_rect(rects):
    rects = [rect for rect in rects if rect is not None]
    if not rects:
        return None
    left, top = min(rect[0] for rect in rects), min(rect[1] for rect in rects)
    right, bottom = max(rect[0] + rect[2] for rect in rects), max(rect[1] + rect[3] for rect in rects)
    return left, top, right - left, bottom - top


def overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def clusters(rects):
    """The groups (indices into rects; None for a group that changes nothing) whose patches overlap, directly or through
    the rectangle round a cluster: lists of two or more, sorted."""
    found = [[index] for index, rect in enumerate(rects) if rect is not None]
    merged = True
    while merged:
        merged = False
        for a, b in combinations(range(len(found)), 2):
            if overlap(union_rect(rects[i] for i in found[a]), union_rect(rects[i] for i in found[b])):
                found[a] = sorted(found[a] + found[b])
                del found[b]
                merged = True
                break
    return sorted(cluster for cluster in found if len(cluster) > 1)


def combined_states(cluster, names):
    """Every combination of two or more of a cluster's groups, to bake as one state; an error over MAX_CLUSTER_GROUPS."""
    if len(cluster) > MAX_CLUSTER_GROUPS:
        raise ValueError('Land-shade states: groups %s overlap in one cluster of %d (at most %d); '
                         'their combined states would be %d bakes' % (
                             ', '.join(str(list(names[i])) for i in cluster), len(cluster), MAX_CLUSTER_GROUPS,
                             2 ** len(cluster) - len(cluster) - 1))
    return [list(subset) for size in range(2, len(cluster) + 1) for subset in combinations(cluster, size)]


def keep_clear(rect, inner, others):
    """A combined state's rectangle, which grows past its groups' own patches (inner) where the land was shaded by more
    than one of them, cut back where it would overlap another cluster's patches (others): on the side, of those that
    keep inner whole, that keeps the most of it. The texels cut off keep the base there."""
    x0, y0, x1, y1 = rect[0], rect[1], rect[0] + rect[2], rect[1] + rect[3]
    for other in others:
        if not overlap((x0, y0, x1 - x0, y1 - y0), other):
            continue
        ox0, oy0, ox1, oy1 = other[0], other[1], other[0] + other[2], other[1] + other[3]
        options = []
        if ox0 >= inner[0] + inner[2]:
            options.append((x0, y0, ox0, y1))
        if ox1 <= inner[0]:
            options.append((ox1, y0, x1, y1))
        if oy0 >= inner[1] + inner[3]:
            options.append((x0, y0, x1, oy0))
        if oy1 <= inner[1]:
            options.append((x0, oy1, x1, y1))
        if not options:
            raise ValueError('Land-shade patch %s overlaps another cluster\'s patch %s' % (inner, other))
        x0, y0, x1, y1 = max(options, key=lambda box: (box[2] - box[0]) * (box[3] - box[1]))
    return x0, y0, x1 - x0, y1 - y0


def check_states(states, names):
    """The game's rule: two states whose patches overlap are never applied together, so the state of their groups
    together must exist. An error naming them otherwise (a silent sum would be wrong where both shaded one texel)."""
    sets = {frozenset(state['groups']) for state in states}
    for a, b in combinations(states, 2):
        if overlap(a['rect'], b['rect']) and frozenset(a['groups']) | frozenset(b['groups']) not in sets:
            raise ValueError('Land-shade states of groups %s and %s overlap without a state of both' % (
                [list(names[i]) for i in a['groups']], [list(names[i]) for i in b['groups']]))


def patch(page_bytes, size, rect):
    """The texels of a rectangle of an RGBM page (rgbm() bytes of a size x size page), run-length coded."""
    from bake_geometry import rle_bgra
    texels = np.frombuffer(page_bytes, dtype=np.uint8).reshape(size, size, 4)
    x, y, width, height = rect
    return rle_bgra(texels[y:y + height, x:x + width].tobytes())


def land_shade_file(geometry, lighting_hash, size, groups, states):
    """The bytes of a <map>.landshade. groups: (cogs, flattened face indices) each; states: dicts of groups (indices),
    rect (x, y, width, height), sun, sky and direct (run-length coded patches) and probes ((index, 10 values))."""
    data = bytearray(MAGIC + HEADER.pack(1, len(MAGIC) + HEADER.size, geometry, lighting_hash, size, size,
                                         len(groups), len(states)))
    for cogs, faces in groups:
        data += struct.pack('<II', len(cogs), len(faces))
        data += struct.pack('<%dI' % len(cogs), *cogs) + struct.pack('<%dI' % len(faces), *faces)
    for state in states:
        data += struct.pack('<I%dI' % len(state['groups']), len(state['groups']), *state['groups'])
        data += struct.pack('<4I3I', *state['rect'], len(state['sun']), len(state['sky']), len(state['direct']))
        data += state['sun'] + state['sky'] + state['direct']
        data += struct.pack('<I', len(state['probes']))
        for index, values in state['probes']:
            data += PROBE.pack(index, *values)
    return bytes(data)


def read_land_shade(data):
    """A <map>.landshade's parts, as land_shade_file takes them, plus its geometry and lighting hashes and size."""
    if data[:8] != MAGIC:
        raise ValueError('Not a land-shade file')
    version, header, geometry, lighting_hash, width, height, group_count, state_count = HEADER.unpack_from(data, 8)
    if version != 1 or header != len(MAGIC) + HEADER.size or width != height:
        raise ValueError('Unsupported land-shade file')
    cursor = header
    groups, states = [], []
    for _ in range(group_count):
        cog_count, face_count = struct.unpack_from('<II', data, cursor)
        cursor += 8
        cogs = list(struct.unpack_from('<%dI' % cog_count, data, cursor))
        cursor += 4 * cog_count
        faces = list(struct.unpack_from('<%dI' % face_count, data, cursor))
        cursor += 4 * face_count
        groups.append((cogs, faces))
    for _ in range(state_count):
        count = struct.unpack_from('<I', data, cursor)[0]
        members = list(struct.unpack_from('<%dI' % count, data, cursor + 4))
        cursor += 4 + 4 * count
        *rect, sun, sky, direct = struct.unpack_from('<4I3I', data, cursor)
        cursor += 28
        state = dict(groups=members, rect=tuple(rect), sun=data[cursor:cursor + sun],
                     sky=data[cursor + sun:cursor + sun + sky],
                     direct=data[cursor + sun + sky:cursor + sun + sky + direct])
        cursor += sun + sky + direct
        probe_count = struct.unpack_from('<I', data, cursor)[0]
        cursor += 4
        state['probes'] = []
        for _ in range(probe_count):
            index, *values = PROBE.unpack_from(data, cursor)
            state['probes'].append((index, values))
            cursor += PROBE.size
        states.append(state)
    if cursor != len(data):
        raise ValueError('Invalid land-shade file length')
    return dict(geometry=geometry, lighting_hash=lighting_hash, size=width, groups=groups, states=states)
