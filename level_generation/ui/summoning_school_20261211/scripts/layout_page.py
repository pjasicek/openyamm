"""Places the eleven Summoning pictures on the spellbook page so the gaps between them are even.

Each page is a grid of two columns and three rows (the medallion takes the left page's first cell), filled in
reading order, so the page reads Novice to Grandmaster. Each picture is sized to the same weight (between its painted
area and its content box, so the thin arrow is not blown up), then moved at most TETHER from its cell's centre by
simulated annealing. The score wants every clearance large, the smallest most (clearance to the other pictures'
painted shapes and to the page's own ink: frame, corner ornaments, medallion, page edges, measured on the clean
page), and the empty patches of parchment small. The user found the Fire page's slots left free spots while some
pictures crowded each other, and a clearance-only score still left empty patches. AREA is about 28 % above the mean
painted area the pictures had in the Fire page's boxes (6400). Writes layout.json (centre x, y and width, height in
640 x 480 book units) for build_page.py, and previews/layout_check.png.

python3 -I layout_page.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

STUDY = Path(__file__).resolve().parents[1]
MASTERS = STUDY / "masters"
CELL = 2  # book units per grid cell (the grid is 320 x 240)
AREA = 8200  # painted book units squared per picture
ROUNDS = 4000
SEED = 7
GAP_SHARE = 0.04  # the emptiest share of free parchment cells that measures the empty gap
GAP_WEIGHT = 1.0  # book units of smallest clearance worth one book unit less empty gap
TETHER = 40  # book units a picture may move from its grid cell's centre


# The parchment of each page in book units (x from, x to), and its top and bottom: pictures stay inside, off the
# page edges, the fold and the tabs column.
PAGES = ((40, 306), (334, 588))
TOP, BOTTOM = 14, 462


def grid_starts():
    """Each page is a grid of two columns and three rows; the medallion takes the left page's first cell. Spells
    fill the rest in reading order (left page, then right; rows top to bottom), so the page reads Novice to
    Grandmaster."""
    cells = []
    for left, right in PAGES:
        for row in range(3):
            for column in range(2):
                cells.append((left + (right - left) * (1 + 2 * column) / 4, TOP + (BOTTOM - TOP) * (1 + 2 * row) / 6))
    return cells[1:]


def obstacles():
    page = Image.open(STUDY / "mockup" / "page_summoning.webp").convert("RGB").resize((320, 240), Image.LANCZOS)
    lum = np.asarray(page).astype(np.float64) @ np.array([0.299, 0.587, 0.114])
    local = ndimage.median_filter(lum, size=25)
    ink = ndimage.binary_opening(lum < local - 18, iterations=1)
    parchment = np.zeros_like(ink)
    for left, right in PAGES:
        parchment[TOP // CELL:BOTTOM // CELL, left // CELL:right // CELL] = True
    # The medallion and its banner, whole (their own ink is too even in tone to show as contrast).
    yy, xx = np.mgrid[0:ink.shape[0], 0:ink.shape[1]]
    medallion = (xx * CELL - 112.5) ** 2 + (yy * CELL - 93) ** 2 < 55 ** 2
    return ink | ~parchment | medallion


def picture_mask(stem, width_units):
    alpha = Image.open(MASTERS / f"{stem}.png").getchannel("A")
    height_units = width_units * alpha.height / alpha.width
    size = (max(1, round(width_units / CELL)), max(1, round(height_units / CELL)))
    return np.asarray(alpha.resize(size, Image.LANCZOS)) > 60, height_units


def painted_fraction(stem):
    """The share of the canvas a picture weighs: between its painted area and the box around it, so a thin picture
    (the arrow) is not blown up to match a solid one."""
    alpha = np.asarray(Image.open(MASTERS / f"{stem}.png").getchannel("A")) > 60
    ys, xs = np.nonzero(alpha)
    box = (xs.max() - xs.min()) * (ys.max() - ys.min()) / alpha.size
    return (alpha.mean() * box) ** 0.5, alpha.shape[1] / alpha.shape[0]


def stamp(grid, mask, cx, cy):
    """ORs mask centred at (cx, cy) cells into grid; returns False if it leaves the grid."""
    h, w = mask.shape
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    if x0 < 0 or y0 < 0 or x0 + w > grid.shape[1] or y0 + h > grid.shape[0]:
        return False
    grid[y0:y0 + h, x0:x0 + w] |= mask
    return True


def clearances(masks, positions, ink):
    """Per picture: the distance (book units) from its painted shape to the nearest ink or other picture."""
    out = []
    for index, (mask, (cx, cy)) in enumerate(zip(masks, positions)):
        others = ink.copy()
        for other, (ox, oy) in enumerate(positions):
            if other != index and not stamp(others, masks[other], ox, oy):
                return None
        own = np.zeros_like(ink)
        if not stamp(own, mask, cx, cy):
            return None
        distance = ndimage.distance_transform_edt(~others)
        overlap = int((own & others).sum())
        out.append(-overlap * 0.5 if overlap else float(distance[own].min()) * CELL)
    return out


def empty_gap(masks, positions, ink):
    """The size of the largest empty patches of parchment: the mean distance (book units) to the nearest picture or
    ink over the emptiest GAP_SHARE of the free cells (about the radius of the biggest empty disc)."""
    filled = ink.copy()
    for mask, (cx, cy) in zip(masks, positions):
        stamp(filled, mask, cx, cy)
    distance = ndimage.distance_transform_edt(~filled)[~filled]
    count = max(1, int(distance.size * GAP_SHARE))
    return float(np.partition(distance, -count)[-count:].mean()) * CELL


def score(values, gap):
    """A soft minimum of the clearances (an overlap is a negative clearance), less GAP_WEIGHT times the empty gap:
    pictures keep apart from each other and still fill the page."""
    soft_min = -5.0 * np.log(sum(np.exp(-value / 5.0) for value in values))
    return soft_min - GAP_WEIGHT * gap


def evaluate(masks, positions, ink):
    values = clearances(masks, positions, ink)
    if not values:
        return None, None, None
    gap = empty_gap(masks, positions, ink)
    return score(values, gap), values, gap


def optimise(stems, starts, area, ink, rng, rounds=900):
    widths = []
    masks = []
    for stem in stems:
        fraction, aspect = painted_fraction(stem)
        width = (area / fraction * aspect) ** 0.5
        mask, _ = picture_mask(stem, width)
        widths.append(width)
        masks.append(mask)
    homes = [(x / CELL, y / CELL) for x, y in starts]
    positions = list(homes)
    current_score, current, gap = evaluate(masks, positions, ink)
    best = (current_score, positions, current, gap)
    # Simulated annealing: early on a worse layout is sometimes kept, so the pictures can get past each other. Each
    # picture stays within TETHER of its cell, so the reading order holds.
    for round_index in range(rounds):
        progress = round_index / rounds
        temperature = 3.0 * (1 - progress) ** 3 + 1e-3
        step = 6.0 * (1 - progress) + 1.0
        index = rng.integers(len(positions))
        dx, dy = rng.normal(0, step, 2)
        moved = (positions[index][0] + dx, positions[index][1] + dy)
        if np.hypot(moved[0] - homes[index][0], moved[1] - homes[index][1]) * CELL > TETHER:
            continue
        trial = list(positions)
        trial[index] = moved
        trial_score, values, trial_gap = evaluate(masks, trial, ink)
        if values is None:
            continue
        if trial_score > current_score or rng.random() < np.exp((trial_score - current_score) / temperature):
            positions, current, current_score, gap = trial, values, trial_score, trial_gap
            if current_score > best[0]:
                best = (current_score, positions, current, gap)
    return best[1], widths, best[2], best[3]


def main():
    stems = [path.stem for path in sorted(MASTERS.glob("sm_*.png"))]
    ink = obstacles()
    rng = np.random.default_rng(SEED)
    positions, widths, values, gap = optimise(stems, grid_starts(), AREA, ink, rng, rounds=ROUNDS)
    print(f"clearance: smallest {min(values):.1f}, mean {np.mean(values):.1f}, largest {max(values):.1f}; "
          f"empty gap {gap:.1f}")
    layout = {}
    for stem, (cx, cy), width, value in zip(stems, positions, widths, values):
        _, height = picture_mask(stem, width)
        layout[stem] = {"x": round(cx * CELL, 1), "y": round(cy * CELL, 1), "w": round(width, 1),
                        "h": round(height, 1), "clearance": round(value, 1)}
    (STUDY / "layout.json").write_text(json.dumps(layout, indent=1))
    preview = Image.open(STUDY / "mockup" / "page_summoning.webp").convert("RGBA")
    overlay = Image.new("RGBA", preview.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    tint = np.zeros((240, 320, 4), dtype=np.uint8)
    tint[ink] = (255, 0, 0, 70)
    overlay.alpha_composite(Image.fromarray(tint).resize(preview.size, Image.NEAREST))
    for stem, item in layout.items():
        image = Image.open(MASTERS / f"{stem}.png").convert("RGBA").resize(
            (round(item["w"] * 2), round(item["h"] * 2)), Image.LANCZOS)
        corner = (round(item["x"] * 2 - image.width / 2), round(item["y"] * 2 - image.height / 2))
        preview.alpha_composite(image, corner)
        draw.text((item["x"] * 2, item["y"] * 2), f"{item['clearance']}", fill=(0, 0, 255, 255))
    preview.alpha_composite(overlay)
    preview.convert("RGB").save(STUDY / "previews" / "layout_check.png")
    print("layout.json written")


if __name__ == "__main__":
    main()
