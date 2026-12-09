#!/usr/bin/env python3
"""Kore's face textures (lane T): xtex.py on art/textures, Codex through the shared slots, surface materials.

  kr_tex.py pic NAME SOURCE X0 Y0 X1 Y1                  crop a reference (art/raw/<SOURCE>.png or
                                                          views/raw/<SOURCE>.png) into pics/NAME.png
  kr_tex.py gen KEY... [--pass main|seam] [--note TEXT] [--parallel N]   Codex image (xtex.py gen)
  kr_tex.py finish KEY... [--version N]                   raw -> finished/<key>.png (x4 master)
  kr_tex.py check KEY...                                  sheets/check_<key>.png (3 x 3 repeat, tone, seams)
  kr_tex.py height KEY... [--note TEXT]                   Codex depth pass of the finished master
  kr_tex.py mat KEY...                                    height + class maps -> source/worlds/kore/
  kr_tex.py band KEY...                                   unroll a trim band's rows after mat (Hesper's lesson)
  kr_tex.py install [KEY...] [--root ROOT]                colour (x4 BC7, x2 PNG) + surface maps into ROOT
                                                          (default: the runtime tree lane W's build copies); the
                                                          master also goes to assets_source/worlds/kore/textures_x4
  kr_tex.py sheet [KEY...]                                sheets/family.png (all finished, 2 x 2)
  kr_tex.py repeat KEY...                                 output/kore/review/T/repeat_<key>.jpg: colour, relief and
                                                          classes each as a 3 x 3 repeat
  kr_tex.py align KEY...                                  roll a finished module tile so its grooves lie on the
                                                          module lines faces.yml gives (run after finish)
  kr_tex.py trims [KEY...]                                the trims composed from finished masters (kr_ratrim,
                                                          kr_raslit, kr_rascan, kr_ghtrim, kr_ghrib), with relief
                                                          and classes
  kr_tex.py panes [KEY...]                                kr_ghpane (drawn) and kr_ghfog (its Codex glass): glazing
                                                          bars on the module, graded alpha (faces.yml `alpha`)
  kr_tex.py flatten KEY... [--sigma 0.08] [--strength 0.85]   even out a tile's low tones (no grid at distance);
                                                          then mat and install

A spec with `stack: N` (a trim) is painted as a seamless square of N stacked bands; `unstack` keeps one band.
A spec with `strip: true` repeats along u only (laid once up a wall, its top edge meant as painted): its finish
rolls and seam-passes u alone.

Everything is xtex.py's (level_generation/textures_xeen/xtex.py: prompts, the seam pass, tone, checks) except:
Codex runs inside level_generation/creatures/claude_shared/codex_slot.sh; a texture's size and kind come from
art/textures/faces.yml (the frozen names) and its prompt data from art/textures/specs.yml; refs `kr/<key>` read
this project's finished masters, `pic/<name>` its crops of the boards and intended views; every cook is lane E's
published output/kore/bin/openyamm_model_texture_cook (rule 6), never build/.
"""
import argparse
import os
import concurrent.futures
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

REPO = Path(__file__).resolve().parents[6]
ART = Path(__file__).resolve().parents[1]
KORE = ART.parent
PROJECT = ART / 'textures'
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'
COOKER = REPO / 'output/kore/bin/openyamm_model_texture_cook'
RUNTIME = PROJECT / 'work/runtime'
MASTERS = REPO / 'assets_source/worlds/kore/textures_x4'
sys.path.insert(0, str(REPO / 'level_generation/textures_xeen'))
sys.path.insert(0, str(REPO / 'level_generation/surface_materials'))
import xtex  # noqa: E402
import mat  # noqa: E402


# Temporary files are written here and renamed into place, never inside a delivery folder (lane W's build copies whole
# folders; lane O's build stopped on one of these temporaries vanishing mid-copy, 2026-12-05).
STAGING = Path(__file__).resolve().parents[1] / '.staging'


def staging_file(name):
    STAGING.mkdir(exist_ok=True)
    return STAGING / f'{name}.{os.getpid()}.tmp'


xtex.HERE = PROJECT
xtex.SPECS = PROJECT / 'specs.yml'
xtex.STATE = PROJECT / 'state.json'
for folder in ('refs', 'raw', 'prompts', 'finished', 'sheets', 'work', 'pics'):
    (PROJECT / folder).mkdir(exist_ok=True)
SOURCE = PROJECT / 'source'
WORLD = 'kore'
_master = xtex.master


def master(ref):
    world, name = ref.split('/')
    if world == 'kr':
        return Image.open(PROJECT / 'finished' / f'{name}.png')
    if world == 'pic':
        return Image.open(PROJECT / 'pics' / f'{name}.png')
    return _master(ref)


xtex.master = master


def specs():
    """specs.yml's prompt data over faces.yml's frozen size and kind (a trim is a tile that repeats along u)."""
    data = yaml.safe_load(xtex.SPECS.read_text())
    faces = yaml.safe_load((PROJECT / 'faces.yml').read_text())
    frozen = {face['key']: face for entry in faces['sets'].values() for face in entry['faces']}
    for key, spec in data.get('grounds', {}).items():
        # Kore's own terrain layers (kr_terrain.py derive packs them): painted as organic 256 tiles, not faces.
        spec.setdefault('size', [256, 256])
        spec.setdefault('kind', 'tile')
        spec.setdefault('face', None)
        spec['ground'] = True
    data.setdefault('textures', {}).update(data.get('grounds', {}))
    for key, spec in data.get('textures', {}).items():
        if spec.get('ground'):
            continue
        face = frozen.get(key)
        if face is None:
            sys.exit(f'{key}: not a frozen face name (art/textures/faces.yml)')
        spec.setdefault('size', [face['size'][0], face['size'][0]] if spec.get('stack') else face['size'])
        spec.setdefault('kind', 'picture' if face['kind'] == 'picture' else 'tile')
        spec.setdefault('face', face)
    return data


xtex.specs = specs


def run_worker(name, prompt, size_text, refs, target):
    log = target.with_suffix('.log')
    worker = xtex.WORKER.format(prompt=prompt, target=target, size=size_text)
    command = [str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(PROJECT),
               '--skip-git-repo-check']
    for ref in refs:
        command += ['-i', str(ref)]
    started = time.time()
    with open(log, 'w') as stream:
        try:
            code = subprocess.run(command, input=worker, text=True, stdout=stream, stderr=subprocess.STDOUT,
                                  timeout=1800).returncode
        except subprocess.TimeoutExpired:
            stream.write('\nkr_tex.py: worker timed out\n')
            code = -1
    return name, target, code == 0 and target.exists(), round(time.time() - started)


xtex.run_worker = run_worker


def cmd_pic(args):
    for folder in (ART / 'raw', KORE / 'views/raw'):
        path = folder / f'{args.source}.png'
        if path.exists():
            break
    else:
        sys.exit(f'no painting {args.source} in art/raw or views/raw')
    image = Image.open(path).convert('RGB').crop((args.x0, args.y0, args.x1, args.y1))
    out = PROJECT / 'pics' / f'{args.name}.png'
    image.save(out)
    print(out, image.size)


# ------------------------------------------------------------------------------------------------ surface maps

