#!/usr/bin/env python3
"""Hesper UI art (lane T): loading screens, star-chart planet art, the ash/ember flake sheet.

  hh_ui.py gen [NAME...] [--note TEXT]   Codex image per item (art/ui/raw/<name>_v<N>.png), refs from the concept
  hh_ui.py finish [NAME...]              raw -> art/ui/finished/<name>.png (loading 1280x960; planets 512x512 RGBA)
  hh_ui.py flakes                        art/ui/finished/hh_ash_flakes.png (procedural, 4 ash + 4 ember sprites)
  hh_ui.py frame [NAME...]               loading pages: finished -> install/icons_x2 with the progress bar's frame
"""
import argparse
import concurrent.futures
import json
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

REPO = Path(__file__).resolve().parents[5]
ART = Path(__file__).resolve().parents[1]
UI = ART / 'ui'
CONCEPT = ART.parent / 'concept/art/raw'
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'

STYLE = ('Dark, moody, painterly fantasy concept art in the lineage of Might and Magic VI-VIII and the Inferno faction '
         'of Heroes of Might and Magic III; the reference images are the concept paintings of this world, Hesper, a '
         'Kreegan hive planet: match their palette (obsidian black, bruise violet, chitin plum, oxblood, flesh red, '
         'ember orange, lava yellow, bone ivory), brushwork and mood. Never a blue sky. No people, no characters, no '
         'text, no letters, no UI, no frame, no border, no watermark, no signature.')

