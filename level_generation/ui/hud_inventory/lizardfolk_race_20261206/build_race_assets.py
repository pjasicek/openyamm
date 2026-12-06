"""Build the Lizardfolk playable-race icons from the artist's packs (see README.md).

    python3 -I build_race_assets.py <folder with 'lizman 1', 'lizman 2', 'lizwoman 1', 'lizwoman 2'> <output dir>

Writes, per character, x2 icons named as character_data.txt rows 79-82 expect:
  <prefix>bod, <prefix>rhd, <prefix>rhu, <prefix>rhb, <prefix>lho, <prefix>lhd, <prefix>lhu   doll layers
  <prefix>-01 .. <prefix>-56                                                                face frames (118x158)
  npc<id>                                                                                   roster portrait (126x146)
and rows.json with each body's Body X / Body Y (the table's authored values; Y is negated as the table stores it).

The doll layers follow the engine's composite (GameplayPartyOverlayRenderer): every hand layer's top-left sits on its
doll type's anchor from doll_types.txt, the body carries what never changes between the poses (tail included), and the
fingers overlay keeps MM8's finger shape (and so its width, from which the main-hand weapon anchor is taken).

Face slots the renders cannot show yet (artist re-render requested in ARTIST_BRIEF.md) get placeholder treatments:
08 poisoned tint, 09 blotches, 12 stone, 54 red flush, 35/36 the head ducking out of the frame. Image-generated
condition frames in generated/<prefix>/ replace the placeholders (CODEX_BRIEF.md).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO = Path('/home/pjasicek/github/OpenYAMM')
TABLES = REPO / 'assets_dev/engine/data_tables'
ICONS = REPO / 'assets_dev/engine/icons_x2'
W, H = 350, 756          # x2 doll panel (175x378 logical)
TW, TH = 118, 158        # x2 face frame
NW, NH = 126, 146        # x2 NPC portrait

# Placement of each pack's pose canvas on the x2 doll panel, from fit.py (best silhouette IoU against the MM8 doll):
# crop the source to box, scale, paste at (dx, dy).
SETS = [
    dict(folder='lizman 1', prefix='lzm1', doll_type=0, ref='pc01', npc=8043,
         box=(1580, 195, 2009, 1195), scale=0.6360, dx=52, dy=65,
         head=dict(cx=979, skull=168, mouth=1037, chin=1072, eye=974, axis=979)),
    dict(folder='lizman 2', prefix='lzm2', doll_type=0, ref='pc01', npc=8044,
         box=(1580, 206, 2004, 1195), scale=0.6360, dx=51, dy=72,
         head=dict(cx=978, skull=165, mouth=1045, chin=1080, eye=977, axis=980.5)),
    dict(folder='lizwoman 1', prefix='lzf1', doll_type=1, ref='pc02', npc=8045,
         box=(1548, 269, 1938, 1174), scale=0.6240, dx=45, dy=122,
         head=dict(cx=975, skull=165, mouth=1110, chin=1140, eye=1042, axis=971.2)),
    dict(folder='lizwoman 2', prefix='lzf2', doll_type=1, ref='pc02', npc=8046,
         box=(1548, 278, 1979, 1174), scale=0.6260, dx=44, dy=127,
         head=dict(cx=965, skull=160, mouth=1118, chin=1150, eye=1038, axis=970.7)),
]


def doll_anchors():
    """doll_types.txt points, logical, Y negated as CharacterDollTable stores them."""
    result = {}
    for line in (TABLES / 'doll_types.txt').read_text(encoding='utf-8').splitlines()[1:]:
        cells = line.split('\t')
        if len(cells) < 28 or not cells[0].strip().isdigit():
            continue
        v = [int(x) for x in cells[8:28]]
        point = lambda i: (v[i], -v[i + 1])
        result[int(cells[0])] = dict(right_open=point(0), right_hold=point(2), right_fingers=point(4),
                                     left_closed=point(6), left_hold=point(8), left_open=point(10))
    return result


def find_case_insensitive(folder, stem):
    for path in folder.iterdir():
        if path.stem.lower() == stem:
            return path
    raise FileNotFoundError(f'{folder}/{stem}')


def placed(path, spec):
    img = Image.open(path).convert('RGBA').crop(spec['box'])
    img = img.resize((round(img.width * spec['scale']), round(img.height * spec['scale'])), Image.LANCZOS)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    canvas.paste(img, (spec['dx'], spec['dy']), img)
    return np.array(canvas).astype(np.int16)


def changed(a, b):
    return np.abs(a - b).max(axis=2) > 12


def dilate(mask, radius):
    image = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * radius + 1))
    return np.array(image) > 0


def anchored_layer(source, mask, point):
    """source pixels on mask as an image whose top-left is the logical point."""
    out = source.copy()
    out[~mask] = 0
    image = Image.fromarray(out[point[1] * 2:, point[0] * 2:].astype(np.uint8))
    box = image.getbbox()
    return image.crop((0, 0, box[2], box[3])) if box else image


def build_doll(spec, anchors, src, out):
    poses ={name: placed(find_case_insensitive(src, name), spec) for name in ['posea', 'poseb', 'posec', 'posed']}
    a, b, c, d = poses['posea'], poses['poseb'], poses['posec'], poses['posed']
    ys, xs = np.mgrid[0:H, 0:W]
    split_x = 190
    right = dilate(changed(a, b) & (xs < split_x), 2)
    left = dilate((changed(a, b) | changed(b, c)) & (xs >= split_x), 2)
    an = anchors[spec['doll_type']]
    right &= (ys >= 2 * min(an['right_open'][1], an['right_hold'][1])) \
        & (xs >= 2 * min(an['right_open'][0], an['right_hold'][0]))
    left &= (ys >= 2 * min(an['left_open'][1], an['left_closed'][1], an['left_hold'][1])) \
        & (xs >= 2 * min(an['left_open'][0], an['left_closed'][0], an['left_hold'][0]))

    body = d.copy()
    body[right | left] = 0
    body_image = Image.fromarray(body.astype(np.uint8))
    bx0, by0, bx1, by1 = body_image.getbbox()
    bx0, by0 = bx0 - bx0 % 2, by0 - by0 % 2
    body_image.crop((bx0, by0, bx1 + bx1 % 2, by1 + by1 % 2)).save(out / f"{spec['prefix']}bod.png")

    p = spec['prefix']
    anchored_layer(a, right, an['right_open']).save(out / f'{p}rhd.png')
    anchored_layer(b, right, an['right_hold']).save(out / f'{p}rhu.png')
    anchored_layer(a, left, an['left_open']).save(out / f'{p}lho.png')
    anchored_layer(c, left, an['left_closed']).save(out / f'{p}lhd.png')
    anchored_layer(b, left, an['left_hold']).save(out / f'{p}lhu.png')

    shape = np.array(Image.open(ICONS / f"{spec['ref']}rhb.png").convert('RGBA'))[:, :, 3] > 20
    fx, fy = an['right_fingers'][0] * 2, an['right_fingers'][1] * 2
    fingers = np.zeros((shape.shape[0], shape.shape[1], 4), np.int16)
    fingers[shape] = b[fy:fy + shape.shape[0], fx:fx + shape.shape[1]][shape]
    Image.fromarray(fingers.astype(np.uint8)).save(out / f'{p}rhb.png')
    # The table's authored Body Y is negative (CharacterDollTable negates it).
    return dict(body_x=bx0 // 2, body_y=-(by0 // 2))


# head: cx centres the generation window (generated/ was made on it), axis is the face's own centre line (eye corners
# and mirror symmetry of the face, measured 2026-12-06), on which the frame and the jaw cut are centred.
# MM8's faces put the pupils on row 73-84 of 158 (pc01 75, pc02 77, pc05 74, pc10 84, pc23 80, pc15 73). A head
# fitted from eye line 77 to chin row 146 came out too wide (three reviews, 2026-12-06: bare skin edge to edge, pupils
# 56-64 px apart against MM8's 35-48, cheeks clipped by the oval), so it is scaled by HEAD_SCALE about the eye line,
# the eye line goes on row 80 and a tapered neck fills the oval below the jaw as on MM8's faces.
EYE_ROW = 80
FIT_EYE_ROW, FIT_CHIN_ROW = 77, 146
HEAD_SCALE = 0.88


def generation_window(head):
    """The first face-only window (chin near the bottom), on which the generated condition frames were made."""
    w = head['skull'] / 0.80
    h = w * TH / TW
    y1 = head['chin'] + h * 0.07
    return (round(head['cx'] - w / 2), round(y1 - h), round(head['cx'] + w / 2), round(y1))


def head_window(head):
    """The face frame's window on the 2048x2090 bust, from the head measured on frame 01 (spec['head']): the eye line
    (head['eye']) falls on EYE_ROW; the head is fitted from eye line to chin over rows 77-146 (the skull at most 92 % of
    the width), then shown at HEAD_SCALE of that size."""
    h = (head['chin'] - head['eye']) * TH / (FIT_CHIN_ROW - FIT_EYE_ROW)
    w = max(h * TW / TH, head['skull'] / 0.92) / HEAD_SCALE
    h = w * TH / TW
    y0 = head['eye'] - h * EYE_ROW / TH
    return (round(head['axis'] - w / 2), round(y0), round(head['axis'] + w / 2), round(y0 + h))


def jaw_mask(head, window):
    """Cut the shoulders: below the nose an ellipse round the jaw (its bottom just under the chin) and a neck tapering
    from the mouth to the frame's bottom stay, as on MM8's faces; above it the head keeps its own silhouette, crest
    and frill included."""
    x0, y0, x1, y1 = window
    sx, sy = TW / (x1 - x0), TH / (y1 - y0)
    centre = head['mouth'] - 1.2 * (head['chin'] - head['mouth'])   # about the nose: the cut tapers to the chin
    cx, cy = (head['axis'] - x0) * sx, (centre - y0) * sy
    a = head['skull'] * 0.5 * sx
    b = (head['chin'] - centre + 10) * sy
    mask = Image.new('L', (TW * 4, TH * 4), 0)
    draw = ImageDraw.Draw(mask)
    draw.rectangle((0, 0, TW * 4, cy * 4), fill=255)
    draw.ellipse(((cx - a) * 4, (cy - b) * 4, (cx + a) * 4, (cy + b) * 4), fill=255)
    neck = head['skull'] * 0.27 * sx
    top = (head['mouth'] - y0) * sy
    draw.polygon([((cx - neck * 1.1) * 4, top * 4), ((cx + neck * 1.1) * 4, top * 4), ((cx + neck) * 4, TH * 4),
                  ((cx - neck) * 4, TH * 4)], fill=255)
    mask = mask.resize((TW, TH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
    return np.array(mask)


def luminance(rgb):
    return rgb[:, :, 0] * 0.299 + rgb[:, :, 1] * 0.587 + rgb[:, :, 2] * 0.114


def treat(slot, frame, rng):
    """Placeholder condition looks until the artist's renders arrive."""
    rgba = frame.astype(np.float32)
    rgb = rgba[:, :, :3]
    grey = luminance(rgb)[:, :, None]
    if slot == 8:      # poisoned: sickly yellow-grey
        rgb[:] = rgb * 0.45 + grey * np.array([1.08, 1.02, 0.55]) * 0.55
    elif slot == 9:    # diseased: dark red-brown blotches
        spots = np.zeros(grey.shape[:2], np.float32)
        for _ in range(22):
            cy, cx = rng.uniform(0.22, 0.85) * TH, rng.uniform(0.2, 0.8) * TW
            r = rng.uniform(2.0, 4.5)
            yy, xx = np.mgrid[0:TH, 0:TW]
            spots = np.maximum(spots, np.exp(-((yy - cy) ** 2 + (xx - cx) ** 2) / (2 * r * r)))
        rgb[:] = rgb * (1 - 0.7 * spots[:, :, None]) + np.array([120, 40, 30]) * 0.7 * spots[:, :, None]
    elif slot == 12:   # petrified: plain grey stone
        stone = (grey - 128) * 1.15 + 128
        rgb[:] = np.clip(stone, 0, 255) * np.array([0.96, 0.97, 1.0])
    elif slot == 54:   # enraged: red flush
        rgb[:] = rgb * np.array([1.15, 0.8, 0.8]) + np.array([35, 0, 0])
    rgba[:, :, :3] = np.clip(rgb, 0, 255)
    return rgba.astype(np.uint8)


