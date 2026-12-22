"""One MM6 doll from the installed layers to reviewable new layers, without stops (the girla recipe, generalised).

    python doll.py build <character row> [--seed N]   # work/<portrait>/: base, Qwen passes, out/, review.png
    python doll.py install <character row>            # out/ into icons_x2, body y in character_data.txt

    python doll.py build <row> --original [--head-prompt F] [--whole-prompt F] [--head-denoise 0.8] [--seed N]
        # in the original frame: the layers from main, no padding, the head kept at its size (denoise 0.8), so the
        # pieces stay close to the bench masks; work/<portrait>_orig/, then conform.py fit into fitted/

Steps of build (README has the why of each):
1. base/: the body with PAD empty rows on top (room for a fuller head), the arm layers as they are.
2. in_doll.png (the body's top rows, 4x on grey) and in_face.png (portrait frame 01); Qwen repaints the head from
   the portrait (prompts/head_generic.txt) into qwen_head.png.
3. head/: the Qwen head above the type's cut row, the original below (merge_head.py's blend, no skin gain).
4. poses/: the doll in its three arm poses, Qwen at denoise 0.7 (prompts/whole_generic.txt), every layer cut
   back inside its own alpha (poses.py cut) into out/.
5. review.png: portrait, old doll and the new doll in poses A, B and C.
The installed body is PAD rows taller, so install moves the body's y in character_data.txt up by PAD/2.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import conform
import poses
from merge_head import qwen_layer

HERE = Path(__file__).resolve().parent
PAD = 24
# Per doll type (0 man, 1 woman): Qwen input rows of the unpadded body, head pass cut, rows the poses keep.
TYPE = {0: dict(top=260, cut=125, head=105), 1: dict(top=300, cut=160, head=130)}
FEATHER = 12


def run(*command):
    print('>', ' '.join(str(c) for c in command), flush=True)
    subprocess.run([str(c) for c in command], check=True, cwd=HERE)


def portrait_name(row):
    with open(poses.TABLES / 'character_data.txt', encoding='utf-8') as stream:
        for line in stream:
            cells = line.rstrip('\r\n').split('\t')
            if cells[0] == str(row):
                return cells[19]
    raise KeyError(row)


def on_grey(image, background=(128, 128, 128)):
    canvas = Image.new('RGBA', image.size, background + (255,))
    canvas.alpha_composite(image)
    return canvas.convert('RGB')


def pose_picture(row, layer_dir, body_point, pose, background=(52, 48, 44)):
    poses.BODY_POINT = body_point
    names = poses.assets(row)
    points = poses.geometry(row)
    canvas = Image.new('RGBA', (350, 756), background + (255,))
    for name in ('bod',) + poses.POSES[pose]:
        canvas.alpha_composite(poses.placed(poses.layer(names, name, layer_dir), points[name], (350, 756)))
    return canvas.convert('RGB')


def build(row, seed, original=False, head_prompt='prompts/head_generic.txt', head_denoise=None,
          whole_prompt='prompts/whole_generic.txt', whole_denoise='0.7', variant=''):
    """original: start from main's layers, PAD 0, head pass at head_denoise (keeps the head's size)."""
    in_frame = original  # step 3 reuses the name original for the pixels
    pad = 0 if in_frame else PAD
    names = poses.assets(row)
    doll_type = poses.rp.read_character_dolls(poses.TABLES / 'character_data.txt')[row].doll_type
    settings = TYPE[doll_type]
    portrait = portrait_name(row)
    work = HERE / 'work' / (portrait + ('_orig' if original else '') + variant)
    base, head_dir, pose_dir, out = work / 'base', work / 'head', work / 'poses', work / 'out'
    for folder in (base, head_dir, pose_dir, out):
        folder.mkdir(parents=True, exist_ok=True)
    body_x, body_y = poses.geometry(row)['bod']
    if original:
        body_x, body_y = conform.original_points(row)
        poses.BODY_POINT = (body_x, body_y)
    padded_point = (body_x, body_y - pad // 2)

    # 1. Padded body and the arm layers (from main with --original: the working tree may hold older passes).
    load = conform.original if original else (lambda a: Image.open(poses.ICONS / f'{a}.png').convert('RGBA'))
    body = load(names['bod'])
    padded = Image.new('RGBA', (body.width, body.height + pad))
    padded.paste(body, (0, pad))
    padded.save(base / f"{names['bod']}.png")
    for name, asset in names.items():
        if name != 'bod':
            load(asset).save(base / f'{asset}.png')

    # 2. Head pass.
    top = settings['top'] + pad
    on_grey(padded.crop((0, 0, padded.width, top))).resize((padded.width * 4, top * 4), Image.LANCZOS).save(
        work / 'in_doll.png')
    on_grey(Image.open(poses.ICONS / f'{portrait}01.png').convert('RGBA')).resize((118 * 4, 158 * 4),
                                                                                    Image.LANCZOS).save(
        work / 'in_face.png')
    if not (work / 'qwen_head.png').exists():
        extra = ['--denoise', head_denoise] if head_denoise else []
        run(sys.executable, 'qwen_edit.py', work / 'qwen_head.png', head_prompt, work / 'in_doll.png',
            work / 'in_face.png', '--seed', seed, *extra)

    # 3. Merge the head (premultiplied blend over FEATHER rows below the cut).
    original = np.asarray(padded).astype(np.float64)
    head = qwen_layer(str(work / 'qwen_head.png'), padded.width, top)
    cut = settings['cut'] + pad
    t = np.clip((np.arange(padded.height) - cut) / FEATHER, 0, 1)[:, None, None]
    upper = np.zeros_like(original)
    upper[:top] = head
    premul_top = np.dstack([upper[..., :3] * upper[..., 3:] / 255, upper[..., 3:]])
    premul_low = np.dstack([original[..., :3] * original[..., 3:] / 255, original[..., 3:]])
    mixed = premul_top * (1 - t) + premul_low * t
    alpha = mixed[..., 3:]
    merged = np.dstack([mixed[..., :3] * 255 / np.maximum(alpha, 1e-6), alpha])
    merged[alpha[..., 0] < 1] = 0
    for file in base.glob('*.png'):
        shutil.copy2(file, head_dir)
    Image.fromarray(merged.round().clip(0, 255).astype(np.uint8), 'RGBA').save(head_dir / f"{names['bod']}.png")

    # 4. Whole-doll passes and the cut.
    point = f'{padded_point[0]},{padded_point[1]}'
    run(sys.executable, 'poses.py', 'compose', row, head_dir, pose_dir, '--body-point', point)
    for pose in 'ABC':
        if not (pose_dir / f'qwen_pose{pose}.png').exists():
            run(sys.executable, 'qwen_edit.py', pose_dir / f'qwen_pose{pose}.png', whole_prompt,
                pose_dir / f'in_pose{pose}.png', '--seed', seed, '--denoise', whole_denoise)
    if in_frame and not (pose_dir / 'qwen_poseA_raw.png').exists():
        run(sys.executable, 'align_pose.py', pose_dir)  # Qwen paints the figure a little smaller or shifted
    run(sys.executable, 'poses.py', 'cut', row, head_dir, pose_dir, out, '--body-point', point,
        '--head-rows', settings['head'] + pad)
    if in_frame:
        run(sys.executable, 'conform.py', 'fit', row, out, work / 'fitted')
        run(sys.executable, 'conform.py', 'score', row, work / 'fitted')

    # 5. Review sheet.
    portrait_image = on_grey(Image.open(poses.ICONS / f'{portrait}01.png').convert('RGBA'), (52, 48, 44))
    old = pose_picture(row, base if in_frame else poses.ICONS, (body_x, body_y), 'A')
    shown = work / 'fitted' if in_frame else out
    new = [pose_picture(row, shown, padded_point, pose) for pose in 'ABC']
    box = old.getbbox()
    pictures = [portrait_image.resize((236, 316), Image.LANCZOS)] + [p.crop((0, 0, 350, 756)) for p in [old] + new]
    sheet = Image.new('RGB', (236 + 4 * 350 + 50, 756), (25, 25, 25))
    x = 0
    for picture in pictures:
        sheet.paste(picture, (x, 0))
        x += picture.width + 10
    sheet.save(work / 'review.png')
    print('review', work / 'review.png', box)


def install(row):
    names = poses.assets(row)
    out = HERE / 'work' / portrait_name(row) / 'out'
    for file in out.glob('*.png'):
        shutil.copy2(file, poses.ICONS / file.name)
    table = poses.TABLES / 'character_data.txt'
    data = table.read_bytes().decode('utf-8')
    pattern = re.compile(rf'^({row}\t(?:[^\t]*\t){{6}})(-?\d+)(\t)', re.MULTILINE)
    match = pattern.search(data)
    old_y = int(match.group(2))
    data = data[:match.start(2)] + str(old_y + PAD // 2) + data[match.end(2):]
    table.write_bytes(data.encode('utf-8'))
    print('installed', sorted(f.name for f in out.glob('*.png')), 'body y', old_y, '->', old_y + PAD // 2,
          names['bod'])


def main():
    args = sys.argv[1:]
    seed = '2'
    if '--seed' in args:
        i = args.index('--seed'); seed = args[i + 1]; del args[i:i + 2]
    options = {}
    for flag, key in (('--head-prompt', 'head_prompt'), ('--whole-prompt', 'whole_prompt'),
                      ('--head-denoise', 'head_denoise'), ('--whole-denoise', 'whole_denoise'),
                      ('--variant', 'variant')):
        if flag in args:
            i = args.index(flag); options[key] = args[i + 1]; del args[i:i + 2]
    if '--original' in args:
        args.remove('--original'); options['original'] = True
    if args[0] == 'build':
        build(int(args[1]), seed, **options)
    elif args[0] == 'install':
        install(int(args[1]))


if __name__ == '__main__':
    main()
