#!/usr/bin/env python3
"""Town fit check (the player's pins of 2026-11-22, F24-F28): how walls, houses, culverts and roads sit on the land.

  tools/xeen/town_fit_check.py [<stem>...] [--odm <built .odm> --sketch <sketch.yml>] [--list]

Every built outdoor map of Xeen (or the given ones; --odm/--sketch for a build folder), on the ground as the game
draws it (wall_check.py's terrain and models). Errors:

- `walls.hollow` (F26, F24): a hollow under a wall: a body (radius 37) looking in under one of its upright faces finds
  neither the land nor a face within HOLLOW_REACH: the wall's foot stands over the land, its underside is seen and a
  villager walks in under it and sticks (Vertigo's terrace wall: a slab across the middle of its slope, 192 over the
  street; pins p5, p15).
- `walls.buried` (F26): the land rises over a wall's top just behind it (more than BURIED over the top within
  BURIED_REACH): the wall reads as a band in a slope with a trench of grass between it and what stands behind
  (pin p6). A wall whose top follows the land is looked at too.
- `houses.plinth` (F73, 2026-11-26): a building's floor more than PLINTH over the lowest dry land under its footprint
  (D1's mill over the gorge's lip); D-199: each part's own footprint (a round part's ring), not the plot rectangle.
  `things.edge` (F73): a tent, well, fountain, crate or stone ring within EDGE_REACH of a drop of more than EDGE_DROP
  (D1's Sardaj tent at the gorge's lip). `things.overhang` no longer skips water under a
  set piece (only under a platform's or a model's span).
- `decorations.on_snow` (F80, 2026-11-27, D4 p8): a green decoration (leafy tree, palm, bush, flower, cactus) on
  ground the game draws as snow (the installed terrain weights): an apple tree on D4's snowfield.
- `houses.buttress_step` (F79, 2026-11-27, D2 p3): a part's root `buttresses` whose top is too steep to walk
  (WalkableNormalZ 0.7077: the studio slopes every buttress at exactly 45 degrees, normal z 0.7071), a front over
  the land: a root the party sticks on beside a trunk, unseen at the view's edge ("an invisible wall" by D2's
  great tree). Listed with --list only (BUTTRESS_PENDING) until the studio takes a buttress `front` (REQUEST
  of PLAYER_FEEDBACK_20261127.md, outdoor section); then an error.
- `houses.foot_gap` (F80, 2026-11-27, D6 p5 "tower is floating"): a building's walls end more than FOOT_GAP over
  the land under their foot, read on the built model (its lowest faces' bottom edges, sampled every 32 on the game's
  land triangles): open air under a corner (Alamar's north-east tower at the mesa's lip). The walls reach the land
  with the building's `foundation` (0 to 1024). Not looked at: a building whose every part stands on another
  (`bottom`: a lintel, a crown), posts and fittings under half a cell, a building `on` a deck, water under the foot.
- `houses.buried_door` (F27): the land before a house door (32 to 160 in front of it, across its leaves) stands more
  than DOOR_BURY over the door's sill: the door is dug into a slope (pin p14).
- `gates.road_off` (F28): the road tiles through a gate (each `seals` line of tools/xeen/town_walls.yml that a road
  crosses) are centred more than ROAD_OFF from the passage's middle: the road runs into the tower beside the arch
  (pin p19). Road tiles are whole cells: a gate on a cell line has a road tile on one side of its middle.
- `culverts.ground_inside` (F25): the land inside a culvert's tunnel (between its front and its dark face) stands more
  than 16 over the tunnel's water: grass climbing into the arch under a black face (pin p3).
- `culverts.dry_water` (F25, D-95): a culvert's water face lies on dry land and shows (over the land there): a flat
  strip of water in a dry ditch.
- `culverts.open_side` (F25): a culvert's tunnel is open at its side: a body looking in at the side half-way along the
  tunnel sees no face turned toward it before the tunnel's middle (the outfall's block standing in the creek; p18).

- `platforms.through` (X2 p6, 2026-11-24): the land rises more than PLATFORM_THROUGH over a platform's top inside
  its top face (a paved court, a dais): the ground shows through the paving as a slope with a thin strip of paving
  left at its edge (Bridge Square's stalls: their floor 1040, the land under them rounded up to 1056, over the court's
  top at 1040; the "cut path strip" of pin p6).
- `things.overhang` (X3 p3, 2026-11-24): the land under a free-standing portal (a mirror's dais), fountain or well
  falls more than OVERHANG under the model's lowest point: its plinth or dais hangs over a slope (Newcastle's mirror
  at the head of the gate ramp, whose road bed cut into the terrace beside it). F59 (2026-11-25) adds tents,
  platforms, obelisks, crates, stone rings and models: Freeda's tent and the troll camp's off a hillside (X5 p3, p8),
  the sky-crack ledge over Gargoyle Peak (X4 p8).
- `decorations.slope` (F59, 2026-11-25): a placed decoration (radius SLOPE_RADIUS or more) stands more than SLOPE_GAP
  over the land under its rim: a boulder off a slope over its shadow (X1 p28), a skull pile (X4 p7), the face tree.
- `actors.over_water` (F24): a walking actor (a row that neither flies nor swims, not `hostile: true`) placed over a
  water tile, on a bridge or a shore: its home is over the creek; it wanders back, steps off the bridge's side into
  the water and sticks against the rail (Vertigo Bridge's guards, pin p1).

- `bridges.step` (F48): a bridge's or pier's deck ends more than BRIDGE_STEP over (or under) the land or the deck
  just beyond its end: a step the party cannot climb (The Great Bridge, the causeway, pins X2 p4, X3 p7) or a deck
  buried in a bank (Medin's jetty, X2 p10). An end over water (a pier's head: a water tile, or the sketch's water
  body or river, whose bed the studio levels to the surface, X2 p12) is not looked at, nor a deck that ends in the air
  by design (D1's Lucio's Jetty, D-5.3: kept in town_fit_kept.yml).
- `houses.jammed` (F49): a house (a building with a door) stands less than HOUSE_GAP from another building, or less
  than WALL_GAP from a wall that stands over its floor, or runs into either: walls through walls, a plinth sticking out, a lane too narrow to
  walk (Joe's shop and warehouse, X1 p21; the quay houses against the terrace wall, X2 p2). Measured from the house's
  wall faces to the other model's upright faces, as built. Pieces of one town wall's circuit, a building's staged
  alternates (`staged`, `hidden`) and a fitting on a house (a doorless building at most half a cell
  each way: D1's barred jail window) are not looked at, nor gatehouses and towers (a house is a `building:` or a thing with `house:`).

- `pieces.overlap` (F74, X6 p15, 2026-11-26): a set piece (a structure of PIECE_KINDS: a tent, a well, a fountain, an
  obelisk, a crate, a stone ring, a portal, a model) runs into a building (its porch, pen or awning included) or
  another set piece: an upright face of the one stands more than PIECE_INTO inside the other's plan hull at the
  piece's heights (Gorm's coach, a closed tent, through the coach house's pen at the Warzone). A piece standing on the
  other (its foot at the other's top) is not one; nor a building's own parts, a staged or hidden alternate, a piece
  and the building it is listed with in town_fit_kept.yml.
- `decorations.in_building` (F80, 2026-11-27, D3 p3, p11): a tree standing on the land inside a building, under its
  roof: the crown out of the roof (check_in_building).
- `walls.ramp`, `walls.trench` (F79/F80, 2026-11-27, D3 p4-p6): in a district with plots, the ground at a wall's foot
  RAMP over or under the level street a cell out: a terrace's step left in front of its wall, a road's bed dug in
  behind it (check_ramps).
- `doorways.proud` (2026-11-27, D6's boarded mines): a doorway's frame top standing more than PROUD over the land
  (or a model) just behind its back: the frame stands proud of the slope it should be set into (check_doorways).
- `doorways.foot_gap` (F91, 2026-11-30, D5 p4 "door is missing ground"): `houses.foot_gap` for a `doorway`: its
  frame's or its hood's cheeks' foot more than FOOT_GAP over the land under it (the Giants' Hall doors half-way up a
  hillside, their hood hanging 67 over the slope). The studio sets a doorway's sill at the land under its `at` and
  its foot 64 under that: on a slope steeper than 64 across the frame the downhill corners hang. Fix: stand it at
  the slope's foot on level land (a terrace under its frame and hood), never half-way up.
- `doors.no_ground` (F91, 2026-11-30, D5 p4): what the party stands on before a door (the land, or a solid top of a
  model under the sill: steps, a deck, a quay; the worst of three points across the door) falls away from it: more
  than SILL_DROP under the sill 96 before the door and at least SILL_FALL lower there than 32 before it; or it lies
  more than SILL_STEP (the party's step, 128) under the sill 32 before the door: nobody walks in. Every door face of
  every kind of thing (a house, a gatehouse, a doorway). A level step up to a door that the party climbs (a pod's
  hatch over its skirt, 92) is not one; a door picture more than SILL_HIGH over the ground is no door on the ground
  (a crest over a gate).
- `doors.high_sill` (F100, 2026-12-17, X2 p077 "maybe put a stair here"): a door's sill more than HIGH_SILL (32) over
  what the party stands on 32 before it (the land, or a step's or a deck's top), across the door: the door sits on
  a bare foundation course over the ground (Tito's Chapel). Give it a `step` (the studio's stoop, `front` for a
  street lower than the sill) or level the land before it.
- `stairs.head_gap` (F100, X2 p069/p071 "maybe add another step here"): an outdoor flight (`kind: stairs`) whose top
  (the land under its foot, plus `raise` and `rise`) differs by more than HEAD_GAP (32) from what lies just past its
  head (32 to 160 beyond, across its width less 32 each side): a ramp of earth or a drop between the top tread and
  the terrace (the quay stairs stopped short of Rivercity's terraces, the land behind them falling into the wall's
  cut). Fix: the flight from level land to level land, its top on the terrace's first full row. A flight up to a
  door (a door's sill within HEAD_GAP of its top, within its width and 64 past its head: X1's town hall steps) is not
  judged: the door's threshold is its level.
- `buildings.no_door` (D-250, 2026-12-17, X4 p086 "put a door here"): a closed, roofed building (`door: none`, a part
  with walls and a gable, hip, cone or flat roof) that is not a stall or tent, an open-sided shed or lean-to, a ruin or
  wreck, a wall tower, gatehouse or keep piece, a chimney, a monument, shrine or machine (NO_DOOR_EXEMPT words in its
  id or title), nor a piece of a building with a door elsewhere: it shows no door on any side. Give it its kit's door
  (a plot `door` that opens nothing: a locked door, D-189), or keep it in town_fit_kept.yml with its reason.
- `props.in_wall` (F40): a decoration whose disc (its radius in decoration_data.txt) reaches more than PROP_INTO into
  a solid upright face of a model, at the decoration's height: a barrel through a tent's wall (Ebenezer's tent, X3
  p2), a crate in a house. A decoration placed on purpose in a model (D4's beacons on Blackfang's wall walk) is
  listed with its reason in tools/xeen/town_fit_kept.yml ({map, rule, thing (a glob), reason}): printed, not failed.
  A decoration that starts hidden and is shown by an event that hides the model is not looked at against that model:
  the two are never seen at once (D2's charred stumps on the line of the burned palisade).

Exit 1 on an error. Run by `towns.py --strict` (like wall_check.py; the sites listed in town_fit_pending.yml, found
on maps not rebuilt yet, are warnings there) and by every outdoor map job on its build before install
(`--odm <build>/<stem>.odm --sketch <L4>/sketch.yml`).
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wall_check as W  # noqa: E402
import deco_footprint  # noqa: E402
import xeenlib  # noqa: E402

HOLLOW_REACH = 96        # a hollow this deep under a wall's face is one a body walks into
HOLLOW_LEAST = 64        # ... over at least this much of the face's length
HOLLOW_HIGH = 320        # a gap under a face higher than this is a passage (a gate's arch), not a hollow
BURIED = 48              # the land this much over a wall's top behind it
BURIED_REACH = 160
DOOR_BURY = 48           # the land this much over a door's sill before it
SILL_STEP = 128          # the ground this far under a door's sill 32 before it: over the party's step (F91)
SILL_DROP = 96           # the ground this far under the sill 96 before the door ...
SILL_FALL = 32           # ... and this much lower there than 32 before it: it falls away from the door
SILL_HIGH = 256          # a door picture this far over the ground is not a door on the ground (a crest)
ROAD_OFF = 128           # a road's tiles centred this far off a gate passage's middle
FLUID = 0x10
ROAD_TILES = range(198, 234)   # the road tile set (the fourth set, 90 + 3 * 36)
DARK = ('7solid01', 'solid01', 'solid10')
STEP = 48
BRIDGE_STEP = 32         # a deck's end this far over or under what is beyond it
HOUSE_GAP = 128          # a house this near another building is jammed (a body of 74 cannot pass; reads as one lump)
PROP_INTO = 8            # a decoration's disc this far into a model's face
HIGH_SILL = 32           # F100: a door's sill this far over the ground 32 before it stands on a bare foundation
HEAD_GAP = 32            # F100: the land past a flight's head this far off its top tread
# D-250: words of a doorless building's id or title that exempt it from buildings.no_door
NO_DOOR_EXEMPT = ('stall', 'tent', 'shed', 'lean', 'ruin', 'wreck', 'burn', 'broken', 'fallen', 'roofless',
                  'tower', 'gate', 'wall', 'keep', 'castle', 'chimney', 'monument', 'shrine', 'pyramid', 'frame',
                  'capstone', 'bench', 'pile', 'stocks', 'gibbet', 'stand', 'chest', 'rope', 'machine', 'clock',
                  'bell', 'sphinx', 'spar', 'adit', 'pylon', 'book', 'lookout', 'post', 'pier', 'lintel', 'window',
                  'watch', 'tree', 'crown', 'shelter', 'hide', 'precinct', 'arena', 'lair', 'warzone')
CONTAINERS = ('barrel', 'cask', 'keg', 'crate', 'sack', 'box', 'bucket')   # measured by their model's width too
WALL_FLUSH = 32          # ... unless it backs onto the wall within this (flush)
PIECE_KINDS = ('tent', 'well', 'fountain', 'obelisk', 'crate', 'stone_ring', 'portal', 'model')
PIECE_INTO = 16          # a piece's or building's face this far inside the other's plan hull runs into it
WALL_GAP = 96            # ... this near a wall standing over its floor: a slot behind it, or the wall runs into it


def world(p):
    return np.array(W.cell_to_world(p), float)


# ------------------------------------------------------------------------------------------------ ray against faces

class Faces:
    """Every model face of a map, for rays: (points, normal, box)."""

    def __init__(self, mp):
        self.items = []
        for m in mp.all_models():
            for pts, n, solid in m.faces:
                self.items.append((pts, n, pts.min(0) - 1, pts.max(0) + 1, solid, m.name))
        self.lo = np.array([i[2] for i in self.items]) if self.items else np.zeros((0, 3))
        self.hi = np.array([i[3] for i in self.items]) if self.items else np.zeros((0, 3))

    def first_hit(self, a, b, facing_only=True, skip_name=None):
        """The fraction along a->b of the first face crossed (facing back toward a when facing_only), else None."""
        lo, hi = np.minimum(a, b), np.maximum(a, b)
        near = np.where(np.all(self.hi >= lo, 1) & np.all(self.lo <= hi, 1))[0]
        d = b - a
        best = None
        for k in near:
            pts, n, _, _, solid, name = self.items[k]
            if skip_name and name == skip_name:
                continue
            denom = float(np.dot(n, d))
            if abs(denom) < 1e-9 or (facing_only and denom >= 0):
                continue
            t = float(np.dot(n, pts[0] - a)) / denom
            if t < 0 or t > 1 or (best is not None and t >= best):
                continue
            hit = a + t * d
            axis = int(np.argmax(np.abs(n)))
            keep = [i for i in range(3) if i != axis]
            if W.in_polygon(hit[keep], pts[:, keep], edge=1.0):
                best = t
        return best


def terrain_hit(mp, a, b, steps=24):
    """The fraction along a->b where the segment first goes under the land, else None."""
    for k in range(1, steps + 1):
        t = k / steps
        p = a + (b - a) * t
        if float(mp.terrain.ground(p[0], p[1])) > p[2]:
            return t
    return None


# ------------------------------------------------------------------------------------------------ walls

def wall_things(mp):
    for tid, s in mp.things.items():
        if s.get('kind') == 'wall' and tid in mp.models:
            yield tid, s


def check_walls(mp, faces, errors, listing):
    for tid, s in wall_things(mp):
        hollow_run, worst, where = 0.0, 0.0, None
        # a gate's passage is a way through, not a hollow
        gates = [(world(g['at']), g.get('width', 256) / 2 + 96) for g in s.get('gates') or [] if 'at' in g]
        buried, bwhere = 0.0, None
        for m in mp.models[tid]:
            for pts, n, solid in m.faces:
                if not solid:
                    continue
                if abs(n[2]) < 0.3:
                    # an upright face: look in under its foot
                    low = pts[:, 2].min()
                    bottom = pts[np.abs(pts[:, 2] - low) < 2.0]
                    if len(bottom) < 2:
                        continue
                    a, b = bottom[np.argmin(bottom[:, 0] + bottom[:, 1])], bottom[np.argmax(bottom[:, 0] + bottom[:, 1])]
                    length = float(np.linalg.norm(b[:2] - a[:2]))
                    if length < 16:
                        continue
                    n2 = n[:2] / max(np.linalg.norm(n[:2]), 1e-9)
                    run = 0.0
                    for k in range(max(1, int(length // STEP))):
                        q = a + (b - a) * ((k + 0.5) / max(1, int(length // STEP)))
                        if any(np.linalg.norm(q[:2] - c) < r for c, r in gates):
                            continue
                        out = q[:2] + n2 * 8
                        g = float(mp.terrain.ground(out[0], out[1]))
                        if low - g < 40 or low - g > HOLLOW_HIGH:
                            continue      # flush, or a passage (a gate's arch) or a wall walk's merlons
                        z = (low + g) / 2
                        start = np.array([out[0], out[1], z])
                        if m.contains(start) or m.contains(np.array([out[0], out[1], low - 8])):
                            continue      # the face stands on more of the wall (a batter's top, a merlon)
                        end = np.array([q[0] - n2[0] * HOLLOW_REACH, q[1] - n2[1] * HOLLOW_REACH, z])
                        th = terrain_hit(mp, start, end)
                        fh = faces.first_hit(start, end, facing_only=False)
                        stop = min([t for t in (th, fh) if t is not None], default=None)
                        if stop is None or stop * (HOLLOW_REACH + 8) >= HOLLOW_REACH * 0.9:
                            run += length / max(1, int(length // STEP))
                            if low - g > worst:
                                worst, where = low - g, q
                    hollow_run = max(hollow_run, run)
                elif n[2] > 0.7:
                    # a top: the land just beyond its edges
                    top = pts[:, 2].max()
                    c = pts[:, :2].mean(0)
                    for i in range(len(pts)):
                        e0, e1 = pts[i][:2], pts[(i + 1) % len(pts)][:2]
                        mid = (e0 + e1) / 2
                        out = mid - c
                        L = np.linalg.norm(out)
                        if L < 1:
                            continue
                        out = out / L
                        for reach in (24, 80, BURIED_REACH):
                            p = mid + out * reach
                            over = float(mp.terrain.ground(p[0], p[1])) - top
                            if over > BURIED and over > buried:
                                buried, bwhere = over, mid
        if hollow_run >= HOLLOW_LEAST:
            errors.append(('walls.hollow', mp.stem, tid, 'a hollow under the wall %d over the land, %d long, at '
                           'cell (%.2f, %.2f): its foot stands over the land' % (worst, hollow_run,
                                                                                 *W.world_to_cell(*where[:2]))))
        if buried > 0:
            errors.append(('walls.buried', mp.stem, tid, 'the land rises %d over its top just behind it at cell '
                           '(%.2f, %.2f): the wall stands as a band in a slope' % (buried, *W.world_to_cell(*bwhere))))
        if listing:
            print('  %s %s hollow %d buried %d' % (mp.stem, tid, hollow_run, buried))


# ------------------------------------------------------------------------------------------------ houses

def check_doors(mp, errors, listing):
    """Door faces: upright faces with a door texture that carry an event (door_check.py's rule)."""
    import door_check as D
    classes = D.load_classes(xeenlib.ROOT / 'assets_dev')
    models = list(mp.all_models())
    for record in mp.records:
        verts = np.array([[v['x'], v['y'], v['z']] for v in record['vertices']], float)
        for face in record['faces']:
            row = classes.get(face['texture_name'].lower())
            if not row or not row.get('door'):
                continue
            pts = verts[face['vertex_indices'][:face['vertex_count']]]
            if len(pts) < 3:
                continue
            nrm = np.zeros(3)
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                nrm += [(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])]
            nrm /= max(np.linalg.norm(nrm), 1e-9)
            if abs(nrm[2]) > 0.1:
                continue
            n2 = nrm[:2] / np.linalg.norm(nrm[:2])
            along = np.array([-n2[1], n2[0]])
            sill = pts[:, 2].min()
            c = pts[:, :2].mean(0)
            half = np.ptp(pts[:, :2] @ along) / 2
            if (mp.things.get(record['name']) or {}).get('kind') == 'wall':
                # a gate's leaf is a wall, its foot sunk 64 under the lowest land by the studio: its sill is the land
                # along its foot (D-203, 2026-11-27: the gate wings became doors by their class)
                sill = max(sill, min(float(mp.terrain.ground(*(c + along * half * s))) for s in (-0.9, 0.0, 0.9)))
            worst = -1e9
            for f in (32, 96, 160):
                for s in (-0.6, 0.0, 0.6):
                    p = c + n2 * f + along * half * s
                    worst = max(worst, float(mp.terrain.ground(p[0], p[1])) - sill)
            if listing:
                print('  %s %s door %s: land before it %+d over the sill' % (mp.stem, record['name'],
                                                                           face['texture_name'], worst))
            if worst > DOOR_BURY:
                errors.append(('houses.buried_door', mp.stem, record['name'], 'the land before its door rises %d over '
                               'the sill (cell %.2f, %.2f): the house is dug into a slope' %
                               (worst, *W.world_to_cell(*c))))
            # doors.no_ground (F91): the worst of three points across the door, 32 and 96 before it
            gaps = []
            for f in (32, 96):
                row_gaps = []
                for s_ in (-0.6, 0.0, 0.6):
                    p = c + n2 * f + along * half * s_
                    top = _up_z(models, p, top=sill + 24)
                    row_gaps.append(sill - max(float(mp.terrain.ground(p[0], p[1])), top if top is not None else -1e9))
                gaps.append(max(row_gaps))
            if listing:
                print('  %s %s door %s: ground %d and %d under the sill (32 and 96 before it)' % (
                    mp.stem, record['name'], face['texture_name'], gaps[0], gaps[1]))
            if HIGH_SILL < gaps[0] <= SILL_STEP and not (gaps[1] > SILL_DROP and gaps[1] - gaps[0] >= SILL_FALL):
                errors.append(('doors.high_sill', mp.stem, record['name'], 'its door %s stands %d over the ground 32 '
                               'before it (cell %.2f, %.2f): a door on a bare foundation course; give it a `step` '
                               '(a stoop) or level the land before it (F100)' % (
                                   face['texture_name'], gaps[0], *W.world_to_cell(*c))))
            if gaps[0] <= SILL_HIGH and (gaps[0] > SILL_STEP or (gaps[1] > SILL_DROP
                                                              and gaps[1] - gaps[0] >= SILL_FALL)):
                errors.append(('doors.no_ground', mp.stem, record['name'], 'the ground before its door %s lies %d '
                               'under the sill (%d) 32 before it and %d under it 96 before it (cell %.2f, %.2f): the '
                               'door hangs over ground falling away; stand it on level ground (a terrace at the '
                               'sill\'s height under it and before it) or give it steps' % (
                                   face['texture_name'], gaps[0], sill, gaps[1], *W.world_to_cell(*c))))