ITEMS = {
    'hh_load_cinder': dict(kind='loading', refs=['o00_arrival', 'o01_cinder_reach'], what=(
        'A loading-screen painting, landscape: Cinder Reach on Hesper. A pale ring-shaped Ancient gate of cold '
        'blue-white light stands on a black basalt mesa in the foreground; beyond it grey ash dunes, branching lava '
        'rivers glowing in black crust, horn-crowned Kreegan hive spires and a crucible chimney smoking on the '
        'horizon, an oxblood-to-charcoal overcast with a dim swollen red sun low on the left, ash falling, a burning '
        'hive pod streaking across the sky. Light comes from the lava below. Keep the lower fifth of the picture '
        'calm and dark (the game draws a progress bar there).')),
    'hh_load_hive': dict(kind='loading', refs=['d01_imp_crucible', 'd05_hall_of_sins'], what=(
        'A loading-screen painting, landscape: inside a Kreegan hive. A tall nave of red veined flesh walls held by '
        'purple-black chitin girders tessellated in triangles, horn-shaped basalt pillars, bone ribs arching '
        'overhead, a molten lava channel glowing along the floor of dark violet triangle tiles, a far doorway shaped '
        'like a closed jaw of bone teeth. Light from the lava below. Keep the lower fifth calm and dark (the game '
        'draws a progress bar there).')),
    'hh_load_derelict': dict(kind='loading', refs=['d03_derelict'], what=(
        'A loading-screen painting, landscape: the Derelict, a crashed starship of the Ancients broken across a black '
        'ridge on Hesper, its pale grey-white alloy hull split open, cold blue emergency light inside, red Kreegan '
        'flesh growing over the hull in veined masses with purple chitin egg pods, an oxblood overcast sky and ash. '
        'Keep the lower fifth calm and dark (the game draws a progress bar there).')),
    'hh_planet_hesper': dict(kind='planet', refs=['o05_planet'], what=(
        'The planet Hesper seen from space as a star-chart icon: one round planet exactly centred, filling 80 percent '
        'of the square canvas, on a pure black background with nothing else. Black and charcoal surface split by a '
        'web of glowing lava cracks and ember-orange rivers, bruise-violet and oxblood cloud swirls, a thin dim red '
        'atmosphere rim, the night side dark. Painted, not a photograph.')),
    'hh_planet_hesper_cleansed': dict(kind='planet', refs=['o05_planet', 'o06_cleansed'], what=(
        'The planet Hesper after its hive was destroyed, as a star-chart icon: one round planet exactly centred, '
        'filling 80 percent of the square canvas, on a pure black background with nothing else. The same planet as '
        'the reference but cooled and quiet: grey ash continents and dark basalt with only faint dull ember lines, '
        'calm pale ash-gold and dusky violet clouds, a warm ash-gold atmosphere rim. Painted, not a photograph.')),
    'hh_planet_locked': dict(kind='planet', refs=['o05_planet'], what=(
        'An unknown distant world on a star chart, not yet reached: one round planet exactly centred, filling 80 '
        'percent of the square canvas, on a pure black background with nothing else. Almost entirely in shadow, a '
        'dark silhouette with only a thin cold grey crescent of light on one edge, its surface unreadable, faint '
        'concentric signal rings of dim amber light around it like an intercepted transmission. Painted, mysterious.')),
    # Map 2, Vharakesh (lane V-T): refs `m2:<painting>` are concept/map2/art paintings saved as art/ui/refs_map2/*.png.
    'hh_load_vharakesh': dict(kind='loading', refs=['m2:l01_gap_mouth', 'm2:s1_sky_storm'], what=(
        'A loading-screen painting, landscape: Vharakesh on Hesper, the Brimstone Shelf. Sulphur-yellow crust '
        'terraces step down past black glass cliffs to a burning lava sea; a winding black road leads to a far '
        'caldera whose rim of horn spires sits under a red translucent shield dome; above it the black eclipsed sun '
        'with a thin ember corona in a purple-black storm sky whose cloud bellies are lit red from below, two '
        'green-white lightning bolts striking the terraces. Keep the lower fifth of the picture calm and dark (the '
        'game draws a progress bar there).')),
    'hh_load_forge': dict(kind='loading', refs=['m2:l03_hellforge', 'm2:d08_a_smelting_floor'], what=(
        'A loading-screen painting, landscape: inside the Hellforge, the Kreegan war forge. A long hall of '
        'purple-black chitin arches and horn tusks, two channels of bright molten metal glowing along the floor, '
        'crucibles on chains pouring molten fire, black iron anvils under drop hammers, green capacitor lanterns in '
        'chitin cages on the piers. Light from the molten metal below. Keep the lower fifth calm and dark (the game '
        'draws a progress bar there).')),
    'hh_load_roost': dict(kind='loading', refs=['m2:d09_a_roost', 'm2:d09_c_lava_falls_grotto'], what=(
        'A loading-screen painting, landscape: the Hellwyrm Roost, a vast volcanic cave of black basalt. Lava falls '
        'pour from the cave walls into a glowing lake crossed by a narrow rock causeway; on a ledge above, a huge '
        'sleeping red-black wyrm coiled among bones and cracked glowing eggs. Light from the lava. Keep the lower '
        'fifth calm and dark (the game draws a progress bar there).')),
    'hh_load_spire': dict(kind='loading', refs=['m2:l07_rib_causeway', 'm2:d10_a_coil_well'], what=(
        'A loading-screen painting, landscape: the Storm Spire, a tall pale Ancient alloy tower out in a burning lava '
        'sea, wrapped in purple chitin and red flesh, a causeway of huge bone ribs leading out to it; green-white '
        'lightning crackles from its crown into a purple-black storm sky; cold blue lamps still burn in its alloy '
        'bands. Keep the lower fifth calm and dark (the game draws a progress bar there).')),
    'hh_load_crown': dict(kind='loading', refs=['m2:l10_demon_gate', 'm2:l11_forsaken_palace'], what=(
        'A loading-screen painting, landscape: inside the Crown caldera. The Demon Gate, a great ring of horn and '
        'purple-black chitin round a swirling vortex of fire that opens onto a green-skied world, stands at the head '
        'of a stair in a yard of glossy black resin paving split by glowing lava gutters; walls of red flesh panels '
        'between bone tusks; the black eclipsed sun in a crimson sky above. Keep the lower fifth calm and dark (the '
        'game draws a progress bar there).')),
    'hh_load_brood': dict(kind='loading', refs=['m2:d13_a_reactor_heart', 'm2:d14_a_brood_throne'], what=(
        'A loading-screen painting, landscape: the deepest hive. A colossal chamber of red veined flesh and '
        'purple-black chitin ribs descending in tiers, molten ichor pits glowing far below, glowing red egg sacs '
        'clustered on the walls, and at the far end a towering throne of horn and chitin where a vast shadowed '
        'shape waits. Light from below. Keep the lower fifth calm and dark (the game draws a progress bar there).')),
}

