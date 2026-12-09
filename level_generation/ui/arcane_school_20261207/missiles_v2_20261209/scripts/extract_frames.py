"""Cuts frames and contact sheets from the capture videos (run_captures.sh).

For every <scene>.mp4 in captures/<label>/<tour>/: frames <scene>_<ms>.png at fixed times after the cast (the video
starts just before the first cast and runs at 60 game frames a second), a sheet <scene>_sheet.png, and a half-speed
<scene>_half.webm preview.

python3 -I extract_frames.py <label> [tour ...]
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
FPS = 60
# The first missile leaves about 24 frames (0.4 s) after the recording starts and lands some 15 frames later; the
# others follow every 18 frames. Frames 25-40 follow the first flight close to far, then its hit, then the volley.
FRAMES = [25, 26, 27, 28, 29, 30, 32, 34, 36, 38, 40, 42, 45, 49, 54, 60, 66, 72, 78, 84]
# Point-to-point casts (cross_*) also launch about 27 frames in and cross the view in some 25 frames.
CROSS_FRAMES = [27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 40, 42, 44, 46, 48, 50, 54, 60]
TIMES = {"default": [round(frame / FPS, 4) for frame in FRAMES],
         "cross": [round(frame / FPS, 4) for frame in CROSS_FRAMES]}


def extract(video, seconds, folder, stem):
    # Frames of an earlier frame list go, so a folder holds one set.
    for old in folder.glob(f"{stem}_[0-9][0-9][0-9][0-9].png"):
        old.unlink()
    frames = [round(t * FPS) for t in seconds]
    expression = "+".join(f"eq(n\\,{frame})" for frame in frames)
    temp = folder / f"tmp_{stem}"
    temp.mkdir(exist_ok=True)
    for old in temp.glob("*.png"):
        old.unlink()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", f"select='{expression}'", "-vsync", "0",
                    str(temp / "f%03d.png")], check=True)
    written = []
    for rank, t in enumerate(seconds):
        source = temp / f"f{rank + 1:03d}.png"
        if not source.exists():
            break
        target = folder / f"{stem}_{round(t * 1000):04d}.png"
        source.replace(target)
        written.append((t, target))
    temp.rmdir()
    return written


def sheet(frames, target, label, columns=5, width=480):
    images = [Image.open(path).convert("RGB") for _, path in frames]
    height = round(width * images[0].height / images[0].width)
    rows = (len(images) + columns - 1) // columns
    canvas = Image.new("RGB", (columns * width, rows * (height + 22)), (16, 12, 22))
    draw = ImageDraw.Draw(canvas)
    for index, ((t, _), image) in enumerate(zip(frames, images)):
        x = (index % columns) * width
        y = (index // columns) * (height + 22)
        canvas.paste(image.resize((width, height), Image.LANCZOS), (x, y + 22))
        draw.text((x + 6, y + 4), f"{label}  frame {round(t * FPS)} ({t:.2f} s)", fill=(230, 220, 255))
    canvas.save(target, optimize=True)


def main():
    label = sys.argv[1]
    tours = sys.argv[2:] or sorted(path.name for path in (HERE / "captures" / label).iterdir() if path.is_dir())
    for tour in tours:
        folder = HERE / "captures" / label / tour
        for video in sorted(folder.glob("*.mp4")):
            stem = video.stem
            frames = extract(video, TIMES["cross" if stem.startswith("cross") else "default"], folder, stem)
            if not frames:
                print(f"{video}: no frames")
                continue
            sheet(frames, folder / f"{stem}_sheet.png", f"{label} {tour}/{stem}")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf",
                            "setpts=2.0*PTS,scale=960:-2", "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "34", "-an",
                            str(folder / f"{stem}_half.webm")], check=True)
            print(f"{folder.name}/{stem}: {len(frames)} frames")


if __name__ == "__main__":
    main()
