#!/usr/bin/env python3
"""The example's ending (mod.yml `endings`, id pact): the certificate's background and the short film before it.

Both come from the capture the loading picture uses (source/loading/isle_capture.jpg, an engine screenshot of the isle).
The still, 1536 x 1024, is light paper, because the certificate writes in dark ink, with a dark disc under its seal and
the isle below the text. The film is six seconds: the picture draws nearer while the red leaves it, over the mod's own
moon hum. Own work, free to reuse like the example.

    python3 make_ending.py

Writes mods/bloodmoon_isle/assets/endings/pact.png and assets/videos/pact.ogv (960 x 540, 24 frames a second, Theora and
Vorbis: docs/modding/OPTIONS_AND_ENDINGS.md has the limits). Needs python3 with NumPy and Pillow, and ffmpeg with
libtheora and libvorbis.
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "mods" / "bloodmoon_isle" / "assets"
STILL = (1536, 1024)
FILM = (960, 540)
RATE, SECONDS = 24, 6
RED = np.array([1.0, 0.42, 0.40])
PAPER, AGED = np.array([0.93, 0.87, 0.74]), np.array([0.74, 0.60, 0.42])
INK, DARK = np.array([0.27, 0.13, 0.10]), np.array([0.07, 0.04, 0.05])
GOLD, CRIMSON = np.array([0.66, 0.51, 0.27]), np.array([0.45, 0.06, 0.07])
# Where the certificate draws the game's seal: its middle and a little more than its radius.
SEAL = (768, 133, 74)


def crop(image, size, zoom=1.0):
    """The largest part of the picture with the size's shape, `zoom` times nearer, at that size."""
    width, height = image.size
    scale = min(width / size[0], height / size[1]) / zoom
    w, h = size[0] * scale, size[1] * scale
    left, top = (width - w) / 2, (height - h) * 0.42
    return np.asarray(image.resize(size, Image.LANCZOS, box=(left, top, left + w, top + h)), np.float32) / 255.0


def tint(pixels, red):
    luma = (pixels @ np.array([0.2126, 0.7152, 0.0722]))[..., None]
    return pixels * (1.0 - red) + luma * RED * red


def save_png(pixels, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(pixels, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)).save(path, optimize=True)


def make_still(capture):
    width, height = STILL
    y, x = np.mgrid[0:height, 0:width]
    edge = np.minimum(np.minimum(x, width - 1 - x), np.minimum(y, height - 1 - y)).astype(np.float32)

    # The sheet: a grain in two sizes, browner towards its edges.
    random = np.random.default_rng(14001)
    grain = np.zeros((height, width), np.float32)
    for cells, strength in ((24, 0.030), (180, 0.018)):
        noise = random.random((cells * 2 // 3, cells), np.float32)
        grain += (np.asarray(Image.fromarray(noise).resize(STILL, Image.BICUBIC)) - 0.5) * strength * 2.0
    age = np.clip(1.0 - (edge - 40.0) / 190.0, 0.0, 1.0)[..., None] ** 2
    pixels = PAPER * (1.0 - age) + AGED * age + grain[..., None]

    # The isle along the foot, in brown ink: it fades into the paper before it reaches the text (over y 690).
    luma = crop(capture, (width, 480)) @ np.array([0.2126, 0.7152, 0.0722])
    low, high = np.percentile(luma, (2, 98))
    ink = (1.0 - np.clip((luma - low) / (high - low), 0.0, 1.0)) ** 1.2
    top = height - 480
    fade = np.clip((y[top:] - 700.0) / 140.0, 0.0, 1.0) * np.clip((edge[top:] - 40.0) / 120.0, 0.0, 1.0)
    weight = (ink * fade * 0.8)[..., None]
    pixels[top:] = pixels[top:] * (1.0 - weight) + INK * weight

    # A dark disc for the game's seal, ringed like the red moon, and the frame.
    seal = np.hypot(x - SEAL[0], y - SEAL[1])
    glow = np.clip(1.0 - (seal - SEAL[2]) / 60.0, 0.0, 1.0)[..., None] * 0.45
    pixels = pixels * (1.0 - glow) + CRIMSON * glow
    pixels[seal < SEAL[2] + 6] = GOLD
    pixels[seal < SEAL[2]] = DARK
    for inset, colour in ((38, GOLD), (34, DARK), (8, CRIMSON), (4, DARK)):
        pixels[edge < inset] = colour
    save_png(pixels, ASSETS / "endings" / "pact.png")


def make_film(capture):
    out = ASSETS / "videos" / "pact.ogv"
    out.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % FILM,
        "-r", str(RATE), "-i", "-", "-stream_loop", "-1", "-i", str(ASSETS / "audio" / "bloodmoon_isle_moon_hum.wav"),
        "-t", str(SECONDS), "-af", "afade=in:d=1,afade=out:st=%d:d=1.5" % (SECONDS - 2), "-c:v", "libtheora", "-q:v",
        "7", "-pix_fmt", "yuv420p", "-c:a", "libvorbis", "-ar", "44100", "-ac", "2", "-q:a", "3", "-map_metadata", "-1",
        "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact", str(out)]
    encoder = subprocess.Popen(command, stdin=subprocess.PIPE)
    frames = RATE * SECONDS
    for frame in range(frames):
        t = frame / (frames - 1)
        ease = t * t * (3.0 - 2.0 * t)
        fade = min(1.0, frame / RATE, (frames - 1 - frame) / RATE)
        pixels = tint(crop(capture, FILM, 1.0 + 0.18 * ease), 0.9 * (1.0 - ease)) * fade
        encoder.stdin.write((np.clip(pixels, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8).tobytes())
    encoder.stdin.close()
    if encoder.wait() != 0:
        raise SystemExit("make_ending.py: ffmpeg failed")


if __name__ == "__main__":
    picture = Image.open(HERE / "loading" / "isle_capture.jpg").convert("RGB")
    make_still(picture)
    make_film(picture)