WORKER = """You are an image-generation worker. Do exactly this and nothing else:
1. Call the built-in image_gen tool ONCE using the attached image(s) as reference images and the IMAGE PROMPT below.
   Output size: {size}.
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
    (UI / 'raw').mkdir(parents=True, exist_ok=True)
    data = state()
    jobs = []
    for name in args.names or list(ITEMS):
        item = ITEMS[name]
        version = len(data.get(name, [])) + 1
        target = UI / 'raw' / f'{name}_v{version}.png'
        prompt = STYLE + '\n' + item['what'] + (f'\nCorrection for this attempt: {args.note}' if args.note else '')
        size = '1536x1024 (landscape)' if item['kind'] == 'loading' else '1024x1024 (square)'
        refs = [UI / 'refs_map2' / f'{r[3:]}.png' if r.startswith('m2:') else CONCEPT / f'{r}.png'
                for r in item['refs']]
        data.setdefault(name, []).append({'version': version, 'prompt': prompt, 'note': args.note})
        jobs.append((name, target, prompt, size, refs))
    (UI / 'state.json').write_text(json.dumps(data, indent=1) + '\n')

    def one(job):
        name, target, prompt, size, refs = job
        command = [str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(UI), '--skip-git-repo-check']
        for ref in refs:
            command += ['-i', str(ref)]
        started = time.time()
        with open(target.with_suffix('.log'), 'w') as log:
            code = subprocess.run(command, input=WORKER.format(prompt=prompt, target=target, size=size), text=True,
                                  stdout=log, stderr=subprocess.STDOUT, timeout=1800).returncode
        return name, code == 0 and target.exists(), round(time.time() - started)

    with concurrent.futures.ThreadPoolExecutor(len(jobs)) as pool:
        for name, ok, seconds in pool.map(one, jobs):
            print(f'{name}: {"ok" if ok else "FAILED"} {seconds}s', flush=True)


def planet_alpha(rgb):
    """The disc and its glow on black: alpha from brightness, the disc itself (filled holes) opaque."""
    luma = rgb @ np.array([0.2126, 0.7152, 0.0722])
    solid = ndimage.binary_fill_holes(ndimage.binary_opening(luma > 10, iterations=3))
    labels, count = ndimage.label(solid)
    if count:
        sizes = ndimage.sum(np.ones_like(labels), labels, range(1, count + 1))
        solid = labels == 1 + int(np.argmax(sizes))
    glow = np.clip(luma / 60.0, 0, 1)
    alpha = np.maximum(ndimage.gaussian_filter(solid.astype(float), 1.5), glow)
    return alpha


def cmd_finish(args):
    (UI / 'finished').mkdir(parents=True, exist_ok=True)
    data = state()
    for name in args.names or list(ITEMS):
        version = args.version or len(data[name])
        raw = Image.open(UI / 'raw' / f'{name}_v{version}.png').convert('RGB')
        if ITEMS[name]['kind'] == 'loading':
            w, h = raw.size
            nw = round(h * 4 / 3)
            out = raw.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h)).resize((1280, 960), Image.LANCZOS)
        else:
            rgb = np.asarray(raw.resize((512, 512), Image.LANCZOS), float)
            alpha = planet_alpha(rgb)
            out = Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), 'RGBA')
        out.save(UI / 'finished' / f'{name}.png')
        print('finished', name, f'v{version}', out.size)


def cmd_flakes(args):
    """Eight 64x64 sprites in a 256x128 sheet: four grey ash flakes (irregular torn shards) above four embers (soft
    glowing points with a hot core). RGBA, straight alpha; colour white-ish so weather.yml's colour tints the ash."""
    rng = np.random.default_rng(1123)
    sheet = np.zeros((128, 256, 4))
    yy, xx = np.mgrid[0:64, 0:64] - 31.5
    for i in range(4):
        angle = np.arctan2(yy, xx)
        radius = np.hypot(xx, yy)
        edge = 14 + sum(rng.uniform(1.5, 5) * np.cos(k * angle + rng.uniform(0, 6.3)) for k in range(2, 7))
        shard = (radius < edge * rng.uniform(0.7, 1.0)).astype(float)
        shard = ndimage.gaussian_filter(shard, 1.2)
        grain = ndimage.gaussian_filter(rng.uniform(0, 1, (64, 64)), 1.0)
        shade = 0.75 + 0.35 * (grain - grain.mean()) / grain.std() * 0.3
        sheet[0:64, i * 64:(i + 1) * 64] = np.dstack([shade, shade * 0.98, shade * 0.97, shard * 0.92])
        core = np.exp(-(radius / rng.uniform(3.0, 5.0)) ** 2)
        halo = np.exp(-(radius / rng.uniform(9.0, 13.0)) ** 2) * 0.45
        a = np.clip(core + halo, 0, 1)
        colour = np.dstack([np.ones_like(a), 0.42 + 0.5 * core, 0.12 + 0.35 * core])
        sheet[64:128, i * 64:(i + 1) * 64] = np.dstack([colour, a])
    (UI / 'finished').mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(sheet * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBA').save(UI / 'finished' /
                                                                                      'hh_ash_flakes.png')
    print('wrote', UI / 'finished' / 'hh_ash_flakes.png')


