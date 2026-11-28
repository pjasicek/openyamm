"""Lane V-DL's dressing helpers for the dungeon look pass (lanes/V-DL.md): curved bone decorations placed by the gens.

The paintings' ceilings carry pale curved ribs; BLV beams are straight boxes (and cost outlines). These helpers place
lane V-DL's procedural bone GLBs (level_generation/props/hh_dungeon_vdl: `scripts/make_bones.py`, metadata
`export/models.json`) as decorations, each sized by its own binding:

- `rib(...)`: a pointed arch rib across a room, its feet on the two walls, its crown just under the ceiling profile
  (checked against the profile along the whole span, so no part of the rib passes through the vault);
- `tusk(...)`: a curved ivory tusk standing on a floor or a block, curving toward its facing.

A gen collects its placements in its objects.yml and calls `save(key)` at the end: the bindings it needs go to
`level_generation/props/hh_dungeon_vdl/needs/<key>.json`; `scripts/binding.py` there merges every map's needs into
the prop's binding.yml (run it before the build, which merges the bindings into the world's decoration tables).
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PROP = os.path.normpath(os.path.join(HERE, '../../../props/hh_dungeon_vdl'))
META = json.load(open(os.path.join(PROP, 'export/models.json')))
RIBS = sorted((k for k, v in META.items() if v['kind'] == 'rib'), key=lambda k: META[k]['aspect'])
NEEDS = {}
STEP = 8          # binding heights are whole multiples of this


def _need(name, model, height, **extra):
    NEEDS[name] = {'model': model, 'height': height, **extra}
    return name


def vault_profile(c, rise, half, gap, scale):
    """The ceiling over a rib_vault room at distance u from its ridge line: flat `c` over the border `gap` from the
    walls, then the leaning side up to `c + rise` over the middle `scale` share."""
    edge = half - gap
    top = edge * scale

    def at(u):
        u = abs(u)
        if u >= edge:
            return c
        if u <= top:
            return c + rise
        return c + rise * (edge - u) / (edge - top)
    return at


def flat_profile(c):
    return lambda u: c


def _fit(model, half_span, ceiling, margin):
    """Highest spring (foot z) for which the rib stays `margin` under the ceiling all along its span, at the scale
    that puts its feet `half_span` from its middle."""
    m = META[model]
    s = half_span / m['half_span']
    best = None
    for x, z, r in m['spine']:
        lim = ceiling(x * s) - z * s - r * s * 1.3 - margin
        best = lim if best is None else min(best, lim)
    return best, s


def rib(key, room, centre, axis, half_span, ceiling, floor, target=None, low=None, margin=16, aspects=None):
    """A rib decoration over `centre` spanning across `axis` ('x': the rib runs east-west, its feet on the west and
    east walls; 'y': north-south), its feet `half_span` from the middle. `ceiling(u)`: the ceiling's height at u from
    the middle along the span. `target`: the wanted spring height (absolute; default two thirds up the room);
    `low`: the lowest acceptable spring. Returns the decoration entry (objects.yml), or None when no rib fits."""
    top_mid = ceiling(0)
    target = target if target is not None else floor + (top_mid - floor) * 0.62
    low = low if low is not None else floor + 192
    best = None
    for model in (aspects or RIBS):
        spring, s = _fit(model, half_span, ceiling, margin)
        if spring < low:
            continue
        score = abs(spring - target)
        if best is None or score < best[0]:
            best = (score, model, s)
    if best is None:
        return None
    _, model, s = best
    m = META[model]
    height = max(STEP, round((m['zmax'] - m['zmin']) * s / STEP) * STEP)
    s = height / (m['zmax'] - m['zmin'])
    spring, _ = _fit(model, m['half_span'] * s, ceiling, margin)
    name = _need(f'{model}_{height}', model, height)
    return {'id': 'deco:' + key, 'room': room, 'at': [round(centre[0]), round(centre[1])], 'decoration': name,
            'height': round(spring - floor), 'hangs': True, 'facing': 0 if axis == 'x' else 90}


def tusk(key, room, at, height, facing, floor_height=None, base=0, model='hh_vdl_tusk'):
    """A curved ivory tusk `height` tall standing at `at` (on the floor, or `base` over it). At facing f its tip
    curves toward the direction f + 180 degrees (the model's +X turns to -X at facing 0; checked in a top-down
    capture). `model`: hh_vdl_horn is the lyre-shaped throne horn (leaning toward f first, then its tip back past
    its root toward f + 180)."""
    h = max(STEP, round(height / STEP) * STEP)
    name = _need(f'{model}_{h}', model, h)
    out = {'id': 'deco:' + key, 'room': room, 'at': [round(at[0]), round(at[1])], 'decoration': name,
           'facing': round(facing) % 360}
    if base:
        out['height'] = round(base)
    if floor_height is not None:
        out['floor_height'] = floor_height
    return out


def other(name, model, height, **extra):
    """A sized binding of another lane's installed model (glow sacs, throne crests): registered with the needs."""
    return _need(name, model, height, **extra)


def save(key):
    os.makedirs(os.path.join(PROP, 'needs'), exist_ok=True)
    with open(os.path.join(PROP, 'needs', key + '.json'), 'w') as f:
        json.dump(NEEDS, f, indent=1, sort_keys=True)


def vault_ribs(r, key, rise, at, axis, gap, out, scale=0.3, margin=16, edge=None, ceiling_surface=None):
    """kit.rib_vault's vault without its beams, and a curved rib decoration at each position of `at` along the
    ridge axis (`axis` as rib_vault's), appended to `out` (the gen's objects.yml decorations)."""
    from kit import rib_vault
    rib_vault(r, rise, at, axis=axis, gap=gap, scale=scale, ribs=False, edge=edge, ceiling_surface=ceiling_surface)
    xs = [p[0] for p in r['outline']]
    ys = [p[1] for p in r['outline']]
    lo, hi = (min(xs), max(xs)) if axis == 'y' else (min(ys), max(ys))
    half = (hi - lo) / 2
    mid = (lo + hi) / 2
    prof = vault_profile(r['ceiling'], rise, half, gap, scale)
    for k, t in enumerate(at):
        c = (mid, t) if axis == 'y' else (t, mid)
        d = rib(f'rib_{key}_{k + 1}', r['id'], c, 'x' if axis == 'y' else 'y', half - 40, prof, r['floor'],
                margin=margin)
        if d:
            out.append(d)


def flat_ribs(r, key, at, axis, out, margin=16, target=None):
    """Curved ribs under a flat ceiling: at each of `at` (y for axis 'x', x for axis 'y') a rib across the room."""
    xs = [p[0] for p in r['outline']]
    ys = [p[1] for p in r['outline']]
    lo, hi = (min(xs), max(xs)) if axis == 'x' else (min(ys), max(ys))
    half = (hi - lo) / 2
    mid = (lo + hi) / 2
    for k, t in enumerate(at):
        c = (mid, t) if axis == 'x' else (t, mid)
        d = rib(f'rib_{key}_{k + 1}', r['id'], c, axis, half - 40, flat_profile(r['ceiling']), r['floor'],
                margin=margin, target=target)
        if d:
            out.append(d)
