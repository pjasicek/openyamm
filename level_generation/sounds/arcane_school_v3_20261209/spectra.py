#!/usr/bin/env python3
"""Spectrogram contact sheets (the eye as a listen proxy): one sheet per group of files, each tile ffmpeg's
showspectrumpic (log frequency, 0-24 kHz; time across) with the file's name.

    python3 -I level_generation/sounds/arcane_school_v3_20261209/spectra.py <out.png> <file.wav>...
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

TILE = (520, 260)


def tile(path, folder, index):
    target = Path(folder) / f'{index}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(path), '-lavfi',
                    f'aformat=channel_layouts=mono,showspectrumpic=s={TILE[0]}x{TILE[1]}:legend=0:fscale=log:'
                    'scale=log:color=intensity:drange=90', '-frames:v', '1', str(target)], check=True)
    return Image.open(target).convert('RGB')


def main():
    out = Path(sys.argv[1])
    files = [Path(p) for p in sys.argv[2:]]
    columns = 3
    rows = (len(files) + columns - 1) // columns
    sheet = Image.new('RGB', (columns * (TILE[0] + 8), rows * (TILE[1] + 26)), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as folder:
        for index, path in enumerate(files):
            image = tile(path, folder, index).resize(TILE)
            x = (index % columns) * (TILE[0] + 8)
            y = (index // columns) * (TILE[1] + 26)
            sheet.paste(image, (x, y + 22))
            draw.text((x + 4, y + 4), f'{path.parent.name}/{path.name}', fill=(240, 240, 240))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    main()