# The engine draws the progress segments (engine icons_x2/loadprog.png, 598x28) at 640x480 (173, 459) on the page
# (LoadingOverlayScreen.cpp); MM7 and MM8 paint the bar's frame into each loading picture, so Hesper's pages carry
# theirs too. In this 1280x960 page's pixels:
LOAD_BAR = (346, 918, 944, 946)  # its rectangle; the segments themselves cover 596x26 of it (loadprog's alpha)
LOAD_WINDOW = (341, 913, 947, 949)  # the frame's opening: 5 px of well around the drawn segments on every side
LOAD_RAIL = 6  # bone rail width around the opening


def rounded_box_sdf(x, y, box, radius):
    """Signed distance to a rounded rectangle (negative inside); box = (x0, y0, x1, y1) in pixel edges."""
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    hx, hy = (box[2] - box[0]) / 2 - radius, (box[3] - box[1]) / 2 - radius
    qx, qy = np.abs(x - cx) - hx, np.abs(y - cy) - hy
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - radius


def bone_colour(light, tip=0.0):
    """Bone ivory from shadow to highlight (light 0..1), browner and darker toward a horn tip (tip 0..1)."""
    stops = np.array([[34, 22, 26], [92, 70, 58], [168, 146, 116], [222, 206, 172], [250, 240, 214]], float)
    pos = np.clip(light, 0, 1) * (len(stops) - 1)
    low = np.floor(pos).astype(int).clip(0, len(stops) - 2)
    f = (pos - low)[..., None]
    colour = stops[low] * (1 - f) + stops[low + 1] * f
    burnt = np.array([70, 40, 40], float)
    t = (np.clip(tip, 0, 1) ** 1.6 * 0.55)[..., None]
    return colour * (1 - t) + burnt * t * (0.4 + 0.6 * np.clip(light, 0, 1)[..., None])


def shade(nx, ny, nz):
    """Lambert plus a small highlight, light from the upper left toward the viewer."""
    light = np.array([-0.35, -0.62, 0.70])
    light /= np.linalg.norm(light)
    lambert = np.clip(nx * light[0] + ny * light[1] + nz * light[2], 0, 1)
    half = light + np.array([0, 0, 1.0])
    half /= np.linalg.norm(half)
    spec = np.clip(nx * half[0] + ny * half[1] + nz * half[2], 0, 1) ** 24
    return 0.12 + 0.72 * lambert + 0.35 * spec


