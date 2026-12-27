"""References and the smoothed Qwen input for the men (run from the doll folder: python men_mm6/make_refs.py).

Per man in work/men_mm6/male<m>/: ref_mm6.png (the MM6 doll 4x on grey 128), ref_mm6_top.png (its upper body),
ref_mm6_arm.png (MM6 arm2), ref_mm6_head.png (the MM6 doll's head 8x, centred), ref_portrait.png (frame 01 4x on grey)
and poses/inP_A_soft2.png, inP_C_soft2.png (the padded inputs of poses A and C, 6x box down and up, blurred 1.5: on the
plain input Qwen copied the outline's pixel stairs; pose B differs from C only in the left hand).
The key colour of an MM6 picture is its corner pixel (malec's is cyan).
"""
import numpy as np
from PIL import Image, ImageFilter

ICONS = '../../../assets_dev/engine/icons_x2'


def mm6(path):
    rgb = np.asarray(Image.open(path).convert('RGB')).astype(int)
    fg = np.abs(rgb - rgb[0, 0]).max(2) >= 40
    return np.where(fg[..., None], rgb, 128).astype(np.uint8), fg


def on_grey(rgb, scale, margin):
    im = Image.fromarray(rgb)
    im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    pad = Image.new('RGB', (im.width + 2 * margin, im.height + 2 * margin), (128, 128, 128))
    pad.paste(im, (margin, margin))
    return pad


for m in 'abcdefgh':
    W = f'work/men_mm6/male{m}'
    doll, fg = mm6(f'work/mm6_orig/ml{m}bod.png')
    ref = on_grey(doll, 4, 60)
    ref.save(f'{W}/ref_mm6.png')
    ref.crop((0, 0, ref.width, 60 + 4 * 165)).save(f'{W}/ref_mm6_top.png')
    on_grey(mm6(f'work/mm6_orig/ml{m}arm2.png')[0], 4, 60).save(f'{W}/ref_mm6_arm.png')
    cols = np.flatnonzero(fg[5:40].any(0))
    cx = (cols[0] + cols[-1]) / 2
    pad = Image.new('RGB', (doll.shape[1] + 80, doll.shape[0] + 40), (128, 128, 128))
    pad.paste(Image.fromarray(doll), (40, 20))
    x0 = int(cx + 40 - 34)
    head = pad.crop((x0, 10, x0 + 68, 90))
    head.resize((head.width * 8, head.height * 8), Image.LANCZOS).save(f'{W}/ref_mm6_head.png')
    por = Image.open(f'{ICONS}/male{m}01.png').convert('RGBA')
    big = por.resize((por.width * 4, por.height * 4), Image.LANCZOS)
    back = Image.new('RGBA', (big.width + 120, big.height + 120), (128, 128, 128, 255))
    back.alpha_composite(big, (60, 60))
    back.convert('RGB').save(f'{W}/ref_portrait.png')
    for p in 'AC':
        im = Image.open(f'{W}/poses/inP_{p}.png').convert('RGB')
        small = im.resize((im.width // 6, im.height // 6), Image.BOX)
        small.resize(im.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5)).save(f'{W}/poses/inP_{p}_soft2.png')
    print(m, 'head middle', cx)
