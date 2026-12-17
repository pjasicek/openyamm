#!/usr/bin/env python3
"""Gate of the no-cloak base renders (references_hd/nocloak_base/): per view, the base master (mm6_thf_rebuild_claude),
the render of the base with the cloak (work/nocloak/uncut/), the render without the cape (nocloak_base/) and an outline
overlay. Also writes <view>_alpha.png (white figure on black, the render's alpha) beside each render.

Masks are alpha >= 128. The cape area of a view is the cape triangles (cloak_cut.cape_masks, LOD0) rasterised with the
view's camera, dilated 4 px. Checks:
- removed_outside_cape_px: pixels the cut removed (uncut and not nocloak) outside the cape area: must be 0, the cut
  touches only the cape;
- nocloak_vs_uncut_outside_cape_px: pixels outside the cape area where the no-cape and the cloak renders differ: must
  be 0, the outline is the base render's everywhere but the cape;
- iou_uncut and bands_uncut_vs_master (outline_fit.bands_of: largest outward / inward deviation per height band, px):
  the cloak render against the base master, i.e. how far the base mesh is from its Codex master (the camera fit);
  iou_*_outside_cape: the same IoU with the cape area left out of both.
Overlay colours: grey both, red base master only, blue render only, yellow the cut (uncut, not no-cloak), outlined
cape area in dark yellow.
Usage (project folder): nocloak_gate.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
sys.path.insert(0, str(HERE.parent / 'rise_of_baa' / 'scripts'))
from glb import Glb  # noqa: E402
import cloak_cut  # noqa: E402
import nocloak_cam as C  # noqa: E402
import outline_fit as OF  # noqa: E402

VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
cams = json.load(open(HERE / 'work/nocloak/cameras.json'))
MD = Path(cams['masters_dir'])
cams = cams['views']
OUT = HERE / 'references_hd/nocloak_base'
UNCUT = HERE / 'work/nocloak/uncut'
g = Glb(HERE / 'work/nocloak/base_nodaggers.glb')
pr = g.doc['meshes'][0]['primitives'][0]
P = g.accessor(pr['attributes']['POSITION']).astype(float)
T = g.accessor(pr['indices']).reshape(-1, 3)
cape = cloak_cut.cape_masks(g)[(0, 0)]
CAPE_TRI = P[T[cape]]

report = {}
cols = []
TW, TH = 300, 450
for v in VIEWS:
    cam = cams[v]
    base_im = Image.open(MD / f'{v}.png').convert('RGBA')
    nc_im = Image.open(OUT / f'{v}.png').convert('RGBA')
    un_im = Image.open(UNCUT / f'{v}.png').convert('RGBA')
    assert base_im.size == nc_im.size == un_im.size == (1024, 1536), (v, base_im.size, nc_im.size)
    b = np.asarray(base_im.getchannel('A')) >= 128
    n = np.asarray(nc_im.getchannel('A')) >= 128
    u = np.asarray(un_im.getchannel('A')) >= 128
    Image.fromarray(np.where(np.asarray(nc_im.getchannel('A')) > 0, np.asarray(nc_im.getchannel('A')), 0).astype(np.uint8),
                    'L').save(OUT / f'{v}_alpha.png')
    area = ndimage.binary_dilation(C.raster_cam(CAPE_TRI, cam), iterations=4)
    cut = u & ~n
    keep = ~area
    r = {'camera': {k: cam[k] for k in ('phi', 'elevation', 'pixel_m')},
         'removed_px': int(cut.sum()),
         'removed_outside_cape_px': int((cut & ~area).sum()),
         'iou_uncut': round(OF.iou(u, b), 4),
         'nocloak_vs_uncut_outside_cape_px': int(((n != u) & keep).sum()),
         'iou_nocloak_outside_cape': round(OF.iou(n & keep, b & keep), 4),
         'iou_uncut_outside_cape': round(OF.iou(u & keep, b & keep), 4),
         'bands_uncut_vs_master': OF.bands_of(u, b)}
    report[v] = r
    print(v, json.dumps({k: r[k] for k in r if k != 'bands_uncut_vs_master'}))
    print('   uncut vs master', r['bands_uncut_vs_master'])
    ov = np.full(b.shape + (3,), 255, np.uint8)
    ov[b & n] = (150, 150, 150)
    ov[b & ~n & ~cut] = (220, 30, 30)
    ov[n & ~b] = (30, 60, 230)
    ov[cut] = (240, 200, 40)
    edge = area & ~ndimage.binary_erosion(area, iterations=3)
    ov[edge] = (150, 110, 0)
    tiles = []
    for im in (base_im, un_im, nc_im):
        t = Image.new('RGBA', im.size, (255, 255, 255, 255))
        t.alpha_composite(im)
        tiles.append(t.convert('RGB').resize((TW, TH), Image.LANCZOS))
    tiles.append(Image.fromarray(ov).resize((TW, TH), Image.LANCZOS))
    cols.append(tiles)

pad = 24
sheet = Image.new('RGB', (TW * 5 + 110, pad + TH * 4 + 4 * pad), 'white')
dr = ImageDraw.Draw(sheet)
labels = ['base master', 'base render (cloak)', 'no-cape render', 'outline vs base master']
for ci, (v, tiles) in enumerate(zip(VIEWS, cols)):
    x = 110 + ci * TW
    dr.text((x + 6, 6), v, fill='black')
    for ri, t in enumerate(tiles):
        y = pad + ri * (TH + pad)
        sheet.paste(t, (x, y))
        rr = report[v]
        if ri == 1:
            dr.text((x + 6, y + TH + 4), f"IoU vs master {rr['iou_uncut']:.3f}", fill='black')
        if ri == 3:
            dr.text((x + 6, y + TH + 4), f"cut outside cape {rr['removed_outside_cape_px']} px; "
                    f"vs cloak render outside {rr['nocloak_vs_uncut_outside_cape_px']} px", fill='black')
for ri, lab in enumerate(labels):
    dr.text((4, pad + ri * (TH + pad) + TH // 2), lab.replace(' ', '\n', 1), fill='black')
dr.text((4, sheet.height - 18), 'overlay: grey both, red master only, blue render only, yellow cut, brown cape area',
        fill='black')
sheet.save(OUT / 'gate_sheet.png')
json.dump(report, open(OUT / 'gate.json', 'w'), indent=1)
print('WROTE', OUT / 'gate_sheet.png')
