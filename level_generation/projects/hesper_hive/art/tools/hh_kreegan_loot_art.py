#!/usr/bin/env python3
"""Lane KL: inventory icons of Hesper's Kreegan loot (lanes/KL.md).

  hh_kreegan_loot_art.py gen [KEY ...] [--note TEXT] [--jobs 4]
                                    one Codex image per item (art/ui/raw/hh_kl_<key>_v<N>.png)
  hh_kreegan_loot_art.py cut [KEY ...] [--pick KEY=N ...]
                                    raw -> finished/hh_kl_<key>_master.png + lanes/KL/staged/icons_x2/hh_kl_<key>.png
                                    (staged; installing is copying them to art/ui/install/icons_x2), fitted
                                    into the like-item's own x2 icon canvas (weapons and shields are also the paper-doll
                                    hand art, drawn at the like-item's Equip X/Y, so they keep its size and pose)
  hh_kreegan_loot_art.py sheet      finished/kreegan_loot_sheet.png: each new icon at 1x game size beside its like-item
                                    and MM6-MM8's best of the class

Each job attaches the boss-relic sheet (the Hesper palette and finish) and the like-item's engine icon (the MM pose,
orientation and silhouette scale). Prompts of every attempt are kept in art/ui/state.json (keys hh_kl_<key>).
"""
import argparse
import concurrent.futures
import json
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

REPO = Path(__file__).resolve().parents[5]
ART = Path(__file__).resolve().parents[1]
UI = ART / 'ui'
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'
ENGINE_ICONS = REPO / 'assets_dev/engine/icons_x2'
RELICS = UI / 'raw/hh_boss_relics_v1.png'
STAGED_ICONS = ART.parent / 'lanes/KL/staged/icons_x2'

STYLE = (
    'One painted fantasy RPG inventory item icon in the style of Might and Magic VII item art and of the attached '
    'Hesper relic sheet: richly painted, crisp, high contrast, lit from the upper left, slight three-quarter view, the '
    'object alone and centred, filling the canvas without touching its edges. The second attached image is the classic '
    'item this one replaces in the game: match its pose, orientation and proportions exactly, so it can be drawn in the '
    'same place in a character\'s hand. Materials of the Kreegan demons (the attached relic sheet): near-black chitin '
    'with a faint purple cast, horn and claw in bone ivory, dark worn bronze fittings, dark red-maroon flesh and sinew, '
    'and molten ember-orange glow (cracks, cores, vents). No blue, no white porcelain, no gold leaf. Fully transparent '
    'background (PNG alpha), never a checkerboard, no floor, no shadow, no text, no frame.')

