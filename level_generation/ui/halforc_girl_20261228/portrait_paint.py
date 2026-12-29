"""Paint the half-orc's frames 02-56 from her master portrait, with the words of expressions.py.

usage: python portrait_paint.py <out dir> [frame ...] [--seed 1]     # source/portrait_master.png -> qNN.png

STILL frames look straight ahead: the master is edited, only eyes, eyebrows and mouth change, so nothing jumps in the
game; an earlier painting of an open mouth is the model for her teeth, 54 the one for clenched teeth. TURNED frames
turn the master's head. POSED frames are edits of the master or of another finished frame, first laid on the side
(MARKS).
"""
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

import expressions as W

GIRL = 'girlg'
TEETH = 'dolls/girlg/qwen_teeth_open.png'  # her teeth in an open mouth, a former painting of frame 02


def original(i):
    folder = Path(__file__).parent / '../mm6_elf_girl_20261228/source/girla_frames'
    return Image.open(folder / f'girla{i:02}.png').convert('RGBA')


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


def teeth_model(path):
    """The open mouth of a painting, enlarged: Qwen's image 2."""
    mouth = Image.open(path).convert('RGB').resize((708, 948), Image.LANCZOS).crop((200, 560, 504, 780))
    return mouth.resize((912, 660), Image.LANCZOS)


def main():
    args, seed = sys.argv[1:], '1'
    if '--seed' in args:
        at = args.index('--seed')
        seed = args[at + 1]
        del args[at:at + 2]
    master, out = 'source/portrait_master.png', Path(args[0])
    out.mkdir(parents=True, exist_ok=True)
    wanted = [int(v) for v in args[1:]] or (W.STILL | W.TURNED | W.POSED | W.MIRRORED | W.SAME)
    for i in sorted(wanted, key=lambda i: (i in W.MIRRORED or i in W.SAME, i in W.POSED, i in W.MODEL, i)):
        if i in W.SAME:
            shutil.copyfile(out / f'q{W.SAME[i]:02}.png', out / f'q{i:02}.png')
            continue
        if i in W.MIRRORED:
            ImageOps.mirror(Image.open(out / f'q{W.MIRRORED[i]:02}.png')).save(out / f'q{i:02}.png')
            continue
        if i in W.POSED:
            source, words = W.POSED[i]
            start = Image.open(master if source == 1 else out / f'q{source:02}.png').convert('RGB')
            start = start.resize((708, 948), Image.LANCZOS)
            if i in W.MARKS:
                start = laid(start, W.MARKS[source], W.MARKS[i])
            start.save(out / f's{i:02}.png')
            text = W.POSE.format(words)
            (out / f'p{i:02}.txt').write_text(text, encoding='utf-8')
            subprocess.run([sys.executable, 'qwen_edit.py', out / f'q{i:02}.png', out / f'p{i:02}.txt',
                            out / f's{i:02}.png', '--seed', seed, '--denoise', '1.0'], check=True)
            continue
        text = W.EDIT.format(W.STILL[i]) if i in W.STILL else W.TURN.format(W.TURNED[i])
        (out / f'p{i:02}.txt').write_text(text, encoding='utf-8')
        images = [master]
        if W.TEETH in text:
            teeth_model(out / f'q{W.MODEL[i]:02}.png' if i in W.MODEL else TEETH).save(out / 'teeth.png')
            images.append(out / 'teeth.png')
        subprocess.run([sys.executable, 'qwen_edit.py', out / f'q{i:02}.png', out / f'p{i:02}.txt', *images,
                        '--seed', seed, '--denoise', '1.0'], check=True)
        if i in W.TURNED:  # the eyes went along with the head
            ImageOps.mirror(Image.open(out / f'q{i:02}.png').convert('RGB')).save(out / f's{i:02}.png')
            subprocess.run([sys.executable, 'qwen_edit.py', out / f'q{i:02}.png', 'prompts/gaze.txt',
                            out / f's{i:02}.png', '--seed', '1', '--denoise', '1.0'], check=True)
            ImageOps.mirror(Image.open(out / f'q{i:02}.png').convert('RGB')).save(out / f'q{i:02}.png')


if __name__ == '__main__':
    main()