# Condition frames repainted by image generation (generated/<prefix>/face_NN.png, CODEX_BRIEF.md): the generator gets
# the artist's frame of that slot on a GEN_W x GEN_H canvas (the face window scaled to the width, centred) and repaints
# the surface only; the frame keeps the artist's silhouette and takes the colours from the generated image.
CONDITION_SLOTS = (8, 9, 11, 12, 37, 38, 39, 54)
GEN_W, GEN_H = 1024, 1536
GEN_BACKGROUND = (110, 110, 110)
HERE = Path(__file__).resolve().parent


def face_frames(src):
    frames = sorted(p for p in src.iterdir() if p.stem.lower().startswith('face_'))
    if len(frames) != 56:
        raise ValueError(f'{src}: {len(frames)} face frames, expected 56')
    return frames


def gen_box(window):
    """The generator's view: the face window widened to GEN_W:GEN_H around its centre, so the whole head shows."""
    x0, y0, x1, y1 = window
    height = (x1 - x0) * GEN_H / GEN_W
    cy = (y0 + y1) / 2
    return (x0, round(cy - height / 2), x1, round(cy - height / 2) + round(height))


def gen_layout(window):
    """Where the face window lies on the generator canvas: its top row and height."""
    x0, y0, x1, y1 = window
    scale = GEN_W / (x1 - x0)
    return scale, round((y0 - gen_box(window)[1]) * scale), round((y1 - y0) * scale)


