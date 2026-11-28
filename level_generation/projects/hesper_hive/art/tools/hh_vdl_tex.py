#!/usr/bin/env python3
"""Lane V-DL's face textures (lanes/V-DL.md, maps/LOOK_BACKLOG.md "New art"): written into the source tree the way
V-T's are (x4 master in source/worlds/hesper/textures_x4, relief and class maps in surface_materials, the master and
its x2/x1 in finished/), then installed by V-T's route:

    python3 art/tools/hh_vdl_tex.py ember | flesh | all
    python3 art/tools/hh_tex.py install --root art/textures/work/stage hh_obsidian_ember hh_flesh_veined
    python3 art/tools/hh_faces.py
    python3 build.py

- `hh_obsidian_ember` (key hh_obsembr): `hh_obsidian_floor` with `hh_obsidian_gilt`'s exact lattice (period 128
  units, the tile's edges, middles and each cell's diagonals) cut as thin channels; the straight joints hold a faint
  molten seam (glowing class), the diagonals stay dark cuts, so about half the joints glow (the paintings' polished
  floors with glowing joints). Exact period: colour, relief and class tile by construction.
- `hh_flesh_veined` (key hh_fleshvn): the prep agent's Codex draft (output/hesper_hive/V-DL/tex_drafts), checked
  seamless; darker veined membrane for the big panels. Wrap-exact: its edges are blended over the tile's wrap so the
  repeat runs on; relief from its brightness (as hh_horn's), class `painted` (wet flesh).
"""
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image
from scipy import ndimage

ART = Path(__file__).resolve().parents[1]
PROJECT = ART / 'textures'
SOURCE = PROJECT / 'source/worlds/hesper'
SURF = SOURCE / 'surface_materials'
REPO = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / 'level_generation/surface_materials'))
import mat  # noqa: E402

KEY = {c['name']: np.array(c['key'], np.uint8) for c in mat.CLASSES}


def save(name, colour, height, classes, wrap='uv'):
    image = Image.fromarray(np.clip(np.rint(colour), 0, 255).astype(np.uint8))
    size = image.width
    image.save(SOURCE / 'textures_x4' / f'{name}.png')
    image.save(PROJECT / 'finished' / f'{name}.png')
    image.resize((size // 2, size // 2), Image.Resampling.LANCZOS).save(PROJECT / 'finished' / f'{name}_x2.png')
    image.resize((size // 4, size // 4), Image.Resampling.LANCZOS).save(PROJECT / 'finished' / f'{name}_x1.png')
    Image.fromarray(np.rint(np.clip(height, 0, 1) * 65535).astype(np.uint16)).save(SURF / f'{name}_h.png')
    Image.fromarray(classes).save(SURF / f'{name}_m.png')
    path = SURF / 'textures.yml'
    settings = yaml.safe_load(path.read_text())
    settings[name] = {'wrap': wrap}
    path.write_text('# Surface material settings per texture (hh_tex.py mat writes them).\n'
                    + yaml.safe_dump(settings, sort_keys=True))
    print('wrote', name, image.size)


def wrap_distance(value, step):
    return np.abs((value + step / 2) % step - step / 2)


def ember():
    base = 'hh_obsidian_floor'
    colour = np.asarray(Image.open(SOURCE / 'textures_x4' / f'{base}.png').convert('RGB'), np.float32)
    relief = np.asarray(Image.open(SURF / f'{base}_h.png'), np.float32) / 65535
    classes = np.array(Image.open(SURF / f'{base}_m.png').convert('RGB'))
    size = colour.shape[0]
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) + 0.5
    period = size / 2
    straight = np.minimum(wrap_distance(x, period), wrap_distance(y, period))
    diagonal = np.minimum(wrap_distance(x - y, period), wrap_distance(x + y, period)) / np.sqrt(2)
    # A slow wobble along each seam so the molten line is not ruled (period-exact: integer harmonics of the tile).
    t = 2 * np.pi / size
    wobble = 1.2 * np.sin(3 * t * x + 1.3) * np.sin(2 * t * y + 0.4) + 0.8 * np.sin(5 * t * (x + y))
    seam_d = np.maximum(straight + wobble * 0.35, 0)
    cut_d = diagonal
    channel = np.clip((6.0 - np.minimum(seam_d, cut_d)) / 6.0, 0, 1)
    # The molten core: bright thin centre, red falloff; brightness varies along the seam (hot and cooled stretches).
    # V-DL round 2: in game the even seams read as a neon grid (D14's court); now only stretches of the joints are
    # hot (about 40 %), dimmer, the rest dark cut lines.
    heat = np.clip(2.2 * (np.sin(2 * t * x + 0.7) * np.cos(3 * t * y + 1.9) + 0.45 * np.sin(5 * t * (x - y) + 0.3)
                          - 0.15), 0, 1)
    core = np.clip(2.8 - seam_d, 0, 1) * heat
    halo = np.clip((7.0 - seam_d) / 7.0, 0, 1) ** 2 * heat
    out = colour * (1 - 0.6 * channel)[..., None]
    glow = core[..., None] * np.array([255, 135, 42], np.float32) + \
        (halo * (1 - core))[..., None] * np.array([110, 24, 6], np.float32)
    out = np.maximum(out, glow)
    height = np.clip(relief * 0.75 + 0.15 - 0.14 * channel, 0, 1)
    glowing = (core > 0.35)
    classes[glowing] = KEY['glowing']
    save('hh_obsidian_ember', out, height, classes)


def flesh():
    draft = REPO / 'output/hesper_hive/V-DL/tex_drafts/hh_flesh_veined_draft.png'
    img = np.asarray(Image.open(draft).convert('RGB').resize((1024, 1024), Image.Resampling.LANCZOS), np.float32)
    size = img.shape[0]
    # Make the wrap exact: blend the tile with itself shifted by half over a band at the edges (offset trick), so
    # the left/right and top/bottom edges continue.
    shifted = np.roll(np.roll(img, size // 2, 0), size // 2, 1)
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    edge = np.minimum(np.minimum(x, size - 1 - x), np.minimum(y, size - 1 - y))
    w = np.clip(1 - edge / 64.0, 0, 1)[..., None]
    w = w * w * (3 - 2 * w)
    colour = img * (1 - w) + shifted * w
    # A touch darker and cooler than the draft (hh_skin is the bright one; this is the large-panel membrane).
    colour *= np.array([0.9, 0.86, 0.92], np.float32)
    lum = colour.mean(axis=2) / 255
    height = 0.35 + 0.5 * ndimage.gaussian_filter(lum, 3, mode='wrap') + 0.15 * ndimage.gaussian_filter(lum, 1,
                                                                                                         mode='wrap')
    height = (height - height.min()) / (height.max() - height.min())
    classes = np.empty((size, size, 3), np.uint8)
    classes[:] = KEY['painted']
    save('hh_flesh_veined', colour, height, classes)


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('ember', 'all'):
        ember()
    if what in ('flesh', 'all'):
        flesh()


main()