def load_frame_layer(width, height, scale=4):
    """The frame as RGBA (straight alpha) plus a shadow mask, rendered at `scale`x and box-filtered down."""
    x0, y0, x1, y1 = LOAD_WINDOW
    outer = (x0 - LOAD_RAIL, y0 - LOAD_RAIL, x1 + LOAD_RAIL, y1 + LOAD_RAIL)
    cy = (outer[1] + outer[3]) / 2
    region = (outer[0] - 44, outer[1] - 16, outer[2] + 44, height)
    rw, rh = region[2] - region[0], region[3] - region[1]
    yy, xx = np.mgrid[0:rh * scale, 0:rw * scale]
    x = region[0] + (xx + 0.5) / scale
    y = region[1] + (yy + 0.5) / scale
    rgb = np.zeros(x.shape + (3,))
    alpha = np.zeros(x.shape)

    # Horns: a curved tapering bone at each end, pointing out and up, under the rail and never in the opening.
    sd_in = rounded_box_sdf(x, y, LOAD_WINDOW, 9.0 - LOAD_RAIL)
    for side in (-1, 1):
        base_x = outer[0] + 7 if side < 0 else outer[2] - 7
        p0 = np.array([base_x, cy + 3])
        p1 = np.array([base_x + side * 26, cy + 6])
        p2 = np.array([base_x + side * 42, cy - 13])
        ts = np.linspace(0, 1, 160)
        curve = ((1 - ts) ** 2)[:, None] * p0 + (2 * (1 - ts) * ts)[:, None] * p1 + (ts ** 2)[:, None] * p2
        radii = 10.5 * (1 - ts) ** 0.85 + 0.7
        best = np.full(x.shape, np.inf)
        best_t = np.zeros(x.shape)
        best_dx = np.zeros(x.shape)
        best_dy = np.zeros(x.shape)
        best_r = np.ones(x.shape)
        for t, (cxp, cyp), r in zip(ts, curve, radii):
            dx, dy = x - cxp, y - cyp
            d = np.hypot(dx, dy) - r
            closer = d < best
            best = np.where(closer, d, best)
            best_t = np.where(closer, t, best_t)
            best_dx = np.where(closer, dx, best_dx)
            best_dy = np.where(closer, dy, best_dy)
            best_r = np.where(closer, r, best_r)
        inside = (best < 0) & (sd_in > 0)
        nx = np.clip(best_dx / best_r, -1, 1)
        ny = np.clip(best_dy / best_r, -1, 1)
        nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
        rings = 1 - 0.10 * (0.5 + 0.5 * np.cos(best_t * 2 * np.pi * 7))
        light = shade(nx, ny, nz) * rings
        horn = bone_colour(light, best_t)
        edge = np.clip(-best * scale / 1.5, 0, 1)
        # A dark rim keeps the horn readable on lava as well as on black rock.
        rim = np.clip(1 - (-best) / 1.1, 0, 1)[..., None]
        horn = horn * (1 - 0.75 * rim)
        rgb = np.where(inside[..., None], horn, rgb)
        alpha = np.maximum(alpha, np.where(sd_in > 0, edge, 0))

    # The rail: a rounded bone tube, segmented like vertebrae along the top and bottom.
    radius_out = 9.0
    sd_out = rounded_box_sdf(x, y, outer, radius_out)
    sd_in = rounded_box_sdf(x, y, LOAD_WINDOW, radius_out - LOAD_RAIL)
    rail = (sd_out < 0) & (sd_in > 0)
    gy, gx = np.gradient(sd_out)
    norm = np.hypot(gx, gy) + 1e-9
    s = np.clip(1 + 2 * sd_out / LOAD_RAIL, -1, 1)  # +1 at the outer edge, -1 at the opening
    nx, ny = gx / norm * s, gy / norm * s
    nz = np.sqrt(np.clip(1 - s ** 2, 0, 1))
    straight_h = (x > outer[0] + radius_out + 2) & (x < outer[2] - radius_out - 2)
    along = x - outer[0]
    period = 30.0
    phase = np.mod(along - 11, period)
    joint = np.exp(-((phase - period / 2) / 1.1) ** 2)
    swell = 0.06 * np.cos((phase / period) * 2 * np.pi)
    joint = np.where(straight_h, joint, 0)
    light = shade(nx, ny, nz) * (1 - 0.4 * joint) + np.where(straight_h, swell, 0)
    tube = bone_colour(light)
    outline = (np.clip(1 - (-sd_out) / 1.0, 0, 1) + np.clip(1 - sd_in / 1.0, 0, 1)).clip(0, 1)[..., None]
    tube = tube * (1 - 0.8 * outline)
    rgb = np.where(rail[..., None], tube, rgb)
    alpha = np.maximum(alpha, np.where(sd_in > 0, np.clip(-sd_out * scale / 1.5, 0, 1), 0))

    def down(a):
        shape = (rh, scale, rw, scale) + a.shape[2:]
        return a.reshape(shape).mean(axis=(1, 3))

    premul = down(rgb * alpha[..., None])
    a = down(alpha)
    colour = premul / np.maximum(a, 1e-6)[..., None]
    shadow = ndimage.gaussian_filter(np.roll(a, 2, axis=0), 2.5)
    opening = down((sd_in <= 0).astype(float))
    inner_shadow = down(np.clip(1 - (-sd_in) / 4.0, 0, 1) * (sd_in <= 0) * np.clip((y - y0) < 4, 0, 1))
    return region, colour, a, shadow, opening, inner_shadow


