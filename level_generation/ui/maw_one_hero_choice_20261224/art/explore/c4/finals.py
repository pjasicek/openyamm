"""The two finalists on the native captures, and their 4x pieces: python3 finals.py"""
from PIL import Image

import pieces as p

HERE = p.Path(__file__).parent
FINALS = {1: lambda k: p.roundel(k, 1339.6, 71.4, 61.9), 2: p.crest}


def shot(number, kind):
    screen = Image.open(p.ROOT / 'native' / ('play_fp.png' if kind == 'lone' else 'play_solo.png')).convert('RGBA')
    piece = FINALS[number](kind)
    piece[0].save(HERE / f'final{number}_{kind}_piece.png')
    p.place(screen, piece)
    screen.convert('RGB').save(HERE / f'final{number}_{kind}.png')


if __name__ == '__main__':
    for number in FINALS:
        for kind in ('lone', 'solo'):
            shot(number, kind)
