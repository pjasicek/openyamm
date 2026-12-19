"""Integrate unresolved links over mail alone, including the relief and gloss maps."""
from pathlib import Path
import json, shutil, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

P = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P.parent / f) for f in ('lod_repair_claude/scripts', 'mm7_m274_texpass_claude/scripts')]
from transfer_textures import rasterize
from viewer_variants import lin, srgb, W, ramp

def averages(luma, sets):
    result = {'linear': round(float(luma.mean()), 5)}
    for tier, regions in sets.items():
        mail = regions[2]
        low, high = mail['range']
        rgb = ramp(mail['colors'], (luma-low)/(high-low))
        result[tier] = (255*srgb(rgb.mean(0))).round(1).tolist()
    return result

def balance(folder, step):
    source = folder / ('bake_' + step)
    dest = folder / 'balanced'
    shutil.copytree(source, dest, dirs_exist_ok=True)
    records = {}
    sets = json.loads((P/'textures/gua_ramps.json').read_text())['materials']
    for i, part in enumerate(('body', 'head')):
        info = sets[i]
        stem = info['mask'].removesuffix('_region_mask.png')
        base = Image.open(P/'textures'/f'{stem}_basecolor.png')
        blue = np.asarray(Image.open(P/'textures'/info['mask']).resize(base.size, Image.Resampling.NEAREST))[:,:,2]
        inside = np.load(P/f'work/{part}_1024_samples.npz')['inside']
        if base.width != len(inside):
            inside = np.repeat(np.repeat(inside, 2, axis=0), 2, axis=1)
        ref = np.asarray(base)[(blue == 255) & inside, :3]
        val = lin(ref.astype('f')/255) @ W
        # Average in linear space before the game's shared tier ramp.
        # Compensate for lost glints after filtering. Calibrated against the three game ramps.
        ground = 1.073*255*srgb(lin(ref.astype('f')/255).mean(0))
        report = records[part] = {'near': averages(val, info['ramps'])}
        for level in [2,3]:
            prefix = f'lod{level}_p{i}'
            rgb = np.array(Image.open(source/f'{prefix}_basecolor.png'))
            mask = np.array(Image.open(source/f'{prefix}_mask.png'))[:,:,2]
            uv = np.load(source/f'lod{level}.npz')[f'p{i}_uv']
            _, x, y, _ = rasterize(uv, len(mask))
            cover = np.zeros_like(mask, bool)
            cover[y,x] = True
            full = cover & (mask == 255)
            before = lin(rgb[full].astype('f')/255) @ W
            alpha = mask[...,None]/255.
            def blend(kind, pixels, mean):
                out = np.rint(pixels*(1-alpha)+mean*alpha).clip(0,255).astype('uint8')
                assert np.array_equal(out[mask==0], pixels[mask==0])
                Image.fromarray(out).save(dest/f'{prefix}_{kind}.png')
                return out
            # Keep large folds and occlusion. Mask-normalized filtering excludes leather, skin and trim.
            def average(pixels):
                def blur(a):
                    return gaussian_filter(a,(2,2,0))
                return blur(alpha*pixels)/np.maximum(blur(alpha),1e-8)
            rgb = blend('basecolor',rgb,ground+.60*(average(rgb)-rgb[full].mean(0)))
            after = lin(rgb[full].astype('f')/255) @ W
            report[str(level)] = dict(before=averages(before, info['ramps']),
                                      after=averages(after, info['ramps']))
            assert after.std() < .5*before.std()
            mr = np.array(Image.open(source/f'{prefix}_mr.png'))
            finish = average(mr)
            # Wire facets broaden the specular response at distance.
            finish[:,:,1] += 30
            blend('mr',mr,finish)
            normal = np.array(Image.open(source/f'{prefix}_normal.png'))
            vec = average(normal)/127.5-1
            vec /= np.maximum(np.linalg.norm(vec,axis=2,keepdims=True),1e-8)
            blend('normal',normal,127.5*(1+vec))
    (P/'review/lods/mail.json').write_text(json.dumps(records,indent=2)+'\n')
    return dest
