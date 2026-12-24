"""The classic Clouds town kit: Clouds of Xeen's own half-timbered town walls on the houses of a Cloudside map, in
place of MM7's Harmondale half-timber kits (the user's choice of 2026-11-24, after a Discord request for the original
building textures; variant A of level_generation/xeen_art/kit_textures/vertigo_classic, composed so every bay meets
every other: compose.py there).

Every part of a building whose kit (its own, else its building's, else the MM7 default `plaster`) is one of MM7's
half-timber kits (plaster, timber, grey, rich, poor) takes the kit's textures by role. A part that names a wall of
its own (a wreck's planks, a pagoda, a machine of gongs) stays as its generator made it: the kit's bays carry their
own timber frame and would not fit its wall. A door or window the part names itself stays too, except MM7's carved
double-door wings (the Vertigo Town Hall's 7hhr1d1), which become the kit's wing of the original's double door. Its
roof, when it is one of the MM7 half-timber roofs or not named, becomes shingle, or thatch where the house had thatch
(the poor kit, hhp2rf): the original's town well and straw hut. The gable is the wall itself, so the posts and beams
run on up the gable end. The building gets the stone footing `base: cwb1` (as X1's plaster houses had, merge point
16): the bays are storey modules, and the base course falls back to the wall, which would show one and a half
storeys of timber up a wall of one.

Roof edges (the user, 2026-11-24: "the roof outlines deserve some more work"): a box part's gable roof runs on
VERGE past each gable end with a barge board under its edge (Map Studio `verge`; the board in the kit's beam), and
its gable or hip roof reaches EAVES out over the walls, where the part names neither itself. Each gable end and each
side on its own: where a wing, a shed or a tower of the same building stands against it as high as the roof, that end
stays flush (`verge_walls` names the free one) or the part keeps no eaves; a part standing wholly inside the
footprint (a chimney) does not count.

The stone buildings (2026-11-24, after the Vertigo pilot): a part of a district plot (the towns' temples, guilds,
banks, stone farmhouses; not the out-of-town structures) built of MM7's `stone` kit (chb1 fieldstone, the hhm1d door)
takes the classic stone kit, Clouds of Xeen's castle walls (fcstl1/fcstl2: sandstone slabs between courses of dressed
blocks, quoins at the corners, the arched iron-banded door), with the same roof edges, shingle roofs, oak trim and
footing. Textures xvswall, xvswin, xvsdoor, xvscornl, xvscornr (kit royal_castle).

The tower kit (2026-11-24): the dark places (the evil towers, Castle Blackfang, Necropolis) in Clouds of Xeen's
tower walls (ftowr1/ftowr2: big dark blocks, the plank door with its iron ring), dark slate roofs (xtslate). Textures
xvtwall, xvtwin, xvtdoor (kit towers).

Every kit's door picture is one 128 bay. On a single leaf wider than that (a listed `['door', w]` bay over 128: the
Darkside towers' 160 and 192 doors, D-180) the kit lays it once, stretched over the leaf (`{texture, fit: true, size:
[128, 256]}`, D-196); a pair of leaves (`leaves: 2`) takes the kit's wing on each leaf.

The kits' windows (xvwin, xvswin, xvtwin) stand one per bay with a plain bay or a post between, as MM7's framed window
bays (D-211, 2026-11-27): a part with a kit window says `windows: alternate` or `none`, never `all` (apply() raises on
it), and the wall over a ground-storey single door with a kit window beside it is plain (`upper_walls`, _over_door).

Which building takes which kit beyond the rules above, and the rules for Darkside's towns (MM8 stand-ins named at the
building level), are data: classic_kit.yml beside this file. apply(sketch, key) with the map key (x1 ... d6).

Textures (assets_dev/worlds/xeen/textures_x4, registered in source/textures.yml, family cloudside_town):
xvwall, xvwin, xvdoor, xvdoorw, xvcornl, xvcornr, xvbeam, xvridge, xvshgl, xvthat.
"""
import math
import os

import yaml

