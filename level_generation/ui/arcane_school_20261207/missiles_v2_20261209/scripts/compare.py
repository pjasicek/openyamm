"""Old-vs-new contact sheets: for each scene, the same frames of the old look (top row) and the new (bottom row),
whole (old row above new) and as close crops round the flight (a row per frame, old left, new right).

Output: captures/compare/<tour>_<scene>.jpg and <tour>_<scene>_crop.jpg.

python3 -I compare.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
CAPTURES = HERE / "captures"
FPS = 60
# tour, scene, frames, crop box (x, y, width, height in the 1920x1080 captures) round the flight.
FLIGHT = [25, 27, 29, 32, 36, 38, 40, 42]
CROSS = [30, 32, 34, 36, 38, 40, 42]
SCENES = [
    ("outdoor_cross", "cross_close", CROSS, (0, 560, 1920, 340)),
    ("outdoor_cross", "cross_mid", CROSS, (0, 380, 1920, 340)),
    ("outdoor_cross", "cross_far", CROSS, (0, 0, 1920, 540)),
    ("outdoor_cross", "cross_dive", CROSS, (0, 0, 1920, 1080)),
    ("outdoor_party", "side", FLIGHT, (1000, 250, 920, 830)),
    ("outdoor_party", "far", FLIGHT, (460, 250, 1000, 830)),
    ("outdoor_party", "sky", FLIGHT, (0, 0, 1100, 1080)),
    ("outdoor_party", "curve", [27, 30, 36, 42, 45, 49, 54, 60, 66], (0, 0, 1920, 1080)),
    ("outdoor_party", "night", FLIGHT, (1000, 250, 920, 830)),
    ("outdoor_solo", "side", FLIGHT, (1000, 250, 920, 830)),
    ("outdoor_solo", "far", FLIGHT, (460, 250, 1000, 830)),
    ("indoor_party", "side", FLIGHT, (460, 150, 1000, 930)),
    ("indoor_party", "far", FLIGHT, (460, 150, 1000, 930)),
]


def frame_path(label, tour, scene, frame):
    return CAPTURES / label / tour / f"{scene}_{round(frame / FPS * 1000):04d}.png"


def build(tour, scene, frames, crop, cropped, width):
    labels = ("old", "new")
    rows = []
    for label in labels:
        paths = [frame_path(label, tour, scene, frame) for frame in frames]
        if not all(path.exists() for path in paths):
            return None
        images = [Image.open(path).convert("RGB") for path in paths]
        if cropped:
            x, y, w, h = crop
            images = [image.crop((x, y, x + w, y + h)) for image in images]
        rows.append(images)
    first = rows[0][0]
    height = round(width * first.height / first.width)
    if cropped:
        # The crops large: a row per frame, old on the left, new on the right.
        canvas = Image.new("RGB", (2 * width, len(frames) * (height + 20)), (16, 12, 22))
        draw = ImageDraw.Draw(canvas)
        for column, (label, images) in enumerate(zip(labels, rows)):
            for row, (frame, image) in enumerate(zip(frames, images)):
                x, y = column * width, row * (height + 20)
                canvas.paste(image.resize((width, height), Image.LANCZOS), (x, y + 20))
                draw.text((x + 4, y + 4), f"{label}  {tour}/{scene} frame {frame}", fill=(230, 220, 255))
        return canvas
    canvas = Image.new("RGB", (len(frames) * width + 40, 2 * (height + 20)), (16, 12, 22))
    draw = ImageDraw.Draw(canvas)
    for row, (label, images) in enumerate(zip(labels, rows)):
        y = row * (height + 20)
        draw.text((6, y + height // 2 + 20), label, fill=(255, 230, 250))
        for column, (frame, image) in enumerate(zip(frames, images)):
            x = 40 + column * width
            canvas.paste(image.resize((width, height), Image.LANCZOS), (x, y + 20))
            draw.text((x + 4, y + 4), f"{tour}/{scene} frame {frame}", fill=(230, 220, 255))
    return canvas


def main():
    out = CAPTURES / "compare"
    out.mkdir(exist_ok=True)
    for tour, scene, frames, crop in SCENES:
        for cropped, suffix, width in ((False, "", 400), (True, "_crop", 960)):
            canvas = build(tour, scene, frames, crop, cropped, width)
            if canvas is None:
                print(f"{tour}/{scene}: frames missing")
                break
            target = out / f"{tour}_{scene}{suffix}.jpg"
            canvas.save(target, quality=90)
            print(target)


if __name__ == "__main__":
    main()
