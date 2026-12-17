"""Lane L1: select a Codex draft for a prop view, resize it to the brief's canvas and flatten its background to
exactly #808080 (the draft's grey drifts by a few levels). The background is estimated by a heavy blur of the
image with the object masked out; the difference to 128 is removed everywhere, then near-background pixels are
set to 128 exactly.
    l1_flat_bg_select.py <draft.png> <out.png> <width> <height> [--record generation_runs.json --run-id ID --why TEXT]
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("draft")
ap.add_argument("out")
ap.add_argument("width", type=int)
ap.add_argument("height", type=int)
ap.add_argument("--record")
ap.add_argument("--run-id")
ap.add_argument("--why", default="")
a = ap.parse_args()

im = np.array(Image.open(a.draft).convert("RGB").resize((a.width, a.height), Image.LANCZOS)).astype(np.float32)
grey = im.mean(axis=2)
# first guess of the background: the border median; the object = pixels far from it or saturated
bg0 = np.median(np.concatenate([grey[:8].ravel(), grey[-8:].ravel(), grey[:, :8].ravel(), grey[:, -8:].ravel()]))
sat = im.max(axis=2) - im.min(axis=2)
obj = (np.abs(grey - bg0) > 10) | (sat > 12)
obj = ndimage.binary_dilation(obj, iterations=12)
# background field: normalised blur of the known background
w = (~obj).astype(np.float32)
sig = max(a.width, a.height) / 24
num = ndimage.gaussian_filter(grey * w, sig)
den = ndimage.gaussian_filter(w, sig)
bg = np.where(den > 1e-3, num / np.maximum(den, 1e-3), bg0)
out = im - (bg - 128.0)[..., None]
obj2 = ndimage.binary_dilation(np.abs(out - 128.0).max(axis=2) > 5, iterations=2)
obj2 = ndimage.binary_opening(obj2, iterations=1) | ndimage.binary_erosion(obj, iterations=12)
near = ~obj2
out[near] = 128.0
out = out.clip(0, 255).astype(np.uint8)
Image.fromarray(out).save(a.out)
print(a.out, out.shape, "bg was", round(float(bg.min()), 1), "-", round(float(bg.max()), 1))
if a.record:
    rec_path = Path(a.record)
    rec = json.loads(rec_path.read_text())
    for r in rec.get("runs", []):
        if r.get("id") == a.run_id:
            r["selected"] = True
            r["selected_by"] = "Claude gate (lane L1)"
            r["selection_note"] = a.why
        elif r.get("selected"):
            r["selected"] = False
    rec.setdefault("claude_gate", []).append({
        "view": Path(a.out).name, "from_draft": a.draft, "why": a.why,
        "postprocess": f"LANCZOS resize to {a.width}x{a.height}; background flattened to #808080",
        "sha256": hashlib.sha256(Path(a.out).read_bytes()).hexdigest()})
    rec_path.write_text(json.dumps(rec, indent=1))
