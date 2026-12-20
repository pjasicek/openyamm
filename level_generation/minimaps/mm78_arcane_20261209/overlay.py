"""The Arcane guilds on the MM7/MM8 minimaps without regenerating them: the guild BModels of the installed map are
drawn top-down in the native minimaps' building style and composited onto the accepted x2 image (the upscaled native
painting); every other pixel stays as it was.

The style (one building tone per map measured from the town's own buildings in the painting, lit by face slope
from the north-west, a cast shadow towards the south-east) is checked by drawing the town's nearby BModels the
same way over the native painting (calibration sheets).

python3 -I overlay.py [--calibrate] [--map 7out02 ...]
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HUD = ROOT / "level_generation/ui/hud_inventory"
sys.path.insert(0, str(ROOT / "tools/mm_export"))
from map_export import parse_odm_file  # noqa: E402

MAPS = [("mm7", "7out02", "Harmondale"), ("mm7", "7out06", "the Bracada Desert"), ("mm8", "out02", "Ravenshore")]
GUILD_MODELS = ("arcane_guild", "arcane_guild_sign")
STYLE = json.loads((HERE / "style.json").read_text())
SUPER = 8  # supersampling of the x2 pixel grid while drawing


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def to_pixels(x, y, size):
    w, h = size
    return (x + 32768) / 65536 * w, (32768 - y) / 65536 * h


def model_faces(model):
    vertices = np.array([[v["x"], v["y"], v["z"]] if isinstance(v, dict) else v for v in model["vertices"]], float)
    for face in model["faces"]:
        if face["attributes"] & 0x2000 or len(face["vertex_indices"]) < 3:  # invisible
            continue
        yield vertices[face["vertex_indices"][:face["vertex_count"]]], face["texture_name"]


def draw(models, reference, box, size, ground_z, receivers=None):
    """RGB, coverage and shadow of the models over the x2 pixel box (x0, y0, x1, y1), at the x2 resolution.
    The native minimaps paint every building in one tone per map (`reference`, measured from the town), lit by
    the slope of each face; texture colours are not used."""
    x0, y0, x1, y1 = box
    width, height = (x1 - x0) * SUPER, (y1 - y0) * SUPER
    colour = np.zeros((height, width, 3))
    top = np.full((height, width), -1e9)
    light = np.array(STYLE["light"], float)
    light /= np.linalg.norm(light)
    faces = []
    for model in models:
        for points, texture in model_faces(model):
            normal = np.cross(points[1] - points[0], points[2] - points[0])
            for i in range(2, len(points) - 1):
                normal = normal + np.cross(points[i] - points[0], points[i + 1] - points[0])
            normal /= max(np.linalg.norm(normal), 1e-9)
            if abs(normal[2]) < 0.05:
                continue  # a wall: no area from above
            if normal[2] < 0:
                normal = -normal
            faces.append((points[:, 2].mean(), points, normal, texture))
    flat = STYLE["ambient"] + STYLE["diffuse"] * light[2]
    for _, points, normal, texture in sorted(faces, key=lambda f: f[0]):
        shade = STYLE["ambient"] + STYLE["diffuse"] * max(0.0, float(np.dot(normal, light)))
        rgb = np.clip(np.asarray(reference) * shade / flat, 0, 255)
        polygon = [((to_pixels(p[0], p[1], size)[0] - x0) * SUPER, (to_pixels(p[0], p[1], size)[1] - y0) * SUPER)
                   for p in points]
        mask = Image.new("L", (width, height), 0)
        ImageDraw.Draw(mask).polygon(polygon, fill=255)
        inside = np.asarray(mask) > 0
        # z of the face's plane at each pixel would be exact; its mean is enough for a top-down shadow source.
        z = points[:, 2].mean()
        colour[inside] = rgb
        top[inside] = np.maximum(top[inside], z)
    covered = top > -1e8
    # The native shadows are short and nearly the same for every height: cap the casting height.
    rise = np.where(covered, np.minimum(top - ground_z, STYLE["shadow_height_cap"]), 0.0)
    # Cast shadow: a ground pixel is dark when a building column towards the light rises above the light ray.
    units_per_pixel = 65536 / size[0] / SUPER
    direction = -light[:2] / np.linalg.norm(light[:2])  # shadow runs away from the light, in world x, y
    step_x, step_y = -direction[0], direction[1]          # towards the light, in image x (east), image y (south)
    slope = light[2] / np.linalg.norm(light[:2])
    shadow = np.zeros((height, width), bool)
    for k in range(1, int(STYLE["shadow_reach"] / units_per_pixel)):
        dx, dy = int(round(k * step_x)), int(round(k * step_y))
        if abs(dx) >= width or abs(dy) >= height:
            break
        shifted = np.zeros_like(rise)
        ys, xs = slice(max(0, -dy), height - max(0, dy)), slice(max(0, -dx), width - max(0, dx))
        yt, xt = slice(max(0, dy), height - max(0, -dy)), slice(max(0, dx), width - max(0, -dx))
        shifted[ys, xs] = rise[yt, xt]
        shadow |= shifted > k * units_per_pixel * slope
    shadow &= ~covered
    if receivers is not None:  # no shadow on the town's other buildings (shadows fall on the ground)
        shadow &= ~receivers

    def reduce(array):
        image = Image.fromarray(np.clip(array * 255, 0, 255).astype(np.uint8))
        return np.asarray(image.resize((x1 - x0, y1 - y0), Image.Resampling.BOX), float) / 255

    alpha = reduce(covered.astype(float))
    premultiplied = np.stack([reduce(colour[:, :, c] / 255 * covered) for c in range(3)], axis=2)
    rgb = np.where(alpha[:, :, None] > 0, premultiplied / np.maximum(alpha[:, :, None], 1e-6), 0) * 255
    shade = np.asarray(Image.fromarray((reduce(shadow.astype(float)) * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(STYLE["shadow_blur"])), float) / 255
    return rgb, alpha, shade


def footprint(models, box, size):
    """Where the models cover the x2 pixel box, at the supersampled grid."""
    x0, y0, x1, y1 = box
    mask = Image.new("L", ((x1 - x0) * SUPER, (y1 - y0) * SUPER), 0)
    painter = ImageDraw.Draw(mask)
    for model in models:
        for points, _ in model_faces(model):
            polygon = [((to_pixels(p[0], p[1], size)[0] - x0) * SUPER, (to_pixels(p[0], p[1], size)[1] - y0) * SUPER)
                       for p in points]
            if len({(round(a), round(b)) for a, b in polygon}) >= 3:
                painter.polygon(polygon, fill=255)
    return np.asarray(mask) > 0


def composite(base, box, rgb, alpha, shade):
    x0, y0, x1, y1 = box
    out = np.asarray(base, float).copy()
    region = out[y0:y1, x0:x1]
    region *= 1 - STYLE["shadow_strength"] * shade[:, :, None]
    region[:] = region * (1 - alpha[:, :, None]) + rgb * alpha[:, :, None]
    soften = STYLE["soften"]
    if soften:
        blurred = np.asarray(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(soften)), float)
        touched = np.zeros(out.shape[:2])
        touched[y0:y1, x0:x1] = np.maximum(alpha, shade)
        touched = np.asarray(Image.fromarray((touched * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)),
                             float)[:, :, None] / 255
        out = out * (1 - touched) + blurred * touched
    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8))


def nearby_models(data, guild, size):
    """The map's other BModels as (distance in x2 pixels, model): those built from the guild's kit (most textures
    shared with it) first, nearest first within a kit match. The native paintings keep some of each building's
    own colour (Bracada's stone towers are pale, its houses tan), so the guild takes its kit's tone."""
    centre = np.mean([to_pixels(*centre_xy(m), size) for m in guild], axis=0)
    kit = {face["texture_name"].lower() for m in guild for face in m["faces"]}
    others = []
    for m in data["bmodels"]:
        if m["name"] in GUILD_MODELS:
            continue
        shared = len(kit & {face["texture_name"].lower() for face in m["faces"]})
        distance = math.hypot(*(np.array(to_pixels(*centre_xy(m), size)) - centre))
        others.append((-min(shared, STYLE["kit_textures"]), distance, m))
    return [(distance, m) for _, distance, m in sorted(others, key=lambda o: o[:2])]


def centre_xy(model):
    c = model["bounding_center"]
    return (c["x"], c["y"]) if isinstance(c, dict) else tuple(c[:2])


def reference_colour(data, guild, base, size):
    """The town's building tone: the median native colour under the fully covered pixels of the nearest BModels
    the painting shows as buildings; with those models (for the calibration sheet)."""
    pixels, used = [], []
    image = np.asarray(base, float)
    for _, model in nearby_models(data, guild, size):
        if len(pixels) == STYLE["reference_models"]:
            break
        box = site_box([model], size, 4)
        _, alpha, _ = draw([model], (0, 0, 0), box, size, 0)
        inside = alpha >= 0.999
        ring = (np.asarray(Image.fromarray((alpha > 0).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(7))) > 0) \
            & (alpha == 0)
        crop = image[box[1]:box[3], box[0]:box[2]]
        values = crop[inside]
        if len(values) < 4 or not ring.any():
            continue
        # Only models the painting shows as buildings: clearly brighter than the ground around them (some, like
        # Harmondale's ruined fort, are not painted at all).
        luminance = values.mean(axis=1)
        if np.median(luminance) < np.median(crop[ring].mean(axis=1)) + STYLE["building_contrast"]:
            continue
        # Keep the lit tops: the half of the covered pixels above the model's median brightness.
        pixels.append(values[luminance >= np.median(luminance)])
        used.append(model)
    assert pixels, "no reference buildings"
    return [float(v) for v in np.median(np.concatenate(pixels), axis=0)], used


def site_box(models, size, margin):
    points = np.concatenate([np.array([[v["x"], v["y"]] if isinstance(v, dict) else v[:2]
                                       for v in m["vertices"]], float) for m in models])
    pixels = np.array([to_pixels(x, y, size) for x, y in points])
    x0, y0 = np.floor(pixels.min(axis=0)).astype(int) - margin
    x1, y1 = np.ceil(pixels.max(axis=0)).astype(int) + margin
    return int(max(0, x0)), int(max(0, y0)), int(min(size[0], x1)), int(min(size[1], y1))


def zoom(image, box, factor=6):
    return image.crop(box).resize(((box[2] - box[0]) * factor, (box[3] - box[1]) * factor), Image.Resampling.NEAREST)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate", action="store_true")
    parser.add_argument("--map", action="append")
    args = parser.parse_args()
    accepted = json.loads((HUD / "accepted_icons.json").read_text())["records"]
    records = []
    for world, stem, town in MAPS:
        if args.map and stem not in args.map:
            continue
        target = next(t for t, r in accepted.items() if r["runtime_output_path"].startswith(
            f"assets_dev/worlds/{world}/icons_x2/{stem}."))
        prior = accepted[target]
        assert sha(ROOT / prior["runtime_output_path"]) == prior["sha256"], target
        base = Image.open(prior["artifact"]).convert("RGB")
        size = base.size
        odm_path = ROOT / "assets_dev/worlds" / world / "maps" / f"{stem}.odm"
        data = parse_odm_file(odm_path)["payload"]
        guild = [m for m in data["bmodels"] if m["name"] in GUILD_MODELS]
        assert len(guild) == 2, stem
        ground = min(v["z"] if isinstance(v, dict) else v[2] for m in guild for v in m["vertices"]) \
            + STYLE["plinth_below_ground"].get(world, 0)
        out = HERE / "maps" / world / stem
        out.mkdir(parents=True, exist_ok=True)
        reference, used = reference_colour(data, guild, base, size)
        if args.calibrate:
            calibrate(used, reference, base, size, out, stem)
            continue
        box = site_box(guild, size, 16)
        neighbours = [m for _, m in nearby_models(data, guild, size)]
        rgb, alpha, shade = draw(guild, reference, box, size, ground, footprint(neighbours, box, size))
        result = composite(base, box, rgb, alpha, shade)
        base.save(out / "previous.png")
        result.save(out / "x2.png", optimize=False)
        layer = np.dstack([rgb, alpha * 255]).astype(np.uint8)
        Image.fromarray(layer).save(out / "guild_layer.png")
        Image.fromarray((shade * 255).astype(np.uint8)).save(out / "shadow_layer.png")
        view = (box[0] - 24, box[1] - 24, box[2] + 24, box[3] + 24)
        sheet = Image.new("RGB", ((view[2] - view[0]) * 12 + 12, (view[3] - view[1]) * 6), (0, 0, 0))
        sheet.paste(zoom(base, view), (0, 0))
        sheet.paste(zoom(result, view), ((view[2] - view[0]) * 6 + 12, 0))
        sheet.save(out / "before_after.png")
        changed = np.argwhere(np.any(np.asarray(base) != np.asarray(result), axis=2))
        records.append(dict(world=world, map=f"{stem}.odm", town=town, target=target,
                            directory=str(out.relative_to(HERE)), x2_size=list(size), box=list(box),
                            reference_colour=reference, reference_bmodels=[m["index"] for m in used],
                            changed_pixels=int(len(changed)),
                            changed_bounds=[int(changed[:, 1].min()), int(changed[:, 0].min()),
                                            int(changed[:, 1].max()) + 1, int(changed[:, 0].max()) + 1],
                            guild_bmodels=[m["index"] for m in guild], odm_sha256=sha(odm_path),
                            previous=prior, outputs={"x2.png": sha(out / "x2.png")}))
        print(stem, "box", box, "changed", len(changed), "pixels")
    if records:
        (HERE / "overlay.json").write_text(json.dumps(dict(style=STYLE, records=records), indent=2) + "\n")
        if len(records) == len(MAPS):
            write_publication(records)


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def write_publication(records):
    """The records publish.py reads: exports, scope, per-map sources, validation (the visual review is written
    after looking at the sheets: review.py)."""
    exports = []
    checks = []
    for record in records:
        out = HERE / record["directory"]
        # The overlay is drawn at x2 directly: the composite is its own master.
        Image.open(out / "x2.png").save(out / "master.png")
        save(out / "sources.json", dict(previous=record["previous"], odm=f"assets_dev/worlds/{record['world']}/maps/"
                                        f"{record['map']}", odm_sha256=record["odm_sha256"],
                                        guild_bmodels=record["guild_bmodels"]))
        exports.append(dict(target=record["target"], world=record["world"], map=record["map"],
                            directory=record["directory"], x2_size=record["x2_size"],
                            outputs={"x2.png": sha(out / "x2.png"), "master.png": sha(out / "master.png")}))
        before = np.asarray(Image.open(record["previous"]["artifact"]).convert("RGB"))
        with Image.open(out / "x2.png") as image:
            after = np.asarray(image.convert("RGB"))
            png = image.format == "PNG"
        x0, y0, x1, y1 = record["box"]
        outside = np.ones(before.shape[:2], bool)
        outside[y0:y1, x0:x1] = False
        odm = ROOT / "assets_dev/worlds" / record["world"] / "maps" / record["map"]
        installed = ROOT / record["previous"]["runtime_output_path"]
        checks.append(dict(target=record["target"], png=png, size=list(after.shape[1::-1]) == record["x2_size"],
                           previous_is_accepted=sha(record["previous"]["artifact"]) == record["previous"]["sha256"],
                           runtime_is_accepted=sha(installed) == record["previous"]["sha256"],
                           unchanged_outside_box=bool((before[outside] == after[outside]).all()),
                           changed_pixels=int(np.any(before != after, axis=2).sum()),
                           odm_current=sha(odm) == record["odm_sha256"]))
    scope = dict(records=[dict(world=r["world"], map=r["map"], name=r["town"], target=r["target"],
                               directory=r["directory"], x2_size=r["x2_size"]) for r in records],
                 count=len(records), worlds={"mm6": 0, "mm7": 2, "mm8": 1},
                 exclusions="Only the three MM7/MM8 maps with an Arcane guild; every other minimap is unchanged.")
    save(HERE / "scope.json", scope)
    save(HERE / "exports.json", dict(count=len(exports), expected=len(MAPS), records=exports))
    passed = all(all(v for k, v in c.items() if k not in ("target", "changed_pixels")) and c["changed_pixels"] > 0
                 for c in checks)
    save(HERE / "validation.json", dict(result="PASS" if passed else "FAIL", count=len(checks),
                                        exports_sha256=sha(HERE / "exports.json"), checks=checks))
    print("validation", "PASS" if passed else "FAIL")


def calibrate(models, reference, base, size, out, stem):
    """The reference BModels drawn over themselves: native | drawn over native, for a style check."""
    panels = []
    for model in models[:STYLE["calibration_models"]]:
        zs = [v["z"] if isinstance(v, dict) else v[2] for v in model["vertices"]]
        box = site_box([model], size, 10)
        rgb, alpha, shade = draw([model], reference, box, size, min(zs))
        drawn = composite(base, box, rgb, alpha, shade)
        panels.append((zoom(base, box), zoom(drawn, box), model["name"]))
    width = max(a.width for a, _, _ in panels) * 2 + 12
    sheet = Image.new("RGB", (width, sum(a.height + 18 for a, _, _ in panels)), (24, 24, 24))
    y = 0
    for a, b, name in panels:
        ImageDraw.Draw(sheet).text((2, y + 2), name, fill=(255, 255, 255))
        sheet.paste(a, (0, y + 16))
        sheet.paste(b, (a.width + 12, y + 16))
        y += a.height + 18
    sheet.save(out / "calibration.png")
    print(stem, "calibration", out / "calibration.png")


if __name__ == "__main__":
    main()
