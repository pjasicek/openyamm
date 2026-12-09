#!/usr/bin/env python3
"""Contact sheets (P.md section 7): each finished piece's painting or intended-view crop beside its four textured
views (tools/look.sh strips, output/kore/P/previews/look_<name>.png). No Blender. Writes
output/kore/review/P/contact_<group>.jpg.

    python3 tools/contact.py [group ...]     (default: every group below)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

KORE = Path('/home/pjasicek/github/OpenYAMM/level_generation/projects/web_world2/kore')
PREV = Path('/home/pjasicek/github/OpenYAMM/output/kore/P/previews')
OUT = Path('/home/pjasicek/github/OpenYAMM/output/kore/review/P')
V, A = KORE / 'views/raw', KORE / 'art/raw'
# group: [(look name, source picture, crop box (x0, y0, x1, y1) in the 1536 x 1024 picture)]
GROUPS = {
    'rind': [('kr_antenna_dish', V / 'rind_v4_antenna_field.png', (640, 60, 1260, 700)),
             ('kr_radiator_fin_door', V / 'rind_v6_rimeworks_foot.png', (560, 0, 1220, 800)),
             ('kr_gate_ring', A / 'r01_dock.png', (0, 40, 720, 760)),
             ('kr_spill_arch', A / 'r02_spill.png', (40, 0, 1400, 1000))],
    'kit_b': [('kr_scan_emitter', V / 'd01_v2_pressure_hall.png', (140, 600, 420, 860)),
              ('kr_specimen_tube', V / 'd02_v2_tube_gallery.png', (0, 0, 320, 830)),
              ('kr_specimen_tube_broken', V / 'd02_v2_tube_gallery.png', (1140, 240, 1380, 760)),
              ('kr_index_lamp', V / 'd02_v1_hatch_index_hall.png', (0, 0, 1536, 1024)),
              ('kr_spray_valve', V / 'd04_v1_potting_hall.png', (0, 0, 1536, 1024)),
              ('kr_signal_lamp', V / 'first_v6_tree_halt.png', (500, 500, 600, 700)),
              ('kr_beacon_lamp_lit', V / 'first_v1_arrival.png', (0, 0, 1536, 1024))],
    'd01': [('kr_pressure_tank', V / 'd01_v2_pressure_hall.png', (620, 620, 1240, 820)),
            ('kr_ice_spike', V / 'd01_v2_pressure_hall.png', (400, 120, 900, 600))],
}
H = 420


def row(name, src, box):
    pic = Image.open(src).convert('RGB').crop(box)
    pic.thumbnail((H, H))
    left = Image.new('RGB', (H, H), (16, 16, 16))
    left.paste(pic, ((H - pic.width) // 2, (H - pic.height) // 2))
    look = PREV / f'look_{name}.png'
    if look.exists():
        strip = Image.open(look).convert('RGB')
        strip = strip.resize((int(strip.width * H / strip.height), H))
    else:
        strip = Image.new('RGB', (4 * H, H), (40, 0, 0))
    out = Image.new('RGB', (H + strip.width, H + 28), (10, 10, 10))
    out.paste(left, (0, 0))
    out.paste(strip, (H, 0))
    ImageDraw.Draw(out).text((8, H + 8), f'{name}   |   {src.name}', fill=(230, 230, 230))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for group in sys.argv[1:] or list(GROUPS):
        rows = [row(*r) for r in GROUPS[group]]
        sheet = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), (10, 10, 10))
        y = 0
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height
        path = OUT / f'contact_{group}.jpg'
        sheet.save(path, quality=86)
        print(path)


main()
