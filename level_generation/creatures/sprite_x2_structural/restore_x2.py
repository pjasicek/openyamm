#!/usr/bin/env python3
"""x2 original monster sprites without drift; the method is in README.md beside this file.

    python restore_x2.py OUTPUT [family ...] [--jobs N]

Reads the packed native sprites (assets_dev/engine/original_sprites) and the archived x2 redraws, writes per family
OUTPUT/mount/engine/original_sprites/atlases/<family> (an indexed x2 atlas the game loads as it is; try it with
run_game.sh --extra-mount OUTPUT/mount), OUTPUT/review/<family>.png and OUTPUT/report/<family>.json.
Needs numpy, scipy and opencv.
"""
import argparse, json, multiprocessing as mp, os, signal, subprocess, sys, tempfile, time, traceback
from pathlib import Path
import cv2, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
R = Path(__file__).resolve().parents[3]
NATIVE = R / "assets_dev/engine/original_sprites/atlases"
REDRAWS = R / "assets_legacy/sprites_new_mm6_20261015"                      # MM6
OTHERS = json.loads(Path(__file__).with_name("redraws_mm7_mm8.json").read_text())   # MM7, MM8: family -> project
COOKER = R / "build/game/openyamm_sprite_atlas_cook"
MARGIN = 10                     # native pixels round the canvas, so nothing works at a border
cv2.setNumThreads(1)


# ---------------------------------------------------------------- small image helpers (colours are premultiplied)
def blur(x, s):
    return cv2.GaussianBlur(x, (0, 0), s, borderType=cv2.BORDER_CONSTANT)

def inner_blur(c, a, s):
    "Blur of c (premultiplied by a) that never mixes in the background."
    d = np.maximum(blur(a, s), 1e-3)
    return blur(c, s) / (d[..., None] if c.ndim == 3 else d)

def up(x):
    return cv2.resize(x, (x.shape[1] * 2, x.shape[0] * 2), interpolation=cv2.INTER_CUBIC)

def double(x):
    return np.repeat(np.repeat(x, 2, 0), 2, 1)

def half(x):
    return (x[::2, ::2] + x[1::2, ::2] + x[::2, 1::2] + x[1::2, 1::2]) / 4