def gen_input(path, window):
    head = Image.open(path).convert('RGBA').crop(gen_box(window)).resize((GEN_W, GEN_H), Image.LANCZOS)
    canvas = Image.new('RGBA', (GEN_W, GEN_H), GEN_BACKGROUND + (255,))
    canvas.alpha_composite(head)
    return canvas.convert('RGB')


def aligned(generated, reference):
    """Shift the generated canvas onto the input by phase correlation of the luminance (the generator may drift a
    few pixels)."""
    a = luminance(np.asarray(reference, np.float32))
    b = luminance(np.asarray(generated, np.float32))
    fa, fb = np.fft.fft2(a - a.mean()), np.fft.fft2(b - b.mean())
    cross = fa * np.conj(fb)
    peak = np.fft.ifft2(cross / (np.abs(cross) + 1e-6)).real
    dy, dx = np.unravel_index(np.argmax(peak), peak.shape)
    dy = dy - GEN_H if dy > GEN_H // 2 else dy
    dx = dx - GEN_W if dx > GEN_W // 2 else dx
    if abs(dx) > 60 or abs(dy) > 60:
        dx = dy = 0
    return np.roll(np.asarray(generated), (dy, dx), axis=(0, 1)), (dx, dy)


def generated_rgb(spec, slot, path, window):
    """The generated colours of a condition frame in this window: the generated canvas covers gen_box() of the
    window it was made on (generation_window), so it is put back on the bust there and cropped like the frame."""
    gen_path = HERE / 'generated' / spec['prefix'] / f'face_{slot:02d}.png'
    if not gen_path.exists():
        return None
    made_on = generation_window(spec['head'])
    generated = Image.open(gen_path).convert('RGB').resize((GEN_W, GEN_H), Image.LANCZOS)
    shifted, offset = aligned(generated, gen_input(path, made_on))
    box = gen_box(made_on)
    bust = Image.open(path).convert('RGB')
    bust.paste(Image.fromarray(shifted).resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), box[:2])
    face = bust.crop(window).resize((TW, TH), Image.LANCZOS)
    print(f"  {spec['prefix']} {slot:02d}: generated, shift {offset}")
    return np.asarray(face)


