"""Paint a portrait's frames 02-56 as the woman of her new frame 01, with the words of <girl>/expressions.py.

usage: python portrait_paint.py <girl> <master painting 708x948> <out dir> [frame ...] [--seed 1]     # writes qNN.png

STILL frames look straight ahead: the master is edited, only eyes, eyebrows and mouth change, so nothing jumps in the
game. In TURNED frames the original frame gives the turn and tilt of the head and the master the woman (25 to 29 are
turned from the master alone). POSED frames are edits of another finished frame, laid on the original's MARKS.
"""
import importlib.util
import io
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps


def words_of(girl):
    path = Path(__file__).parent / girl / 'expressions.py'
    spec = importlib.util.spec_from_file_location(f'{girl}_expressions', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GIRL = sys.argv[1] if len(sys.argv) > 1 else 'girla'
W = words_of(GIRL)


def original(i):
    blob = subprocess.run(['git', 'show', f'{W.ORIGINALS}:assets_dev/engine/icons_x2/{GIRL}{i:02}.png'],
                          capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(blob)).convert('RGBA')


def laid(picture, marks, onto):
    """The picture turned, scaled and shifted so that its marks lie on the others (least squares)."""
    here, there = (np.array([complex(*point) for point in points]) for points in (marks, onto))
    turn = np.vdot(there - there.mean(), here - here.mean()) / np.vdot(there - there.mean(), there - there.mean())
    move = here.mean() - turn * there.mean()
    grey = picture.getpixel((12, 12))
    return picture.transform(picture.size, Image.AFFINE, (turn.real, -turn.imag, move.real, turn.imag, turn.real,
                                                          move.imag), Image.BICUBIC, fillcolor=grey)


def main():
    args, seed = sys.argv[2:], '1'
    if '--seed' in args:
        at = args.index('--seed')
        seed = args[at + 1]
        del args[at:at + 2]
    master, out = args[0], Path(args[1])
    out.mkdir(parents=True, exist_ok=True)
    wanted = [int(v) for v in args[2:]] or (W.STILL | W.TURNED | W.POSED).keys() - getattr(W, 'BLENDED', ())
    for i in sorted(wanted, key=lambda i: (i in W.MIRRORED, i in W.POSED, i not in W.TILT, i in (38, 39), i)):
        frame = original(i).resize((708, 948), Image.LANCZOS)
        grey = Image.new('RGBA', frame.size, (128, 128, 128, 255))
        grey.alpha_composite(frame)
        grey.convert('RGB').save(out / f'in{i:02}.png')
        alone = i in W.STILL or 25 <= i <= 29  # from the master alone; beside the original Qwen turned 25 too far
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
        text = W.EDIT.format(W.STILL[i]) if i in W.STILL else (W.TURN if alone else W.SWAP).format(W.TURNED[i])
        (out / f'p{i:02}.txt').write_text(text, encoding='utf-8')
        images = [master] if alone else [out / f'in{i:02}.png', master]
        subprocess.run([sys.executable, 'qwen_edit.py', out / f'q{i:02}.png', out / f'p{i:02}.txt', *images,
                        '--seed', seed, '--denoise', '1.0' if alone else '0.9'], check=True)


if __name__ == '__main__':
    main()