CONFIG = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'classic_kit.yml')))

KIT = {'wall': 'xvwall', 'window': 'xvwin', 'door': 'xvdoor', 'post_left': 'xvcornl', 'post_right': 'xvcornr',
       'trim': 'xvbeam', 'gable': 'xvwall', 'ridge': 'xvridge'}
STONE_KIT = {'wall': 'xvswall', 'window': 'xvswin', 'door': 'xvsdoor', 'post_left': 'xvscornl',
             'post_right': 'xvscornr', 'trim': 'xvbeam', 'gable': 'xvswall', 'ridge': 'xvridge'}
TOWER_KIT = {'wall': 'xvtwall', 'window': 'xvtwin', 'door': 'xvtdoor', 'post_left': 'xvtwall',
             'post_right': 'xvtwall', 'trim': 'xvbeam', 'gable': 'xvtwall', 'ridge': 'xvridge'}
KITS = {'house': KIT, 'stone': STONE_KIT, 'tower': TOWER_KIT}
# A two-leaf door (`door: {leaves: 2}`) hangs its picture on each leaf, the second mirrored: each kit's wing of the
# original's double door, not its door bay (whose frame and wall would show twice, with a gap between: the user,
# 2026-11-24, on Necropolis).
WINGS = {'house': 'xvdoorw', 'stone': 'xvsdoorw', 'tower': 'xvtdoorw'}
SHINGLE, THATCH, SLATE = 'xvshgl', 'xvthat', 'xtslate'
HALF_TIMBER_KITS = {'plaster', 'timber', 'grey', 'rich', 'poor'}
HALF_TIMBER_ROOFS = {'hhm1rf', 'hhm2rf', 'hhm3rf', 'hhp2rf', '7hhr1rf'}
DEFAULT_KIT = 'plaster'    # MM7's first kit: what a part of a building that names none is built of
OWN_ROLES = ('wall', 'door', 'window')
# MM7's double-door wings on a kit house: one wing of the original's double door (the second leaf hangs it mirrored)
DOOR_WINGS = {'7hhr1d1': 'xvdoorw', '7hhr1d2': 'xvdoorw'}
STOREY = 256           # a kit bay's height: the studio lays walls in rows of it
DOOR_PICTURE = [128, 256]  # every kit's door picture (xvdoor, xvsdoor, xvtdoor): one 128 bay, one storey
FOOTING = 'cwb1'
VERGE = 40                 # how far a gable's slopes run past its ends (map units); the barge board is 24 high
EAVES = 24                 # how far a gable's or hip's roof reaches out over the walls
WALL_HEIGHT = 256          # Map Studio's part defaults
ROOF_ROOM = 512            # how high a roof may stand over its walls, for the overlap test
DEFAULT_ROOF = 'gable'     # MM7's ordinary house roof


def _extent(part):
    """A part's footprint (x0, y0, x1, y1) in its plot's map units and its height range (z0, z1), or None."""
    bottom = part.get('bottom', 0)
    top = bottom + part.get('wall_height', WALL_HEIGHT) + (0 if part.get('roof') == 'none' else ROOF_ROOM)
    if part.get('shape') == 'round' and 'radius' in part:
        cx, cy = part.get('at', [0, 0])
        r = part['radius']
        return (cx - r, cy - r, cx + r, cy + r), (bottom, top)
    if part.get('shape', 'box') == 'box' and 'size' in part:
        x, y = part.get('at', [0, 0])
        return (x, y, x + part['size'][0], y + part['size'][1]), (bottom, top)
    return None