def warp(x, u):
    h, w = u.shape[:2]
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(x, gx + u[..., 0], gy + u[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


# ---------------------------------------------------------------- sources
def redraw_folder(name):
    return R / OTHERS[name] if name in OTHERS else REDRAWS / name

class Family:
    def __init__(self, name):
        self.name = name
        self.manifest = json.loads((NATIVE / name / "manifest.json").read_text())
        self.folder = redraw_folder(name)
        self.redraw = json.loads((self.folder / "manifest.json").read_text())
        canvas = self.redraw.get("logical_canvas", self.manifest["logical_canvas"])
        self.redraw_pivot = self.redraw.get("logical_pivot", [canvas[0] / 2, canvas[1]])
        self.W, self.H = (int(np.ceil(v)) + 2 * MARGIN for v in self.manifest["logical_canvas"])
        self.variants = [int(v) for v in self.manifest["variants"]]
        self.palettes = {v: np.frombuffer((NATIVE / name / self.manifest["variants"][str(v)]["lookup"]).read_bytes(),
                                          np.uint8).reshape(256, 4)[:, :3] for v in self.variants}
        variants = self.redraw.get("variants")
        bases = [int(k) for k, v in variants.items() if str(k).isdigit() and isinstance(v, dict)
                 and v.get("exact_base_bypass")] if isinstance(variants, dict) else []
        self.base = next((v for v in bases if v in self.variants), self.variants[0])
        with tempfile.TemporaryDirectory() as t:
            subprocess.run([COOKER, "--indices", NATIVE / name, t], check=True, stdout=subprocess.DEVNULL)
            self.pages = [np.fromfile(Path(t) / f"page-{i}.r8", np.uint8).reshape(p["size"][1], p["size"][0])
                          for i, p in enumerate(self.manifest["pages"])]
        self.redraw_pages = {}
        # Names sharing one stored drawing are restored once.
        self.alias, first = {}, {}
        for n, f in sorted(self.manifest["frames"].items()):
            key = (f["page"], *f["atlas_xywh"])
            self.alias[n] = first.setdefault(key, n)
        self.frames = sorted(set(self.alias.values()))
        self.index = {n: self._native(n) for n in self.frames}

    def _origin(self, n):
        "Whole native pixels, and the half pixel a frame narrower by an odd number stands off the grid."
        x, y = self.manifest["frames"][n]["crop_origin_px"]
        return int(np.floor(x)) + MARGIN, int(np.floor(y)) + MARGIN, x - np.floor(x), y - np.floor(y)

    def _native(self, n):
        f = self.manifest["frames"][n]
        x, y, w, h = f["atlas_xywh"]
        ox, oy, _, _ = self._origin(n)
        out = np.zeros((self.H, self.W), np.uint8)
        out[oy:oy + h, ox:ox + w] = self.pages[f["page"]][y:y + h, x:x + w]
        return out

    def native(self, n, variant=None):
        ix = self.index[n]
        a = (ix > 0).astype(np.float32)
        return np.dstack([self.palettes[variant or self.base].astype(np.float32)[ix] / 255 * a[..., None], a])

    def redrawn(self, n):
        f, p = self.redraw["frames"][n], self.redraw["frames"][n]["page"]
        if p not in self.redraw_pages:
            self.redraw_pages[p] = Image.open(self.folder / self.redraw["pages"][p]["base"]).convert("RGBA")
        x, y, w, h = f["atlas_xywh"]
        a = np.asarray(self.redraw_pages[p].crop((x, y, x + w, y + h)), np.float32) / 255
        a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
        dw, dh = f.get("draw_size_px", [w, h])
        # The two canvases share their pivot; this frame's own grid may stand half a pixel off.
        _, _, fx, fy = self._origin(n)
        px = 2 * (self.manifest["logical_pivot"][0] - self.redraw_pivot[0] + MARGIN - fx)
        py = 2 * (self.manifest["logical_pivot"][1] - self.redraw_pivot[1] + MARGIN - fy)
        ox, oy = f["crop_origin_px"][0] + px, f["crop_origin_px"][1] + py
        m = np.float32([[w / dw, 0, -ox * w / dw], [0, h / dh, -oy * h / dh]])
        return cv2.warpAffine(a, m, (2 * self.W, 2 * self.H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)

    def sequences(self):
        "Each action and view in playing order, every drawing in the first sequence that shows it."
        out, seen = [], set()
        if self.name in OTHERS:         # <creature and action><step letter><view digit>
            groups = {}
            for n in self.frames:
                groups.setdefault((n[:-2], n[-1]), []).append(n)
            return list(groups.values())
        for action in self.redraw.get("animations", {}).values():
            for frames in action["views"].values():
                s = []
                for f in frames:
                    n = self.alias.get(f["frame"])
                    if n and n not in s and n not in seen:
                        s.append(n)
                seen.update(s)
                if s:
                    out.append(s)
        return out + [[n] for n in self.frames if n not in seen]


# ---------------------------------------------------------------- matching
def features(x):
    "Shape, hue and local contrast: what a native frame and its differently lit redraw have in common."
    c, a = x[..., :3], x[..., 3]
    col = c / np.maximum(a, 1e-3)[..., None] * (a > .05)[..., None]
    s = col.sum(2) + .12
    light = np.sqrt(np.maximum(col.mean(2), 0)) * a
    out = [1.5 * blur(a, .7), 4 * blur((col[..., 1] - col[..., 0]) / s * a, .7), 3 * blur((col[..., 1] - col[..., 2]) / s * a, .7)]
    for k in (3, 7):
        m = inner_blur(light, a, k)
        v = np.sqrt(np.maximum(inner_blur(light * light / np.maximum(a, 1e-3), a, k) - m * m, 0)) + .03
        out.append(.45 * blur(((light - m * a) / v * (a > .5)).astype(np.float32), .6))
    return np.dstack(out).astype(np.float32)

def register(target, source):
    "Dense motion u at native size with target(p) ~ source(p + u(p)); returns u and the moved source."
    H, W = target.shape[:2]
    e = (np.abs(target).sum(2) + np.abs(source).sum(2)) > .05
    ys, xs = np.nonzero(e.any(1))[0], np.nonzero(e.any(0))[0]
    y0, y1, x0, x1 = max(ys[0] - 12, 0), min(ys[-1] + 13, H), max(xs[0] - 12, 0), min(xs[-1] + 13, W)
    fn, fr = target[y0:y1, x0:x1], source[y0:y1, x0:x1]
    # the whole figure first
    small = [cv2.resize(f, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA) for f in (fn, fr)]
    dx, dy = min((((small[0] - np.roll(small[1], (-j, -i), (0, 1))) ** 2).sum(), i * 4, j * 4)
                 for j in range(-6, 7) for i in range(-9, 10))[1:]
    h, w = fn.shape[:2]
    u = np.empty((h, w, 2), np.float32)
    u[...] = (dx, dy)
    for f, smooth, steps in ((.25, 2.2, 60), (.5, 2.0, 60), (1, 1.8, 24), (1, 1.2, 16)):
        a, b = (fn, fr) if f == 1 else (cv2.resize(z, None, fx=f, fy=f, interpolation=cv2.INTER_AREA) for z in (fn, fr))
        v = cv2.resize(u, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR) * f
        norm = np.maximum(blur(np.ones(v.shape[:2], np.float32), smooth), 1e-3)[..., None]
        ax, ay = cv2.Sobel(a, -1, 1, 0, ksize=3), cv2.Sobel(a, -1, 0, 1, ksize=3)
        for _ in range(steps):
            q = warp(b, v)
            r = a - q
            gx, gy = (cv2.Sobel(q, -1, 1, 0, ksize=3) + ax) / 16, (cv2.Sobel(q, -1, 0, 1, ksize=3) + ay) / 16
            A, B, C = blur((gx * gx).sum(2), 1.6) + .004, blur((gx * gy).sum(2), 1.6), blur((gy * gy).sum(2), 1.6) + .004
            P, Q = blur((gx * r).sum(2), 1.6), blur((gy * r).sum(2), 1.6)
            D = A * C - B * B
            s = np.dstack([(C * P - B * Q) / D, (A * Q - B * P) / D])
            s *= np.minimum(1, 1 / np.maximum(np.linalg.norm(s, axis=2, keepdims=True), 1e-6))
            v = blur(v + s.astype(np.float32), smooth) / norm
        u = cv2.resize(v, (w, h), interpolation=cv2.INTER_LINEAR) / f
    out = np.empty((H, W, 2), np.float32)
    out[...] = (dx, dy)
    out[y0:y1, x0:x1] = u
    return out, warp(source, out)

def misfit(a, b, s):
    return np.sqrt(blur(((a - b) ** 2).sum(2), s))

def motion_trust(target, moved, u):
    "Native against native: a strict match, and no folds (a fold is something hidden, not motion)."
    bend = sum(np.abs(np.gradient(u[..., i], axis=j)) for i in (0, 1) for j in (0, 1)).astype(np.float32)
    return (np.clip(1.7 - misfit(target, moved, 1.6) / .42, 0, 1) * np.clip(1.8 - blur(bend, 1.5) / .5, 0, 1)).astype(np.float32)


# ---------------------------------------------------------------- one family
class Restorer:
    def __init__(self, family):
        self.f, self.own, self.maps, self.shares, self.steps = family, {}, {}, {}, []
        self.figure = {n: double(family.index[n] > 0) for n in family.frames}
        for n in family.frames:
            target = features(family.native(n))
            if n not in family.redraw["frames"]:        # a few MM7/MM8 frames never got one
                empty = np.zeros((2 * family.H, 2 * family.W, 4), np.float32)
                self.own[n] = empty, np.zeros((family.H, family.W, 2), np.float32), target, empty[::2, ::2, 3].copy()
                continue
            redraw = family.redrawn(n)
            u, moved = register(target, features(half(redraw)))
            self.own[n] = redraw, u, target, np.clip(1.6 - misfit(target, moved, 2.0) / .55, 0, 1).astype(np.float32)

    def detail(self, n, motion=None):
        "Log brightness of the redraw of n against its own surroundings, moved by motion; and how far to trust it."
        redraw, u, _, trust = self.own[n]
        total = u if motion is None else (motion + warp(u, motion)).astype(np.float32)
        w = warp(redraw, up(total) * 2)
        a = w[..., 3]
        light = np.sqrt(np.maximum((w[..., :3] / np.maximum(a, .05)[..., None]).mean(2), 0))
        d = (light + .05) / (inner_blur(light * a, a, 2.0) + .05)
        inside = np.clip(blur((a > .6).astype(np.float32), 1.5) * 2 - 1, 0, 1)
        return np.log(np.clip(d, .58, 1.8)), inside * np.clip(up(trust if motion is None else warp(trust, motion)), 0, 1)

    def donor(self, n):
        "For an action without any redraw: the drawing of the same view in another action that fits n best."
        def fit(m):
            u, moved = register(self.own[n][2], self.own[m][2])
            return motion_trust(self.own[n][2], moved, u)[self.f.index[n] > 0].mean()
        have = [m for m in self.f.frames if m in self.f.redraw["frames"]]
        near = min(abs(int(m[-1]) - int(n[-1])) for m in have)      # the same view, or else the next one
        others = {}
        for m in have:
            if abs(int(m[-1]) - int(n[-1])) == near:
                others.setdefault((m[:-2], m[-1]), m)
        return max(others.values(), key=fit)

    def chain(self, sequence):
        key = len(sequence) // 2 if len(sequence) < 6 else 2
        drawn = [i for i, n in enumerate(sequence) if n in self.f.redraw["frames"]]
        start = []
        if drawn:
            key = min(drawn, key=lambda i: abs(i - key))
            master = sequence[key]
            self.maps[master] = self.detail(master)
            self.shares[master] = [1., 0., 0.]
        else:
            master = self.donor(sequence[key])
            self.maps.setdefault(master, self.detail(master))
            start = [master]
        for path in (start + sequence[key::-1], start + sequence[key:]):
            motion = trust = None
            for p, n in zip(path, path[1:]):
                target = self.own[n][2]
                step, moved = register(target, self.own[p][2])
                self.steps.append((n, p, step, moved))
                t = motion_trust(target, moved, step)
                motion = step if motion is None else (step + warp(motion, step)).astype(np.float32)
                trust = t if trust is None else t * warp(trust, step)
                d, dt = self.detail(master, motion)
                big = up(step) * 2
                sources = [(d, dt * np.clip(up(trust), 0, 1)),
                           (warp(self.maps[p][0], big), warp(self.maps[p][1], big) * np.clip(up(t), 0, 1)), self.detail(n)]
                total, left, share = np.zeros_like(d), np.ones_like(d), []
                for sd, st in sources:
                    w = left * blur(st, 1.0)
                    total, left = total + w * sd, left - w
                    share.append(float(w[self.figure[n]].mean()))
                self.maps[n], self.shares[n] = (total, np.clip(1 - left, 0, 1)), share

    def colours(self, n):
        "Native colours without pixel blocks, times the detail; per palette. Outline: the native one without its stairs."
        ix = self.f.index[n]
        m = double((ix > 0).astype(np.float32))
        alpha = np.clip((blur(m, 1.5) - .5) * 4.2 + .5, 0, 1)
        # Wisps, sparks and one-pixel lines are not stairs: where smoothing would drop or add a whole pixel, keep it.
        solid, native = double(half((alpha >= .5).astype(np.float32))), m > 0
        alpha[native & (solid < .5)] = 1
        alpha[~native & (solid > .5)] = 0
        d, t = self.maps[n]
        d = d * t
        out = {}
        for v in self.f.variants:
            c = double(np.sqrt(self.f.native(n, v)[..., :3]))
            base = inner_blur(c, m, 1.15)
            fine = inner_blur((c - inner_blur(c, m, 2.0) * m[..., None]).astype(np.float32), m, .6)
            # nearly white metal and fire keep their plain surface: detail there only sparkles
            calm = np.clip((.98 - base.max(2)) / .25, .12, 1)
            out[v] = np.clip(base * np.exp(d * calm)[..., None] + .35 * fine, 0, 1)     # square root of the colour
        return out, alpha

    def coherence(self, source):
        "Correlation of fine detail between neighbours after taking the native motion out: 1 sticks to the body."
        out = []
        for n, p, step, moved in self.steps:
            g = double((misfit(self.own[n][2], moved, 1.6) < .3) & (self.f.index[n] > 0))
            if g.sum() < 400:
                continue
            a, b = source(n)[g], warp(source(p), up(step) * 2)[g]
            a, b = a - a.mean(), b - b.mean()
            out.append((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-9))
        return float(np.mean(out)) if out else float("nan")

    def native_detail(self, n):
        x = self.f.native(n)
        l = np.sqrt(x[..., :3].mean(2))
        return up(np.log((l + .05) / (inner_blur(l, x[..., 3], 1.6) + .05)).astype(np.float32))


def quantise(colours, alpha, palettes):
    "One index per pixel, the best fit for all palettes at once; 0 stays transparent."
    vs = list(palettes)
    table = np.hstack([np.sqrt(palettes[v][1:] / 255.) for v in vs])
    on = alpha >= .5
    d, i = cKDTree(table).query(np.hstack([colours[v][on] for v in vs]))
    out = np.zeros(alpha.shape, np.uint8)
    out[on] = i + 1
    return out, float((d ** 2).mean() / len(vs) / 3)


def write_package(family, drawings, target):
    sys.path.insert(0, str(R / "tools"))
    from cook_original_sprites import pack
    names, frames = family.frames, {}
    boxes = {}
    for n in names:
        ys, xs = np.nonzero(drawings[n])
        boxes[n] = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    placed, pages = pack([(boxes[n][3] - boxes[n][1], boxes[n][2] - boxes[n][0]) for n in names])
    sheets = [np.zeros((h, w), np.uint8) for w, h in pages]
    for n, (page, x, y) in zip(names, placed):
        x0, y0, x1, y1 = boxes[n]
        sheets[page][y:y + y1 - y0, x:x + x1 - x0] = drawings[n][y0:y1, x0:x1]
        _, _, fx, fy = family._origin(n)
        frames[n] = {"page": page, "atlas_xywh": [x, y, x1 - x0, y1 - y0],
                     "crop_origin_px": [x0 - 2 * MARGIN + int(2 * fx), y0 - 2 * MARGIN + int(2 * fy)]}
    # An alias shares the drawing but may stand elsewhere.
    for n, first in family.alias.items():
        if n != first:
            a, b = (family.manifest["frames"][k]["crop_origin_px"] for k in (n, first))
            o = frames[first]["crop_origin_px"]
            frames[n] = dict(frames[first], crop_origin_px=[o[0] + 2 * (a[0] - b[0]), o[1] + 2 * (a[1] - b[1])])
    runtime = dict(family.manifest, pixels_per_logical_pixel=2, frames=dict(sorted(frames.items())),
                   pages=[{"size": s, "texture": f"runtime/page-{i}.oyatlas"} for i, s in enumerate(pages)])
    source = {k: v for k, v in runtime.items() if k != "texture_profile"}
    source.update(schema_version=1, pages=[{"size": s, "base": f"atlas/page-{i}.r8"} for i, s in enumerate(pages)])
    (target / "atlas").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "atlas").mkdir()
        for i, s in enumerate(sheets):
            s.tofile(t / f"atlas/page-{i}.r8")
        for v in family.manifest["variants"].values():
            for root in (t, target):
                (root / v["lookup"]).write_bytes((NATIVE / family.name / v["lookup"]).read_bytes())
        (t / "manifest.json").write_text(json.dumps(source))
        (target / "manifest.json").write_text(json.dumps(runtime, separators=(",", ":")) + "\n")
        subprocess.run([COOKER, t, target], check=True, stdout=subprocess.DEVNULL)
    return sum(w * h for w, h in pages)


def on_grey(c, a):
    return (np.clip(c ** 2 * a[..., None] + (1 - a[..., None]) * np.array([.35, .37, .4]), 0, 1) * 255).astype(np.uint8)

def review(family, colours, drawings, path):
    "Native over new, one frame in each of up to six sequences and a neighbour, cut to the figure."
    seqs = sorted(family.sequences(), key=lambda s: -len(s))[:6]
    cells = []
    for s in seqs:
        for n in dict.fromkeys((s[0], s[len(s) // 2])):
            ix = drawings[n]
            ys, xs = np.nonzero(ix)
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            old = double(np.dstack([family.native(n)]))
            old = (np.clip(old[..., :3] + (1 - old[..., 3:]) * np.array([.35, .37, .4]), 0, 1) * 255).astype(np.uint8)
            p = family.palettes[family.base][ix] / 255.
            new = on_grey(np.sqrt(p), (ix > 0) * 1.)
            tall = max(1, 420 / (y1 - y0), 1)
            pair = np.vstack([old[y0:y1, x0:x1], new[y0:y1, x0:x1]])
            cells.append(Image.fromarray(pair).resize((max(1, int(pair.shape[1] * 380 / (y1 - y0))), 760), Image.LANCZOS))
    cells = cells[:8]
    sheet = Image.new("RGB", (sum(c.width + 6 for c in cells), 760), (30, 30, 30))
    x = 0
    for c in cells:
        sheet.paste(c, (x, 0))
        x += c.width + 6
    sheet.save(path)


def restore(job):
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    name, out = job
    t0 = time.time()
    try:
        family = Family(name)
        r = Restorer(family)
        seqs = family.sequences()
        for s in seqs:
            r.chain(s)
        colours, drawings, errors, shift, overlap = {}, {}, [], 0., 1.
        ys, xs = np.mgrid[:family.H, :family.W]
        for n in family.frames:
            colours[n], alpha = r.colours(n)
            drawings[n], e = quantise(colours[n], alpha, family.palettes)
            errors.append(e)
            m, a = (family.index[n] > 0) * 1., half((drawings[n] > 0) * 1.)
            c = [np.array([(xs * z).sum(), (ys * z).sum()]) / z.sum() for z in (m, a)]
            shift = max(shift, float(np.abs(c[0] - c[1]).max()))
            overlap = min(overlap, float(((a > .5) & (m > 0)).sum() / ((a > .5) | (m > 0)).sum()))
        moving = [s for s in seqs if len(s) > 1]
        redraw = {n: r.detail(n)[0] for n in family.frames}
        family_missing = [n for n in family.frames if n not in family.redraw["frames"]]
        target = out / "mount/engine/original_sprites/atlases" / name
        texels = write_package(family, drawings, target)
        size = lambda root: sum(f.stat().st_size for f in root.rglob("*") if f.is_file())
        report = {"family": name, "frames": len(family.frames), "names": len(family.alias), "tiers": len(family.variants),
                  "without_redraw": len(family_missing),
                  "centre_shift_px": round(shift, 3), "outline_overlap": round(overlap, 4),
                  "stick_native": round(r.coherence(r.native_detail), 3), "stick_redraw": round(r.coherence(redraw.get), 3),
                  "stick_new": round(r.coherence(lambda n: r.maps[n][0]), 3),
                  "trust": round(float(np.mean([r.maps[n][1][r.figure[n]].mean() for n in family.frames])), 3),
                  "worst_trust": round(min(float(r.maps[n][1][r.figure[n]].mean()) for n in family.frames), 3),
                  "tracked": round(float(np.mean([sum(r.shares[n][:2]) for s in moving for n in s] or [np.nan])), 3),
                  "palette_error": round(float(np.sqrt(np.mean(errors)) * 255), 2),
                  "bytes": size(target), "bytes_native": size(NATIVE / name), "texels": texels,
                  "opaque": int(sum((d > 0).sum() for d in drawings.values())), "seconds": round(time.time() - t0)}
        (out / "report" / f"{name}.json").write_text(json.dumps(report))
        review(family, colours, drawings, out / "review" / f"{name}.png")
        return report
    except Exception:
        return {"family": name, "failed": traceback.format_exc()}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("families", nargs="*")
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args()
    names = args.families or sorted(p.name for p in NATIVE.iterdir() if (redraw_folder(p.name) / "manifest.json").is_file())
    for folder in ("mount/engine/original_sprites/atlases", "review", "report"):
        (args.output / folder).mkdir(parents=True, exist_ok=True)
    failed = 0
    def stop(*_):
        for worker in mp.active_children():
            worker.kill()
        os._exit(1)
    with mp.get_context("fork").Pool(args.jobs, maxtasksperchild=1) as pool:
        # Set after the fork: a stopped run takes its workers along.
        for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            signal.signal(s, stop)
        for r in pool.imap_unordered(restore, [(n, args.output) for n in names]):
            failed += "failed" in r
            print(r.get("failed") and f"FAILED {r['family']}\n{r['failed']}" or json.dumps(r), flush=True)
    return failed


if __name__ == "__main__":
    sys.exit(main())