# ------------------------------------------------------------------------------------------------ bridges (F48)

def _up_z(models, p, top=None):
    """The highest solid face turned up over the point (under `top` when given)."""
    best = None
    for m in models:
        if p[0] < m.lo[0] - 1 or p[0] > m.hi[0] + 1 or p[1] < m.lo[1] - 1 or p[1] > m.hi[1] + 1:
            continue
        for pts, n, solid in m.faces:
            if n[2] < 0.7 or not solid or not W.in_polygon(p, pts[:, :2]):
                continue
            z = pts[0][2] - (n[0] * (p[0] - pts[0][0]) + n[1] * (p[1] - pts[0][1])) / n[2]
            if (top is None or z <= top) and (best is None or z > best):
                best = z
    return best


def sketch_wet(sketch, p):
    """A world point inside the sketch's water: a body's polygon or a river's band (common/wild.py `_wet`). A pier's
    head over a river's edge can read a shore tile that is not a water tile (X2 p12, Nystor's pier)."""
    x, y = W.world_to_cell(*p)
    water = sketch.get('water') or {}
    for body in water.get('bodies') or []:
        poly = body.get('polygon') or []
        inside = False
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
        if inside:
            return True
    for river in water.get('rivers') or []:
        line, half = river.get('line') or [], (river.get('width_cells') or 1) * 0.5
        for (x1, y1), (x2, y2) in zip(line, line[1:]):
            dx, dy = x2 - x1, y2 - y1
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / max(dx * dx + dy * dy, 1e-9)))
            if math.hypot(x1 + t * dx - x, y1 + t * dy - y) <= half:
                return True
    return False