# key: (like icon, generation size, what). Order = review page order (guns first, the user's two).
ITEMS = {
    'blaster_shotgun': ('blastsg', '1024x1536', 'the Blaster Shotgun: a short heavy Ancient blaster held upright, '
                        'muzzle up, whose single emitter has been replaced by a bank of seven short emitter barrels in a '
                        'ring at the top, glowing ember-orange inside; Kreegan chitin plates and bone hooks grown over '
                        'its dark gunmetal body, a ribbed bronze grip at the bottom'),
    'blaster_cannon': ('raygun2', '1024x1536', 'the Blaster Cannon: a long massive two-hand blaster held upright, '
                       'muzzle up, a single wide flared bell muzzle with a molten ember-orange core at the top, a thick '
                       'barrel wrapped in black chitin bands and bronze heat fins, a swollen glowing ember power cell in '
                       'the middle, a bone-and-bronze grip and stock at the bottom; clearly heavier than a rifle'),
    'ember_blade': ('item015', '1024x1536', 'the Ember Blade: a one-handed broadsword, point up, its straight blade of '
                    'black chitin with a molten ember-orange seam running down its centre, bone ivory cross-guard of two '
                    'short curved horns, a sinew-wrapped grip and a bronze pommel at the bottom'),
    'harrower_warglaive': ('item010', '1024x1536', 'Harrower Warglaive: a long two-handed greatsword, point up, '
                            'its wide blade of serrated dark chitin with hooked bone teeth along one edge, a long '
                            'sinew-wrapped grip and a horned bronze guard'),
    'ion_pike': ('7item037', '1024x1536', 'the Ion Pike: a long polearm held upright, point up, a long thin dark '
                 'chitin shaft, at the top a barbed bone-ivory spearhead with a crescent chitin blade on one side and a '
                 'glowing ember-orange core where blade meets shaft, bronze rings along the shaft'),
    'hive_sting': ('ldagger3', '1024x1536', 'the Hive Sting: a long dagger, point up, its blade a single barbed '
                   'black chitin stinger with a thin ember-orange seam and a drop of glowing venom at the tip, a short '
                   'bone-ivory guard of two hooked spurs, a sinew-wrapped grip and a small bronze pommel at the bottom'),
    'pit_cleaver': ('item040', '1024x1536', 'the Pit Cleaver: a huge two-handed battle axe held upright, a long dark '
                    'chitin haft with bronze rings, at the top a broad crescent axe head of black chitin with a jagged '
                    'bone edge and molten ember-orange cracks through it, a bone spike on top'),
    'crucible_maul': ('item075', '1024x1536', 'the Crucible Maul: a one-handed war hammer held upright, head up, the '
                      'head a small black iron crucible bound in bronze, glowing molten ember-orange inside and '
                      'dripping, chitin spikes around it, a horn haft wrapped in sinew'),
    'spinebow': ('bow5', '1024x1536', 'the Spinebow: a tall recurve longbow standing upright, its limbs made of a '
                 'curved demon spine of linked dark bone vertebrae and black chitin plates, the string a taut glowing '
                 'ember-orange sinew, a bronze-wrapped grip in the middle'),
    'chitin_plate': ('7item078', '1536x1024', 'Chitin Plate: a full body plate armour cuirass with pauldrons, seen from '
                     'the front, built of overlapping glossy near-black chitin plates with a faint purple cast, bone '
                     'ridges along the shoulders, dark bronze rivets and thin ember-orange seams between the plates'),
    'chitin_mail': ('7item075', '1024x1536', 'Chitin Mail: a long scale hauberk with short sleeves, seen from the '
                    'front, made of many small overlapping near-black chitin scales like a beetle\'s, dark bronze '
                    'borders, a bone clasp at the chest'),
    'hellhound_hide': ('item088', '1024x1024', 'Hellhound Hide: a leather armour jerkin with shoulder guards, seen from '
                       'the front, made of charred dark red-maroon hound hide with coarse black fur at the collar, '
                       'stitched with sinew, a few bone studs and faint ember cracks in the leather'),
    'carapace_shield': ('7item083', '1024x1536', 'Carapace Shield: a large tall kite shield made from one curved '
                        'near-black chitin carapace with a faint purple cast, a raised bone ridge down its middle, '
                        'dark bronze rim, a small ember-orange glowing crack near the top'),
    'horned_helm': ('item113', '1024x1024', 'Horned Helm: a closed helmet of near-black chitin plates with two curved '
                    'bone-ivory horns sweeping back, a narrow eye slit glowing faint ember-orange, dark bronze rim'),
    'sinew_girdle': ('item120', '1536x1024', 'Sinew Girdle: a wide belt seen from the front, braided dark red-maroon '
                     'sinew and leather straps, a buckle made of a bone-ivory claw clutching a small ember-orange stone'),
    'ashwing_cloak': ('item126', '1536x1024', 'Ashwing Cloak: a folded cloak made of a leathery dark demon wing '
                      'membrane, ash grey-black with faint ember-orange veins, a bone clasp, ragged edges'),
    'talon_gauntlets': ('item130', '1024x1536', 'Talon Gauntlets: one armoured gauntlet held upright, fingers up, '
                        'near-black chitin plates over the hand ending in curved bone-ivory claw tips, a dark bronze '
                        'cuff at the bottom'),
    'clawed_greaves': ('item136', '1024x1536', 'Clawed Greaves: a pair of tall armoured boots side by side, near-black '
                       'chitin greaves with a bone spur at each knee and curved claw toes, dark bronze straps'),
    'ember_signet': ('item146', '1024x1024', 'Ember Signet: a heavy finger ring of dark bronze and black chitin, set '
                     'with a round molten ember-orange stone held by four small bone claws'),
    'ganglion_amulet': ('item151', '1024x1536', 'Ganglion Amulet: a pendant on a short sinew cord, a knotted cluster of '
                        'dark purple nerve ganglia sealed in a bronze cage, small ember-orange sparks crackling between '
                        'the knots'),
    'ichor_draught': ('item180', '1024x1536', 'Ichor Draught: a small round glass potion flask with a bronze neck and '
                      'stopper, wrapped in a black chitin cage, full of thick glowing dark-red hive ichor'),
    'vent_draught': ('item180', '1024x1536', 'Vent Draught: a small round glass potion flask with a bronze neck and '
                      'stopper, wrapped in a black chitin cage, full of bright molten ember-orange liquid'),
    'royal_jelly': ('item182', '1024x1536', 'Royal Jelly: a small potion flask carved from a hollow bone-ivory hive '
                    'cell, sealed with dark wax and a bronze cap, a thick translucent amber-violet jelly showing '
                    'through a cracked window in its side'),
}

