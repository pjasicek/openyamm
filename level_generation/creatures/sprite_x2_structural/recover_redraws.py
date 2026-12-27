#!/usr/bin/env python3
"""Cut the MM7/MM8 redraws whose PNGs are gone out of their raw image-generation sheets again.

    python recover_redraws.py OUTPUT

The projects' registration.json names, for every frame, its sheet (SHA-256 or batch), rectangle, scale and offset at 2x.
The sheets are found by content in Codex's generated_images folders. Writes OUTPUT/<family>/manifest.json with one
picture per frame, in the form restore_x2.py reads, and names the folders in redraws_mm7_mm8.json.
"""
import collections, hashlib, json, multiprocessing as mp, os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[3]
NATIVE = R / "assets_dev/engine/original_sprites/atlases"
CREATURES = R / "level_generation/creatures"
LIST = Path(__file__).with_name("redraws_mm7_mm8.json")
SHEETS = {}


def sheets():
    files = [os.path.join(d, n) for home in Path.home().glob(".codex*") for d, _, names in os.walk(home / "generated_images")
             for n in names if n.endswith(".png")]
    def digest(path):
        with open(path, "rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest(), path
    with ThreadPoolExecutor(8) as pool:
        return dict(pool.map(digest, files))


def read(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def batch_sheet(folder, batch):
    "The selected raw sheet of a batch, for registrations that do not name it."
    entry = read(folder / "generation.json").get("batches", {}).get(batch, {})
    chosen = Path(entry.get("selected", "-")).name
    raws = [a["raw"] for a in entry.get("attempts", []) if isinstance(a.get("raw"), dict)] + [entry.get("raw")]
    for raw in raws:
        if isinstance(raw, dict) and (raw is entry.get("raw") or Path(raw["path"]).name == chosen):
            return raw["sha256"]
    return None


def records(family, wanted):
    "frame -> (sheet, rect, scale, offset); the project with the most sheets first, others fill its gaps."
    folders = list(CREATURES.glob(f"mm8_packed_outline_collection_20261002/families/mm[78]_{family}"))
    for project in CREATURES.glob(f"mm7_mm8_packed_outline/*/mm[78]_{family}"):
        folders += [project, *(p.parent for p in project.glob("*/registration.json") if "partial" not in str(p))]
    best = {}
    options = []
    for folder in dict.fromkeys(folders):
        found = {}
        for name, r in read(folder / "registration.json").items():
            name = name.lower()
            scale = isinstance(r, dict) and (r.get("scale") or r.get("scale_to_2x"))
            if name not in wanted or not scale or not r.get("raw_rect") or "video" in str(r.get("sampling_kind", "")):
                continue
            sheet = r.get("raw_sha256") or batch_sheet(folder, r.get("batch"))
            if sheet in SHEETS and r.get("raw_size") in (None, list(Image.open(SHEETS[sheet]).size)):
                found[name] = sheet, r["raw_rect"], scale, r["translate"]
        options.append(found)
    for found in sorted(options, key=len, reverse=True):
        for name, record in found.items():
            best.setdefault(name, record)
    return best


def recover(job):
    family, out = job
    wanted = set(json.loads((NATIVE / family / "manifest.json").read_text())["frames"])
    found = records(family, wanted)
    by_sheet = collections.defaultdict(list)
    for name, record in found.items():
        by_sheet[record[0]].append((name, *record[1:]))
    target = out / family
    target.mkdir(parents=True, exist_ok=True)
    pages, frames = [], {}
    for sheet, items in by_sheet.items():
        image = np.asarray(Image.open(SHEETS[sheet]).convert("RGBA"))
        _, labels, stats, _ = cv2.connectedComponentsWithStats((image[..., 3] > 8).astype(np.uint8), connectivity=8)
        for name, rect, scale, offset in items:
            x0, y0, x1, y1 = (int(round(v)) for v in rect)
            x0, y0 = max(x0, 0), max(y0, 0)
            crop, part = image[y0:y1, x0:x1].copy(), labels[y0:y1, x0:x1]
            # neighbours on the sheet reach into the rectangle: keep the bodies that mostly lie inside it
            inside = np.bincount(part.ravel(), minlength=len(stats))
            keep = inside * 2 >= stats[:, cv2.CC_STAT_AREA]
            keep[0] = True
            crop[~keep[part]] = 0
            Image.fromarray(crop).save(target / f"{name}.png", compress_level=1)
            h, w = crop.shape[:2]
            frames[name] = {"page": len(pages), "atlas_xywh": [0, 0, w, h], "draw_size_px": [w * scale, h * scale],
                            "crop_origin_px": [offset[0] + (x0 - rect[0]) * scale, offset[1] + (y0 - rect[1]) * scale]}
            pages.append({"base": f"{name}.png", "size": [w, h]})
    (target / "manifest.json").write_text(json.dumps({"pixels_per_logical_pixel": 2, "pages": pages, "frames": frames}))
    return family, len(frames), len(wanted), len(by_sheet), sorted(wanted - set(frames))


def main():
    out = Path(sys.argv[1]).resolve()
    known = json.loads(LIST.read_text())
    lost = [p.name for p in sorted(NATIVE.iterdir()) if not p.name.startswith("mm6") and (
        p.name not in known or str(out) in str(R / known[p.name]))]
    cache = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    SHEETS.update(json.loads(cache.read_text()) if cache else sheets())
    with mp.get_context("fork").Pool(8) as pool:
        for family, got, wanted, count, missing in pool.imap(recover, [(f, out) for f in lost]):
            print(family, f"{got}/{wanted} frames from {count} sheets", missing[:12], flush=True)
            if got:
                known[family] = str((out / family).relative_to(R))
    LIST.write_text(json.dumps(dict(sorted(known.items())), indent=1) + "\n")


if __name__ == "__main__":
    main()