def _blocked(part, others, strip):
    """True when a strip next to the part (x0, y0, x1, y1) meets another part of its building that stands as high as
    the part's roof (a part standing wholly inside the part's own footprint, a chimney, does not count)."""
    own = _extent(part)
    (px0, py0, px1, py1), _ = own
    foot = part.get('bottom', 0) + part.get('wall_height', WALL_HEIGHT)
    sx0, sy0, sx1, sy1 = strip
    for other in others:
        extent = _extent(other)
        if extent is None:
            return True
        (ox0, oy0, ox1, oy1), (oz0, oz1) = extent
        if oz1 <= foot or oz0 >= foot + ROOF_ROOM:
            continue
        if px0 <= ox0 and ox1 <= px1 and py0 <= oy0 and oy1 <= py1:
            continue
        if ox0 < sx1 and ox1 > sx0 and oy0 < sy1 and oy1 > sy0:
            return True
    return False


def _roof_edges(building, part, parts):
    """The eaves and the verge on a box part's gable or hip roof where it names none: the eaves where both eaves
    sides are free (all four sides on a hip), the verge at each gable end that is free; what it did."""
    roof = part.get('roof') or building.get('roof') or DEFAULT_ROOF
    if part.get('shape', 'box') != 'box' or roof not in ('gable', 'hip') or 'eaves_walls' in part or 'posts' in part \
            or 'eaves_walls' in building or _extent(part) is None:
        return ''
    others = [other for other in parts if other is not part]
    (x0, y0, x1, y1), _ = _extent(part)
    along = part.get('ridge_along') or building.get('ridge_along')
    # Map Studio: the ridge runs along the box's first side (east-west) when it is the longer, or as `ridge_along` says.
    east_west = along == 'ew' or (along != 'ns' and (x1 - x0) >= (y1 - y0))
    strips = {'s': (x0, y1, x1, y1 + EAVES), 'n': (x0, y0 - EAVES, x1, y0),
              'w': (x0 - EAVES, y0, x0, y1), 'e': (x1, y0, x1 + EAVES, y1)}
    sides = ('s', 'n') if east_west else ('w', 'e')
    if roof == 'hip':
        sides = ('s', 'n', 'w', 'e')
    done = ''
    eaves = 0
    if 'eaves' not in part and 'eaves' not in building \
            and not any(_blocked(part, others, strips[side]) for side in sides):
        part['eaves'] = eaves = EAVES
        done += 'e'
    elif isinstance(part.get('eaves', building.get('eaves')), (int, float)):
        eaves = part.get('eaves', building.get('eaves'))
    if roof != 'gable' or any(key in part or key in building for key in ('verge', 'half_hip')):
        return done
    # The gable ends: beyond each, a strip as deep as the verge and as wide as the roof with its eaves.
    if east_west:
        ends = {'w': (x0 - VERGE, y0 - eaves, x0, y1 + eaves), 'e': (x1, y0 - eaves, x1 + VERGE, y1 + eaves)}
    else:
        ends = {'n': (x0 - eaves, y0 - VERGE, x1 + eaves, y0), 's': (x0 - eaves, y1, x1 + eaves, y1 + VERGE)}
    free = [wall for wall, strip in ends.items() if not _blocked(part, others, strip)]
    if free:
        part['verge'] = VERGE
        if len(free) < 2:
            part['verge_walls'] = free
        done += 'v'
    return done


PEN = {'sill': 'xvbeam', 'post': 'xvbeam', 'trim': 'xvbeam'}
OFFICE = 512               # the stables office along its door wall (four bays: the door and the sign)
GAP = 4                    # between a stables' parts, so no two faces lie in one plane


