#!/usr/bin/env python3
"""Map 2's dark twins of map-1 face textures (lane V-O2, Vharakesh look pass round 7).

Vharakesh's paintings show near-black chitin with ember light; map 1's lilac `hh_chitin_girder` read as a bright pink
lattice over Hornholt's towers, the palace and the brood shaft (sheet r6). Map 1 keeps its texture, so map 2 gets a
graded twin under its own key, swapped in by `maps/vharakesh/landmarks/vlm.py` MAP2_PALETTE.

A twin is the original's x4 master graded toward `hh_obsidian_floor`'s colour (per-channel gain, highlights
compressed), with the original's relief and class maps unchanged, so tiling, relief and wrap are exactly the original's.

    python3 art/tools/hh_dark_twin.py              # write the twins' masters and surface maps into the source tree
    python3 art/tools/hh_tex.py install --root art/textures/work/stage hh_chitin_girder_dark
    python3 art/tools/hh_faces.py                  # publish under the runtime keys (RUNTIME_NAMES)
    python3 build.py                               # into output/hesper_hive/root
"""
import shutil
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

PROJECT = Path(__file__).resolve().parents[1] / 'textures'
SOURCE = PROJECT / 'source/worlds/hesper'
SURFACES = SOURCE / 'surface_materials'

# twin: (original, per-channel gain, highlight compression)
TWINS = {
    'hh_chitin_girder_dark': ('hh_chitin_girder', (0.52, 0.34, 0.40), 0.40),
}


def grade(colour, gain, compress):
    v = colour / 255.0
    v = v * (1.0 - compress * v)            # soften the bright pipe crests before the gain
    return np.clip(v * np.array(gain) / (1.0 - compress * 0.5) * 255.0, 0, 255)


def main():
    settings_path = SURFACES / 'textures.yml'
    settings = yaml.safe_load(settings_path.read_text())
    for twin, (original, gain, compress) in TWINS.items():
        colour = np.asarray(Image.open(PROJECT / 'finished' / f'{original}.png').convert('RGB'), np.float32)
        image = Image.fromarray(np.rint(grade(colour, gain, compress)).astype(np.uint8))
        w, h = image.size
        image.save(PROJECT / 'finished' / f'{twin}.png')
        image.resize((w // 2, h // 2), Image.Resampling.LANCZOS).save(PROJECT / 'finished' / f'{twin}_x2.png')
        image.resize((w // 4, h // 4), Image.Resampling.LANCZOS).save(PROJECT / 'finished' / f'{twin}_x1.png')
        image.save(SOURCE / 'textures_x4' / f'{twin}.png')
        for suffix in ('_h', '_m'):
            shutil.copy2(SURFACES / f'{original}{suffix}.png', SURFACES / f'{twin}{suffix}.png')
        settings[twin] = dict(settings[original])
        mean = np.asarray(image, np.float32).reshape(-1, 3).mean(0).round(1)
        print(f'{twin}: from {original}, mean {mean.tolist()}')
    settings_path.write_text('# Surface material settings per texture (hh_tex.py writes them).\n'
                             + yaml.safe_dump(dict(sorted(settings.items())), sort_keys=True))


if __name__ == '__main__':
    main()