def check_bridges(mp, errors, listing):
    for tid, s in mp.things.items():
        if s.get('kind') != 'bridge' or tid not in mp.models or len(s.get('line') or []) < 2:
            continue
        line = [world(p) for p in s['line']]
        others = [m for name, ms in mp.models.items() if name != tid for m in ms]
        for index, (end, before) in enumerate(((line[0], line[1]), (line[-1], line[-2]))):
            if index == 1 and s.get('ends_in_air'):
                continue
            u = (end - before) / np.linalg.norm(end - before)
            side = np.array([-u[1], u[0]]) * float(s.get('width', 384)) * 0.25
            for offset in (0.0, 1.0, -1.0):
                inside = end - u * 40 + side * offset
                beyond = end + u * 24 + side * offset
                deck = _up_z(mp.models[tid], inside)
                if deck is None or bool(mp.terrain.blocked(*beyond)[0]) or sketch_wet(mp.sketch, beyond):
                    break             # no deck there (a rope bridge), or the end is over water: a pier's head
                land = float(mp.terrain.ground(*beyond))
                floor = _up_z(others, beyond, deck + BRIDGE_STEP + 16)
                under = max(land, floor) if floor is not None else land
                if listing:
                    print('  %s %s end %d: deck %d, beyond %d' % (mp.stem, tid, index, deck, under))
                if abs(deck - under) > BRIDGE_STEP:
                    errors.append(('bridges.step', mp.stem, tid, 'its deck ends %+d over what is beyond it (cell '
                                   '%.2f, %.2f): a step the party cannot %s' %
                                   (deck - under, *W.world_to_cell(*end), 'climb' if deck > under else 'step down onto '
                                    'from the buried end')))
                    break


# ------------------------------------------------------------------------------------------------ houses (F49)

PLATFORM_THROUGH = 4      # the land may touch a platform's top, not rise through it
PLATFORM_SAMPLE = 64


OVERHANG = 24
# buildings carry plinths and lintels over gaps on purpose; F59 (2026-11-25) adds every free-standing thing that has
# a foot of its own: a tent off a hillside (Freeda's, the troll camp's), a platform (a ledge) over a peak, a stone ring
OVERHANG_KINDS = ('portal', 'fountain', 'well', 'tent', 'platform', 'obelisk', 'crate', 'stone_ring', 'model')
EDGE_KINDS = ('fountain', 'well', 'tent', 'crate', 'stone_ring')
EDGE_REACH = 256         # map units beyond the footprint's box (half a cell)
EDGE_DROP = 160          # the land there under the thing's foot
SLOPE_GAP = 24            # a placed decoration's z this far over the land under its rim (F59: a boulder off a slope)
SLOPE_RADIUS = 32         # decorations smaller than this (flowers, bones, bottles) are not looked at
SLOPE_RING = 0.75         # where under the decoration the land is read (a share of its radius)


def check_overhangs(mp, errors, listing):
    for tid, s in mp.things.items():
        if s.get('kind') not in OVERHANG_KINDS or tid not in mp.models or s.get('hidden'):
            continue
        if float(s.get('raise', 0) or 0) > OVERHANG:
            continue          # set on something on purpose (X4's pedestal caps on their pedestals)
        for m in mp.models[tid]:
            bottom = float(m.lo[2])
            worst = None
            for x in np.linspace(m.lo[0] + 16, m.hi[0] - 16, 6):
                for y in np.linspace(m.lo[1] + 16, m.hi[1] - 16, 6):
                    if m.hull is not None and not W.in_polygon((x, y), m.hull):
                        continue
                    drop = bottom - float(mp.terrain.ground(x, y))
                    if drop > OVERHANG and s.get('kind') in ('platform', 'model') \
                            and bool(mp.terrain.blocked(np.array([x]), np.array([y]))[0][0]):
                        continue      # over water: a culvert's cap, a quay's lintel span the water on purpose
                                      # (a tent or a well over a river bank hangs: F73, D1 p2)
                    if drop > OVERHANG and (worst is None or drop > worst[0]):
                        worst = (drop, x, y)
            if listing:
                print('  %s %s: %s' % (mp.stem, tid, 'on its land' if worst is None else 'over %+d' % worst[0]))
            if worst is not None:
                errors.append(('things.overhang', mp.stem, tid, 'the land falls %d under its foot at cell %.2f, %.2f: '
                               'it hangs over a slope' % (worst[0], *W.world_to_cell(worst[1], worst[2]))))
                break
            # F73 (2026-11-26, D1 p2 "tent is in air"): a set piece standing at a cliff's or a bank's edge reads as
            # hanging in the air even when its foot is on the land: the land EDGE_REACH beyond its footprint falls
            # more than EDGE_DROP under its foot (the Sardaj tent's end on the gorge's lip, 700 over the river)
            if s.get('kind') in EDGE_KINDS:
                edge = None
                for x in np.linspace(m.lo[0] - EDGE_REACH, m.hi[0] + EDGE_REACH, 9):
                    for y in np.linspace(m.lo[1] - EDGE_REACH, m.hi[1] + EDGE_REACH, 9):
                        if m.lo[0] - EDGE_REACH < x < m.hi[0] + EDGE_REACH and \
                                m.lo[1] - EDGE_REACH < y < m.hi[1] + EDGE_REACH:
                            continue  # the ring only
                        drop = bottom - float(mp.terrain.ground(x, y))
                        if drop > EDGE_DROP and (edge is None or drop > edge[0]):
                            edge = (drop, x, y)
                if listing and edge is not None:
                    print('  %s %s: edge %+d' % (mp.stem, tid, edge[0]))
                if edge is not None:
                    errors.append(('things.edge', mp.stem, tid, 'the land falls %d %d beyond its foot at cell %.2f, '
                                   '%.2f: it stands at an edge and reads as in the air; move it in' % (
                                       edge[0], EDGE_REACH, *W.world_to_cell(edge[1], edge[2]))))
                    break


def scene_decorations(mp):
    """{(x, y): [(name, z)]} of the built map's decorations (its scene.yml beside the .odm)."""
    out = {}
    scene = Path(str(mp.odm_path)[:-4] + '.scene.yml')
    if not scene.exists():
        return out
    data = yaml.load(scene.read_text(), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader)) or {}
    for e in data.get('entities') or []:
        pos = e.get('position') or {}
        out.setdefault((int(pos.get('x', 0)), int(pos.get('y', 0))), []).append((str(e.get('name', '')).lower(),
                                                                               float(pos.get('z', 0))))
    return out


SNOW_WEIGHT = 0.5       # a decoration on ground drawn at least this much snow stands in the snow
GREEN_WORDS = ('tree', 'palm tree', 'flower', 'flowers', 'bush', 'shrub', 'cactus', 'corn', 'mushroom')
SNOW_KEPT = {'tree30', 'tree33', 'tree36'}   # 'tree' rows drawn as pines and firs (X5's snowfield firs)