def wrap_of(spec):
    """The axes a face repeats on: both for a tile, u alone for a strip or a trim (laid once up a wall), none for a
    picture."""
    if spec['kind'] != 'tile':
        return ''
    face = spec.get('face') or {}
    return 'u' if spec.get('strip') or face.get('kind') == 'trim' else 'uv'


def cmd_height(args):
    jobs = []
    for name in args.names:
        finished = PROJECT / 'finished' / f'{name}.png'
        image = Image.open(finished).convert('RGB')
        count, axis = mat.reference_layout(*image.size)
        width, height = image.size
        size = (width, height * count) if axis == 'rows' else (width * count, height)
        reference = Image.new('RGB', size)
        for index in range(count):
            reference.paste(image, (0, index * height) if axis == 'rows' else (index * width, 0))
        scale = min(1.0, (1.6e6 / (size[0] * size[1])) ** 0.5)
        if scale < 1.0:
            reference = reference.resize((round(size[0] * scale), round(size[1] * scale)), Image.LANCZOS)
        ref_path = PROJECT / 'refs' / f'{name}_height_ref.png'
        reference.save(ref_path)
        prompt = mat.prompt_for('height', count, axis, [])
        if args.note:
            prompt += '\nCorrection for this attempt: ' + args.note
        target = PROJECT / 'raw' / f'{name}_height.png'
        (PROJECT / 'prompts' / f'{name}_height.txt').write_text(prompt + '\n')
        jobs.append((name, target, ref_path, prompt))

    def one(job):
        name, target, ref_path, prompt = job
        log = target.with_suffix('.log')
        started = time.time()
        with open(log, 'w') as stream:
            code = subprocess.run([str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(PROJECT),
                                   '--skip-git-repo-check', '-i', str(ref_path)],
                                  input=mat.WORKER_PROMPT.format(target=target, prompt=prompt), text=True,
                                  stdout=stream, stderr=subprocess.STDOUT, timeout=1800).returncode
        return name, code == 0 and target.exists(), round(time.time() - started)

    with concurrent.futures.ThreadPoolExecutor(args.parallel) as pool:
        results = list(pool.map(one, jobs))
    state = xtex.load_state()
    for name, ok, seconds in results:
        print(f'{name}: height {"ok" if ok else "FAILED"} {seconds}s', flush=True)
        if ok and name in state:
            state[name]['aligned_after_height'] = False
    xtex.save_state(state)


def luma(rgb):
    return rgb @ np.array([0.2126, 0.7152, 0.0722])


def class_indices(rgb, rule):
    """Class index per texel from the spec's mat rules (base class, then the rules in order, later ones winning).
    Tests: cyan (Kore's machine light: bright, green and blue well above red), warm (amber light, honey, gold),
    green (moss and leaves), dark (luma below the value), light (luma above it), sat (HSV saturation above the
    value). A test with several keys holds where all of them hold (2026-12-05, the Granary: brass is darker and more
    saturated than the warm cream beside it, {dark: 125, sat: 0.62}; a vent's lit gaps {dark: 135, sat: 0.6})."""
    names = [entry['name'] for entry in mat.CLASSES]
    out = np.full(rgb.shape[:2], names.index(rule['base']), int)
    y = luma(rgb)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    top = rgb.max(axis=-1)
    saturation = np.where(top > 0, (top - rgb.min(axis=-1)) / np.maximum(top, 1e-6), 0.0)
    for cls, test in rule.get('rules', []):
        mask = np.ones(rgb.shape[:2], bool)
        if 'cyan' in test:
            limit = test['cyan'] if isinstance(test['cyan'], (int, float)) else 150
            mask &= (g > limit) & (b > limit - 10) & (g - r > 45) & (b - r > 40)
        if 'warm' in test:
            mask &= (r > 150) & (r - b > 70) & (g > 90)
        if 'green' in test:
            mask &= (g > r + 8) & (g > b + 8) & (y < 150)
        if 'dark' in test:
            mask &= y < test['dark']
        if 'light' in test:
            mask &= y > test['light']
        if 'sat' in test:
            mask &= saturation > test['sat']
        out[mask] = names.index(cls)
    return out