def build_faces(spec, src, out):
    frames = face_frames(src)
    window = head_window(spec['head'])
    jaw = jaw_mask(spec['head'], window)
    rng = np.random.default_rng(spec['npc'])
    built = {}
    for slot in range(1, 57):
        path = frames[slot - 1]
        source = Image.open(path).convert('RGBA')
        frame = np.array(source.crop(window).resize((TW, TH), Image.LANCZOS))
        rgb = generated_rgb(spec, slot, path, window) if slot in CONDITION_SLOTS else None
        if rgb is not None:
            frame[:, :, :3] = rgb
        elif slot in CONDITION_SLOTS:
            frame = treat(slot, frame, rng)
        frame[:, :, 3] = np.minimum(frame[:, :, 3], jaw)
        built[slot] = frame
    for slot in (35, 36):   # duck out of the frame (MM8's dodge), from the dodge start frame
        shift = int(TH * (0.33 if slot == 35 else 0.66))
        frame = np.zeros_like(built[34])
        frame[shift:] = built[34][:TH - shift]
        built[slot] = frame
    for slot, frame in built.items():
        Image.fromarray(frame).save(out / f"{spec['prefix']}-{slot:02d}.png")
    return window


def write_gen_inputs(src_root, out):
    for spec in SETS:
        frames = face_frames(src_root / spec['folder'])
        window = generation_window(spec['head'])
        target = out / spec['prefix']
        target.mkdir(parents=True, exist_ok=True)
        for slot in CONDITION_SLOTS:
            gen_input(frames[slot - 1], window).save(target / f'face_{slot:02d}.png')