def snow_weights(mp):
    """The map's drawn snow share per texel (its terrain_materials weights), or None."""
    from PIL import Image
    folder = Path(str(mp.odm_path)).parent.parent / 'terrain_materials'
    config = folder / f'{mp.stem}.yml'
    if not config.exists():
        return None
    data = yaml.safe_load(config.read_text()) or {}
    names = [layer.get('name') for layer in data.get('layers') or []]
    if 'snow' not in names or names.index('snow') >= int(data.get('weighted_layers', 0)):
        return None
    index = names.index('snow')
    image = Image.open(folder / data['weights'][index // 4]).convert('RGBA')
    return np.asarray(image)[:, :, index % 4].astype(np.float32) / 255.0


def check_snow(mp, errors, listing):
    """`decorations.on_snow` (F80, 2026-11-27, D4 p8 "tree is out of place"): a green decoration (a leafy or fruit
    tree, a palm, a bush, a flower, a cactus: its decoration_data description in GREEN_WORDS, not a snow kind `sno*`
    nor SNOW_KEPT) standing on ground the game draws as snow (the map's terrain_materials weights, SNOW_WEIGHT or
    more): Magic Mountain's mixed stand put an apple tree on D4's snowfield. Installed maps only (a scratch build has
    no weights yet)."""
    weights = snow_weights(mp)
    if weights is None:
        return
    words = {}
    path = xeenlib.ROOT / 'assets_dev' / 'engine' / 'data_tables' / 'decoration_data.txt'
    for line in path.read_text(encoding='latin-1').splitlines()[2:]:
        cols = line.split('\t')
        if len(cols) > 2 and cols[1]:
            words[cols[1].lower()] = cols[2].strip().lower()
    size = weights.shape[0]
    for (x, y), items in scene_decorations(mp).items():
        for name, _z in items:
            if words.get(name) not in GREEN_WORDS or name.startswith('sno') or name in SNOW_KEPT:
                continue
            cx, cy = W.world_to_cell(x, y)
            share = weights[min(size - 1, max(0, int(cy * size / 128))), min(size - 1, max(0, int(cx * size / 128)))]
            if share >= SNOW_WEIGHT:
                if listing:
                    print('  %s %s at %.1f, %.1f: snow %.2f' % (mp.stem, name, cx, cy, share))
                errors.append(('decorations.on_snow', mp.stem, name, 'a %s (%s) stands on snow at cell %.1f, %.1f: '
                               'a green plant in the snowfield; use a snow kind there' % (words[name], name, cx, cy)))


def check_slopes(mp, errors, listing):
    """`decorations.slope` (F59, 2026-11-25): a placed decoration of some size stands more than SLOPE_GAP over the
    land under its rim: the studio stands it on the land at its middle (or its lowest `decoration_feet`), so on a
    slope its downhill side hangs over its shadow (X1 p28's boulder, X4 p7's skull pile, X5 p6's face tree). Fixed by
    `common/wild.py slope_fit()`: a set piece (titled or clicked) gets a level pad, the rest sink to their rim."""
    sizes = decoration_sizes()
    placed = scene_decorations(mp)
    for tid, s in mp.things.items():
        if s.get('kind') != 'decoration' or 'at' not in s or s.get('hidden'):
            continue
        name = str(s.get('decoration', '')).lower()
        # 2026-11-25 (xeen-fb4-outdoor2): the drawn footprint (deco_footprint: the model's extent, else the table's
        # radius), as common/level_pads.py sinks and pads by: decoration_data's collision radius overstated the drawn
        # size of a model (X1's stump5a: radius 96, drawn 49) and the two never agreed. A flat piece on its pole (a
        # flag, a banner: drawn less than 16 thick) stands at its middle.
        reach, thick = deco_footprint.footprint(name)
        radius = reach if reach > 0 else sizes.get(name, (0.0, 0.0))[0]
        # the world's own models are set pieces, except its rocks (basalt, boulder: F73 2026-11-26, X7 p6)
        rock = any(w in deco_footprint.description(name) for w in ('basalt', 'boulder', 'rock'))
        if radius < SLOPE_RADIUS or radius > 384 or 'tree' in name or (name.startswith('xeen_') and not rock) \
                or 0 < thick < 16:
            continue
        p = world(s['at'])
        z = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for n, zz in placed.get((int(round(p[0])) + dx, int(round(p[1])) + dy), []):
                    if n == name:
                        z = zz
        if z is None:
            continue
        angles = np.linspace(0, 2 * np.pi, 12, endpoint=False)
        ring = [float(mp.terrain.ground(p[0] + math.cos(a) * radius * SLOPE_RING,
                                        p[1] + math.sin(a) * radius * SLOPE_RING)) for a in angles]
        if z - float(mp.terrain.ground(p[0], p[1])) > 16:
            continue          # stands on something (a wall walk, a deck), not on the land
        gap = z - min(ring)
        if listing:
            print('  %s %s %s: %+d over its rim\'s lowest land' % (mp.stem, tid, name, gap))
        if gap > SLOPE_GAP:
            errors.append(('decorations.slope', mp.stem, tid, '%s (radius %d) stands %d over the land under its rim at '
                           'cell %.2f, %.2f: it hangs off a slope' % (name, radius, gap, *s['at'])))


def check_platforms(mp, errors, listing):
    for tid, s in mp.things.items():
        if s.get('kind') != 'platform' or tid not in mp.models:
            continue
        worst = None
        for m in mp.models[tid]:
            ups = [(pts, nrm) for pts, nrm, solid in m.faces if nrm[2] > 0.7]
            if not ups:
                continue
            top = max(float(pts[:, 2].max()) for pts, _ in ups)
            for pts, nrm in ups:
                if float(pts[:, 2].min()) < top - 1:
                    continue                      # a sloped or lower face (a step): only the flat top
                lo, hi = pts[:, :2].min(0), pts[:, :2].max(0)
                for x in np.arange(lo[0] + 16, hi[0] - 15, PLATFORM_SAMPLE):
                    for y in np.arange(lo[1] + 16, hi[1] - 15, PLATFORM_SAMPLE):
                        if not W.in_polygon((x, y), pts[:, :2], edge=-16):
                            continue
                        rise = float(mp.terrain.ground(x, y)) - top
                        if rise > PLATFORM_THROUGH and (worst is None or rise > worst[0]):
                            worst = (rise, x, y)
        if listing:
            print('  %s %s: %s' % (mp.stem, tid, 'land under its top' if worst is None else 'land %+d' % worst[0]))
        if worst is not None:
            errors.append(('platforms.through', mp.stem, tid, 'the land rises %d over its top at cell %.2f, %.2f: the '
                           'ground shows through the paving' % (worst[0], *W.world_to_cell(worst[1], worst[2]))))


def _upright_segments(model, floor, top):
    """The xy segments of a model's solid upright faces that stand between `floor` and `top`."""
    segs = []
    for pts, n, solid in model.faces:
        if abs(n[2]) > 0.3 or not solid or pts[:, 2].max() <= floor + 48 or pts[:, 2].min() >= top:
            continue
        xy = pts[:, :2]
        d = np.ptp(xy, 0)
        if np.hypot(*d) < 8:
            continue
        a, b = xy[np.argmin(xy @ (xy[-1] - xy[0]))], xy[np.argmax(xy @ (xy[-1] - xy[0]))]
        if np.allclose(a, b):
            a, b = xy.min(0), xy.max(0)
        segs.append((a, b, np.asarray(n[:2], dtype=float)))
    return segs


def _seg_gap(hull, a, b):
    """The distance from a convex hull (xy) to a segment; negative when the segment enters it."""
    for t in np.linspace(0.0, 1.0, 9):
        if _strictly_in(a + (b - a) * t, hull):
            return -1.0
    best = 1e18
    for i in range(len(hull)):
        p, q = hull[i], hull[(i + 1) % len(hull)]
        best = min(best, _pseg(p, a, b), _pseg(q, a, b), _pseg(a, p, q), _pseg(b, p, q))
    return best


def _strictly_in(p, hull, inset=16.0):
    if not W.in_polygon(p, hull):
        return False
    for i in range(len(hull)):
        if _pseg(p, hull[i], hull[(i + 1) % len(hull)]) < inset:
            return False
    return True


def _pseg(p, a, b):
    d = b - a
    t = 0.0 if not d.any() else max(0.0, min(1.0, float(np.dot(p - a, d) / np.dot(d, d))))
    return float(np.hypot(*(a + t * d - p)))


def _is_house(mp, name):
    s = mp.things.get(name) or {}
    # a house: a `building:` (a door of the towns' houses) or a thing that is one (`house:`); a gatehouse, a tower or a
    # ghost house's gate with a door is a work of the wall or the wild, not a house of the town (D1, D6; P3 2026-11-24)
    return name.startswith('building:') or (s.get('kind') == 'building' and not s.get('hidden') and s.get('house'))


def _along_walls(house, a, b, floor, top):
    """Whether every point of a segment that lies inside a house's hull is within WALL_FLUSH of one of the house's
    own upright faces (the segment runs along its wall, not into its body)."""
    own = _upright_segments(house, floor, top)
    for t in np.linspace(0.0, 1.0, 17):
        p = a + (b - a) * t
        if _strictly_in(p, house.hull) and min((_pseg(p, q, r) for q, r, _ in own), default=1e18) > WALL_FLUSH:
            return False
    return True


def _fitting(s):
    size = s.get('size') or [9, 9]
    return s.get('kind') == 'building' and s.get('door', 'none') == 'none' and max(size) <= 0.5


def check_houses(mp, cfg, errors, listing):
    import fnmatch
    circuit = [g for site in (cfg.get(mp.stem) or []) for g in site.get('circuit', [])]
    names = list(mp.models)
    for name in names:
        if not _is_house(mp, name) or any(fnmatch.fnmatch(name, g) for g in circuit):
            continue
        for house in mp.models[name]:
            if house.hull is None:
                continue
            floor, top = house.lo[2], house.hi[2]
            worst = None
            for other in names:
                s = mp.things.get(other) or {}
                if other == name or s.get('staged') or s.get('hidden') or _fitting(s) \
                        or s.get('kind') not in ('building', 'wall', None) \
                        or (other.split('#')[0] == name.split('#')[0] and not other.startswith('building:')):
                    continue
                if s.get('kind') is None and not other.startswith('building:'):
                    continue
                for m in mp.models[other]:
                    if np.any(house.lo[:2] > m.hi[:2] + HOUSE_GAP) or np.any(m.lo[:2] > house.hi[:2] + HOUSE_GAP):
                        continue
                    # a gatehouse, a tower or another work that is not a house counts as a wall (P3: D1's gatehouse
                    # 112 from the smithy is a lane, not two houses reading as one lump)
                    is_wall = not _is_house(mp, other)
                    limit = WALL_GAP if is_wall else HOUSE_GAP
                    for a, b, n in _upright_segments(m, floor, top):
                        g = _seg_gap(house.hull, a, b)
                        if is_wall and 0 <= g <= WALL_FLUSH:
                            continue    # its back flush against a terrace's or a town wall's face
                        if is_wall and g < 0 and _along_walls(house, a, b, floor, top):
                            continue    # inside the convex hull only: it runs along the house's own wall (a tower
                            # standing forward of the front put the terrace wall's flush face inside the hull)
                        if is_wall and g >= 0 and float(np.max((house.hull - a) @ n)) <= 1.0:
                            continue    # a face looking away from the house (a wall's end behind its back corner)
                        if g < limit and (worst is None or g < worst[0]):
                            worst = (g, other, (a + b) / 2)
            if worst is not None:
                if listing:
                    print('  %s %s: %s at %d' % (mp.stem, name, worst[1], worst[0]))
                errors.append(('houses.jammed', mp.stem, name, '%s at cell %.2f, %.2f: %s' %
                               (worst[1], *W.world_to_cell(*worst[2]),
                                'runs into it' if worst[0] < 0 else 'only %d between them' % worst[0])))


def _hull_depth(hull, a, b):
    """How far a segment reaches inside a convex hull (xy): the largest distance from the hull's edge of its points that
    lie inside (0 when none does)."""
    best = 0.0
    for t in np.linspace(0.0, 1.0, 17):
        p = a + (b - a) * t
        if W.in_polygon(p, hull):
            best = max(best, min(_pseg(p, hull[i], hull[(i + 1) % len(hull)]) for i in range(len(hull))))
    return best


def check_pieces(mp, errors, listing):
    """F74: set pieces running into buildings and into each other (pieces.overlap)."""
    def kind(name):
        s = mp.things.get(name) or {}
        if s.get('staged') or s.get('hidden'):
            return None
        if s.get('kind') in PIECE_KINDS:
            return 'piece'
        if name.startswith('building:') or s.get('kind') == 'building':
            return 'building'
        return None
    names = [n for n in mp.models if kind(n)]
    seen = set()
    for name in names:
        if kind(name) != 'piece':
            continue
        for piece in mp.models[name]:
            if piece.hull is None:
                continue
            for other in names:
                if other == name or (other, name) in seen:
                    continue
                for m in mp.models[other]:
                    if m.hull is None or np.any(piece.lo[:2] > m.hi[:2]) or np.any(m.lo[:2] > piece.hi[:2]):
                        continue
                    if piece.lo[2] >= m.hi[2] - 16 or m.lo[2] >= piece.hi[2] - 16:
                        continue    # one stands on the other (or hangs over it)
                    lo, hi = max(piece.lo[2], m.lo[2]), min(piece.hi[2], m.hi[2])
                    worst = (0.0, None)
                    for a_model, b_model in ((m, piece), (piece, m)):
                        for a, b, _ in _upright_segments(a_model, lo, hi):
                            depth = _hull_depth(b_model.hull, a, b)
                            if depth > worst[0]:
                                worst = (depth, (a + b) / 2)
                    if worst[0] > PIECE_INTO:
                        seen.add((name, other))
                        if listing:
                            print('  %s %s: %s %d inside' % (mp.stem, name, other, worst[0]))
                        errors.append(('pieces.overlap', mp.stem, name, '%s at cell %.2f, %.2f: runs %d into it' %
                                       (other, *W.world_to_cell(*worst[1]), worst[0])))


# ------------------------------------------------------------------------------------------------ props (F40)

def decoration_sizes():
    sizes = {}
    path = xeenlib.ROOT / 'assets_dev' / 'engine' / 'data_tables' / 'decoration_data.txt'
    for line in path.read_text(encoding='latin-1').splitlines()[2:]:
        cols = line.split('\t')
        if len(cols) > 5 and cols[1]:
            try:
                sizes[cols[1].lower()] = (float(cols[4]), float(cols[5]))
            except ValueError:
                pass
    return sizes


def never_together(sketch):
    """(shown, hidden) pairs an event swaps: a thing that starts hidden and is shown by an event that hides the other
    (D2's charred stumps where the burned palisade stood): the two are never seen at once."""
    pairs = set()
    for ev in sketch.get('events') or []:
        shown, hidden = set(), set()
        for eff in ev.get('effects') or []:
            if not isinstance(eff, dict):
                continue
            for key, into in (('show', shown), ('hide', hidden)):
                v = eff.get(key)
                into.update(v if isinstance(v, list) else [v] if v else [])
        pairs.update((a, b) for a in shown for b in hidden)
    return pairs


def check_props(mp, errors, listing):
    sizes = decoration_sizes()
    swapped = never_together(mp.sketch)
    for tid, s in mp.things.items():
        if s.get('kind') != 'decoration' or 'at' not in s or s.get('against'):
            continue
        radius, height = sizes.get(str(s.get('decoration', '')).lower(), (0.0, 0.0))
        # F66 (2026-11-25): a decoration drawn as a 3D model is as wide as its model (deco_footprint), which the
        # table's collision radius can understate (X6 p3's barrels through the coach's wall)
        if any(w in deco_footprint.description(s.get('decoration', '')) for w in CONTAINERS):
            radius = max(radius, deco_footprint.footprint(s.get('decoration', ''))[1])
        if radius < 16:
            continue
        p = world(s['at'])
        z0 = float(mp.terrain.ground(p[0], p[1])) + 8
        z1 = z0 + max(height, 32) - 16
        angles = np.linspace(0, 2 * np.pi, 12, endpoint=False)
        ring = np.stack([np.cos(angles), np.sin(angles)], 1) * (radius - PROP_INTO)
        cloud = np.array([[p[0] + r[0], p[1] + r[1], z] for r in ring for z in (z0, (z0 + z1) / 2, z1)])
        hit = None
        for name, ms in mp.models.items():
            if s.get('hidden') and (tid, name) in swapped:
                continue
            for m in ms:
                if np.any(p < m.lo[:2] - radius) or np.any(p > m.hi[:2] + radius) or m.lo[2] > z1 or m.hi[2] < z0:
                    continue
                for pts, n, solid in m.faces:
                    if abs(n[2]) > 0.8 or not solid:
                        continue
                    side = (cloud - pts[0]) @ n
                    if side.min() >= 0 or side.max() <= 0:
                        continue
                    axis = int(np.argmax(np.abs(n)))
                    keep = [i for i in range(3) if i != axis]
                    inside = [W.in_polygon(q[keep] - n[keep] * ((q - pts[0]) @ n), pts[:, keep])
                              for q in cloud if abs((q - pts[0]) @ n) < radius]
                    if any(inside):
                        hit = name
                        break
                if hit:
                    break
            if hit:
                break
        if hit:
            errors.append(('props.in_wall', mp.stem, tid, '%s (radius %d) stands through a face of %s (cell %.2f, '
                           '%.2f)' % (s.get('decoration'), radius, hit, *s['at'])))


def _pseg_poly(p, xy):
    """The distance from p to an upright face's footprint (a segment in xy)."""
    axis = xy[-1] - xy[0]
    if not axis.any():
        axis = np.ptp(xy, 0)
    a, b = xy[np.argmin(xy @ axis)], xy[np.argmax(xy @ axis)]
    return _pseg(p, a, b)


# ------------------------------------------------------------------------------------------------ gates

def gate_lines(mp, cfg):
    """(name, [a, b] cells) of every way through a wall: each `gates` entry of a sketch wall (the passage across the
    wall's line at its `at`, `width` wide) and each seal of town_walls.yml."""
    out = []
    for tid, s in mp.things.items():
        line = s.get('line') or []
        for g in s.get('gates') or []:
            if len(line) < 2 or 'at' not in g:
                continue
            at = np.array(g['at'], float)
            best = None
            for p, q in zip(line, line[1:] + ([line[0]] if s.get('closed') else [])):
                p, q = np.array(p, float), np.array(q, float)
                d = q - p
                t = np.clip(np.dot(at - p, d) / max(np.dot(d, d), 1e-9), 0, 1)
                dist = np.linalg.norm(p + t * d - at)
                if best is None or dist < best[0]:
                    best = (dist, d / np.linalg.norm(d))
            u = best[1]
            half = g.get('width', 256) / 2 / W.TILE
            out.append((tid, [list(at - u * half), list(at + u * half)]))
    for enc in cfg.get(mp.stem) or []:
        for seal in enc.get('seals', []):
            out.append((enc['name'], seal))
    return out


def check_gates(mp, cfg, errors, listing):
    tiles = mp.tiles
    seen = []
    for name, seal in gate_lines(mp, cfg):
        if True:
            a, b = np.array(seal[0], float), np.array(seal[1], float)
            if any(np.linalg.norm((a + b) / 2 - m) < 0.5 for m in seen):
                continue
            seen.append((a + b) / 2)
            ax = b - a
            L = np.linalg.norm(ax)
            if L < 1e-6:
                continue
            u = ax / L
            normal = np.array([-u[1], u[0]])
            covered = []
            # the road tiles the passage crosses: sample the seal line and a cell either side of it
            for k in range(0, 97):
                t = -1.0 + k / 96 * (L + 2.0)     # the passage and a cell beyond each end: the road's whole width
                hit = False
                for off in (-0.4, 0.0, 0.4):
                    p = a + u * t + normal * off
                    r, c = int(math.floor(p[1])), int(math.floor(p[0]))
                    if 0 <= r < 128 and 0 <= c < 128 and tiles[r, c] in ROAD_TILES:
                        hit = True
                if hit:
                    covered.append(t)
            if not covered:
                continue
            # the road's middle along the seal: the middle of the road cells' extent, measured on the seal line
            lo_t, hi_t = min(covered), max(covered)
            # widen to the whole cells under the samples
            mid = (lo_t + hi_t) / 2
            off = (mid - L / 2) * W.TILE
            if listing:
                print('  %s %s gate %s: road middle %+d from the passage middle' % (mp.stem, name, seal, off))
            if abs(off) > ROAD_OFF:
                errors.append(('gates.road_off', mp.stem, name, 'the road through the gate at %s is centred %d '
                               'off the passage\'s middle: it runs into the gate\'s tower; put the gate on the road '
                               'tiles\' middle (a cell\'s middle, x.5)' % ([[round(float(v), 2) for v in pt] for pt in seal], off)))


# ------------------------------------------------------------------------------------------------ culverts

def check_culverts(mp, faces, errors, listing):
    for tid, s in mp.things.items():
        if s.get('kind') != 'culvert' or tid not in mp.models:
            continue
        rec = [r for r in mp.records if r['name'] == tid]
        verts = [np.array([[v['x'], v['y'], v['z']] for v in r['vertices']], float) for r in rec]
        water, dark = None, None
        for r, vs in zip(rec, verts):
            for f in r['faces']:
                pts = vs[f['vertex_indices'][:f['vertex_count']]]
                if f['texture_name'].lower() in DARK:
                    dark = pts
                elif f['attributes'] & FLUID and water is None and np.ptp(pts[:, 2]) < 1:
                    water = pts    # the first water face is the tunnel's (the outflow follows)
        if water is None or dark is None:
            continue
        front_xy = world(s['at'])
        dark_c = dark[:, :2].mean(0)
        depth = float(np.linalg.norm(dark_c - front_xy))
        if depth < 1:
            continue
        back_dir = (dark_c - front_xy) / depth      # from the mouth's front to its dark face
        wz = float(water[:, 2].mean())
        crown = float(dark[:, 2].max())
        # ground inside the tunnel
        inside = max(float(mp.terrain.ground(*(front_xy + back_dir * depth * f))) for f in (0.25, 0.5, 0.75, 1.0))
        if inside - wz > 16:
            errors.append(('culverts.ground_inside', mp.stem, tid, 'the land inside its tunnel stands %d over the '
                           'tunnel\'s water: grass climbs in under the dark face' % (inside - wz)))
        # dry water
        wc = water[:, :2].mean(0)
        corners = np.vstack([water[:, :2], wc[None, :]])
        wet, _ = mp.terrain.blocked(corners[:, 0], corners[:, 1])
        g = float(np.min(mp.terrain.ground(corners[:, 0], corners[:, 1])))
        if not bool(wet.any()) and wz > g + 1:
            errors.append(('culverts.dry_water', mp.stem, tid, 'its water lies on dry land, %d over it: a flat strip '
                           'of water in a dry mouth (D-95: no water on dry land)' % (wz - g)))
        # open sides: look in at each side half-way along the tunnel
        across = np.array([back_dir[1], -back_dir[0]])
        half_w = float(np.abs((dark[:, :2] - dark_c) @ across).max())
        thick = float(s.get('thickness', 64))
        mid = front_xy + back_dir * min(depth - 4, thick + (depth - thick) * 0.5)
        wall_w = float((s.get('wall') or [s.get('width', 288) + 288])[0])
        open_at = []
        for sign in (1, -1):
            for z in np.linspace(wz + 24, crown - 16, 4):
                start = np.append(mid + sign * across * (max(half_w, wall_w / 2) + 48), z)
                if float(mp.terrain.ground(start[0], start[1])) > z:
                    continue
                end = np.append(mid, z)
                if terrain_hit(mp, start, end) is not None:
                    continue
                if faces.first_hit(start, end, facing_only=True) is None:
                    open_at.append((sign, z))
        if listing:
            print('  %s %s depth %d water %d inside %+d open %d' % (mp.stem, tid, depth, wz, inside - wz, len(open_at)))
        if open_at:
            errors.append(('culverts.open_side', mp.stem, tid, 'its tunnel is open at the side (%d of 8 looks in see '
                           'no face): the block\'s side shows the tunnel cut through' % len(open_at)))


# ------------------------------------------------------------------------------------------------ actors

def ground_rows():
    """The monster rows that walk (not `Fly` Y) and do not swim (no swimmer modifier, not of the `Swimmer` kind in
    bolster_monsters.txt: MM6's sea serpents and, since D-200, the Xeen octopods walk on water), engine and Xeen
    tables."""
    rows = set()
    for path in (xeenlib.ROOT / 'assets_dev/engine/data_tables/monster_data.txt', xeenlib.WORLD / 'data_tables/monster_data.txt'):
        for line in path.read_text(encoding='latin-1').splitlines():
            f = line.split('\t')
            if len(f) > 10 and f[0].strip().isdigit() and f[9].strip().upper() == 'N':
                rows.add(f[0].strip())
    mods = (xeenlib.WORLD / 'modifiers.yml').read_text()
    for row in list(rows):
        if '\n  %s:' % row in mods and 'swim' in mods.split('\n  %s:' % row, 1)[1].split('\n  1', 1)[0]:
            rows.discard(row)
    for path in (xeenlib.ROOT / 'assets_dev/engine/data_tables/bolster_monsters.txt',
                 xeenlib.WORLD / 'data_tables/bolster_monsters.txt'):
        for line in path.read_text(encoding='latin-1').splitlines():
            f = line.split('\t')
            if len(f) > 3 and f[0].strip().isdigit() and 'Swimmer' in (f[2].strip(), *f[3].split(',')):
                rows.discard(f[0].strip())
    return rows


def check_actors(mp, errors, listing):
    """`actors.over_water` (F24): a walking townsperson or guard (a peaceful actor: `hostile: false`, a talking NPC, or
    one of a group the sketch's relations make friendly) placed over water, on a bridge: its home is over the creek, it
    wanders back there and steps off the bridge's side into the water against the rail (Vertigo Bridge, pin p1)."""
    walkers = ground_rows()
    for k, a in enumerate(mp.sketch.get('actors') or []):
        at = a.get('at')
        if not at or a.get('hidden') or a.get('hostile') is True:
            continue
        if str(a.get('monster')) not in walkers:
            continue      # a flyer, a swimmer or an unknown row
        x, y = W.cell_to_world(at)
        wet, _ = mp.terrain.blocked(np.array([x]), np.array([y]))
        if bool(wet[0]):
            errors.append(('actors.over_water', mp.stem, 'actor %d (%s)' % (k, a.get('monster')), 'starts over water '
                           'at cell (%.2f, %.2f) (on a bridge or a shore): it wanders back there and sticks against '
                           'the rail or in the water; start it on land' % tuple(at)))


# ------------------------------------------------------------------------------------------------ driver

class FitMap(W.Map):
    def __init__(self, stem, odm=None, sketch=None):
        super().__init__(stem, odm, sketch)
        from map_export import parse_odm_file
        odm = Path(odm) if odm else xeenlib.WORLD / 'maps' / f'{stem}.odm'
        self.odm_path = odm
        payload = parse_odm_file(odm)['payload']
        self.records = payload['bmodels']
        self.tiles = np.array(payload['tile_map']).reshape(128, 128)


def outdoor_stems():
    return sorted(p.stem for p in (xeenlib.WORLD / 'maps').glob('xeen_*.odm'))


PLINTH = 192             # a building's floor this far over the lowest land under its walls stands on a tall plinth


PLINTH_RING = 16         # points on a round part's ring (D-199)


def plinth_points(s):
    """The cell points under a building's walls (D-199, 2026-11-26): each part's own footprint, a round part's centre
    and PLINTH_RING points on its ring at its radius, a rectangle part's corners, edges' middles and middle (parts in
    units from the plot's north-west corner, turned with the building about its plot's middle); the plot rectangle's
    for a building without parts."""
    x0, y0 = float(s['at'][0]), float(s['at'][1])
    w, h = float(s['size'][0]), float(s['size'][1])
    parts = [part for part in s.get('parts') or [] if isinstance(part, dict) and 'at' in part]
    points = []
    for part in parts:
        px, py = x0 + float(part['at'][0]) / 512.0, y0 + float(part['at'][1]) / 512.0
        if part.get('shape') == 'round' or 'radius' in part:
            r = float(part.get('radius') or 0) / 512.0
            points.append((px, py))
            angles = [2 * math.pi * i / PLINTH_RING for i in range(PLINTH_RING)]
            points += [(px + r * math.cos(a), py + r * math.sin(a)) for a in angles]
        elif part.get('size'):
            pw, ph = float(part['size'][0]) / 512.0, float(part['size'][1]) / 512.0
            points += [(px + pw * fx, py + ph * fy) for fx in (0.0, 0.5, 1.0) for fy in (0.0, 0.5, 1.0)]
    if not points:
        points = [(x0 + w * fx, y0 + h * fy) for fx in (0.0, 0.5, 1.0) for fy in (0.0, 0.5, 1.0)]
    turn = math.radians(float(s.get('turn') or 0))
    if turn:
        cx, cy = x0 + w / 2.0, y0 + h / 2.0       # clockwise seen from above, y running south
        points = [(cx + (x - cx) * math.cos(turn) - (y - cy) * math.sin(turn),
                   cy + (x - cx) * math.sin(turn) + (y - cy) * math.cos(turn)) for x, y in points]
    return points


def check_plinths(mp, errors, listing):
    """`houses.plinth` (F73, 2026-11-26, D1 p3 "the mill is in the air"): a building whose sketch `floor` stands more
    than PLINTH over the lowest land under its walls (plinth_points: each part's own footprint, D-199) stands on a tall
    stone plinth over a falling bank and reads as built in the air (Miller Dunn's mill over the gorge's lip, 268).
    A building over water (a quay house, a mill race) is not judged where the land is a water tile."""
    for tid, s in mp.things.items():
        if s.get('kind') != 'building' or s.get('floor') is None or 'at' not in s or not s.get('size'):
            continue
        if min(float(s['size'][0]), float(s['size'][1])) < 0.5:
            continue          # posts, benches, lids: they stand where they are put (the rope bridge's posts)
        low = None
        for cx, cy in plinth_points(s):
            p = world((cx, cy))
            if bool(mp.terrain.blocked(np.array([p[0]]), np.array([p[1]]))[0][0]):
                continue
            g = float(mp.terrain.ground(p[0], p[1]))
            if low is None or g < low[0]:
                low = (g, cx, cy)
        if low is None:
            continue
        rise = float(s['floor']) - low[0]
        if listing:
            print('  %s %s: plinth %d' % (mp.stem, tid, rise))
        if rise > PLINTH:
            errors.append(('houses.plinth', mp.stem, tid, 'its floor stands %d over the land at cell %.2f, %.2f: a '
                           'tall plinth over a bank; move it onto level land or level its plot' % (rise, low[1], low[2])))


THROUGH_SHARE = 0.6      # a scattered tree's trunk this far into a placed decoration's drawn radius grows through it


def check_through(mp, errors, listing):
    """`decorations.through` (F73, 2026-11-26, X7 p7 "stone and tree are clipping together"): a scattered tree, bush or
    rock (a scene decoration the sketch does not place) standing inside a placed decoration's drawn footprint: the
    studio's scatter keeps off buildings and bmodel things, not placed decorations (REQUEST to the studio), so a dead
    tree grew out of a basalt boulder on X7's crag."""
    placed = {}
    sketch_at = set()     # every decoration the sketch places (hidden ones and long pieces too): not scattered
    for tid, s in mp.things.items():
        if s.get('kind') != 'decoration' or 'at' not in s:
            continue
        p = world(s['at'])
        sketch_at.add((int(round(p[0])), int(round(p[1]))))
        if s.get('hidden'):
            continue
        name = str(s.get('decoration', '')).lower()
        reach, _ = deco_footprint.footprint(name)
        if 64 <= reach <= 384:    # round pieces; a hull piece or a Sphinx is long, judged by its faces elsewhere
            placed[tid] = (p, reach, name)
    if not placed:
        return
    for (x, y), items in scene_decorations(mp).items():
        if any(abs(x - a) <= 1 and abs(y - b) <= 1 for a, b in sketch_at):
            continue
        for name, _z in items:
            for tid, (p, reach, pname) in placed.items():
                d = math.hypot(x - p[0], y - p[1])
                if d < reach * THROUGH_SHARE:
                    if listing:
                        print('  %s %s: %s %d inside' % (mp.stem, tid, name, d))
                    errors.append(('decorations.through', mp.stem, tid, 'a scattered %s stands %d from the middle of '
                                   '%s (drawn radius %d): it grows through it' % (name, d, pname, reach)))


ROOT_SLOPE_MOST = 0.95   # a root buttress's fall over its depth: steeper is a slope the party cannot walk (0.7077)
BUTTRESS_PENDING = False  # an error since D1 and D2 took the studio's buttress `front` (xeen-fb6-outdoor2, 2026-11-27)


def check_buttresses(mp, errors, listing):
    """`houses.buttress_step` (F79, 2026-11-27, D2 p3 "an invisible wall"): a part's `buttresses` whose front stands
    over the floor (height over depth) or whose top slopes more steeply than ROOT_SLOPE_MOST: a low end face and a
    45-degree top beside a trunk that the party sticks on, unseen at the view's edge (D2's great tree). Roots run
    into the ground at about 30 degrees, walked over."""
    def plots(node):
        if isinstance(node, dict):
            if isinstance(node.get('parts'), list):
                yield node.get('id') or node.get('building'), node
            for value in node.values():
                yield from plots(value)
        elif isinstance(node, list):
            for value in node:
                yield from plots(value)
    for tid, s in plots(mp.sketch):
        for part in s.get('parts') or []:
            b = part.get('buttresses') if isinstance(part, dict) else None
            if not isinstance(b, dict):
                continue
            depth, height = float(b.get('depth', 64)), float(b.get('height', 0) or 0)
            front = float(b['front']) if 'front' in b else height - depth
            if (height - front) <= depth * ROOT_SLOPE_MOST:
                continue
            text = ('%s: buttresses %d high over %d deep, their fronts %d over the floor: a top too steep to walk, '
                    'a root the party sticks on; at most %.2f fall over the depth' % (
                        part.get('id'), height, depth, front, ROOT_SLOPE_MOST))
            if BUTTRESS_PENDING:
                if listing:
                    print('  pending houses.buttress_step %s %s %s' % (mp.stem, tid, text))
                continue
            errors.append(('houses.buttress_step', mp.stem, tid, text))


FOOT_GAP = 24            # a building's walls ending this far over the land under them: open air under the wall


def check_foot_gap(mp, errors, listing):
    """`houses.foot_gap` (F80, 2026-11-27, D6 p5): see the module's docstring."""
    for name, models in mp.models.items():
        thing = mp.things.get(name) or mp.things.get(name.split('#')[0]) or {}
        doorway = thing.get('kind') == 'doorway'      # F91 (2026-11-30): a doorway's frame and hood cheeks too
        if not (name.startswith('building:') or thing.get('kind') == 'building' or doorway) or thing.get('on'):
            continue
        parts = [part for part in thing.get('parts') or [] if isinstance(part, dict)]
        if parts and all(float(part.get('bottom') or 0) > 0 for part in parts):
            continue          # a lintel over a gate, a crown on a tower: it stands on another model
        if thing.get('size') and min(float(thing['size'][0]), float(thing['size'][1])) < 0.5:
            continue          # posts, a barred window on a wall
        worst = None
        for m in models:
            foot = float(m.lo[2])
            for pts, n, _solid in m.faces:
                if abs(n[2]) > 0.3 or float(pts[:, 2].min()) > foot + 4:
                    continue
                low = pts[np.abs(pts[:, 2] - foot) <= 4]
                if len(low) < 2:
                    continue
                far = int(np.argmax(np.hypot(low[:, 0] - low[0, 0], low[:, 1] - low[0, 1])))
                a, b = low[0, :2], low[far, :2]
                ts = np.linspace(0.0, 1.0, max(1, int(np.hypot(*(b - a)) / 32)) + 1)
                xs, ys = a[0] + (b[0] - a[0]) * ts, a[1] + (b[1] - a[1]) * ts
                wet = mp.terrain.blocked(xs, ys)[0]
                for x, y, g, w in zip(xs, ys, mp.terrain.ground(xs, ys), wet):
                    if not w and (worst is None or foot - float(g) > worst[0]):
                        worst = (foot - float(g), x / 512.0 + 64, 64 - y / 512.0, foot)
        if worst is None:
            continue
        if listing:
            print('  %s %s: foot %d over the land' % (mp.stem, name, worst[0]))
        if worst[0] > FOOT_GAP and doorway:
            errors.append(('doorways.foot_gap', mp.stem, name, 'its frame ends at %d, %d over the land at cell %.2f, '
                           '%.2f: open air under the frame or its hood; stand it at the slope\'s foot on level land '
                           '(a terrace under its frame and hood)' % (worst[3], worst[0], worst[1], worst[2])))
        elif worst[0] > FOOT_GAP:
            errors.append(('houses.foot_gap', mp.stem, name, 'its walls end at %d, %d over the land at cell %.2f, '
                           '%.2f: open air under the wall; carry them down with `foundation`' % (
                               worst[3], worst[0], worst[1], worst[2])))


PROUD = 96               # a doorway's frame top this far over what stands behind it: its back shows over the slope
PROUD_BEHIND = 24        # ... measured this far behind its back
PROUD_SLOPE = 128        # ... where the land behind it stands this much over the land before it: a frame on a slope


def check_doorways(mp, errors, listing):
    """`doorways.proud` (2026-11-27, D6's boarded mines on the crag's foot, after/d6/01-d6_mine1_close.png): a
    `doorway` set against a slope (the land PROUD_BEHIND behind its back more than PROUD_SLOPE over the land as far
    before its front; the back is the side away from the way its door looks: `facing`, s when left out, turned
    `turn` clockwise) whose frame's top stands more than PROUD over the land behind it, with no other model's face
    within 96 behind it there: its top and back stand out over the hillside. Fix: a `depth` that reaches back into
    the slope (or set it lower). A doorway on level land is a free-standing way in and not judged."""
    looks = {'s': (0.0, -1.0), 'n': (0.0, 1.0), 'e': (1.0, 0.0), 'w': (-1.0, 0.0)}
    faces = None
    for tid, s in mp.things.items():
        if s.get('kind') != 'doorway' or tid not in mp.models or s.get('hidden'):
            continue
        dx, dy = looks.get(s.get('facing', 's'), (0.0, -1.0))
        t = math.radians(float(s.get('turn') or 0))
        front = np.array([dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)])
        side = np.array([-front[1], front[0]])
        own = mp.models[tid]
        pts = np.concatenate([np.concatenate([f[0] for f in m.faces]) for m in own])
        top = float(pts[:, 2].max())
        along = pts[:, :2] @ front
        lo, hi = float((pts[:, :2] @ side).min()), float((pts[:, :2] @ side).max())
        us = np.linspace(lo + 8, hi - 8, max(2, int((hi - lo) / 32) + 1))
        back = side * 0 + front * (float(along.min()) - PROUD_BEHIND)
        ahead = front * (float(along.max()) + PROUD_BEHIND)
        before = float(np.mean([mp.terrain.ground(*(ahead + side * u)) for u in us]))
        worst = None
        for u in us:
            q = back + side * u
            ground = float(mp.terrain.ground(q[0], q[1]))
            if ground - before <= PROUD_SLOPE:
                continue                # level land behind it here: no slope to be set into
            reach = ground
            if reach < top - PROUD:     # a wall or a rock right behind it (a tower's door, a gate in a castle)
                faces = faces or Faces(mp)
                a = np.array([q[0] + front[0] * (PROUD_BEHIND + 4), q[1] + front[1] * (PROUD_BEHIND + 4), top - PROUD])
                b = np.array([q[0] - front[0] * 96, q[1] - front[1] * 96, top - PROUD])
                if faces.first_hit(a, b, facing_only=False, skip_name=tid) is not None:
                    reach = top
            if worst is None or top - reach > worst[0]:
                worst = (top - reach, q, ground - before)
        if worst is None:
            if listing:
                print('  %s %s: on level land' % (mp.stem, tid))
            continue
        if listing:
            print('  %s %s: top %d over what stands behind it, on a slope rising %d' % (mp.stem, tid, worst[0],
                                                                                         worst[2]))
        if worst[0] > PROUD:
            errors.append(('doorways.proud', mp.stem, tid, 'its frame\'s top (%d) stands %d over the slope behind it '
                           '(rising %d from its front) at cell (%.2f, %.2f): the frame stands out of the hillside; '
                           'give it a `depth` that reaches into the slope, or set it lower' % (
                               top, worst[0], worst[2], *W.world_to_cell(*worst[1]))))


IN_BUILDING_FOOT = 64     # a tree whose foot is this near the land under it stands on the ground (not a crown on a trunk)


def check_in_building(mp, errors, listing):
    """`decorations.in_building` (F80, 2026-11-27, D3 p3 "the tree is inside the building", p11 "tree is stuck in
    house"): a tree (a placed or scattered decoration named tree or palm) standing on the land inside a building,
    under one of its roofs or floors (a face of the building's model over its foot, its plan around the foot): its
    crown grows out of the roof (Sandcaster's palms in house 7 and the Appraiser's Tower). A crown set on a tree
    house's trunk (D2's treetops, its foot far over the land) is not one."""
    buildings = [(name, m) for name, ms in mp.models.items() for m in ms
                 if (name.startswith('building:') or (mp.things.get(name) or {}).get('kind') == 'building')
                 and not (mp.things.get(name) or {}).get('hidden') and m.hull is not None]
    for (x, y), items in scene_decorations(mp).items():
        for name, z in items:
            if 'tree' not in name and 'palm' not in name:
                continue
            if z - float(mp.terrain.ground(x, y)) > IN_BUILDING_FOOT:
                continue
            for bname, m in buildings:
                if not (m.lo[0] < x < m.hi[0] and m.lo[1] < y < m.hi[1]) or m.hi[2] < z + 64 \
                        or not W.in_polygon((x, y), m.hull):
                    continue
                if any(abs(n[2]) >= 0.3 and pts[:, 2].min() > z + 32 and W.in_polygon((x, y), pts[:, :2])
                       for pts, n, _solid in m.faces):
                    if listing:
                        print('  %s %s: %s inside' % (mp.stem, bname, name))
                    errors.append(('decorations.in_building', mp.stem, bname, 'a %s stands inside it at cell %.2f, '
                                   '%.2f: its crown grows out of the roof; move it into a yard' % (
                                       name, *W.world_to_cell(x, y))))
                    break


RAMP = 96                # the land this much higher (or lower) at a wall's foot than a cell out on level street
RAMP_RUN = 128           # ... along at least this much of the wall's face


FOOTING = 48             # a top narrower than this is no ground (a rail, a parapet's or a kerb's top): a party of 74
#                          does not stand on it (stair treads are 54 or more, fence rails 8-16; 2026-11-27, X1's
#                          garden fence along terrace_wall_4's back read as a step behind it)


def _narrowest(xy):
    """The least width of a convex outline (over its edges' normals)."""
    best = float('inf')
    for i in range(len(xy)):
        e = xy[(i + 1) % len(xy)] - xy[i]
        length = float(np.linalg.norm(e))
        if length < 1e-6:
            continue
        s = xy @ (np.array([-e[1], e[0]]) / length)
        best = min(best, float(s.max() - s.min()))
    return best


def _surface_tops(mp):
    return [(pts, pts[:, :2].min(0), pts[:, :2].max(0)) for m in mp.all_models() for pts, n, solid in m.faces
            if n[2] > 0.7 and solid and _narrowest(pts[:, :2]) >= FOOTING]


def _surface(mp, tops, p):
    """What a party stands on at p: the land, or a paving's or deck's top up to 288 over it."""
    g = float(mp.terrain.ground(p[0], p[1]))
    best = g
    for pts, lo, hi in tops:
        if lo[0] <= p[0] <= hi[0] and lo[1] <= p[1] <= hi[1]:
            z = float(pts[:, 2].max())
            if g - 8 <= z <= g + 288 and z > best and W.in_polygon(p, pts[:, :2]):
                best = z
    return best


def check_ramps(mp, errors, listing):
    """`walls.ramp` and `walls.trench` (F79/F80, 2026-11-27, D3 p4-p6 "level the ground", "fill that hole"): a
    wall standing inside a district with plots (both its sides in it: a town's streets, yards and courts), the ground at a wall's foot stands more than RAMP over
    (a ramp: a terrace's one-cell step left in front of its retaining wall) or under (a trench: a road's bed dug
    into the terrace behind it) the ground a cell out, where the ground runs level beyond (a street; a hillside
    falling past the wall is not one), over at least RAMP_RUN of a face. The ground is the land or a paving's top
    (platform, stairs, deck) over it, never a top narrower than FOOTING (a fence's rail, a parapet)."""
    towns = [[world(c) for c in d['polygon']] for d in mp.sketch.get('districts') or []
             if d.get('polygon') and d.get('plots')]
    if not towns:
        return
    tops = _surface_tops(mp)
    models = list(mp.all_models())
    for tid, s in wall_things(mp):
        if float(s.get('thickness', 128)) <= 48:
            continue            # a gate's leaf
        gates = [(world(g['at']), g.get('width', 256) / 2 + 96) for g in s.get('gates') or [] if 'at' in g]
        found = {}
        for m in mp.models[tid]:
            for pts, n, solid in m.faces:
                if not solid or abs(n[2]) > 0.3:
                    continue
                low = pts[:, 2].min()
                bottom = pts[np.abs(pts[:, 2] - low) < 2.0]
                if len(bottom) < 2:
                    continue
                a = bottom[np.argmin(bottom[:, 0] + bottom[:, 1])][:2]
                b = bottom[np.argmax(bottom[:, 0] + bottom[:, 1])][:2]
                length = float(np.linalg.norm(b - a))
                if length < RAMP_RUN or length <= float(s.get('thickness', 128)) + 8:
                    continue        # an end face
                n2 = n[:2] / max(np.linalg.norm(n[:2]), 1e-9)
                k = max(1, int(length // 64))
                for i in range(k):
                    q = a + (b - a) * ((i + 0.5) / k)
                    p0, p1, p2 = q + n2 * 24, q + n2 * 512, q + n2 * 1024
                    behind = q - n2 * (float(s.get('thickness', 128)) + 24)
                    if any(np.linalg.norm(q - c) < r for c, r in gates) \
                            or not any(W.in_polygon(p0, t) and W.in_polygon(behind, t) for t in towns):
                        continue    # a wall inside a district (a town's outer wall over a bank outside it is not)
                    if bool(mp.terrain.blocked(np.array([p0[0], p1[0]]), np.array([p0[1], p1[1]]))[0].any()):
                        continue
                    z0 = float(mp.terrain.ground(p0[0], p0[1])) + 40
                    if any(o.lo[0] <= p0[0] <= o.hi[0] and o.lo[1] <= p0[1] <= o.hi[1]
                           and o.contains(np.array([p0[0], p0[1], z0])) for o in models):
                        continue    # another piece stands at the foot
                    g0, g1, g2 = (_surface(mp, tops, p) for p in (p0, p1, p2))
                    if abs(g1 - g2) > 24:
                        continue    # no level street a cell out
                    for rule, rise in (('walls.ramp', g0 - g1), ('walls.trench', g1 - g0)):
                        if rise > RAMP:
                            f = found.setdefault(rule, [0.0, 0.0, None])
                            f[0] += length / k
                            if rise > f[1]:
                                f[1], f[2] = rise, q
        for rule, (run, rise, q) in sorted(found.items()):
            if listing:
                print('  %s %s %s: %d along, %d' % (mp.stem, tid, rule, run, rise))
            if run >= RAMP_RUN:
                what = ('the ground climbs %d to its foot within a cell of level street' if rule == 'walls.ramp' else
                        'the ground falls %d to its foot within a cell of level ground')
                errors.append((rule, mp.stem, tid, (what + ', %d along it, at cell (%.2f, %.2f): a %s against the '
                               'wall; put the step behind it or level the ground') % (
                                   rise, run, *W.world_to_cell(*q), 'ramp' if rule == 'walls.ramp' else 'trench')))


def door_sills(mp):
    """(middle [x, y], sill z) of every door face of the map's models (door_check.py's door classes)."""
    import door_check as D
    classes = D.load_classes(xeenlib.ROOT / 'assets_dev')
    out = []
    for record in mp.records:
        verts = np.array([[v['x'], v['y'], v['z']] for v in record['vertices']], float)
        for face in record['faces']:
            row = classes.get(face['texture_name'].lower())
            if not row or not row.get('door'):
                continue
            pts = verts[face['vertex_indices'][:face['vertex_count']]]
            if len(pts) >= 3:
                out.append((pts[:, :2].mean(0), float(pts[:, 2].min())))
    return out


def check_stair_heads(mp, errors, listing):
    """F100 stairs.head_gap (see the module's docstring)."""
    models = list(mp.all_models())
    doors = door_sills(mp)
    for tid, s in mp.things.items():
        if s.get('kind') != 'stairs' or not isinstance(s.get('line'), list) or len(s['line']) != 2:
            continue
        foot, head = world(s['line'][0]), world(s['line'][1])
        way = head - foot
        length = float(np.linalg.norm(way))
        if length < 1.0:
            continue
        way /= length
        across = np.array([-way[1], way[0]])
        half = max(float(s.get('width', 256.0)) * 0.5 - 32.0, 0.0)
        top = float(s['top']) if 'top' in s else (float(mp.terrain.ground(foot[0], foot[1])) + float(s.get('raise', 0.0))
                                                  + float(s.get('rise', 256.0)))
        own = [m for m in models if m.name != tid]
        # a flight up to a door (X1's town hall steps): the door's sill at its top tread, within its width and 64
        # past its head, is the level it climbs to
        if any(abs(sill - top) <= HEAD_GAP and float(np.linalg.norm(c - head)) <= half + 32.0 + 64.0
               for c, sill in doors):
            if listing:
                print('  %s %s stairs: up to a door' % (mp.stem, tid))
            continue
        worst = (0.0, None)
        for f in (32.0, 96.0, 160.0):
            for u in (-half, 0.0, half):
                p = head + way * f + across * u
                z = float(mp.terrain.ground(p[0], p[1]))
                deck = _up_z(own, p, top=top + HEAD_GAP + 8)
                if deck is not None and deck > z:
                    z = deck
                if abs(z - top) > abs(worst[0]):
                    worst = (z - top, p)
        if listing:
            print('  %s %s stairs: top %d, past the head at most %+d' % (mp.stem, tid, top, worst[0]))
        if abs(worst[0]) > HEAD_GAP:
            errors.append(('stairs.head_gap', mp.stem, tid, 'the ground past its head lies %+d off its top tread (%d) '
                           'at cell (%.2f, %.2f): the flight stops short of the level it climbs to; run it from level '
                           'land to level land (F100)' % (worst[0], top, *W.world_to_cell(*worst[1]))))


def check_no_door(mp, errors, listing):
    """D-250 buildings.no_door (see the module's docstring)."""
    for tid, s in mp.things.items():
        if s.get('kind') != 'building' or s.get('door') != 'none':
            continue
        words = (str(tid) + ' ' + str(s.get('title') or '')).lower()
        if any(word in words for word in NO_DOOR_EXEMPT):
            continue
        parts = [part for part in s.get('parts') or [] if isinstance(part, dict)]
        closed = [part for part in parts if str(part.get('roof', 'gable')) in ('gable', 'hip', 'cone', 'flat')
                  and not part.get('posts') and 'bottom' not in part and float(part.get('wall_height', 256)) >= 192]
        if not closed:
            continue
        if listing:
            print('  %s %s: doorless, %d closed parts' % (mp.stem, tid, len(closed)))
        errors.append(('buildings.no_door', mp.stem, tid, '%r is a closed, roofed building with `door: none`: it shows '
                       'no door on any side; give it its kit\'s door (a plot `door` that opens nothing, D-189) on the '
                       'side facing its street, or keep it in town_fit_kept.yml with the reason (D-250)'
                       % (s.get('title') or tid)))


def check_map(stem, odm=None, sketch=None, listing=False):
    errors = []
    mp = FitMap(stem, odm, sketch)
    faces = Faces(mp)
    cfg = yaml.safe_load(W.CONFIG.read_text()) or {}
    check_walls(mp, faces, errors, listing)
    check_doors(mp, errors, listing)
    check_gates(mp, cfg, errors, listing)
    check_culverts(mp, faces, errors, listing)
    check_actors(mp, errors, listing)
    check_bridges(mp, errors, listing)
    check_houses(mp, cfg, errors, listing)
    check_pieces(mp, errors, listing)
    check_props(mp, errors, listing)
    check_platforms(mp, errors, listing)
    check_overhangs(mp, errors, listing)
    check_slopes(mp, errors, listing)
    check_plinths(mp, errors, listing)
    check_foot_gap(mp, errors, listing)
    check_through(mp, errors, listing)
    check_in_building(mp, errors, listing)
    check_ramps(mp, errors, listing)
    check_doorways(mp, errors, listing)
    check_buttresses(mp, errors, listing)
    check_snow(mp, errors, listing)
    check_stair_heads(mp, errors, listing)
    check_no_door(mp, errors, listing)
    return errors


def check_all(stems=None, listing=False):
    errors = []
    for stem in stems or outdoor_stems():
        errors += check_map(stem, listing=listing)
    return errors


PENDING = Path(__file__).resolve().with_name('town_fit_pending.yml')


def pending():
    """Sites found on 2026-11-23 on maps not yet rebuilt (town_fit_pending.yml: `<stem>: [<rule> <thing>, ...]`): a
    warning until their map's next rebuild fixes them; an entry whose fault is gone is an error (drop it)."""
    data = yaml.safe_load(PENDING.read_text()) if PENDING.exists() else {}
    return {(stem, entry) for stem, entries in (data or {}).items() for entry in entries or []}


def towns_check():
    """(errors, notes) as text lines for towns.py --strict."""
    known = pending()
    errors, notes, seen = [], [], set()
    for rule, stem, what, text in drop_kept(check_all())[0]:
        key = (stem, '%s %s' % (rule, what))
        seen.add(key)
        line = 'town_fit %s %s %s: %s' % (rule, stem, what, text)
        (notes if key in known else errors).append(line + (' (pending its map\'s rebuild)' if key in known else ''))
    for stem, entry in sorted(known - seen):
        errors.append('town_fit %s: %s is fixed: drop it from tools/xeen/town_fit_pending.yml' % (stem, entry))
    return errors, notes


KEPT = Path(__file__).resolve().with_name('town_fit_kept.yml')


def drop_kept(errors):
    """Split the findings into errors and those town_fit_kept.yml keeps (with the reason)."""
    import fnmatch
    entries = (yaml.safe_load(KEPT.read_text()) or []) if KEPT.exists() else []
    out, kept = [], []
    for rule, stem, what, text in errors:
        hit = next((e for e in entries if fnmatch.fnmatch(stem, e.get('map', '')) and e.get('rule') == rule
                    and fnmatch.fnmatch(what, e.get('thing', ''))), None)
        if hit:
            kept.append((rule, stem, what, text, hit.get('reason', '')))
        else:
            out.append((rule, stem, what, text))
    return out, kept


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('stems', nargs='*')
    ap.add_argument('--odm')
    ap.add_argument('--sketch')
    ap.add_argument('--list', action='store_true')
    args = ap.parse_args()
    if args.odm:
        stem = args.stems[0] if args.stems else Path(args.odm).stem
        errors = check_map(stem, args.odm, args.sketch, args.list)
    else:
        errors = check_all(args.stems or None, args.list)
    errors, kept = drop_kept(errors)
    for rule, stem, what, text, reason in kept:
        print('kept %s %s %s: %s (%s)' % (rule, stem, what, text, reason))
    # 2026-12-17: the sites town_fit_pending.yml lists (found when a rule was added, on maps not rebuilt in that round)
    # are warnings here too, as in towns.py --strict; a listed site that passes now is an error (drop it)
    known, seen, waiting = pending(), set(), []
    for rule, stem, what, text in errors:
        key = (stem, '%s %s' % (rule, what))
        seen.add(key)
        if key in known:
            waiting.append((rule, stem, what, text))
            print('pending %s %s %s: %s (until its map\'s next rebuild)' % (rule, stem, what, text))
    errors = [e for e in errors if e not in waiting]
    checked = set(args.stems) if args.stems else ({stem} if args.odm else set(outdoor_stems()))
    for stem, entry in sorted(known - seen):
        if stem in checked:
            errors.append(('pending.fixed', stem, entry, 'fixed: drop it from tools/xeen/town_fit_pending.yml'))
    for rule, stem, what, text in errors:
        print('ERROR %s %s %s: %s' % (rule, stem, what, text))
    print('town_fit_check: %d error(s)' % len(errors))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