# MM6-MM8's best ordinary item of each class (engine icons), for the contact sheet.
BEST = {
    'blaster_shotgun': ['raygun2'], 'blaster_cannon': ['7item065'], 'ember_blade': ['7item011'],
    'harrower_warglaive': ['item009'], 'ion_pike': ['item050'], 'hive_sting': ['item029'],
    'pit_cleaver': ['7item030'], 'crucible_maul': ['7item054'], 'spinebow': ['item060'], 'chitin_plate': ['item098'],
    'chitin_mail': ['7item075'], 'hellhound_hide': ['7item070'], 'carapace_shield': ['item103'],
    'horned_helm': ['6helm5'], 'sinew_girdle': ['7item104'], 'ashwing_cloak': ['7item109'],
    'talon_gauntlets': ['gontlet5'], 'clawed_greaves': ['7item119'], 'ember_signet': ['7item127'],
    'ganglion_amulet': ['amulet5'], 'ichor_draught': ['item180'], 'vent_draught': ['item180'],
    'royal_jelly': ['item182'],
}

WORKER = """You are an image-generation worker. Do exactly this and nothing else:
1. Call the built-in image_gen tool ONCE using the attached image(s) as reference images and the IMAGE PROMPT below.
   Output size: {size}. Background: transparent.
2. Copy the generated PNG file unchanged to {target}.
3. Reply with only the absolute path of the copied file.
Do not read other files, do not inspect, edit, resize or retry the result.

IMAGE PROMPT:
{prompt}
"""


def state():
    path = UI / 'state.json'
    return json.loads(path.read_text()) if path.exists() else {}


def cmd_gen(args):
    keys = args.keys or list(ITEMS)
    (UI / 'raw').mkdir(parents=True, exist_ok=True)
    data = state()
    jobs = []
    for key in keys:
        like, size, what = ITEMS[key]
        prompt = STYLE + '\nThe item: ' + what + '.'
        if args.note:
            prompt += f'\nCorrection for this attempt: {args.note}'
        name = f'hh_kl_{key}'
        version = len(data.get(name, [])) + 1
        data.setdefault(name, []).append({'version': version, 'prompt': prompt, 'note': args.note})
        jobs.append((UI / 'raw' / f'{name}_v{version}.png', prompt, size, ENGINE_ICONS / f'{like}.png'))
    (UI / 'state.json').write_text(json.dumps(data, indent=1) + '\n')

    def one(job):
        target, prompt, size, like = job
        command = [str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(UI),
                   '--skip-git-repo-check', '-i', str(RELICS), '-i', str(like)]
        started = time.time()
        with open(target.with_suffix('.log'), 'w') as log:
            code = subprocess.run(command, input=WORKER.format(prompt=prompt, target=target, size=size), text=True,
                                  stdout=log, stderr=subprocess.STDOUT, timeout=1800).returncode
        return target.name, code == 0 and target.exists(), round(time.time() - started)

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        for name, ok, seconds in pool.map(one, jobs):
            print(f'{name}: {"ok" if ok else "FAILED"} {seconds}s', flush=True)


def load_rgba(path):
    return np.asarray(Image.open(path).convert('RGBA'), float) / 255.0


def to_image(rgba):
    return Image.fromarray(np.clip(np.round(rgba * 255), 0, 255).astype(np.uint8), 'RGBA')


def clean_alpha(rgba):
    """Keep the large opaque blobs (drops stray specks), firm up the soft fringe."""
    alpha = rgba[..., 3]
    labels, count = ndimage.label(alpha > 0.1)
    if count:
        sizes = ndimage.sum(np.ones_like(labels), labels, range(1, count + 1))
        keep = np.isin(labels, 1 + np.nonzero(sizes >= 0.02 * sizes.max())[0])
        alpha = alpha * ndimage.binary_dilation(keep, iterations=2)
    alpha = np.clip((alpha - 0.08) / 0.84, 0, 1)
    return np.dstack([rgba[..., :3], alpha])