def cmd_mat(args):
    data = xtex.specs()
    folder = SOURCE / 'worlds' / WORLD / 'surface_materials'
    colours = SOURCE / 'worlds' / WORLD / 'textures_x4'
    folder.mkdir(parents=True, exist_ok=True)
    colours.mkdir(parents=True, exist_ok=True)
    settings_path = folder / 'textures.yml'
    settings = (yaml.safe_load(settings_path.read_text()) or {}) if settings_path.is_file() else {}
    state = xtex.load_state()
    for name in args.names:
        if state.get(name, {}).get('drawn'):
            print(f'{name}: drawn by trims or panes, which wrote its relief and classes; mat leaves it alone')
            continue
        spec = data['textures'][name]
        finished = PROJECT / 'finished' / f'{name}.png'
        master_rgb = np.asarray(Image.open(finished).convert('RGB'))
        size = (master_rgb.shape[1], master_rgb.shape[0])
        count, axis = mat.reference_layout(*size)
        raw = PROJECT / 'raw' / f'{name}_height.png'
        lum = master_rgb.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32) / 255.0
        if raw.exists():
            heights = [c.astype(np.float32).mean(-1) / 255.0 for c in
                       mat.returned(raw, size, count, axis, Image.LANCZOS)]
            height = np.mean(heights, axis=0)
            if state.get(name, {}).get('aligned_after_height'):
                # `align` rolled the master after its depth pass: roll the depth the same way.
                height = np.roll(height, tuple(state[name]['aligned']), axis=(0, 1))
            shift = mat.phase_shift(mat.edges(lum), mat.edges(height))
            # A module tile repeats every module, so its depth pass's offset is known only modulo it (kr_swmirr's
            # 2 x 2 plates measured -507 px of a 512 px module: really +5, 2026-12-05).
            module = ((spec.get('face') or {}).get('cut') or {}).get('module') if isinstance(
                (spec.get('face') or {}).get('cut'), dict) else None
            if module:
                periods = (module[1] * xtex.SCALE, module[0] * xtex.SCALE)
                shift = tuple(int((s + p // 2) % p - p // 2) if p else int(s) for s, p in zip(shift, periods))
            corr = float(np.corrcoef(lum.ravel(), height.ravel())[0, 1])
            if max(abs(shift[0]) / size[1], abs(shift[1]) / size[0]) > mat.MAX_SHIFT_FRACTION:
                from scipy import ndimage
                print(f'{name}: depth pass misaligned by {shift}, height from the master\'s brightness')
                height = ndimage.gaussian_filter(lum, 2.0, mode='wrap')
        else:
            # No depth pass (glow strips, flat panes): the master's own smoothed brightness.
            from scipy import ndimage
            shift, corr = (0, 0), 1.0
            height = ndimage.gaussian_filter(lum, 2.0, mode='wrap')
        height = mat.seamless(height, wrap_of(spec))
        height = (height - height.min()) / max(float(height.max() - height.min()), 1e-6)
        indices = class_indices(master_rgb.astype(np.float32), spec['mat'])
        palette = np.array([entry['key'] for entry in mat.CLASSES], np.uint8)
        Image.fromarray(np.clip(np.rint(height * 65535.0), 0, 65535).astype(np.uint16)).save(folder / f'{name}_h.png')
        Image.fromarray(palette[indices]).save(folder / f'{name}_m.png')
        (colours / f'{name}.png').write_bytes(finished.read_bytes())
        settings.setdefault(name, {})['wrap'] = wrap_of(spec)
        if spec['mat'].get('painted_shading') is not None:
            settings[name]['painted_shading'] = spec['mat']['painted_shading']
        shares = {mat.CLASSES[i]['name']: round(float((indices == i).mean()), 3) for i in np.unique(indices)}
        print(f'{name}: shift {shift} corr {corr:.2f} classes {shares}')
    settings_path.write_text('# Surface material settings per texture (kr_tex.py mat writes them).\n'
                             + yaml.safe_dump(dict(sorted(settings.items())), sort_keys=True))


def cmd_band(args):
    """A trim's layout runs across its height (a light strip between two rails). The tile finish leaves every tile
    rolled by half, which puts the strip on its top and bottom edges: roll the master, its source copy, relief and
    classes back by half the height. Run after `mat`; a second run does nothing (state.json keeps the digest)."""
    import hashlib
    state = xtex.load_state()
    for name in args.names:
        finished = PROJECT / 'finished' / f'{name}.png'
        record = state[name]
        digest = hashlib.sha256(finished.read_bytes()).hexdigest()
        if record.get('unrolled') == digest:
            print(name, 'already unrolled')
            continue
        source = SOURCE / 'worlds' / WORLD
        paths = [finished, source / 'textures_x4' / f'{name}.png',
                 source / 'surface_materials' / f'{name}_h.png', source / 'surface_materials' / f'{name}_m.png']
        for path in paths:
            pixels = np.array(Image.open(path))
            Image.fromarray(np.roll(pixels, pixels.shape[0] // 2, axis=0)).save(path)
        image = Image.open(finished)
        image.resize((image.width // 2, image.height // 2), Image.LANCZOS).save(PROJECT / 'finished' / f'{name}_x2.png')
        image.resize((image.width // 4, image.height // 4), Image.LANCZOS).save(PROJECT / 'finished' / f'{name}_x1.png')
        record['unrolled'] = hashlib.sha256(finished.read_bytes()).hexdigest()
        print(name, 'unrolled')
    xtex.save_state(state)



# ------------------------------------------------------------------------------------------------ strips, align

STRIP_SEAM = """Use case: precise-object-edit.
Reference 1 is a texture for a fantasy RPG that will repeat seamlessly from left to right only; it was rolled
sideways by half, so it shows a hard straight seam along its vertical centre line where mismatched parts meet.
Repaint only a narrow band, about one tenth of the width, along that vertical centre line, so everything continues
naturally and invisibly across it, with the same features, colours, brightness and scale as on either side, the
top and bottom edges kept exactly where they are. Keep every other part of the picture exactly as it is, at the same
positions and the same framing. No new objects, no frame, no vignette, flat even lighting."""


def strip_names(names, data):
    return [n for n in names if data['textures'][n].get('strip')]


def cmd_gen(args):
    data = xtex.specs()
    strips = strip_names(args.names, data)
    others = [n for n in args.names if n not in strips]
    saved = xtex.SEAM_PROMPT
    try:
        if others:
            xtex.cmd_gen(argparse.Namespace(**{**vars(args), 'names': others}))
        if strips:
            if args.pass_ == 'seam':
                xtex.SEAM_PROMPT = STRIP_SEAM
            xtex.cmd_gen(argparse.Namespace(**{**vars(args), 'names': strips}))
    finally:
        xtex.SEAM_PROMPT = saved


def finish_strip(name, spec, record, version):
    from scipy import ndimage
    width, height = xtex.master_size(spec)
    if not record.get('seam_raw') or not (PROJECT / record['seam_raw']).exists():
        raw = Image.open(PROJECT / record['raw'])
        image = xtex.crop_to_aspect(raw.convert('RGB'), width / height).resize((width, height), Image.LANCZOS)
        rolled = np.roll(np.asarray(image, float), width // 2, axis=1)
        canvas, _ = xtex.canvas_for(width / height)
        Image.fromarray(rolled.astype(np.uint8)).resize(canvas, Image.LANCZOS).save(
            PROJECT / 'refs' / f'{name}_v{version}_rolled.png')
        np.save(PROJECT / 'work' / f'{name}_v{version}_rolled.npy', rolled)
        print(f'{name} v{version}: rolled sideways for the seam pass (kr_tex.py gen {name} --pass seam)')
        return None
    rolled = np.load(PROJECT / 'work' / f'{name}_v{version}_rolled.npy')
    seam = np.asarray(Image.open(PROJECT / record['seam_raw']).convert('RGB').resize((width, height), Image.LANCZOS),
                      float)
    dx, dy = xtex.register(rolled, seam)
    seam = np.roll(seam, (dy, dx), axis=(0, 1))
    band = np.zeros((height, width), bool)
    bw = max(8, width // 14)
    band[:, width // 2 - bw:width // 2 + bw] = True
    ring = ndimage.binary_dilation(band, iterations=bw) & ~band
    gains = xtex.channel_gains(seam, rolled, ring)
    seam = xtex.linear_to_srgb(xtex.srgb_to_linear(seam) * gains)
    alpha = np.clip(ndimage.gaussian_filter(band.astype(float), bw / 3) * 1.6, 0, 1)
    ramp = np.clip(np.minimum(np.arange(width), np.arange(width)[::-1]) / bw, 0, 1)[None, :]
    alpha = (alpha * ramp)[..., None]
    out = rolled * (1 - alpha) + seam * alpha
    return out, {'seam_shift': [dx, dy], 'seam_gains': [round(float(g), 3) for g in gains]}


def cmd_finish(args):
    data = xtex.specs()
    strips = strip_names(args.names, data)
    others = [n for n in args.names if n not in strips]
    if others:
        xtex.cmd_finish(argparse.Namespace(**{**vars(args), 'names': others}))
    if not strips:
        return
    state = xtex.load_state()
    for name in strips:
        spec = data['textures'][name]
        record_list = state[name]['versions']
        version = args.version or len(record_list)
        record = record_list[version - 1]
        result = finish_strip(name, spec, record, version)
        if result is None:
            continue
        rgb, info = result
        rgb, gain = xtex.tone(rgb, spec)
        info['gain'] = round(float(gain), 3)
        save_master(name, np.clip(np.rint(rgb), 0, 255).astype(np.uint8))
        record['finished'] = info
        state[name]['chosen'] = version
        print(name, f'v{version}', info)
    xtex.save_state(state)


def bleed(rgba, threshold=1):
    """A cut-out's colour under its fully transparent texels: the nearest visible texel's, so filtering and mips never
    pull another colour into its edges (lane P, 2026-12-05: pink and black under the hedges' alpha tinted their
    crests). Texels with any alpha (a pane's graded glass) keep their own colour."""
    from scipy import ndimage
    opaque = rgba[..., 3] >= threshold
    if opaque.all() or not opaque.any():
        return rgba
    _, (iy, ix) = ndimage.distance_transform_edt(~opaque, return_indices=True)
    out = rgba.copy()
    out[..., :3] = rgba[iy, ix, :3]
    return out


def save_master(name, pixels):
    rgba = pixels.ndim == 3 and pixels.shape[2] == 4
    if rgba:
        pixels = bleed(pixels)
    image = Image.fromarray(pixels, 'RGBA' if rgba else 'RGB')
    image.save(PROJECT / 'finished' / f'{name}.png')
    for factor, suffix in ((2, '_x2'), (4, '_x1')):
        size = (image.width // factor, image.height // factor)
        if rgba:
            # Colour and alpha resized apart (Pillow premultiplies RGBA, leaving black under alpha 0), then bled.
            colour = np.asarray(image.convert('RGB').resize(size, Image.LANCZOS))
            alpha = np.asarray(image.getchannel('A').resize(size, Image.LANCZOS))
            smaller = Image.fromarray(bleed(np.dstack([colour, alpha])), 'RGBA')
            smaller.save(PROJECT / 'finished' / f'{name}{suffix}.png')
        else:
            image.resize(size, Image.LANCZOS).save(PROJECT / 'finished' / f'{name}{suffix}.png')


def despill_magenta(rgba, reach=3):
    """A face keyed off magenta keeps a fringe of opaque texels tinted by it (the hedges: 0.2 % of their texels, all
    on the crests' edges, read as purple fuzz). Fringe texels within `reach` of the cut that lean magenta (blue and
    red both over green) are cut away; any left deeper inside take the nearest clean texel's colour."""
    from scipy import ndimage
    rgb = rgba[..., :3].astype(int)
    visible = rgba[..., 3] > 0
    tinted = visible & (rgb[..., 2] > rgb[..., 1] + 4) & (rgb[..., 0] > rgb[..., 1] + 18)
    fringe = tinted & ndimage.binary_dilation(~visible, iterations=reach)
    out = rgba.copy()
    out[..., 3] = np.where(fringe, 0, out[..., 3])
    inner = tinted & ~fringe
    if inner.any():
        _, (iy, ix) = ndimage.distance_transform_edt(inner | ~visible, return_indices=True)
        out[inner, :3] = rgba[iy[inner], ix[inner], :3]
    return out, int(fringe.sum()), int(inner.sum())


def cmd_bleed(args):
    """Re-save finished cut-out masters with their colour bled under the transparent texels (and their x2, x1);
    --despill first cuts away a magenta key's fringe."""
    for name in args.names:
        pixels = np.asarray(Image.open(PROJECT / 'finished' / f'{name}.png').convert('RGBA'))
        note = ''
        if args.despill:
            pixels, cut, recoloured = despill_magenta(pixels)
            note = f', {cut} fringe texels cut, {recoloured} recoloured'
        save_master(name, pixels)
        print(name, 'bled' + note)


def groove_offset(profile, period):
    """The phase (pixels) at which a period's lines are darkest, and how clearly they stand out."""
    from scipy import ndimage
    smooth = ndimage.gaussian_filter1d(profile, 2, mode='wrap')
    scores = np.array([smooth[np.arange(o, len(smooth), period)].mean() for o in range(period)])
    best = int(np.argmin(scores))
    contrast = (float(np.median(smooth)) - float(scores[best])) / max(float(smooth.std()), 1e-6)
    return best, contrast


def cmd_align(args):
    data = xtex.specs()
    state = xtex.load_state()
    for name in args.names:
        spec = data['textures'][name]
        cut = spec['face']['cut'] if spec.get('face') else 'organic'
        if not isinstance(cut, dict):
            print(name, 'no module lines: nothing to align')
            continue
        image = np.asarray(Image.open(PROJECT / 'finished' / f'{name}.png'))
        lum = luma(image[..., :3].astype(float))
        shifts, notes = [0, 0], []
        for axis, period in ((1, cut['module'][0]), (0, cut['module'][1])):
            if not period:
                continue
            px = period * xtex.SCALE
            if px >= lum.shape[axis]:
                # One module the whole tile: its edge lines are already the wrap; look for the phase all the same.
                px = lum.shape[axis]
            profile = lum.mean(axis=0 if axis == 1 else 1)
            offset, contrast = groove_offset(profile, px)
            shifts[axis] = -offset   # np.roll's axis 1 is u (columns), axis 0 is v (rows)
            notes.append(f'{"u" if axis == 1 else "v"} phase {offset}px contrast {contrast:.1f}'
                         + ('' if contrast > 1.0 else ' (WEAK: check the lines by eye)'))
        rolled = np.roll(image, (shifts[0], shifts[1]), axis=(0, 1))
        save_master(name, rolled)
        previous = state[name].get('aligned', [0, 0]) if state[name].get('aligned_after_height') else [0, 0]
        state[name]['aligned'] = [shifts[0] + previous[0], shifts[1] + previous[1]]
        # A depth pass made before this roll no longer fits the master: mat rolls it the same way.
        state[name]['aligned_after_height'] = (PROJECT / 'raw' / f'{name}_height.png').exists()
        print(name, 'aligned', ', '.join(notes))
    xtex.save_state(state)


# ------------------------------------------------------------------------------------------------ trims, panes

def periodic_noise(shape, scale, seed):
    """Smooth noise that wraps in both axes (filtered white noise in the frequency domain)."""
    rng = np.random.default_rng(seed)
    h, w = shape
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    spectrum = np.fft.fft2(rng.standard_normal(shape)) * np.exp(-((fx * w / scale) ** 2 + (fy * h / scale) ** 2))
    field = np.fft.ifft2(spectrum).real
    return (field - field.mean()) / max(field.std(), 1e-6)


def write_sources(name, colour, height, classes, wrap='uv'):
    """A drawn face's master, height and classes into finished/ and the surface source tree."""
    folder = SOURCE / 'worlds' / WORLD / 'surface_materials'
    colours = SOURCE / 'worlds' / WORLD / 'textures_x4'
    folder.mkdir(parents=True, exist_ok=True)
    colours.mkdir(parents=True, exist_ok=True)
    save_master(name, colour)
    Image.fromarray(colour).save(colours / f'{name}.png')
    height = (height - height.min()) / max(float(height.max() - height.min()), 1e-6)
    Image.fromarray(np.rint(height * 65535).astype(np.uint16)).save(folder / f'{name}_h.png')
    keys = {entry['name']: entry['key'] for entry in mat.CLASSES}
    palette = np.array([keys[n] for n in classes['names']], np.uint8)
    Image.fromarray(palette[classes['index']]).save(folder / f'{name}_m.png')
    settings_path = folder / 'textures.yml'
    settings = (yaml.safe_load(settings_path.read_text()) or {}) if settings_path.is_file() else {}
    settings.setdefault(name, {})['wrap'] = wrap
    settings_path.write_text('# Surface material settings per texture (kr_tex.py mat writes them).\n'
                             + yaml.safe_dump(dict(sorted(settings.items())), sort_keys=True))
    state = xtex.load_state()
    state.setdefault(name, {'versions': []})['drawn'] = True
    xtex.save_state(state)


def cyan_channel(width, rows, seed):
    """A strip of soft cyan light: bright core, falling off to the slot's edges, a faint flicker along it."""
    y = (np.arange(rows) - (rows - 1) / 2) / (rows / 2)
    core = np.exp(-(y / 0.35) ** 2)[:, None]
    flicker = 1 + 0.06 * periodic_noise((rows, width), 6, seed)
    glow = np.clip(core * flicker, 0, 1)
    dark = np.array([30, 70, 76], float)
    cyan = np.array([95, 224, 230], float)
    white = np.array([210, 250, 250], float)
    mid = dark + (cyan - dark) * np.clip(glow * 1.6, 0, 1)[..., None]
    return np.clip(mid + (white - cyan) * np.clip(glow - 0.6, 0, 1)[..., None] * 1.8, 0, 255), glow


def gold_channel(width, rows, seed):
    """The Sunworks' glowing gold seam: a warm bright core falling off to the slot's edges, a faint shimmer along it."""
    y = (np.arange(rows) - (rows - 1) / 2) / (rows / 2)
    core = np.exp(-(y / 0.4) ** 2)[:, None]
    shimmer = 1 + 0.05 * periodic_noise((rows, width), 8, seed)
    glow = np.clip(core * shimmer, 0, 1)
    dark = np.array([92, 62, 24], float)
    gold = np.array([238, 186, 84], float)
    white = np.array([255, 238, 196], float)
    mid = dark + (gold - dark) * np.clip(glow * 1.5, 0, 1)[..., None]
    return np.clip(mid + (white - gold) * np.clip(glow - 0.65, 0, 1)[..., None] * 2.0, 0, 255), glow


def alloy_band(rows, centre_row):
    """Rows of the finished kr_rawall master round one of its horizontal grooves (a painted inlaid line)."""
    wall = np.asarray(Image.open(PROJECT / 'finished/kr_rawall.png').convert('RGB')).astype(float)
    start = centre_row - rows // 2
    return np.take(wall, np.arange(start, start + rows) % wall.shape[0], axis=0)


def painted_iron(width, rows, paint, seed, rivet_every):
    """White- or green-painted cast iron: a rolled profile, painted mottling, flakes showing dark iron, rivets."""
    y = np.linspace(-1, 1, rows)[:, None]
    roll = 0.78 + 0.32 * np.cos(y * np.pi / 2.2) - 0.1 * np.clip(y, 0, 1)
    mottle = 1 + 0.05 * periodic_noise((rows, width), 24, seed) + 0.03 * periodic_noise((rows, width), 90, seed + 1)
    flakes = periodic_noise((rows, width), 60, seed + 2) > 2.0
    base = np.array(paint, float)[None, None, :] * (roll * mottle)[..., None]
    iron = np.array([58, 52, 46], float)
    colour = np.where(flakes[..., None], iron, base)
    height = roll[:, 0][:, None].repeat(width, 1) - 0.4 * flakes
    xs = np.arange(width)[None, :]
    ys = np.arange(rows)[:, None]
    for cx in range(rivet_every // 2, width, rivet_every):
        for cy in (rows // 4, 3 * rows // 4):
            d = np.hypot(xs - cx, ys - cy) / max(3, rows // 12)
            dome = np.clip(1 - d ** 2, 0, 1)
            colour = colour * (1 + 0.25 * dome[..., None] * (ys < cy)[..., None] - 0.2 * dome[..., None] * (ys >= cy)[..., None])
            height = height + 0.5 * dome
    return np.clip(colour, 0, 255), height, flakes


def cmd_trims(args):
    names = args.names or ['kr_ratrim', 'kr_raslit', 'kr_rascan']
    sc = xtex.SCALE
    for name in names:
        if name == 'kr_hulltr':
            # Lane P's plinth and cornice band (512 x 128): slices of the finished hull panel, a seam line at each
            # edge and plain panel between, so the band continues the wall it runs along.
            wall = np.asarray(Image.open(PROJECT / 'finished/kr_hullpn.png').convert('RGB')).astype(float)
            g = wall.shape[0] // 2
            rows = 128 * sc
            top = np.take(wall, np.arange(g - 32, g + 32) % wall.shape[0], axis=0)
            middle = np.take(wall, np.arange(300, 300 + rows - 128), axis=0) * 1.04
            colour = np.concatenate([top, middle, top[::-1]], axis=0)
            height = luma(colour) / 255.0
            names_, index = ['bright_metal'], np.zeros(colour.shape[:2], int)
        elif name in ('kr_ratrim', 'kr_raslit'):
            # Slices of the finished wall, top to bottom: a groove line at each edge (the inlaid line the wall's
            # panels end on), plain panel alloy, and the cyan channel in the middle. Every slice is a full row of the
            # seamless wall, so the trim repeats along u exactly; its joints fall on the wall's 128 grid.
            wall = np.asarray(Image.open(PROJECT / 'finished/kr_rawall.png').convert('RGB')).astype(float)
            g = 512   # a horizontal groove of the wall (its module lines are at rows 0 and 512)
            if name == 'kr_ratrim':
                plan = [('groove', 16), ('alloy', 92), ('lip', 8), ('slot', 24), ('lip', 8), ('alloy', 92),
                        ('groove', 16)]
            else:
                plan = [('groove', 12), ('alloy', 40), ('lip', 6), ('slot', 12), ('lip', 6), ('alloy', 40),
                        ('groove', 12)]
            pieces, kinds = [], []
            interior = 160
            for kind, rows_ in plan:
                if kind == 'groove':
                    start = g - rows_ // 2
                elif kind in ('alloy', 'lip'):
                    start = interior
                    interior += rows_
                if kind == 'slot':
                    light, glow = cyan_channel(wall.shape[1], rows_, 11)
                    pieces.append(light)
                    kinds.append(np.where(glow > 0.12, 2, 1))
                    continue
                piece = np.take(wall, np.arange(start, start + rows_) % wall.shape[0], axis=0)
                if kind == 'lip':
                    piece = piece * 0.72
                pieces.append(piece)
                kinds.append(np.full(piece.shape[:2], 1 if kind == 'lip' else 0))
            colour = np.concatenate(pieces, axis=0)
            index = np.concatenate(kinds, axis=0)
            height = luma(colour) / 255.0
            height[index > 0] = height.min()
            names_ = ['bright_metal', 'mortar', 'glowing']
        elif name == 'kr_swseam':
            # The Sunworks' light (D14's halls, D13's decks): plain alloy of the finished calm wall at each edge, thin
            # dark lips and a glowing gold channel in the middle; every alloy slice a full row of the seamless wall.
            # The alloy is drawn in the calm wall's colour and mottling (its slices would carry its gold border line
            # as a tick at every tile edge), seamless by construction.
            wall = np.asarray(Image.open(PROJECT / 'finished/kr_swcalm.png').convert('RGB')).astype(float)
            inner = wall[128:-128, 128:-128]
            base, spread = inner.reshape(-1, 3).mean(0), float(luma(inner).std() / max(luma(inner).mean(), 1))
            rows_total, width = 32 * sc, wall.shape[1]
            lip, alloy = 4, (rows_total - 48 - 8) // 2
            light, glow = gold_channel(width, 48, 21)

            def plain(rows, seed):
                mottle = 1 + spread * (0.8 * periodic_noise((rows, width), 24, seed)
                                       + 0.4 * periodic_noise((rows, width), 5, seed + 1))
                return base[None, None, :] * mottle[..., None]
            top, bottom = plain(alloy, 31), plain(alloy, 33)
            lip_rows = plain(lip, 35) * 0.62
            colour = np.concatenate([top, lip_rows, light, lip_rows, bottom], axis=0)
            index = np.concatenate([np.zeros((alloy, wall.shape[1]), int), np.ones((lip, wall.shape[1]), int),
                                    np.where(glow > 0.12, 2, 1), np.ones((lip, wall.shape[1]), int),
                                    np.zeros((alloy, wall.shape[1]), int)], axis=0)
            height = luma(colour) / 255.0
            height[index > 0] = height.min()
            names_ = ['bright_metal', 'mortar', 'glowing']
        elif name == 'kr_rascan':
            rows = 64 * sc
            colour, glow = cyan_channel(256 * sc, rows, 13)
            height = glow
            names_, index = ['glowing'], np.zeros((rows, 256 * sc), int)
        else:
            sys.exit(f'{name}: not a drawn trim (the Glasshouse irons are Codex stacks: gen, finish, unstack)')
        target = {'kr_ratrim': 135, 'kr_raslit': 140, 'kr_rascan': None, 'kr_hulltr': 140, 'kr_swseam': None}[name]
        if target:
            colour, gain = xtex.tone(colour, {'tone': {'luma': target}})
        write_sources(name, np.clip(np.rint(colour), 0, 255).astype(np.uint8), height,
                      {'names': names_, 'index': index}, wrap='u')
        print(name, 'drawn', colour.shape[1] // sc, 'x', colour.shape[0] // sc)


def cmd_key(args):
    """A cutout face painted on magenta (the hedges): clean alpha 0 and 255, transparent texels filled with the
    nearest opaque colour so filtering never brings magenta in, the tone applied to the opaque texels only."""
    from scipy import ndimage
    data = xtex.specs()
    for name in args.names:
        spec = data['textures'][name]
        rgb = np.asarray(Image.open(PROJECT / 'finished' / f'{name}.png').convert('RGB'), float)
        distance = np.sqrt(((rgb - np.array([255, 0, 255], float)) ** 2).sum(axis=2))
        hue_m = (rgb[..., 0] > rgb[..., 1] + 60) & (rgb[..., 2] > rgb[..., 1] + 60)
        opaque = ndimage.binary_opening((distance > 140) & ~hue_m, iterations=1)
        _, (iy, ix) = ndimage.distance_transform_edt(~opaque, return_indices=True)
        filled = rgb[iy, ix]
        if spec.get('key_tone'):
            filled, gain = xtex.tone(filled, {'tone': spec['key_tone']}, opaque)
        alpha = opaque * 255.0
        if args.floor:
            # --floor N (a face the map lays translucent, as kr_rtveil): the holes keep alpha N and a soft blur of
            # the strands' colour, a faint haze instead of a cut; the strands' edges soften by a texel. Laid as an
            # ordinary face this would draw as speckles (devdocs/INDOOR_TRANSLUCENT_FACES.md).
            # The haze is the clean strands' own colour (a blur weighted by their mask), never the magenta fringe's:
            # strand texels tinted toward magenta (blue and red both over green) are left out and take it too.
            r, g, b = filled[..., 0], filled[..., 1], filled[..., 2]
            clean = opaque & ~((b > g + 4) & (r > g + 4))
            weight = ndimage.gaussian_filter(clean.astype(float), 8, mode='wrap')
            haze = np.stack([ndimage.gaussian_filter(np.where(clean, filled[..., c], 0.0), 8, mode='wrap')
                             for c in range(3)], axis=-1) / np.maximum(weight, 1e-3)[..., None]
            # Far inside a large hole the blur has no strand to weigh: the nearest clean strand's colour instead.
            _, (cy, cx) = ndimage.distance_transform_edt(~clean, return_indices=True)
            haze = np.where((weight > 0.05)[..., None], haze, filled[cy, cx])
            filled = np.where(clean[..., None], filled, haze)
            alpha = ndimage.gaussian_filter(np.where(opaque, 255.0, float(args.floor)), 1.0, mode='wrap')
        save_master(name, np.dstack([np.clip(np.rint(filled), 0, 255).astype(np.uint8),
                                     np.clip(np.rint(alpha), 0, 255).astype(np.uint8)]))
        print(name, f'keyed: {opaque.mean():.0%} opaque' + (f', holes at alpha {args.floor}' if args.floor else ''))


def cmd_unstack(args):
    """A `stack` trim was painted as a square of stacked bands (a seamless tile both ways): find the joints between
    bands (the darkest rows at the band's period), and keep one band as the trim's master at its frozen size."""
    data = xtex.specs()
    for name in args.names:
        spec = data['textures'][name]
        face = spec['face']
        band = face['size'][1] * xtex.SCALE
        image = np.asarray(Image.open(PROJECT / 'finished' / f'{name}.png').convert('RGB'))
        offset, contrast = groove_offset(luma(image.astype(float)).mean(axis=1), band)
        rows = np.roll(image, -offset, axis=0)
        # The band whose rows vary least from the others' mean look (the most typical one), whole between joints.
        bands = [rows[k * band:(k + 1) * band] for k in range(image.shape[0] // band)]
        means = np.array([b.reshape(-1, 3).mean(0) for b in bands])
        pick = int(np.argmin(np.abs(means - means.mean(0)).sum(1)))
        chosen = bands[pick]
        square = PROJECT / 'finished' / f'{name}_stack.png'
        Image.fromarray(image).save(square)
        save_master(name, chosen)
        print(name, f'unstacked: joints at {offset}px (contrast {contrast:.1f}), band {pick} of {len(bands)}')


def bars_mask(width, height, module, bar):
    mask = np.zeros((height, width), bool)
    u, v = module
    for x in range(0, width, u * xtex.SCALE):
        mask[:, max(0, x - bar):x + bar] = True
    mask[:, width - bar:] = True
    for y in range(0, height, v * xtex.SCALE):
        mask[max(0, y - bar):y + bar, :] = True
    mask[height - bar:, :] = True
    return mask


def cmd_panes(args):
    faces = yaml.safe_load((PROJECT / 'faces.yml').read_text())
    frozen = {f['key']: f for e in faces['sets'].values() for f in e['faces']}
    for name in args.names or ['kr_ghpane', 'kr_ghfog', 'kr_raglass', 'kr_skypn']:
        face = frozen[name]
        w, h = face['size'][0] * xtex.SCALE, face['size'][1] * xtex.SCALE
        if name == 'kr_skypn':
            # The vault's panel seen from below (lane P's broken panel over the Fall): the pale vault blue-white of
            # kr_first_morning, a faint mottling, the seam at the panel's edges as kr_sky_seams draws it (a darker
            # recess with a paler lit edge), so the panel reads as part of the built sky around its hole.
            y, x = np.mgrid[:h, :w]
            d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)).astype(float)
            line = np.exp(-(d / 10.0) ** 2)
            edge = np.exp(-((d - 16) / 5.0) ** 2)
            vault = np.array([182, 198, 212], float)
            colour = vault[None, None, :] * (1 + 0.01 * periodic_noise((h, w), 8, 71)[..., None]
                                              + 0.008 * periodic_noise((h, w), 60, 72)[..., None])
            colour = colour * (1 - 0.35 * line[..., None]) + np.array([228, 234, 240]) * 0.4 * edge[..., None]
            write_sources(name, np.clip(np.rint(colour), 0, 255).astype(np.uint8), 1 - 0.6 * line,
                          {'names': ['painted'], 'index': np.zeros((h, w), int)})
            print(name, 'drawn sky panel', face['size'])
            continue
        if name == 'kr_swpane':
            # D13's glass floor over black space, laid at the map's opacity (0.35): a calm pale glass with faint scuffs
            # and streaks, a polished gold frame along the tile's edges (a pane a tile). The glass is polished_stone,
            # not glass: the class glass glows indoors and would turn the floor milky over the dark.
            y, x = np.mgrid[:h, :w]
            d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)).astype(float)
            frame = d < 22
            streaks = 1 + 0.02 * periodic_noise((h, w), 30, 81) + 0.005 * periodic_noise((h, w), 6, 82)
            scuff = np.clip(np.abs(periodic_noise((h, w), 90, 83)) - 2.4, 0, 1) * 0.5
            glass = np.array([196, 214, 220], float)[None, None, :] * streaks[..., None] + 30 * scuff[..., None]
            gold = np.array([196, 156, 76], float)[None, None, :] * (1 + 0.05 * periodic_noise((h, w), 20, 84))[..., None]
            gold = gold + np.array([48, 40, 22]) * np.exp(-((d - 8) / 3.0) ** 2)[..., None]
            gold = gold * np.where(d > 18, 0.7, 1.0)[..., None]
            colour = np.where(frame[..., None], gold, glass)
            height = np.where(frame, 0.85 + 0.1 * np.exp(-((d - 8) / 4.0) ** 2), 0.3)
            write_sources(name, np.clip(np.rint(colour), 0, 255).astype(np.uint8), height,
                          {'names': ['polished_stone', 'bright_metal'], 'index': frame.astype(int)})
            print(name, 'drawn glass floor pane', face['size'])
            continue
        if name == 'kr_raglass':
            # Clear glass laid at the map's opacity (0.3): an almost even pale cool tint with soft frost veils and a
            # few faint frost ferns; alpha 255 (the opacity is the map's). Drawn, so it tiles exactly and stays calm.
            veil = np.clip(periodic_noise((h, w), 10, 61) * 0.5 + periodic_noise((h, w), 40, 62) * 0.25 - 0.4, 0, 1)
            fern = np.clip(np.abs(periodic_noise((h, w), 70, 63)) - 2.2, 0, 1) * 2
            tint = np.array([196, 222, 230], float)
            frost = np.array([238, 244, 246], float)
            amount = np.clip(veil * 0.55 + fern * 0.6, 0, 1)[..., None]
            colour = tint * (1 - amount) + frost * amount
            colour, _ = xtex.tone(colour, {'tone': {'luma': 205}})
            write_sources(name, np.clip(np.rint(colour), 0, 255).astype(np.uint8), 0.3 + 0.2 * amount[..., 0],
                          {'names': ['glass'], 'index': np.zeros((h, w), int)})
            print(name, 'drawn clear glass', face['size'])
            continue
        bar = 4 * xtex.SCALE
        if name == 'kr_ghfog':
            glass = np.asarray(Image.open(PROJECT / 'finished' / f'{name}.png').convert('RGB')).astype(float)
        else:
            tint = np.array([206, 226, 222], float)
            streaks = 1 + 0.03 * periodic_noise((h, w), 30, 41)
            glass = tint[None, None, :] * streaks[..., None]
        iron, iron_height, flakes = painted_iron(w, h, (214, 208, 192), 51, 10 ** 6)
        mask = bars_mask(w, h, face['cut']['module'], bar)
        # The bars' own roll across their width, drawn where they lie.
        colour = np.where(mask[..., None], iron, glass)
        alpha = np.where(mask, face['alpha']['bars'], face['alpha']['glass']).astype(np.uint8)
        height = np.where(mask, 0.8 + 0.2 * iron_height, 0.3)
        index = np.where(mask, 1, 0)
        rgba = np.dstack([np.clip(np.rint(colour), 0, 255).astype(np.uint8), alpha])
        write_sources(name, rgba, height, {'names': ['glass', 'painted'], 'index': index})
        print(name, 'panes drawn', face['size'], 'alpha', face['alpha'])


# ------------------------------------------------------------------------------------------------ install

def write_atomic(target, payload):
    """A new file renamed over the old name: never written through a hard link, never seen half-written."""
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.read_bytes() == payload:
        return False
    temporary = staging_file(target.name)
    temporary.write_bytes(payload)
    temporary.replace(target)
    target.chmod(0o644)
    return True


def cmd_install(args):
    sys.path.insert(0, str(REPO / 'tools'))
    import cook_surface_textures as cook
    if not COOKER.is_file():
        sys.exit(f'no published cooker {COOKER} (lane E publishes output/kore/bin/)')
    data = xtex.specs()
    names = args.names or [n for n in data['textures'] if (PROJECT / 'finished' / f'{n}.png').exists()
                           and not data['textures'][n].get('ground')]
    work = PROJECT / 'work' / 'cook'
    (work / 'cooked').mkdir(parents=True, exist_ok=True)
    jobs = []
    for name in names:
        source = PROJECT / 'finished' / f'{name}.png'
        target = work / 'cooked' / f'{name}.oytex'
        if target.exists() and target.stat().st_mtime_ns >= source.stat().st_mtime_ns:
            continue
        jobs.append('\t'.join((str(source), str(target), 'bc7', *cook.job_settings(cook.FULL_SIZE),
                               cook.sha256(source)[:16], 'surface')) + '\n')
    if jobs:
        (work / 'jobs.tsv').write_text(''.join(jobs))
        result = subprocess.run([str(COOKER), str(work / 'jobs.tsv')], text=True, capture_output=True)
        cooked = sum(line.startswith('cooked\t') for line in result.stdout.splitlines())
        if cooked != len(jobs):
            sys.exit(f'cooked {cooked} of {len(jobs)}\n{result.stdout}\n{result.stderr}')
    root = Path(args.root).resolve() if args.root else RUNTIME
    for name in names:
        package = root / 'worlds' / WORLD
        write_atomic(package / 'textures_x4' / f'{name}.oytex', (work / 'cooked' / f'{name}.oytex').read_bytes())
        placeholder = package / 'textures_x4' / f'{name}.png'
        if placeholder.exists():
            placeholder.unlink()   # kr_faces.py's x4 placeholder: the cooked face replaces it
        write_atomic(package / 'textures_x2' / f'{name}.png', (PROJECT / 'finished' / f'{name}_x2.png').read_bytes())
        if not args.root:
            # The finished master under its native key (plan 10.10), only from the delivery install.
            write_atomic(MASTERS / f'{name}.png', (PROJECT / 'finished' / f'{name}.png').read_bytes())
        print('installed', name, '->', package)
    with_maps = [n for n in names if (SOURCE / 'worlds' / WORLD / 'surface_materials' / f'{n}_h.png').exists()]
    if with_maps:
        command = [sys.executable, str(REPO / 'tools/surface_materials.py'), 'cook', '--world', WORLD,
                   '--sources', str(SOURCE), '--output', str(root), '--cooker', str(COOKER)]
        for name in with_maps:
            command += ['--only', f'{WORLD}/{name}']
        subprocess.run(command, check=True)


def cmd_sheet(args):
    from PIL import ImageDraw
    data = xtex.specs()
    names = args.names or [n for n in data['textures'] if (PROJECT / 'finished' / f'{n}.png').exists()]
    cell = 256
    cols = 6
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell, rows * (cell + 16)), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        image = Image.open(PROJECT / 'finished' / f'{name}_x2.png').convert('RGB')
        tile = Image.new('RGB', (image.width * 2, image.height * 2))
        for dx in (0, 1):
            for dy in (0, 1):
                tile.paste(image, (dx * image.width, dy * image.height))
        tile.thumbnail((cell, cell), Image.LANCZOS)
        x, y = (i % cols) * cell, (i // cols) * (cell + 16)
        sheet.paste(tile, (x, y + 16))
        draw.text((x + 3, y + 2), name, fill=(255, 220, 0))
    out = PROJECT / 'sheets' / (args.out or 'family.png')
    sheet.save(out)
    print(out)


def cmd_repeat(args):
    """Hesper's tiling lesson: colour, relief and classes each repeated 3 x 3, side by side."""
    from PIL import ImageDraw
    out_dir = REPO / 'output/kore/review/T'
    out_dir.mkdir(parents=True, exist_ok=True)
    source = SOURCE / 'worlds' / WORLD / 'surface_materials'
    for name in args.names:
        planes = [('colour', Image.open(PROJECT / 'finished' / f'{name}_x2.png').convert('RGB'))]
        for suffix, label in (('_h', 'relief'), ('_m', 'classes')):
            path = source / f'{name}{suffix}.png'
            if path.exists():
                image = Image.open(path)
                if suffix == '_h':
                    image = Image.fromarray((np.asarray(image, np.float32) / 257).astype(np.uint8))
                planes.append((label, image.convert('RGB').resize(planes[0][1].size, Image.NEAREST)))
        width, height = planes[0][1].size
        cell = 3 * width
        scale = min(1.0, 900 / cell)
        sheet = Image.new('RGB', (round(cell * scale) * len(planes) + 10 * len(planes), round(3 * height * scale) + 20),
                          (24, 24, 24))
        draw = ImageDraw.Draw(sheet)
        for index, (label, image) in enumerate(planes):
            tiled = Image.new('RGB', (3 * width, 3 * height))
            for dx in range(3):
                for dy in range(3):
                    tiled.paste(image, (dx * width, dy * height))
            tiled = tiled.resize((round(3 * width * scale), round(3 * height * scale)), Image.LANCZOS)
            x = index * (tiled.width + 10)
            sheet.paste(tiled, (x, 20))
            draw.text((x + 4, 4), f'{name} {label} 3x3', fill=(255, 220, 0))
        target = out_dir / f'repeat_{name}.jpg'
        sheet.save(target, quality=90)
        print(target)


def cmd_flatten(args):
    """Even out a finished tile's low tones: its luma blurred with wrap at sigma = width x `sigma` is pulled toward
    its mean by `strength` (one gain per texel, applied in linear light to all three channels), so detail stays and
    the tile-sized light and dark patches that read as a grid at distance go (the Rind's ice walls, kr_raice repeated
    up 2,000-unit walls, 2026-12-05). The master before is kept as raw/<key>/preflat.png."""
    from scipy import ndimage
    for name in args.names:
        path = PROJECT / 'finished' / f'{name}.png'
        image = Image.open(path)
        pixels = np.asarray(image.convert('RGBA' if image.mode == 'RGBA' else 'RGB')).astype(float)
        keep = PROJECT / 'raw' / name
        keep.mkdir(parents=True, exist_ok=True)
        if not (keep / 'preflat.png').exists():
            image.save(keep / 'preflat.png')
        srgb = pixels[..., :3] / 255.0
        lin = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
        lum = lin @ np.array([0.2126, 0.7152, 0.0722])
        low = ndimage.gaussian_filter(lum, pixels.shape[1] * args.sigma, mode='wrap')
        gain = (lum.mean() / np.maximum(low, 1e-4)) ** args.strength
        lin = np.clip(lin * gain[..., None], 0, 1)
        out = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055) * 255
        result = np.round(out).clip(0, 255).astype(np.uint8)
        if pixels.shape[2] == 4:
            result = np.dstack([result, pixels[..., 3].astype(np.uint8)])
        before = low.std() / low.mean()
        after_low = ndimage.gaussian_filter(lum * gain, pixels.shape[1] * args.sigma, mode='wrap')
        save_master(name, result)
        print(f'{name}: low-tone spread {before:.3f} -> {after_low.std() / after_low.mean():.3f}')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    pic = sub.add_parser('pic')
    pic.add_argument('name')
    pic.add_argument('source')
    for corner in ('x0', 'y0', 'x1', 'y1'):
        pic.add_argument(corner, type=int)
    gen = sub.add_parser('gen')
    gen.add_argument('names', nargs='+')
    gen.add_argument('--pass', dest='pass_', choices=['main', 'seam'], default='main')
    gen.add_argument('--parallel', type=int, default=6)
    gen.add_argument('--note', default='')
    gen.add_argument('--version', type=int)
    finish = sub.add_parser('finish')
    finish.add_argument('names', nargs='+')
    finish.add_argument('--version', type=int)
    check = sub.add_parser('check')
    check.add_argument('names', nargs='+')
    height = sub.add_parser('height')
    height.add_argument('names', nargs='+')
    height.add_argument('--note', default='')
    height.add_argument('--parallel', type=int, default=6)
    matp = sub.add_parser('mat')
    matp.add_argument('names', nargs='+')
    sub.add_parser('band').add_argument('names', nargs='+')
    install = sub.add_parser('install')
    install.add_argument('names', nargs='*')
    install.add_argument('--root')
    sheet = sub.add_parser('sheet')
    sheet.add_argument('names', nargs='*')
    sheet.add_argument('--out')
    sub.add_parser('repeat').add_argument('names', nargs='+')
    sub.add_parser('align').add_argument('names', nargs='+')
    sub.add_parser('trims').add_argument('names', nargs='*')
    sub.add_parser('panes').add_argument('names', nargs='*')
    sub.add_parser('unstack').add_argument('names', nargs='+')
    keyp = sub.add_parser('key')
    keyp.add_argument('--floor', type=int, default=0)
    keyp.add_argument('names', nargs='+')
    bleedp = sub.add_parser('bleed')
    bleedp.add_argument('--despill', action='store_true')
    bleedp.add_argument('names', nargs='+')
    flat = sub.add_parser('flatten')
    flat.add_argument('names', nargs='+')
    flat.add_argument('--sigma', type=float, default=0.08)
    flat.add_argument('--strength', type=float, default=0.85)
    args = parser.parse_args()
    {'pic': cmd_pic, 'gen': cmd_gen, 'finish': cmd_finish, 'check': xtex.cmd_check, 'height': cmd_height,
     'mat': cmd_mat, 'band': cmd_band, 'install': cmd_install, 'sheet': cmd_sheet, 'repeat': cmd_repeat,
     'align': cmd_align, 'trims': cmd_trims, 'panes': cmd_panes, 'unstack': cmd_unstack, 'key': cmd_key,
     'bleed': cmd_bleed, 'flatten': cmd_flatten}[args.command](args)


if __name__ == '__main__':
    main()
