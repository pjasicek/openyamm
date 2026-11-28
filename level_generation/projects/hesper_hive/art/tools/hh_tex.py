#!/usr/bin/env python3
"""Hesper hive face textures (lane T): xtex.py on art/textures, Codex through the shared slots, surface materials.

  hh_tex.py gen NAME... [--pass main|seam] [--note TEXT] [--parallel N]   Codex image (xtex.py gen)
  hh_tex.py finish NAME... [--version N]                                    raw -> finished/<name>.png (x4 master)
  hh_tex.py check NAME...                                                   sheets/check_<name>.png
  hh_tex.py height NAME... [--note TEXT]                                    Codex depth pass of the finished master
  hh_tex.py mat NAME...                                                     height + class maps -> source tree
  hh_tex.py install --root ROOT [NAME...]                                   colour (x4 BC7, x2 PNG) + surface maps
  hh_tex.py sheet [NAME...]                                                 sheets/family.png (all finished, 2x2)
  hh_tex.py graft --root ROOT                                               Derelict's steel/flesh wall transitions
  hh_tex.py lamp --root ROOT                                                armoury lamp on its own hull plate
  hh_tex.py gilt --root ROOT                                                D12's gilt obsidian floor (drawn lattice)
  hh_tex.py band NAME...                                                    unroll a trim band's rows after mat
  hh_tex.py vortex --root ROOT                                              the Demon Gate's animated green vortex
  hh_tex.py hive_button --root ROOT                                         MM6 Hive's wall button (face, sides)

Everything is xtex.py's (level_generation/textures_xeen/xtex.py: prompts, references, the seam pass, tone, checks,
the colour cook) except: Codex runs inside level_generation/creatures/claude_shared/codex_slot.sh; `hh/<name>` refs
read this project's finished masters; heights are mat.py's depth-pass prompt (level_generation/surface_materials);
classes are per-texture rules in specs.yml (`mat`), since the cook's classes have no flesh, chitin or bone: the
nearest look stands in (painted = wet flesh, polished_stone = chitin/horn/obsidian, plaster = bone, glowing = lava
and lights). The surface source tree is art/textures/source/worlds/hesper/ (textures_x4 masters, surface_materials),
cooked by tools/surface_materials.py --sources there --output ROOT.
"""
import argparse
import concurrent.futures
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[5]
ART = Path(__file__).resolve().parents[1]
PROJECT = ART / 'textures'
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'
sys.path.insert(0, str(REPO / 'level_generation/textures_xeen'))
sys.path.insert(0, str(REPO / 'level_generation/surface_materials'))
import xtex  # noqa: E402
import mat  # noqa: E402

xtex.HERE = PROJECT
xtex.SPECS = PROJECT / 'specs.yml'
xtex.STATE = PROJECT / 'state.json'
for folder in ('refs', 'raw', 'prompts', 'finished', 'sheets', 'work'):
    (PROJECT / folder).mkdir(exist_ok=True)
SOURCE = PROJECT / 'source'
WORLD = 'hesper'
_master = xtex.master


def master(ref):
    world, name = ref.split('/')
    if world == 'hh':
        return Image.open(PROJECT / 'finished' / f'{name}.png')
    return _master(ref)


xtex.master = master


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
            stream.write('\nhh_tex.py: worker timed out\n')
            code = -1
    return name, target, code == 0 and target.exists(), round(time.time() - started)


xtex.run_worker = run_worker


# ------------------------------------------------------------------------------------------------ surface maps

def wrap_of(spec):
    return 'uv' if spec['kind'] == 'tile' else ''


def cmd_height(args):
    data = xtex.specs()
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
        for name, ok, seconds in pool.map(one, jobs):
            print(f'{name}: height {"ok" if ok else "FAILED"} {seconds}s', flush=True)


def luma(rgb):
    return rgb @ np.array([0.2126, 0.7152, 0.0722])