def premultiplied_resize(rgba, size):
    pre = np.dstack([rgba[..., :3] * rgba[..., 3:], rgba[..., 3:]])
    out = np.asarray(to_image(pre).resize(size, Image.LANCZOS), float) / 255.0
    alpha = out[..., 3:]
    rgb = np.where(alpha > 1e-4, out[..., :3] / np.maximum(alpha, 1e-4), 0)
    return np.dstack([np.clip(rgb, 0, 1), alpha[..., 0]])


def fit_into(rgba, canvas, margin=2):
    """Tight-crop and scale to fit the canvas (aspect kept), centred; the canvas is the like-item's icon size."""
    ys, xs = np.nonzero(rgba[..., 3] > 0.02)
    crop = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape[:2]
    cw, ch = canvas
    scale = min((cw - 2 * margin) / w, (ch - 2 * margin) / h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    small = premultiplied_resize(crop, (nw, nh))
    small[..., 3][small[..., 3] < 0.03] = 0
    out = np.zeros((ch, cw, 4))
    x0, y0 = (cw - nw) // 2, (ch - nh) // 2
    out[y0:y0 + nh, x0:x0 + nw] = small
    return out


def latest(name):
    return len(state().get(name, []))


def cmd_cut(args):
    picks = {key: int(v) for key, v in (pick.split('=') for pick in args.pick)}
    finished = UI / 'finished'
    install = STAGED_ICONS
    finished.mkdir(exist_ok=True)
    install.mkdir(parents=True, exist_ok=True)
    for key in args.keys or list(ITEMS):
        name = f'hh_kl_{key}'
        version = picks.get(key, latest(name))
        raw = UI / 'raw' / f'{name}_v{version}.png'
        if not raw.exists():
            print(key, 'no raw', raw.name)
            continue
        master = clean_alpha(load_rgba(raw))
        ys, xs = np.nonzero(master[..., 3] > 0.02)
        master = master[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        to_image(master).save(finished / f'{name}_master.png')
        like = Image.open(ENGINE_ICONS / f'{ITEMS[key][0]}.png')
        icon = fit_into(master, like.size)
        to_image(icon).save(install / f'{name}.png')
        print(key, f'v{version}', 'master', master.shape[1::-1], 'icon', icon.shape[1::-1])


def cmd_sheet(args):
    """Each row: like-item, new icon, MM6-MM8's best of the class, at 1x game size (x2 files halved), on the
    inventory's dark ground, with a 2x zoom of the new icon."""
    install = STAGED_ICONS
    rows = []
    for key in ITEMS:
        icon = install / f'hh_kl_{key}.png'
        if not icon.exists():
            continue
        cells = [ENGINE_ICONS / f'{ITEMS[key][0]}.png', icon] + [ENGINE_ICONS / f'{b}.png' for b in BEST[key]]
        images = [Image.open(p).convert('RGBA') for p in cells]
        images = [im.resize((max(1, im.width // 2), max(1, im.height // 2)), Image.LANCZOS) for im in images]
        images.append(Image.open(icon).convert('RGBA'))  # the 2x file as it is
        rows.append((key, images))
    if not rows:
        print('no icons yet')
        return
    columns = 6
    cell_w = 3 * 140 + 300
    groups = [rows[i:i + columns] for i in range(0, len(rows), columns)]
    heights = [max(max(im.height for im in images) for _, images in group) + 40 for group in groups]
    sheet = Image.new('RGBA', (columns * cell_w, sum(heights) + 20), (24, 20, 22, 255))
    draw = ImageDraw.Draw(sheet)
    y = 10
    for group, height in zip(groups, heights):
        for column, (key, images) in enumerate(group):
            x = column * cell_w + 10
            draw.text((x, y), key, fill=(230, 210, 180, 255))
            for index, image in enumerate(images):
                sheet.alpha_composite(image, (x, y + 18))
                x += image.width + (12 if index < len(images) - 1 else 0)
        y += height
    out = UI / 'finished/kreegan_loot_sheet.png'
    sheet.save(out)
    print(out, sheet.size)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    gen = sub.add_parser('gen')
    gen.add_argument('keys', nargs='*')
    gen.add_argument('--note', default='')
    gen.add_argument('--jobs', type=int, default=4)
    cut = sub.add_parser('cut')
    cut.add_argument('keys', nargs='*')
    cut.add_argument('--pick', action='append', default=[])
    sub.add_parser('sheet')
    args = parser.parse_args()
    {'gen': cmd_gen, 'cut': cmd_cut, 'sheet': cmd_sheet}[args.command](args)


if __name__ == '__main__':
    main()