def stables(plot):
    """A stables plot rebuilt as MM8's stables are (Ravenshore's, Shadowspire's): the door part's footprint becomes a
    small closed office on the door wall (the door, the sign) and beside it an open pen on posts with a low plank
    fence and a roof; the plot's `shed` becomes a fenced paddock without a roof. True when it rebuilt the plot."""
    door = plot.get('door') if isinstance(plot.get('door'), dict) else None
    parts = plot.get('parts') or []
    body = next((p for p in parts if door and p.get('id') == door.get('part')), None)
    if body is None or 'size' not in body or door.get('wall') not in ('n', 's', 'e', 'w'):
        return False
    (x, y), (w, h) = body.get('at', [0, 0]), body['size']
    wall = door['wall']
    along_x = wall in ('n', 's')
    length, depth = (w, h) if along_x else (h, w)
    office_long = min(OFFICE, length // 2)
    office_deep = min(OFFICE, depth)
    keep = {k: v for k, v in body.items() if k not in ('id', 'at', 'size', 'walls', 'upper_walls', 'verge',
                                                         'verge_walls', 'ridge_along', 'eaves')}
    # The pen stands GAP clear of the office (no face of its posts in the office's wall) and has no fence on that
    # side, which is the office's wall.
    if along_x:
        oy = y if wall == 'n' else y + h - office_deep
        office = dict(keep, id='office', at=[x, oy], size=[office_long, office_deep])
        pen = {'at': [x + office_long + GAP, y], 'size': [w - office_long - GAP, h], 'ridge_along': 'ew',
               'sill_walls': ['s', 'e', 'n']}
    else:
        ox = x if wall == 'w' else x + w - office_deep
        office = dict(keep, id='office', at=[ox, y], size=[office_deep, office_long])
        pen = {'at': [x, y + office_long + GAP], 'size': [w, h - office_long - GAP], 'ridge_along': 'ns',
               'sill_walls': ['s', 'e', 'w']}
    office.setdefault('roof', 'gable')
    pen.update({'id': 'pen', 'posts': 24, 'post_every': 256, 'sill': 96, 'wall_height': 256, 'windows': 'none',
                'roof': 'gable', 'roof_pitch': 30, 'textures': dict(PEN, roof=SHINGLE)})
    rebuilt = [office, pen]
    for part in parts:
        if part is body:
            continue
        if part.get('id') == 'shed' and 'size' in part:
            # The old lean-to shed behind: a fenced paddock open to the sky, trimmed to start GAP clear of the pen,
            # its fence open on the pen's side (the horses walk out).
            (sx, sy), (sw, sh) = part.get('at', [0, 0]), part['size']
            sx1, sy1 = sx + sw, sy + sh
            if sx >= x + w - sw:                      # beyond the east wall
                sx, side = max(sx, x + w + GAP), 'w'
            elif sx1 <= x + sw:                       # beyond the west wall
                sx1, side = min(sx1, x - GAP), 'e'
            elif sy >= y + h - sh:                    # beyond the south wall
                sy, side = max(sy, y + h + GAP), 'n'
            else:                                     # beyond the north wall
                sy1, side = min(sy1, y - GAP), 's'
            part = {'id': 'shed', 'at': [sx, sy], 'size': [sx1 - sx, sy1 - sy], 'posts': 16, 'post_every': 256,
                    'sill': 112, 'sill_walls': [wall_ for wall_ in 'senw' if wall_ != side], 'wall_height': 144,
                    'windows': 'none', 'roof': 'none', 'textures': dict(PEN)}
        rebuilt.append(part)
    plot['parts'] = rebuilt
    door['part'] = 'office'
    return True


def _wall(textures):
    wall = (textures or {}).get('wall')
    return wall.get('texture') if isinstance(wall, dict) else wall


def _wide_door_bay(part):
    """True when one of the part's listed walls has a door bay wider than the kits' 128 door picture (D-196: the
    Darkside towers' 160 and 192 leaves, sized by D-180 to their dungeons' ways out)."""
    walls = part.get('walls') or {}
    rows = walls.values() if isinstance(walls, dict) else [walls]
    return any(isinstance(bay, (list, tuple)) and len(bay) == 2 and bay[0] == 'door'
               and isinstance(bay[1], (int, float)) and bay[1] > DOOR_PICTURE[0]
               for row in rows if isinstance(row, (list, tuple)) for bay in row)


# D-180 (b) and D-190: what makes a building big (tools/xeen/door_check.py BIG_WALL, BIG_FRONT, BIG_WORDS)
BIG_WALL = 640
BIG_FRONT = 1024
BIG_WORDS = ('temple', 'castle', 'keep', 'gatehouse', 'guild', 'tower')
TOWN_DOOR_DROPS = ('leaves', 'arch', 'hood', 'frame')


def _door_front(part, wall):
    """The length of the part's wall the door is cut in (one facet of a round part)."""
    if part.get('shape') == 'round' or 'radius' in part:
        return 2.0 * float(part.get('radius', 0)) * math.sin(math.pi / float(part.get('sides') or 8))
    size = part.get('size') or [0, 0]
    return float(size[0] if wall in ('n', 's') else size[1])


def _narrow_door_bays(part, width):
    """D-203: a listed door bay wider than the town door (a pair's 256 bay) becomes the leaf with wall either side,
    the wall's length kept. Returns whether a bay changed."""
    changed = False
    for key in ('walls', 'upper_walls'):
        walls = part.get(key)
        if not isinstance(walls, dict):
            continue
        for side, row in walls.items():
            if not isinstance(row, list):
                continue
            new = []
            for bay in row:
                if isinstance(bay, (list, tuple)) and len(bay) == 2 and bay[0] == 'door' \
                        and isinstance(bay[1], (int, float)) and bay[1] > width:
                    edge = (bay[1] - width) / 2
                    edge = int(edge) if edge == int(edge) else edge
                    new += [['wall', edge], ['door', width], ['wall', edge]]
                    changed = True
                else:
                    new.append(bay)
            walls[side] = new
    return changed


def _town_door(plot, part):
    """D-203: True when a district plot's door part takes the town door (one leaf of its kit's single door), False
    for a town hall (the kit's wing pair), a D-180 (b) big building or a D-190 slim front (a door wall at least BIG_WALL
    high on a building with a BIG_WORDS word or a front of BIG_FRONT), a door into a BLV (D-180 (a): its own sized bay,
    D-196, or a plot whose click moves to a .blv) and a stall or tent (`door: tile`, a leave_walls wall)."""
    town = CONFIG.get('town_door')
    door = plot.get('door')
    if not town or not isinstance(door, dict) or door.get('part') != part.get('id') or door.get('tile'):
        return False
    building = (plot.get('building') or '').lower()
    if any(word in building for word in town.get('pair_words') or []):
        return False
    if _wall(plot.get('textures')) in CONFIG['leave_walls'] or (door.get('leaves') != 2 and _wide_door_bay(part)):
        return False
    clicks = str([plot.get(key) for key in ('effects', 'else_effects', 'lua')])
    if 'MoveToMap' in clicks and '.blv' in clicks.lower():
        return False
    wall = float(part.get('wall_height', plot.get('wall_height', WALL_HEIGHT)))
    words = '%s %s' % (building, (plot.get('title') or '').lower())
    if wall >= BIG_WALL and (any(word in words for word in BIG_WORDS)
                             or _door_front(part, door.get('wall')) >= BIG_FRONT):
        return False
    return True


def _rule(key, building, is_plot):
    """The kit a building takes and how: {'kit': house | stone | tower | default, 'walls': [...]} or None."""
    names = CONFIG.get('buildings', {}).get(key) or {}
    entry = names.get(building.get('title')) or names.get(building.get('id')) or names.get(building.get('building'))
    if entry:
        return entry if isinstance(entry, dict) else {'kit': entry}
    wall = _wall(building.get('textures'))
    if not wall:
        return {'kit': 'default'}
    if not is_plot or wall in CONFIG['leave_walls']:
        return None
    town = (CONFIG.get('towns') or {}).get(key)
    if town:
        return {'kit': town}
    civic = any(word in (building.get('building') or '') for word in CONFIG['civic_words'])
    return {'kit': 'stone' if civic else 'house'}


def _fit(building, part, own, is_plot, counts):
    """The kits' bays are one storey (256) high pictures, and the studio lays walls in rows of 256 from the foot, a
    top row that is lower showing the lower part of its panels (`oymap audit`'s textures.feature_repeated and
    feature_cut, 2026-11-24): a window or a corner quoin then shows one and a part, the posts end in stubs under the
    roof. A district house's walls are a whole number of storeys (the nearest, a half storey up); a ruin, a wall lower
    than a storey and a structure's walls of any other height show the kit's wall in place of its windows and posts."""
    height = float(part.get('wall_height', building.get('wall_height', STOREY)))
    ruin = part.get('ruin') or building.get('ruin')
    if not ruin and height % STOREY == 0:
        return
    if not ruin and is_plot and height > STOREY:
        part['wall_height'] = max(STOREY, int(height / STOREY + 0.5) * STOREY)
        counts['storeys'] = counts.get('storeys', 0) + 1
        return
    for role in ('window', 'post_left', 'post_right'):
        if role in own:
            own[role] = own['wall']
    counts['plain'] = counts.get('plain', 0) + 1


KIT_WINDOWS = {kit['window'] for kit in KITS.values()}   # each a picture meant once per bay (texture class feature)
BAY = 128                  # Map Studio's bay width (BayWidth): a wall not listed has round(length / BAY) bays


def _default_bays(count, posts, windows, door_bay):
    """Map Studio's defaultBays (OutdoorBuildings.cpp): posts at the ends, the door with a window each side, windows
    in every second bay away from it."""
    bays = ['wall'] * count
    if posts and count >= 2:
        bays[0], bays[-1] = 'post_left', 'post_right'
    first, last = (1, count - 1) if posts and count >= 2 else (0, count)
    for bay in range(first, last):
        offset = abs(bay - door_bay) + 1 if door_bay >= 0 else bay - first
        if windows == 'all' or (windows == 'alternate' and offset % 2 == 0):
            bays[bay] = 'window'
    if 0 <= door_bay < count:
        bays[door_bay] = 'door'
    return bays


def _over_door(building, part, own, counts):
    """The rows above a ground-floor door (D-211; xeen-fb7-outdoor, 2026-11-27, `oymap audit`
    textures.feature_repeated on D1, D3, D4, X1-X6): left to the studio they show a window over the door, so a door
    with a window each side (every wall laid by rule) became three of the kit's window bays side by side up the
    house, the window row the user named as bad tiling (docs/xeen/formats/TEXTURE_FIT.md). Where a bay beside the
    door is one of the kits' windows, the part's `upper_walls` for that wall shows the plain wall over the door
    instead; elsewhere it stays the studio's."""
    if part.get('shape', 'box') != 'box' or len(part.get('size') or []) != 2:
        return
    if float(part.get('wall_height', building.get('wall_height', STOREY))) <= STOREY:
        return
    if own.get('window') not in KIT_WINDOWS:
        return          # another world's window panel (MM7's half-timber storey modules) is the studio's business
    doors = [building['door']] if isinstance(building.get('door'), dict) else []
    doors += [d for d in building.get('doors') or [] if isinstance(d, dict)]
    for door in doors:
        wall = door.get('wall')
        if door.get('part') != part.get('id') or wall not in ('n', 'e', 's', 'w') or door.get('leaves') == 2 \
                or int(door.get('storey', 1)) != 1:
            continue
        upper = part.get('upper_walls') if isinstance(part.get('upper_walls'), dict) else {}
        if wall in upper or wall in (building.get('upper_walls') or {}):
            continue
        listed = (part.get('walls') or building.get('walls') or {}).get(wall)
        if isinstance(listed, list):
            entries = [list(b) if isinstance(b, (list, tuple)) else b for b in listed]
            roles = [b[0] if isinstance(b, list) else b for b in entries]
            if 'door' not in roles:
                continue
            at = int(door['bay']) if 'bay' in door else roles.index('door')
        else:
            count = max(1, int(round(_door_front(part, wall) / BAY)))
            posts = 'post_left' in own and 'post_right' in own
            at = min(int(door.get('bay', (count - 1) // 2)), count - 1)
            roles = _default_bays(count, posts, part.get('windows', 'alternate'), at)
            entries = list(roles)
        if not any(0 <= k < len(roles) and roles[k] == 'window' for k in (at - 1, at + 1)):
            continue
        row = []
        for k, (entry, role) in enumerate(zip(entries, roles)):
            role = 'wall' if k == at else role
            row.append([role, entry[1]] if isinstance(entry, list) else role)
        part.setdefault('upper_walls', {})[wall] = row
        counts['over_door'] = counts.get('over_door', 0) + 1


def apply(sketch, key=None):
    """Put the classic kits on the sketch's buildings (district plots and building structures), as the rules and
    classic_kit.yml say for map `key`."""
    plots = [plot for district in sketch.get('districts') or [] for plot in district.get('plots') or []]
    buildings = [(s, False) for s in sketch.get('structures') or [] if s.get('kind') == 'building']
    buildings += [(plot, True) for plot in plots]
    counts = {'buildings': 0, 'parts': 0, 'house': 0, 'stone': 0, 'tower': 0, 'shingle': 0, 'thatch': 0,
              'verges': 0, 'eaves': 0}
    special = set(CONFIG['special_walls'])
    for plot in plots if key in (CONFIG.get('stables_maps') or []) else []:
        if any(word in (plot.get('building') or '') for word in CONFIG['stables_words']) and stables(plot):
            counts['stables'] = counts.get('stables', 0) + 1
    for building, is_plot in buildings:
        rule = _rule(key, building, is_plot)
        if rule is None:
            continue
        building_wall = _wall(building.get('textures'))
        changed = False
        for part in building.get('parts') or []:
            kit = part.get('kit') or building.get('kit') or DEFAULT_KIT
            own = dict(part.get('textures') or {})
            own_wall = _wall(own)
            if part.get('id') == 'chimney' and own_wall == FOOTING:      # a stone chimney stays stone (D-257)
                continue
            if rule['kit'] == 'default':
                name = 'house' if kit in HALF_TIMBER_KITS else 'stone' if kit == 'stone' and is_plot else None
                if name is None or (own_wall and own_wall not in KITS[name].values()):
                    continue
            else:
                name = rule['kit']
                if own_wall in special or (rule.get('walls') and (own_wall or building_wall) not in rule['walls']):
                    continue
            textures = KITS[name]
            if isinstance(own.get('door'), str) and own['door'] in DOOR_WINGS:
                own['door'] = DOOR_WINGS[own['door']]
            for role, texture in textures.items():
                # A door or window of the part's own stays on the kits' houses (the town hall's double door).
                if rule['kit'] == 'default' and role in own and role in OWN_ROLES and role != 'wall':
                    continue
                # A special door (a portcullis over a castle's wide gateway) stays on every kit: the kits' doors are one
                # 128 bay, tiled over a wider doorway (D1's Kalindra gate, doors.tiled, 2026-11-24)
                if role == 'door' and (own.get('door') or (building.get('textures') or {}).get('door')) \
                        in (CONFIG.get('keep_doors') or []):
                    own['door'] = own.get('door') or building['textures']['door']
                    continue
                # D-196 (2026-11-26): a single leaf wider than the kit's 128 door shows the picture once, stretched
                # over the leaf (laid at its own width it showed one and a half doors on the towers' 192 leaves)
                if role == 'door' and _wide_door_bay(part):
                    own[role] = {'texture': texture, 'fit': True, 'size': list(DOOR_PICTURE)}
                    counts['fitted_doors'] = counts.get('fitted_doors', 0) + 1
                    continue
                own[role] = texture
            # D-203 (2026-11-27): a town building's door is one leaf of its kit's single door, square, the picture
            # once; the pairs, arches, hoods and frames of the stand-in towns (D1's and D4's houses, Necropolis's
            # shops and halls) go, as does a door height of the part's own
            door_picture = own.get('door')
            door_picture = door_picture.get('texture') if isinstance(door_picture, dict) else door_picture
            if is_plot and door_picture in (KITS[name]['door'], WINGS[name]) and _town_door(building, part):
                town = CONFIG['town_door']
                if isinstance(own.get('door'), dict):
                    counts['fitted_doors'] -= 1      # the pair's 256 bay, not a D-196 wide single leaf
                dropped = [k for k in TOWN_DOOR_DROPS if building['door'].pop(k, None) is not None]
                dropped += ['door_height'] if part.pop('door_height', None) is not None else []
                dropped += ['bay'] if _narrow_door_bays(part, town.get('width', DOOR_PICTURE[0])) else []
                if town.get('height', STOREY) != STOREY:
                    part['door_height'] = town['height']
                if dropped or own['door'] != KITS[name]['door']:
                    counts['town_doors'] = counts.get('town_doors', 0) + 1
                own['door'] = KITS[name]['door']
            # F74 (X6 p16, 2026-11-26): the doors of a building's `doors` list too (the Warzone's arena gate, Castle
            # Basenji's gate): a kit's single door hung whole on each of two leaves showed two arched doors side by
            # side, their frames meeting (tools/xeen/door_check.py doors.twin_singles)
            doors = [building['door']] if isinstance(building.get('door'), dict) else []
            doors += [d for d in building.get('doors') or [] if isinstance(d, dict)]
            if any(d.get('leaves') == 2 and d.get('part') == part.get('id') for d in doors):
                if isinstance(own.get('door'), dict):
                    counts['fitted_doors'] -= 1
                own['door'] = WINGS[name]
            # A storey of masonry that hangs out over the one below shows its own stone from beneath, not the oak trim (the
            # Witch Tower's brown strip, X1 pin 2026-12-22); a pitched roof's edges keep the trim.
            if name in ('stone', 'tower') and float(part.get('bottom', 0) or 0) > 0 \
                    and (part.get('roof') or building.get('roof') or DEFAULT_ROOF) not in ('gable', 'hip'):
                own['trim'] = own['wall']
            roof = own.get('roof') or (building.get('textures') or {}).get('roof')
            if roof is None or roof in HALF_TIMBER_ROOFS:
                if name == 'tower':
                    own['roof'] = SLATE
                else:
                    thatch = name == 'house' and (kit == 'poor' or roof == 'hhp2rf')
                    own['roof'] = THATCH if thatch else SHINGLE
                    counts['thatch' if thatch else 'shingle'] += 1
            if key in (CONFIG.get('fit_maps') or []):
                _fit(building, part, own, is_plot, counts)
            # D-211 (2026-11-27): the kits' window bays are pictures meant once per bay, so `windows: all` laid a row
            # of them along every wall (three to seven side by side, textures.feature_repeated); the generators say
            # `alternate` (or `none`) themselves
            if part.get('windows') == 'all' and own.get('window') in KIT_WINDOWS:
                raise ValueError('%s, part %s: classic kit windows are one per bay: use windows: alternate (D-211)'
                                 % (building.get('title') or building.get('id') or building.get('building'),
                                    part.get('id')))
            _over_door(building, part, own, counts)
            part['textures'] = own
            counts[name] += 1
            counts['parts'] += 1
            changed = True
            edges = _roof_edges(building, part, building.get('parts') or [])
            counts['verges'] += 'v' in edges
            counts['eaves'] += 'e' in edges
        if changed:
            if rule['kit'] != 'tower':
                building.setdefault('textures', {}).setdefault('base', FOOTING)
            counts['buildings'] += 1
    return ['classic kit: %(buildings)d buildings, %(parts)d parts (house %(house)d, stone %(stone)d, tower %(tower)d; '
            '%(shingle)d shingle roofs, %(thatch)d thatch), %(verges)d verges, %(eaves)d eaves, %(stables)d stables, '
            '%(storeys)d heights in whole storeys, %(plain)d parts without windows or posts, %(fitted)d wide single '
            'doors fitted, %(town)d town doors made single (D-203), %(over)d walls with the wall over their door '
            '(D-211)'
            % dict(counts, stables=counts.get('stables', 0), storeys=counts.get('storeys', 0),
                   plain=counts.get('plain', 0), fitted=counts.get('fitted_doors', 0),
                   town=counts.get('town_doors', 0), over=counts.get('over_door', 0))]