def cmd_frame(args):
    """Loading pages: art/ui/finished/<name>.png (the painting) -> install/icons_x2/<name>.png with the bar frame."""
    names = args.names or [name for name, item in ITEMS.items() if item['kind'] == 'loading']
    destination = UI / 'install/icons_x2'
    destination.mkdir(parents=True, exist_ok=True)
    layer = None
    for name in names:
        page = np.asarray(Image.open(UI / 'finished' / f'{name}.png').convert('RGB'), float)
        assert page.shape[:2] == (960, 1280), (name, page.shape)
        if layer is None:
            layer = load_frame_layer(page.shape[1], page.shape[0])
        (rx0, ry0, rx1, ry1), colour, a, shadow, opening, inner_shadow = layer
        part = page[ry0:ry1, rx0:rx1]
        part = part * (1 - 0.55 * shadow[..., None])
        # The opening: the painting dimmed toward dark chitin, darker under the top rail, as MM8's recessed well.
        chitin = np.array([24, 13, 20], float)
        well = part * 0.35 + chitin * 0.65
        well = well * (1 - 0.5 * inner_shadow[..., None])
        part = part * (1 - opening[..., None]) + well * opening[..., None]
        part = part * (1 - a[..., None]) + colour * a[..., None]
        out = page.copy()
        out[ry0:ry1, rx0:rx1] = part
        Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), 'RGB').save(destination / f'{name}.png')
        print('framed', name)


def cmd_relics(args):
    raw = UI / 'raw/hh_boss_relics_v1.png'
    assert Image.open(raw).size == (2172, 724)
    destination = UI / 'install/icons_x2'
    destination.mkdir(parents=True, exist_ok=True)
    for name, region, size, canvas in [('collar', '710x724+0+0', '68x146', '70x150'),
                                       ('crown', '780x724+710+0', '90x116', '92x120'),
                                       ('fang', '682x724+1490+0', '56x54', '60x60')]:
        crop = ['magick', raw, '-crop', region, '+repage', '-trim', '+repage']
        if name == 'crown':
            (UI / 'finished').mkdir(exist_ok=True)
            subprocess.run(crop + ['PNG32:' + str(UI / 'finished/hh_crown_master.png')], check=True)
        subprocess.run(crop + ['-filter', 'Lanczos', '-resize', size, '-gravity', 'center', '-background', 'none',
                               '-extent', canvas, 'PNG32:' + str(destination / f'hh_{name}.png')], check=True)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    gen = sub.add_parser('gen')
    gen.add_argument('names', nargs='*')
    gen.add_argument('--note', default='')
    finish = sub.add_parser('finish')
    finish.add_argument('names', nargs='*')
    finish.add_argument('--version', type=int)
    sub.add_parser('flakes')
    sub.add_parser('relics')
    frame = sub.add_parser('frame')
    frame.add_argument('names', nargs='*')
    args = parser.parse_args()
    {'gen': cmd_gen, 'finish': cmd_finish, 'flakes': cmd_flakes, 'relics': cmd_relics,
     'frame': cmd_frame}[args.command](args)


if __name__ == '__main__':
    main()
