"""Art and backdrops for the party-of-six HUD mockups, from installed art and earlier native captures (read only).

    python3 level_generation/ui/party_of_six_20261218/prepare_art.py

- art/: frame pieces, gems, touch plates and the pet compass from the Summoner HUD study; the socket end ornament, six
  installed faces and the socket's scroll and potion (cut from a native capture);
- art/full_5.png (installed fullscreen frame), full_6.png (five shields for six members), full_plain.png (no shields);
- bg/: the world with the minimap cluster and no party bar (desktop_*, touch_*), and two native fullscreen captures.
"""
import importlib.util
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
UI = HERE.parent
ROOT = UI.parent.parent
STUDY = UI / 'summoner_hud_20261210'
ICONS = ROOT / 'assets_source/engine/icons_x2'
FACES = ROOT / 'assets_dev/engine/icons_x2'
FIVE = UI / 'compact_status_20261207/refs/current_5members_nobuffs_2560x1440.png'
OVERLAYS = UI / 'obsidian_curved_portraits_20260929/native/overlay_arcs/images'

spec = importlib.util.spec_from_file_location('make_backdrops', STUDY / 'make_backdrops.py')
mb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mb)


def feathered(size, inset):
    mask = Image.new('L', size, 0)
    ImageDraw.Draw(mask).rectangle([inset, inset, size[0] - inset - 1, size[1] - inset - 1], fill=255)
    return mask.filter(ImageFilter.GaussianBlur(inset / 2))


def fullscreen_frames(art):
    """The fullscreen frame is 1280 x 228 for 640 x 114 units; its shields stand at 95.5, 191.5, 288 and 383.5."""
    frame = Image.open(ICONS / 'obsidian_hud_fullscreen_basebar.png').convert('RGBA')
    frame.save(art / 'full_5.png')
    top, size = 28, (56, 74)
    mask = feathered(size, 5)
    shield = frame.crop((191 - 28, top, 191 + 28, top + size[1]))
    plain = frame.copy()
    for centre in (191, 384, 576, 767):
        clean = frame.crop((centre + 96 - 28, top, centre + 96 + 28, top + size[1]))
        plain.paste(clean, (centre - 28, top), mask)
    plain.save(art / 'full_plain.png')
    six = plain.copy()
    for index in range(5):
        six.paste(shield, (round(2 * (97 + 77 * index)) - 28, top), mask)
    six.save(art / 'full_6.png')


def main():
    art, bg, fonts = HERE / 'art', HERE / 'bg', HERE / 'fonts'
    for folder in (art, bg, fonts):
        folder.mkdir(exist_ok=True)
    names = [f'frame_{p}' for p in ('tl', 'tr', 'bl', 'br', 'top', 'bottom', 'left', 'right')]
    names += ['reading_surface', 'aggro_explore', 'hud_selection_diamond', 'personal_buffs', 'hud_status_plate',
              'touch_normal', 'options', 'action_magnifier', 'action_pouch', 'action_pause', 'action_attack',
              'action_cast', 'action_quickcast']
    for name in names:
        shutil.copyfile(STUDY / f'art/{name}.png', art / f'{name}.png')
    for name in ('compass', 'pillar', 'panel', 'rim_normal', 'rim_lit', 'glyph_attack', 'glyph_defend', 'glyph_stay',
                 'glyph_follow', 'glyph_recall'):
        shutil.copyfile(STUDY / f'art/g4/{name}.png', art / f'{name}.png')
    for name in ('wolf', 'earth', 'imp', 'devil', 'griffin'):
        shutil.copyfile(STUDY / f'art/pet_{name}.jpg', art / f'pet_{name}.jpg')
    for name in ('alegreya_variable.ttf', 'alegreya_ofl.txt', 'openyamm_lucida_faithful.ttf'):
        shutil.copyfile(STUDY / 'fonts' / name, fonts / name)
    for number in (1, 2, 3, 8, 9, 36):
        shutil.copyfile(FACES / f'pc{number:02d}-01.png', art / f'face_{number:02d}.png')

    cap = Image.open(ICONS / 'obsidian_party_endcap_socket.png').convert('RGBA').crop((156, 104, 745, 1430))
    cap.resize((round(480 * 589 / 1326), 480), Image.LANCZOS).save(art / 'endcap.png')
    five = Image.open(FIVE).convert('RGB')
    x0, r = 2560 / 3 / 2 - 223, 11.5
    for name, cx in (('scroll', x0 + 7 - 46.2 + 46.2 * 0.4066), ('potion', x0 + 439 + 46.2 * 0.5934)):
        cut = five.crop([round(v * 3) for v in (cx - r, 428 - r, cx + r, 428 + r)]).convert('RGBA')
        mask = Image.new('L', cut.size, 0)
        ImageDraw.Draw(mask).ellipse([1, 1, cut.width - 2, cut.height - 2], fill=255)
        cut.putalpha(mask)
        cut.save(art / f'socket_{name}.png')
    for name in ('action_up', 'action_down', 'action_talk', 'follower_slot_normal'):
        shutil.copyfile(ICONS / f'obsidian_{name}.png', art / f'{name}.png')
    for name in ('07', '15'):
        shutil.copyfile(STUDY / f'art/hireling_npc{name}.jpg', art / f'follower_{name}.jpg')
    gem = Image.open(STUDY / 'art/aggro_explore.png').convert('RGBA')
    gem.crop(gem.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()).save(art / 'aggro_explore.png')
    fullscreen_frames(art)

    world = mb.load(mb.WORLD)
    cluster, mask = mb.cluster_layer(mb.load(mb.CLUSTER), world)
    k, wu = mb.K, 1600 / mb.K
    cx, cy = (wu - 14 - 62.72) * k, (24 + 65.33) * k
    touch = mb.union(mb.solid(cluster.size, ellipses=[(cx - 57.5 * k, cy - 57.5 * k, cx + 57.5 * k, cy + 57.5 * k)]),
                     mb.solid(cluster.size, rects=[(1600 - 57 * k, 148 * k, 1600, 174 * k)]),
                     mb.difference_mask(cluster, world, (round(1600 - 158 * k), 0, 1600, round(22 * k)), 32, 80))
    for kind, layer, widths in (('desktop', mask, (1200, 1600)), ('touch', touch, (1200, 1600, 1800, 2000))):
        for width in widths:
            canvas = mb.world_for(world, width)
            mb.place(canvas, cluster, layer, width - 1600)
            canvas.save(bg / f'{kind}_{width}.jpg', quality=90)
    for name, source in (('inventory', 'inventory.png'), ('house', 'house-topic.png')):
        Image.open(OVERLAYS / source).convert('RGB').save(bg / f'full_{name}.jpg', quality=90)


main()