def class_indices(rgb, rule):
    """Class index per texel from the spec's mat rules (base class, then the rules in order, later ones winning)."""
    names = [entry['name'] for entry in mat.CLASSES]
    out = np.full(rgb.shape[:2], names.index(rule['base']), int)
    y = luma(rgb)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    for cls, test in rule.get('rules', []):
        if 'hot' in test:
            mask = (r > 120) & (r - b > 60) & (r + g > 180)
        elif 'green' in test:
            # Kreegan energy (lane V-T: D10's coil): bright, green well above red and blue.
            mask = (g > 140) & (g - r > 25) & (g - b > 40)
        elif 'gold' in test:
            # Gilt (lane V-T): warm, saturated and bright enough, unlike ivory bone or lava's deep red.
            mask = (r > 140) & (r - b > 70) & (g > 90) & (g - b > 40)
        elif 'cold' in test:
            mask = (b > 150) & (b - r > 25) & (y > 140)
        elif 'dark' in test:
            mask = y < test['dark']
        else:
            mask = y > test['light']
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
    for name in args.names:
        spec = data['textures'][name]
        finished = PROJECT / 'finished' / f'{name}.png'
        master_rgb = np.asarray(Image.open(finished).convert('RGB'))
        size = (master_rgb.shape[1], master_rgb.shape[0])
        count, axis = mat.reference_layout(*size)
        heights = [c.astype(np.float32).mean(-1) / 255.0 for c in
                   mat.returned(PROJECT / 'raw' / f'{name}_height.png', size, count, axis, Image.LANCZOS)]
        height = np.mean(heights, axis=0)
        lum = master_rgb.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32) / 255.0
        shift = mat.phase_shift(mat.edges(lum), mat.edges(height))
        corr = float(np.corrcoef(lum.ravel(), height.ravel())[0, 1])
        if max(abs(shift[0]) / size[1], abs(shift[1]) / size[0]) > mat.MAX_SHIFT_FRACTION:
            # The depth pass did not keep the framing: the master's own smoothed brightness stands in.
            from scipy import ndimage
            print(f'{name}: depth pass misaligned by {shift}, height from the master\'s brightness')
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
    settings_path.write_text('# Surface material settings per texture (hh_tex.py mat writes them).\n'
                             + yaml.safe_dump(dict(sorted(settings.items())), sort_keys=True))


def cmd_install(args):
    xtex.cmd_install(argparse.Namespace(names=args.names, root=args.root, world=WORLD))
    subprocess.run([sys.executable, str(REPO / 'tools/surface_materials.py'), 'cook', '--world', WORLD,
                    '--sources', str(SOURCE), '--output', str(Path(args.root).resolve())], check=True)


def cmd_beam(args):
    """The Ward column repeats vertically and around eight faces. Its light comes from the beam itself."""
    name = 'hh_wardray'
    y, x = np.mgrid[:256, :256] * (2 * np.pi / 256)
    phase = x + 0.017 * np.sin(y) + 0.009 * np.sin(3 * y + x)
    filament = (0.5 + 0.5 * np.cos(7 * phase)) ** 5
    halo = (0.5 + 0.5 * np.cos(2 * phase - 0.3)) ** 2
    color = np.stack((124 + 82 * halo + 48 * filament, 9 + 14 * halo + 68 * filament,
                      17 + 15 * halo + 21 * filament), axis=2).astype(np.uint8)
    master = Image.fromarray(color)
    master.save(PROJECT / 'finished' / f'{name}.png')
    master.resize((128, 128), Image.Resampling.LANCZOS).save(PROJECT / 'finished' / f'{name}_x2.png')
    base = SOURCE / 'worlds' / WORLD
    master.save(base / 'textures_x4' / f'{name}.png')
    key = next(entry['key'] for entry in mat.CLASSES if entry['name'] == 'glowing')
    Image.new('RGB', master.size, tuple(key)).save(base / 'surface_materials' / f'{name}_m.png')
    Image.fromarray(np.full(color.shape[:2], 32768, np.uint16)).save(base / 'surface_materials' / f'{name}_h.png')
    cmd_install(argparse.Namespace(names=[name], root=args.root))


HIVE_BUTTON = {'hh_hive_button': 'hvtrim1', 'hh_hive_button_side': 'hvwl3'}


