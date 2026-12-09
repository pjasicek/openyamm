"""Cuts the Time Stop capture videos (run_captures.sh) into frame sequences, contact sheets and animated previews.

The creation's impact flash is found in the video's brightness (the cast is IMPACT before it, the break STOP after
the cast); the frames are taken at fixed offsets from them (the video runs at 60 game frames a second).
Output per tour, in captures/<name>/:
creation_<ms>.png and shatter_<ms>.png (milliseconds from the cast, and from the break), creation_sheet.png,
shatter_sheet.png, and creation.webm / shatter.webm (real time), *_half.webm (half speed), creation.gif /
shatter.gif.

python3 -I extract_frames.py [outdoor] [indoor]
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
CAPTURES = HERE / 'captures'
FPS = 60
# time_stop_cast's impact after the cast (game/fx/TimeStopScreenEffect.h TimeStopCastImpactSeconds).
IMPACT = 1.1
# The tours' stop (skill 10): the break comes when it runs out.
STOP = 5.0
CREATION = [0.0, 0.4, 0.8, 1.0, 1.08, 1.12, 1.17, 1.22, 1.3, 1.4, 1.55, 1.75, 2.1, 2.8]
SHATTER = [-0.6, -0.28, -0.22, -0.15, -0.08, -0.02, 0.02, 0.07, 0.15, 0.25, 0.4, 0.6, 0.9, 1.3]
SMALL = (64, 36)


def frame_stats(video):
    """Mean brightness and colourfulness of every frame, from a tiny decode."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-vf', f'scale={SMALL[0]}:{SMALL[1]}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], check=True, capture_output=True).stdout
    size = SMALL[0] * SMALL[1] * 3
    stats = []
    for start in range(0, len(raw) - size + 1, size):
        pixels = raw[start:start + size]
        total = 0
        chroma = 0
        for index in range(0, size, 3):
            r, g, b = pixels[index], pixels[index + 1], pixels[index + 2]
            total += r + g + b
            chroma += max(r, g, b) - min(r, g, b)
        count = size // 3
        stats.append((total / (3 * count), chroma / count))
    return stats


def find_impact(stats):
    """The impact flash: the brightest frame of the first four seconds."""
    return max(range(min(len(stats), 4 * FPS)), key=lambda index: stats[index][0])


def extract(video, frames, names, folder):
    expression = '+'.join(f'eq(n\\,{frame})' for frame in frames)
    temp = folder / 'tmp_frames'
    temp.mkdir(exist_ok=True)
    for old in temp.glob('*.png'):
        old.unlink()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(video), '-vf', f"select='{expression}'",
                    '-vsync', '0', str(temp / 'f%03d.png')], check=True)
    # select keeps the order of the frame numbers, which are ascending here.
    order = sorted(range(len(frames)), key=lambda index: frames[index])
    written = []
    for rank, index in enumerate(order):
        source = temp / f'f{rank + 1:03d}.png'
        target = folder / names[index]
        source.replace(target)
        written.append(target)
    temp.rmdir()
    return [folder / name for name in names]


def sheet(paths, labels, target, columns=5, width=480):
    images = [Image.open(path).convert('RGB') for path in paths]
    height = round(width * images[0].height / images[0].width)
    rows = (len(images) + columns - 1) // columns
    canvas = Image.new('RGB', (columns * width, rows * (height + 22)), (16, 12, 22))
    draw = ImageDraw.Draw(canvas)
    for index, (image, label) in enumerate(zip(images, labels)):
        x = (index % columns) * width
        y = (index // columns) * (height + 22)
        canvas.paste(image.resize((width, height), Image.LANCZOS), (x, y + 22))
        draw.text((x + 6, y + 4), label, fill=(230, 220, 255))
    canvas.save(target, optimize=True)


def previews(video, start_frame, end_frame, stem, folder):
    start = max(0, start_frame) / FPS
    length = (end_frame - max(0, start_frame)) / FPS
    cut = ['-ss', f'{start:.3f}', '-t', f'{length:.3f}', '-i', str(video)]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *cut, '-vf', 'scale=960:-2', '-c:v', 'libvpx-vp9', '-b:v', '0',
                    '-crf', '32', '-an', str(folder / f'{stem}.webm')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *cut, '-vf', 'setpts=2.0*PTS,scale=960:-2', '-c:v', 'libvpx-vp9',
                    '-b:v', '0', '-crf', '32', '-an', str(folder / f'{stem}_half.webm')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *cut, '-vf',
                    'fps=30,scale=640:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse',
                    str(folder / f'{stem}.gif')], check=True)


def main(names):
    for name in names:
        folder = CAPTURES / name
        video = folder / f'{name}.mp4'
        stats = frame_stats(video)
        impact = find_impact(stats)
        cast = impact - round(IMPACT * FPS)
        broken = cast + round(STOP * FPS) if cast + round((STOP + 1.4) * FPS) < len(stats) else None
        print(f'{name}: {len(stats)} frames, impact flash at {impact} (cast {cast}), break at {broken}')
        creation_frames = [cast + round(t * FPS) for t in CREATION]
        creation_names = [f'creation_{round(t * 1000):04d}.png' for t in CREATION]
        paths = extract(video, creation_frames, creation_names, folder)
        sheet(paths, [f'{t:+.2f} s from the cast' for t in CREATION], folder / 'creation_sheet.png')
        previews(video, cast - round(0.2 * FPS), cast + round(3.0 * FPS), 'creation', folder)
        if broken is not None:
            shatter_frames = [broken + round(t * FPS) for t in SHATTER]
            shatter_names = [f'shatter_{"m" if t < 0 else "p"}{abs(round(t * 1000)):04d}.png' for t in SHATTER]
            paths = extract(video, shatter_frames, shatter_names, folder)
            sheet(paths, [f'{t:+.2f} s from the break' for t in SHATTER], folder / 'shatter_sheet.png')
            previews(video, broken - round(1.0 * FPS), broken + round(1.8 * FPS), 'shatter', folder)
        with open(folder / 'frame_stats.txt', 'w') as out:
            for index, (light, chroma) in enumerate(stats):
                out.write(f'{index} {index - cast} {light:.1f} {chroma:.1f}\n')


if __name__ == '__main__':
    main(sys.argv[1:] or ['outdoor', 'indoor'])
