"""Backdrops for the mockups (bg/), composited from earlier native captures of the same camera (New Sorpigal's gate,
the start pose of oute3), because new game runs could not start on 2026-12-10: tools/heavy.sh waits while swap is
more than half used, and it stayed at 71 of 134 GB all session. tours/run_captures.sh takes real ones when it can.

Sources (all engine-native captures, 16:9):
- the world without HUD: level_generation/ui/solo_action_hud_20261113/art/bg_goblins.jpg (render hud off, goblins);
- the five-member split-arc basebar: compact_status_20261207/refs/current_5members_nobuffs_2560x1440.png;
- the minimap cluster (plate, studs, followers and combat-log buttons): compact_status_20261207/native/captures/
  party_none.jpg (2026-12-07, the installed cluster);
- the solo unit frame and the action column: compact_status_20261207/native/captures/solo_buffs.jpg (buff tiles and
  the Fly indicator left out).

Each HUD part is cut with a mask (its rectangle, and where its outline meets the world, the pixels that differ from the
HUD-less world of the same camera) and placed at its anchor for each width, as the game anchors it: the basebar at the
bottom centre, the cluster at the top right, the unit frame and column at the top left. Wider screens show the world
scaled up from the 16:9 capture. Writes bg/<party|solo>_<W>x900.jpg and bg/<party|solo>_hudoff_<W>x900.jpg.

    python3 level_generation/ui/summoner_hud_20261210/make_backdrops.py
"""
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
UI = HERE.parent
H = 900
K = H / 480
WORLD = UI / 'solo_action_hud_20261113/art/bg_goblins.jpg'
FIVE = UI / 'compact_status_20261207/refs/current_5members_nobuffs_2560x1440.png'
CLUSTER = UI / 'compact_status_20261207/native/captures/party_none.jpg'
SOLO = UI / 'compact_status_20261207/native/captures/solo_buffs.jpg'
PARTY_WIDTHS = (1600, 1200, 2100, 1800, 2000)
SOLO_WIDTHS = (1600, 1800, 2000)


def load(path):
    return Image.open(path).convert('RGB').resize((1600, H), Image.LANCZOS)


def world_for(world, width):
    """The HUD-less world at a width: the 16:9 capture cropped (narrower) or scaled up and cropped (wider)."""
    if width <= 1600:
        left = (1600 - width) // 2
        return world.crop((left, 0, left + width, H))
    scale = width / 1600
    big = world.resize((width, round(H * scale)), Image.LANCZOS)
    top = (big.height - H) // 2
    return big.crop((0, top, width, top + H))


def difference_mask(hud, world, box, low=28, high=70):
    """Alpha where the HUD capture differs from the HUD-less world inside box (x0, y0, x1, y1)."""
    diff = ImageChops.difference(hud.crop(box), world.crop(box)).convert('L')
    diff = diff.point(lambda v: 0 if v <= low else 255 if v >= high else int((v - low) * 255 / (high - low)))
    diff = diff.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    mask = Image.new('L', hud.size, 0)
    mask.paste(diff, box[:2])
    return mask


def solid(size, rects=(), ellipses=()):
    mask = Image.new('L', size, 0)
    draw = ImageDraw.Draw(mask)
    for r in rects:
        draw.rectangle([round(v) for v in r], fill=255)
    for e in ellipses:
        draw.ellipse([round(v) for v in e], fill=255)
    return mask


def union(*masks):
    out = masks[0]
    for m in masks[1:]:
        out = ImageChops.lighter(out, m)
    return out


def basebar_layer(five, world):
    """The five-member frame with its end ornaments and sockets: (image, mask) at 16:9."""
    x0 = (1600 - 446 * K) / 2
    y0 = H - 104 * K
    frame = solid(five.size, rects=[(x0, y0 + 2, x0 + 446 * K, H)])
    outline = difference_mask(five, world, (round(x0 - 44 * K), round(y0 - 8 * K), round(x0 + 490 * K), H))
    return five, union(frame, outline)


def cluster_layer(cluster, world):
    """The minimap cluster and the followers / combat-log buttons under it: (image, mask) at 16:9. The minimap with
    its rim and alert glow is a disc; the studs, zoom buttons and plate are cut where they differ from the world."""
    wu = 1600 / K
    cx, cy = (wu - 14 - 62.72) * K, (24 + 65.33) * K
    disc = solid(cluster.size, ellipses=[(cx - 66 * K, cy - 66 * K, cx + 66 * K, cy + 66 * K)])
    disc = disc.filter(ImageFilter.GaussianBlur(1.2))
    zoom = solid(cluster.size, ellipses=[(cx + dx * K - 8 * K, cy + 33.3 * K - 8 * K, cx + dx * K + 8 * K, cy + 33.3 * K + 8 * K)
                                         for dx in (-47.6, 47.4)])
    buttons = solid(cluster.size, rects=[(1600 - 57 * K, 148 * K, 1600, 174 * K)])
    plate = difference_mask(cluster, world, (round(1600 - 158 * K), 0, 1600, round(24 * K)), low=32, high=80)
    studs = difference_mask(cluster, world, (round(cx + 30 * K), round(cy - 76 * K), 1600, round(cy + 40 * K)), low=32, high=80)
    return cluster, union(disc, zoom, buttons, plate, studs)


def solo_layers(solo, world):
    """The unit frame (without its buff tiles) and the action column: (image, mask) at 16:9."""
    core = solid(solo.size, rects=[(57.6 * K, 21.9 * K, 226 * K, 74.2 * K), (7.47 * K, 94.9 * K, 58.67 * K, H - 2.7 * K)],
                 ellipses=[(7.47 * K, 6.4 * K, 71.47 * K, 89.6 * K)])
    outline = union(difference_mask(solo, world, (0, 0, round(232 * K), round(78.5 * K))),
                    difference_mask(solo, world, (0, round(78.5 * K), round(79 * K), round(93 * K))),
                    difference_mask(solo, world, (round(4 * K), round(92 * K), round(62 * K), H)))
    return solo, union(core, outline)


def place(canvas, layer, mask, dx):
    """Paste a 16:9 layer shifted by dx (its anchor moved for the width)."""
    shifted = Image.new('RGB', canvas.size)
    shifted_mask = Image.new('L', canvas.size, 0)
    shifted.paste(layer, (round(dx), 0))
    shifted_mask.paste(mask, (round(dx), 0))
    canvas.paste(shifted, (0, 0), shifted_mask)


def main():
    out = HERE / 'bg'
    out.mkdir(exist_ok=True)
    world = load(WORLD)
    five, five_mask = basebar_layer(load(FIVE), world)
    cluster, cluster_mask = cluster_layer(load(CLUSTER), world)
    solo, solo_mask = solo_layers(load(SOLO), world)
    for width in PARTY_WIDTHS:
        base = world_for(world, width)
        base.save(out / f'party_hudoff_{width}x900.jpg', quality=92)
        canvas = base.copy()
        place(canvas, five, five_mask, (width - 1600) / 2)
        place(canvas, cluster, cluster_mask, width - 1600)
        canvas.save(out / f'party_{width}x900.jpg', quality=92)
    for width in SOLO_WIDTHS:
        base = world_for(world, width)
        base.save(out / f'solo_hudoff_{width}x900.jpg', quality=92)
        canvas = base.copy()
        place(canvas, solo, solo_mask, 0)
        place(canvas, cluster, cluster_mask, width - 1600)
        canvas.save(out / f'solo_{width}x900.jpg', quality=92)


if __name__ == '__main__':
    main()