def cmd_hive_button(args):
    """MM6 Hive's wall button (lane BT, the user: "use the buttons from The Hive"): its face `hvtrim1` (the purple X
    stud) and sides `hvwl3` (veined flesh), from the shared x4 masters of the MM6 surface pass
    (level_generation/textures_x4/masters/mm6), at MM6's size (one texel per unit at x1). The face's four quadrants
    glow (class `glowing`) so the button reads across a dark room; its dark X grooves and the sides do not."""
    masters = REPO / 'level_generation/textures_x4/masters/mm6'
    base = SOURCE / 'worlds' / WORLD
    settings_path = base / 'surface_materials' / 'textures.yml'
    settings = yaml.safe_load(settings_path.read_text()) or {}
    keys = {entry['name']: entry['key'] for entry in mat.CLASSES}
    from scipy import ndimage
    for name, stock in HIVE_BUTTON.items():
        master = Image.open(masters / f'{stock}.png').convert('RGB')
        master.save(PROJECT / 'finished' / f'{name}.png')
        master.resize((master.width // 2, master.height // 2), Image.Resampling.LANCZOS).save(
            PROJECT / 'finished' / f'{name}_x2.png')
        master.save(base / 'textures_x4' / f'{name}.png')
        rgb = np.asarray(master).astype(np.float32)
        lum = luma(rgb) / 255.0
        if name == 'hh_hive_button':
            classes = np.where(lum[..., None] > 0.2, keys['glowing'], keys['polished_stone'])
        else:
            classes = np.broadcast_to(np.array(keys['painted']), rgb.shape)
        Image.fromarray(classes.astype(np.uint8)).save(base / 'surface_materials' / f'{name}_m.png')
        height = ndimage.gaussian_filter(lum, 2.0, mode='wrap')
        height = (height - height.min()) / max(float(height.max() - height.min()), 1e-6)
        Image.fromarray(np.rint(height * 65535.0).astype(np.uint16)).save(
            base / 'surface_materials' / f'{name}_h.png')
        settings.setdefault(name, {})['wrap'] = 'uv'
    settings_path.write_text('# Surface material settings per texture (hh_tex.py mat writes them).\n'
                             + yaml.safe_dump(dict(sorted(settings.items())), sort_keys=True))
    cmd_install(argparse.Namespace(names=list(HIVE_BUTTON), root=args.root))


def cmd_graft(args):
    """Two 256-unit wall strips on one repeating atlas keep both ends continuous through texture filtering."""
    from scipy import ndimage

    source = SOURCE / 'worlds' / WORLD
    surfaces = source / 'surface_materials'
    steel, flesh = 'hh_alloy_wall', 'hh_flesh_wall'
    planes = [(source / 'textures_x4', ''), (surfaces, '_h'), (surfaces, '_m')]
    inputs = [(np.array(Image.open(folder / f'{steel}{suffix}.png')),
               np.array(Image.open(folder / f'{flesh}{suffix}.png'))) for folder, suffix in planes]
    tissue = inputs[0][1].astype(np.float32) / 255
    relief = inputs[1][1].astype(np.float32) / 65535
    rows, columns = relief.shape
    assert rows == columns == 1024
    y, x = np.indices(relief.shape, dtype=np.float32)
    angle = y * (2 * np.pi / rows)
    x /= columns
    # Let the raised violet arteries reach farther across the hull than the red membrane between them.
    ridge = ndimage.gaussian_filter(tissue[..., 2] - tissue[..., 0], 2, mode='wrap')
    tendrils = np.clip((ridge + 0.18) / 0.38, 0, 1) ** 1.6
    front = (0.52 + 0.086 * np.sin(angle + 0.7) + 0.045 * np.sin(3 * angle + 0.21)
             + 0.057 * np.cos(5 * angle + 0.6) + 0.022 * np.sin(11 * angle + 1.2))
    halves = []
    for across, root_column in [(x, -1), (1 - x, 0)]:
        reached = across + 0.32 * tendrils + 0.072 * (relief - 0.5) > front
        # Only vessels attached to living tissue survive. The repeated rows join strands across the V seam.
        reached = np.tile(reached, (3, 1))
        root = np.zeros_like(reached)
        root[:, root_column] = True
        halves.append(ndimage.binary_propagation(root, mask=reached)[rows:2 * rows])
    tissue_mask = np.concatenate(halves, axis=1)
    coverage = ndimage.gaussian_filter(tissue_mask.astype(np.float32), 0.85, mode='wrap')
    contact_shadow = 1 - 0.44 * ndimage.gaussian_filter(tissue_mask.astype(np.float32), 7, mode='wrap')

    for (folder, suffix), (alloy, growth) in zip(planes, inputs):
        alloy = np.concatenate([alloy, alloy], axis=1)
        growth = np.concatenate([growth, growth], axis=1)
        if suffix == '_m':
            pixels = np.where(tissue_mask[..., None], growth, alloy)
        elif suffix == '_h':
            pixels = np.rint(alloy * (1 - coverage) + growth * coverage).astype(alloy.dtype)
        else:
            pixels = np.rint(alloy * ((1 - coverage) * contact_shadow)[..., None]
                             + growth * coverage[..., None]).astype(alloy.dtype)
        # Check colour, depth and material class on both sides of all three map joins.
        ends = [(slice(0, 32), alloy), (slice(columns - 32, columns + 32), growth), (slice(-32, None), alloy)]
        for sample, expected in ends:
            assert np.array_equal(pixels[:, sample], expected[:, sample])
        image = Image.fromarray(pixels)
        image.save(folder / f'hh_graft{suffix}.png')
        if not suffix:
            image.save(PROJECT / 'finished/hh_graft.png')
            image.resize((columns, rows // 2), Image.Resampling.LANCZOS).save(PROJECT / 'finished/hh_graft_x2.png')
    settings_path = surfaces / 'textures.yml'
    settings = yaml.safe_load(settings_path.read_text())
    settings['hh_graft'] = {'wrap': 'uv'}
    settings_path.write_text('# Surface material settings per texture (hh_tex.py writes them).\n'
                             + yaml.safe_dump(settings, sort_keys=True))
    cmd_install(argparse.Namespace(names=['hh_graft'], root=args.root))


def cmd_lamp(args):
    """Mount the lamp and its two grilles on the armoury's actual hull texture, at the two faces' native phase."""
    from scipy import ndimage

    source = SOURCE / 'worlds' / WORLD
    surfaces = source / 'surface_materials'
    # The complete cast housing in the original 128 x 256 painting, traced on its 330 x 660 inspection view.
    outline = [(114, 66), (216, 66), (216, 137), (231, 152), (231, 503), (216, 518),
               (216, 588), (114, 588), (114, 518), (99, 503), (99, 152), (114, 137)]
    mask = Image.new('L', (512, 1024))
    ImageDraw.Draw(mask).polygon([(round(x * 512 / 330), round(y * 1024 / 660)) for x, y in outline], fill=255)
    mask = np.asarray(mask.resize((384, 768), Image.Resampling.LANCZOS), np.float32) / 255
    coverage = np.zeros((1024, 1024), np.float32)
    mount = np.s_[192:960, 256:640]  # U 64..160, V 48..240 at four source texels per map unit.
    coverage[mount] = mask
    contact = 1 - 0.48 * ndimage.gaussian_filter(coverage, 3, mode='wrap')
    for folder, suffix in ((source / 'textures_x4', ''), (surfaces, '_h'), (surfaces, '_m')):
        with Image.open(folder / f'hh_alloy_wall{suffix}.png') as base:
            hull = np.array(base)
        with Image.open(folder / f'hh_alloy_light{suffix}.png') as fixture:
            if suffix == '_h':
                fixture = fixture.convert('F')
            method = Image.Resampling.NEAREST if suffix == '_m' else Image.Resampling.LANCZOS
            part = np.asarray(fixture.resize((384, 768), method))
        if suffix == '_m':
            output = hull.copy()
            output[mount] = np.where((mask >= 0.5)[..., None], part, hull[mount])
        elif suffix == '_h':
            output = hull.copy()
            output[mount] = np.rint(hull[mount] * (1 - mask) + part * mask).clip(0, 65535).astype(hull.dtype)
        else:
            shaded = hull * ((1 - coverage) * contact)[..., None]
            shaded[mount] += part * mask[..., None]
            output = np.rint(shaded).astype(hull.dtype)
        # The full mounting rectangle has unchanged hull pixels on all four sides.
        edge = np.ones(hull.shape[:2], bool)
        edge[208:944, 272:624] = False
        assert np.array_equal(output[edge], hull[edge])
        image = Image.fromarray(output)
        image.save(folder / f'hh_armoury_lamp{suffix}.png')
        if not suffix:
            image.save(PROJECT / 'finished/hh_armoury_lamp.png')
            image.resize((512, 512), Image.Resampling.LANCZOS).save(PROJECT / 'finished/hh_armoury_lamp_x2.png')
    settings_path = surfaces / 'textures.yml'
    settings = yaml.safe_load(settings_path.read_text())
    settings['hh_armoury_lamp'] = settings['hh_alloy_wall'].copy()
    settings_path.write_text('# Surface material settings per texture (hh_tex.py writes them).\n'
                             + yaml.safe_dump(settings, sort_keys=True))
    cmd_install(argparse.Namespace(names=['hh_armoury_lamp'], root=args.root))


def cmd_band(args):
    """A trim band's layout runs across its height (hh_alloy_window: a row of windows between two rails). The tile
    finish leaves every tile rolled by half (its seam pass repairs the centre lines), which puts a band's windows on
    its top and bottom edges. Roll the master, its source copy, relief and classes back by half the height; the band
    still repeats left to right, and its top and bottom edges are the painted rails that meet the wall. Run after
    `mat`; a second run on the same master does nothing (state.json keeps the unrolled master's digest)."""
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


VORTEX_FRAMES = 16
VORTEX_ARMS = 4


def vortex_frame_names():
    """The Demon Gate's vortex: frame 0 keeps the face key `hh_portal` (the sequence name in the frame table)."""
    return ['hh_portal'] + [f'hh_portal_f{i:02}' for i in range(1, VORTEX_FRAMES)]


def cmd_vortex(args):
    """The Demon Gate's green vortex (paintings l10, d11_a, d11_d), drawn so it can turn: four spiral arms of
    periodic noise in (angle, log radius), so a quarter turn returns the same picture and the 16 frames loop. Each
    frame turns 90/16 degrees and pours one sixteenth of a period inward. Green-white core, acid-green arms, dark
    edges and corners (the ring frame covers the square's corners). Everything glows. The frame table rows are
    art/texture_frames_hesper.txt (build.py appends them to the root's private engine table)."""
    size = 1024
    rng = np.random.default_rng(1337)
    period = 256

    def periodic(wavelength):
        spectrum = np.fft.fft2(rng.standard_normal((period, period)))
        f = np.fft.fftfreq(period)
        radius = np.hypot(*np.meshgrid(f, f))
        field = np.real(np.fft.ifft2(spectrum * np.exp(-(radius * wavelength) ** 2)))
        return (field - field.min()) / np.ptp(field)

    coarse, fine = periodic(18), periodic(5)

    def sample(field, u, v):
        # Bilinear lookup on a field that repeats every `period` texels in both axes (u, v in periods).
        x, y = (u % 1.0) * period, (v % 1.0) * period
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - x0, y - y0
        x1, y1 = (x0 + 1) % period, (y0 + 1) % period
        x0, y0 = x0 % period, y0 % period
        return ((field[y0, x0] * (1 - fx) + field[y0, x1] * fx) * (1 - fy)
                + (field[y1, x0] * (1 - fx) + field[y1, x1] * fx) * fy)

    yy, xx = (np.mgrid[0:size, 0:size].astype(np.float32) + 0.5) / size - 0.5
    radius = np.hypot(xx, yy)
    angle = np.arctan2(yy, xx) / (2 * np.pi)
    logr = np.log(np.maximum(radius, 1e-3))
    ramp = np.array([[0.00, 4, 9, 4], [0.30, 14, 40, 10], [0.55, 52, 130, 22], [0.75, 150, 225, 70],
                     [0.90, 222, 255, 196], [1.00, 246, 255, 238]], np.float32)
    source = SOURCE / 'worlds' / WORLD
    surfaces = source / 'surface_materials'
    glowing = np.array(next(entry['key'] for entry in mat.CLASSES if entry['name'] == 'glowing'), np.uint8)
    settings_path = surfaces / 'textures.yml'
    settings = yaml.safe_load(settings_path.read_text())
    for index, name in enumerate(vortex_frame_names()):
        phase = index / VORTEX_FRAMES
        # u runs once round each arm (four arms per turn) twisted by the log radius; v pours inward.
        u = VORTEX_ARMS * angle - 1.4 * logr + phase
        v = 0.35 * logr + phase
        arms = 0.5 + 0.5 * np.cos(2 * np.pi * u)
        streaks = sample(coarse, u, v) * 0.6 + sample(fine, u * 2, v * 3) * 0.4
        energy = np.clip(0.18 + 0.45 * arms ** 1.3 + 0.75 * (streaks - 0.5) + 0.25 * arms * streaks, 0, 1)
        core = np.clip(1 - radius / 0.12, 0, 1) ** 1.5
        rim = np.clip((0.52 - radius) / 0.12, 0, 1) ** 1.2          # dark at the rim and in the corners
        value = np.clip(energy * rim * (0.7 + 0.4 * np.clip(1 - radius / 0.45, 0, 1)) + core * 0.9, 0, 1)
        colour = np.stack([np.interp(value, ramp[:, 0], ramp[:, channel]) for channel in (1, 2, 3)], axis=-1)
        image = Image.fromarray(np.clip(np.rint(colour), 0, 255).astype(np.uint8))
        image.save(PROJECT / 'finished' / f'{name}.png')
        image.resize((size // 2, size // 2), Image.Resampling.LANCZOS).save(PROJECT / 'finished' / f'{name}_x2.png')
        image.resize((size // 4, size // 4), Image.Resampling.LANCZOS).save(PROJECT / 'finished' / f'{name}_x1.png')
        image.save(source / 'textures_x4' / f'{name}.png')
        height = 0.5 + 0.12 * (value - 0.5)
        Image.fromarray(np.rint(height * 65535).astype(np.uint16)).save(surfaces / f'{name}_h.png')
        Image.fromarray(np.broadcast_to(glowing, (size, size, 3)).copy()).save(surfaces / f'{name}_m.png')
        settings[name] = {'wrap': ''}
    settings_path.write_text('# Surface material settings per texture (hh_tex.py writes them).\n'
                             + yaml.safe_dump(settings, sort_keys=True))
    cmd_install(argparse.Namespace(names=vortex_frame_names(), root=args.root))


def cmd_gilt(args):
    """D12's gilt floor (lane V-T): the seamless obsidian floor with an exact gold lattice. The Codex painting's
    triangle grid did not repeat at the tile size (broken lines at every join), so the inlay is drawn: the tile's
    edges, both middles and each quarter's diagonals (D05's chitin floor triangles), a four-pointed gilt star at
    every crossing. Period 1024 texels (256 units) in both axes, so colour, relief and class tile exactly."""
    from scipy import ndimage

    name, base = 'hh_obsidian_gilt', 'hh_obsidian_floor'
    source = SOURCE / 'worlds' / WORLD
    surfaces = source / 'surface_materials'
    colour = np.asarray(Image.open(source / 'textures_x4' / f'{base}.png').convert('RGB'), np.float32)
    relief = np.asarray(Image.open(surfaces / f'{base}_h.png'), np.float32) / 65535
    classes = np.array(Image.open(surfaces / f'{base}_m.png').convert('RGB'))
    size = colour.shape[0]
    assert colour.shape[:2] == (size, size) == relief.shape
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) + 0.5
    period = size / 2  # two lattice cells per tile: lines at 0 and size/2, diagonals inside each cell

    def wrap_distance(value, step):
        return np.abs((value + step / 2) % step - step / 2)

    straight = np.minimum(wrap_distance(x, period), wrap_distance(y, period))
    diagonal = np.minimum(wrap_distance(x - y, period), wrap_distance(x + y, period)) / np.sqrt(2)
    distance = np.minimum(straight, diagonal)
    width = 5.0
    line = np.clip(width + 0.75 - distance, 0, 1)
    # Stars: four-pointed, at the cell corners and centres (every crossing of the lattice).
    cx, cy = wrap_distance(x, period / 2), wrap_distance(y, period / 2)
    star = np.clip(1.0 - (np.minimum(cx, cy) * 3.2 + np.maximum(cx, cy) * 0.55) / 22.0, 0, 1)
    star = np.clip(star * 6, 0, 1)
    gold = np.maximum(line, star)
    # Gilt shading: a bevel across the inlay (bright crest, darker flanks), a slight warm variation along it.
    crest = np.clip(1 - distance / (width + 1), 0, 1)
    tone = (0.62 + 0.38 * crest)[..., None] * np.array([212, 166, 64], np.float32) \
        + (crest ** 6)[..., None] * np.array([40, 44, 30], np.float32)
    tone *= (0.92 + 0.08 * ndimage.gaussian_filter(relief, 6, mode='wrap'))[..., None]
    # The obsidian beside the inlay sinks a little (a cut channel), so the gilt reads inset, not painted on.
    channel = np.clip((width + 4 - distance) / 4, 0, 1) * (1 - gold)
    out = colour * (1 - 0.35 * channel)[..., None]
    out = out * (1 - gold[..., None]) + tone * gold[..., None]
    height = np.clip(relief * 0.75 + 0.12 - 0.06 * channel + 0.10 * gold * (0.6 + 0.4 * crest), 0, 1)
    metal = np.array(next(entry['key'] for entry in mat.CLASSES if entry['name'] == 'bright_metal'), np.uint8)
    classes[gold >= 0.5] = metal
    image = Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8))
    image.save(source / 'textures_x4' / f'{name}.png')
    image.save(PROJECT / 'finished' / f'{name}.png')
    image.resize((size // 2, size // 2), Image.Resampling.LANCZOS).save(PROJECT / 'finished' / f'{name}_x2.png')
    image.resize((size // 4, size // 4), Image.Resampling.LANCZOS).save(PROJECT / 'finished' / f'{name}_x1.png')
    Image.fromarray(np.rint(height * 65535).astype(np.uint16)).save(surfaces / f'{name}_h.png')
    Image.fromarray(classes).save(surfaces / f'{name}_m.png')
    settings_path = surfaces / 'textures.yml'
    settings = yaml.safe_load(settings_path.read_text())
    settings[name] = {'wrap': 'uv'}
    settings_path.write_text('# Surface material settings per texture (hh_tex.py writes them).\n'
                             + yaml.safe_dump(settings, sort_keys=True))
    cmd_install(argparse.Namespace(names=[name], root=args.root))


def cmd_sheet(args):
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


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    gen = sub.add_parser('gen')
    gen.add_argument('names', nargs='+')
    gen.add_argument('--pass', dest='pass_', choices=['main', 'seam'], default='main')
    gen.add_argument('--parallel', type=int, default=8)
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
    height.add_argument('--parallel', type=int, default=8)
    matp = sub.add_parser('mat')
    matp.add_argument('names', nargs='+')
    install = sub.add_parser('install')
    install.add_argument('names', nargs='*')
    install.add_argument('--root', required=True)
    sub.add_parser('beam').add_argument('--root', required=True)
    sub.add_parser('graft').add_argument('--root', required=True)
    sub.add_parser('lamp').add_argument('--root', required=True)
    sub.add_parser('gilt').add_argument('--root', required=True)
    sub.add_parser('band').add_argument('names', nargs='+')
    sub.add_parser('vortex').add_argument('--root', required=True)
    sub.add_parser('hive_button').add_argument('--root', required=True)
    sheet = sub.add_parser('sheet')
    sheet.add_argument('names', nargs='*')
    sheet.add_argument('--out')
    args = parser.parse_args()
    {'gen': xtex.cmd_gen, 'finish': xtex.cmd_finish, 'check': xtex.cmd_check, 'height': cmd_height,
     'mat': cmd_mat, 'install': cmd_install, 'beam': cmd_beam, 'graft': cmd_graft, 'lamp': cmd_lamp, 'gilt': cmd_gilt, 'band': cmd_band, 'vortex': cmd_vortex,
     'hive_button': cmd_hive_button,
     'sheet': cmd_sheet}[args.command](args)


if __name__ == '__main__':
    main()
