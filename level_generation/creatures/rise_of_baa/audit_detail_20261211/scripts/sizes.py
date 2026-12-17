#!/usr/bin/env python3
"""Print image sizes and array shapes used by the audit (read-only)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
A = C / 'rise_of_baa/audit_detail_20261211'
imgs = [
    'rob_archpriest_claude/references_hd/00_three_quarter.png', 'rob_archpriest_claude/references_hd/01_front.png',
    'rob_devil_claude/references_hd/00_three_quarter.png', 'rob_devil_claude/references_hd/01_front.png',
    'rob_horned_demon_claude/references_hd/00_three_quarter.png', 'rob_horned_demon_claude/references_hd/01_front.png',
    'rob_magog_claude/references_hd/00_three_quarter.png',
    'rob_spider_claude/references_hd/00_three_quarter.png', 'rob_spider_claude/references_hd/01_front.png',
    'rob_archpriest_claude/meshy/ap_retex_body_v1/texture_urls_0_base_color.png',
    'rob_devil_claude/meshy/retexture_body_v1/texture_urls_0_base_color.png',
    'rob_devil_claude/meshy/retexture_head_v1/texture_urls_0_base_color.png',
    'rob_horned_demon_claude/meshy/retexture_body_v1/texture_urls_0_base_color.png',
    'rob_horned_demon_claude/meshy/retexture_head_v1/texture_urls_0_base_color.png',
    'rob_spider_claude/meshy/spider_retex_v1/texture_urls_0_base_color.png',
]
for p in imgs:
    im = Image.open(C / p)
    print(p, im.size, im.mode)
arrs = ['rob_archpriest_claude/work/ap_labels.npy', 'rob_devil_claude/work/dv_fid.npy',
        'rob_horned_demon_claude/work/hd_fid.npy', 'rob_horned_demon_claude/work/hd_head_fid.npy']
for p in arrs:
    a = np.load(C / p, mmap_mode='r')
    print(p, a.shape, a.dtype)
z = np.load(C / 'rob_spider_claude/n/work/texels_2k.npz')
print('spider texels', {k: z[k].shape for k in z.files})
z = np.load(C / 'rob_devil_claude/work/uv_v1_uv.npz')
print('devil npz', {k: z[k].shape for k in z.files})
for p in sorted((A / 'extracted').glob('*.png')):
    print(p.name, Image.open(p).size)
# magog body vs devil body
mg = np.asarray(Image.open(A / 'extracted/magog__BaaDevil_A__img1.png'), np.int16)
dv = np.asarray(Image.open(A / 'extracted/devil__BaaDevil_A__img1.png'), np.int16)
d = np.abs(mg - dv).max(-1)
print('magog body vs devil body: max diff', int(d.max()), 'texels differing >2:', int((d > 2).sum()), 'of', d.size)
for f in ('dv_basecolor.png',):
    a = np.asarray(Image.open(C / 'rob_magog_claude/textures' / f), np.int16)
    print('magog textures/dv_basecolor vs shipped magog body max diff', int(np.abs(a - mg).max()))
    b = np.asarray(Image.open(C / 'rob_devil_claude/textures' / f), np.int16)
    print('devil textures/dv_basecolor vs shipped devil body max diff', int(np.abs(b - dv).max()),
          '>2:', int((np.abs(b - dv).max(-1) > 2).sum()))
    print('magog copy vs devil current textures max diff', int(np.abs(a - b).max()), '>2:', int((np.abs(a - b).max(-1) > 2).sum()))