def build_npc_portrait(spec, src, window, out):
    """The roster portrait: frame 01's face close up on a dark painted backdrop, like MM8's npcNNNN (the face fills
    the width, the frame's edge cuts just under the chin)."""
    first = face_frames(src)[0]
    head = spec['head']
    w = head['skull'] * 1.10
    h = w * NH / NW
    y1 = head['chin'] + h * 0.07
    box = (round(head['cx'] - w / 2), round(y1 - h), round(head['cx'] + w / 2), round(y1))
    head = Image.open(first).convert('RGBA').crop(box).resize((NW, NH), Image.LANCZOS)
    yy, xx = np.mgrid[0:NH, 0:NW]
    glow = np.exp(-(((xx - NW * 0.5) / (NW * 0.55)) ** 2 + ((yy - NH * 0.35) / (NH * 0.6)) ** 2))
    backdrop = np.zeros((NH, NW, 4), np.uint8)
    backdrop[:, :, :3] = (np.array([28, 34, 24]) + glow[:, :, None] * np.array([46, 58, 34])).astype(np.uint8)
    backdrop[:, :, 3] = 255
    image = Image.fromarray(backdrop)
    image.alpha_composite(head)
    image.convert('RGB').save(out / f"npc{spec['npc']}.png")


def main():
    if sys.argv[1] == '--gen-inputs':
        write_gen_inputs(Path(sys.argv[2]), Path(sys.argv[3]))
        return
    src_root = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    anchors = doll_anchors()
    rows = {}
    for spec in SETS:
        src = src_root / spec['folder']
        rows[spec['prefix']] = build_doll(spec, anchors, src, out)
        window = build_faces(spec, src, out)
        build_npc_portrait(spec, src, window, out)
        print(spec['prefix'], rows[spec['prefix']])
    (out / 'rows.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')


main()
