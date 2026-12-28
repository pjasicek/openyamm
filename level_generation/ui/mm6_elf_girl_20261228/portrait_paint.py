"""Paint the elf girl's frames 02-56 from her master portrait, with the words of expressions.py.

usage: python portrait_paint.py <out dir> [frame ...] [--seed 1]     # work/master.png -> qNN.png

STILL frames look straight ahead: the master is edited, only eyes, eyebrows and mouth change, so nothing jumps in the
game. TURNED frames turn the master's head. POSED frames are edits of the master or of another finished frame: laid on
the MARKS of girla's frame, or (TILT) seen from another place of the camera.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

import expressions as W

GIRL = 'girlf'


def original(i):
    return Image.open(Path(__file__).parent / f'source/girla_frames/girla{i:02}.png').convert('RGBA')


def laid(picture, marks, onto):
    """The picture turned, scaled and shifted so that its marks lie on the others (least squares)."""
    here, there = (np.array([complex(*point) for point in points]) for points in (marks, onto))
    turn = np.vdot(there - there.mean(), here - here.mean()) / np.vdot(there - there.mean(), there - there.mean())
    move = here.mean() - turn * there.mean()
    grey = picture.getpixel((12, 12))
    # a smaller head needs more neck: the lower edge is continued as in a mirror
    size, more = picture.size, picture.crop((0, picture.height - 300, picture.width, picture.height))
    longer = Image.new('RGB', (size[0], size[1] + 300))
    longer.paste(picture, (0, 0))
    longer.paste(ImageOps.flip(more), (0, size[1]))
    return longer.transform(size, Image.AFFINE, (turn.real, -turn.imag, move.real, turn.imag, turn.real,
                                                          move.imag), Image.BICUBIC, fillcolor=grey)


def main():
    args, seed = sys.argv[1:], '1'
    if '--seed' in args:
        at = args.index('--seed')
        seed = args[at + 1]
        del args[at:at + 2]
    master, out = 'work/master.png', Path(args[0])
    out.mkdir(parents=True, exist_ok=True)
    wanted = [int(v) for v in args[1:]] or (W.STILL | W.TURNED | W.POSED)
    for i in sorted(wanted, key=lambda i: (i in W.MIRRORED, i in W.POSED, i not in W.TILT, i)):
        if i in W.MIRRORED:
            ImageOps.mirror(Image.open(out / f'q{W.MIRRORED[i]:02}.png')).save(out / f'q{i:02}.png')
            continue
        if i in W.POSED:
            source, words = W.POSED[i]
            start = Image.open(master if source == 1 else out / f'q{source:02}.png').convert('RGB')
            start = start.resize((708, 948), Image.LANCZOS)
            if i in W.MARKS and i not in W.TILT:
                start = laid(start, W.MARKS[source], W.MARKS[i])
            start.save(out / f's{i:02}.png')
            text = W.POSE.format(words)
            if i in W.TILT:
                text = text.replace('Change only the expression', 'Change the expression and the angle of view')
                text = text.replace('the same tilt of the head and the same angle of view, ', '')
            (out / f'p{i:02}.txt').write_text(text, encoding='utf-8')
            subprocess.run([sys.executable, 'qwen_edit.py', out / f'q{i:02}.png', out / f'p{i:02}.txt',
                            out / f's{i:02}.png', '--seed', seed, '--denoise', '1.0'], check=True)
            continue
        text = W.EDIT.format(W.STILL[i]) if i in W.STILL else W.TURN.format(W.TURNED[i])
        (out / f'p{i:02}.txt').write_text(text, encoding='utf-8')
        images = [master]
        if i in W.MODEL:
            images.append(out / f'm{i:02}.png')
            face = Image.open(W.MODEL[i]).convert('RGBA')
            grey = Image.new('RGBA', face.size, (128, 128, 128, 255))
            grey.alpha_composite(face)
            grey.convert('RGB').resize((708, 948), Image.LANCZOS).save(images[1])
        subprocess.run([sys.executable, 'qwen_edit.py', out / f'q{i:02}.png', out / f'p{i:02}.txt', *images,
                        '--seed', seed, '--denoise', '1.0'], check=True)


if __name__ == '__main__':
    main()
