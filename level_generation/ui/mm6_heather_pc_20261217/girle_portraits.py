"""A 56-frame MM6 player portrait family for NPC portrait 157 (prefix girle), with the MM9 PC portrait tooling.

Like the Kreegan race (`../kreegan_race_20261216/kg_portraits.py`): no native expression frames exist, so every slot
takes its head angle and state from the template family (MM6 girla) and its expression from the slot meaning in
`mappings/mm6_girla.json`; the identity comes from one Codex-generated HD neutral head (`masters/master_face.png`).
`portraits.py` is reused for extraction, measuring, verification, repairs and sheets.

    python3 girle_portraits.py prepare girle
    python3 girle_portraits.py extract girle
    python3 girle_portraits.py repair girle 18 48 --families girlb,girlc --frontal 48
    python3 girle_portraits.py sheet girle
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'hud_inventory/mm9_pc_portraits'))
import portraits as P  # noqa: E402

P.HERE = HERE
ROOT = P.ROOT


def template_frame(info, number):
    """MM6 families are named without a hyphen (girla01.png); MM7/MM8 ones with (pc02-01.png)."""
    family = P.template_family(info, number)
    separator = '' if family.startswith('girl') or family.startswith('boy') else '-'
    return P.ICONS / f'{family}{separator}{number:02d}.png'


P.template_frame = template_frame
# The shared family cache (MM7/MM8 families) plus the MM6 template, measured by `measure-template`.
P.FAMILY_MEASUREMENTS = HERE / 'measurements_families.json'

BRIEF = """# Codex brief: {title} ({cid}), a Might and Magic VI player portrait sheet, sheet {letter}

Scope: image generation only, with your built-in image generation tool. Write only into
`{folder}`. No builds, no other edits, no scripts that alter pixels.

Sheet {letter} holds portrait slots {first:02d}-{last:02d}.

## Inputs (attached in this order)

1. `template_{letter}.png`: LAYOUT, FRAMING AND STYLE TARGET. 28 transparent portraits of an existing Might and
   Magic VI party member (not the new character) in 7 columns x 4 rows, read left to right then top to bottom.
   Sheet 1092x728, slots 156x182, each portrait window 118x158 at inset (19,12). For every slot it defines the head
   size and position inside its window, the head angle and tilt, the gaze, the expression, how much of the head is
   visible (partial heads stay partial), the tall oval cut-out with only a short neck stub and no shoulders, the
   bright warm photographic studio lighting, and the state treatment (tints, stone, closed eyes, bruises, sores).
2. `identity.png`: IDENTITY. The NEW character's neutral face (transparent; view it over a solid colour).{identity_master}

## The new character

{description}.

## What to produce

One image: the new character drawn into the 28 slots of input 1, so the result can replace the template character
in the same game without looking out of place.

- Identity, hair (length, waves, colour, streaks, side parting), face proportions, eyes, brows, lips, skin tone and
  the small gold drop earrings come from input 2{master_clause}. Do not copy the template's face, blonde hair,
  headband or large earrings: the new character wears no headband.
- Framing comes from input 1: same head size in its window (the face as large as the template's face), same
  horizontal centre, same oval cut-out and lower cut-off with only a short neck stub, same head angle, tilt and gaze
  direction, same partial/low position for ducking slots. Her long hair falls down both sides of the face and is
  cut by the oval edge as the template's hair is; it never widens the head beyond the template's head with its hair.
  No shoulders, collar or clothing.
- Expression and state per slot, adjusted to the template's head angle (slot: meaning):
{slot_lines}
- Her own features never mirror: the side parting stays on her own right (viewer's left), the larger mass of hair
  on the viewer's right in frontal slots; in turned or tilted slots the hair follows the head naturally.
- Poisoned, diseased, stone and enraged slots treat the whole head as the template's state does: sickly
  yellow-green skin, blotchy sores, grey stone (hair and earrings too), flushed red. Every other slot keeps the
  identity's colours exactly.
- Injury slots: bruising and a pained or dazed expression as in the template; no open wounds.
- Style: the photographic Might and Magic VI party-portrait look of input 1 (warm even studio light, natural
  saturated skin, crisp hair strands). Fresh high-resolution rendering with real fine detail; no pixel-art
  enlargement, painterly strokes or blur.

## Transparency and layout

- Genuinely transparent RGBA background (alpha 0) outside each oval portrait. No checkerboard, painted backdrop,
  shadow or halo. Clean thin antialiased edges. Transparency can look brown or grey in a preview: check the
  alpha channel before rejecting a result for its background.
- EXACTLY 7 columns x 4 rows, 28 separate portraits in reading order, generous uniform transparent gutters so
  no two portraits touch. Landscape around 1536x1024. No text, labels, borders, rings or guide marks.

## Records

- Copy the exact generated file, unmodified, to `raw_{letter}.png`. If the result has a wrong grid count,
  touching portraits, no real transparency or the template's face instead of the new one, do ONE corrective
  regeneration and keep the first as `raw_{letter}_rejected.png`.
- Write `generation_{letter}.json`: exact prompt(s), input paths with sha256, output path, sha256, size, mode,
  and a one-paragraph self-check against this brief.
"""

MASTER_INPUT = """
3. `raw_A.png`: the ACCEPTED sheet A of this same character (transparent; view it over a solid colour). It is the
   identity master for this sheet: the same hair (volume, length, waves, colour, parting; not bigger, curlier or
   more orange, not glossier or neater), skin tone, face shape, earrings, lighting and rendering as sheet A, and the same head size: a
   frontal head in this sheet fills its window exactly as much as a frontal head in sheet A."""


def prepare(cid):
    info, folder = P.character(cid), P.workspace(cid)
    slots = P.mapping(cid)
    for letter, first in P.SHEETS:
        template = Image.new('RGBA', P.SHEET)
        for slot in range(28):
            frame = Image.open(template_frame(info, first + slot)).convert('RGBA')
            assert frame.size == P.SIZE, template_frame(info, first + slot)
            P.place(template, frame, slot)
        template.save(folder / f'template_{letter}.png')
        lines = '\n'.join(f'  - {n:02d} (portrait {n - first + 1}): {slots[n]["meaning"]}'
                          for n in range(first, first + 28))
        relative = folder.relative_to(ROOT)
        (folder / f'brief_{letter}.md').write_text(BRIEF.format(
            cid=cid, title=info['title'], letter=letter, folder=relative, first=first, last=first + 27,
            description=info['description'][0].upper() + info['description'][1:],
            identity_master=MASTER_INPUT if letter == 'B' else '',
            master_clause=' and the sheet A identity master' if letter == 'B' else '', slot_lines=lines))
    master = Image.open(HERE / info['master']).convert('RGBA')
    master.crop(master.getbbox()).resize((543, 724), Image.Resampling.LANCZOS).save(folder / 'identity.png')
    relative = folder.relative_to(ROOT)
    for letter, inputs in (('A', ['template_A.png', 'identity.png']),
                           ('B', ['template_B.png', 'identity.png', 'raw_A.png'])):
        P.write_runner(folder / f'run_{letter}.sh', P.codex_command(folder, letter, inputs),
                       relative / f'raw_{letter}.png', relative / f'codex_run_{letter}.log')
    print(f'Prepared {cid}: run {relative}/run_A.sh, review raw_A.png, then run_B.sh')


def comparison(cid):
    """Per slot: template, new frame on grey, new frame on the dark HUD tone."""
    info, folder = P.character(cid), P.workspace(cid)
    slots = P.mapping(cid)
    cw, ch, cols = P.SIZE[0], P.SIZE[1], 7
    for letter, first in P.SHEETS:
        image = Image.new('RGB', (cols * (3 * cw + 12), 4 * (ch + 18)), (24, 24, 24))
        draw = ImageDraw.Draw(image)
        for slot in range(28):
            number = first + slot
            x0, y0 = slot % cols * (3 * cw + 12), slot // cols * (ch + 18)
            new = folder / 'frames' / f'{info["prefix"]}{number:02d}.png'
            for k, (path, background) in enumerate(((template_frame(info, number), (90, 90, 90)),
                                                    (new, (90, 90, 90)), (new, (20, 18, 24)))):
                image.paste(P.tile(path, (cw, ch), background), (x0 + k * cw, y0 + 18))
            draw.text((x0 + 2, y0 + 3), f'{number:02d} {slots[number]["meaning"][:44]}', fill=(255, 220, 0))
        image.save(folder / f'comparison_{letter}.png')


P.comparison = comparison


def measure_template(model, family):
    """Add an MM6 family (no hyphen in its names) to the local copy of the family measurements."""
    import json
    from mediapipe.tasks import python as mp_tasks
    from mediapipe.tasks.python import vision
    shared = HERE.parent / 'hud_inventory/mm9_pc_portraits/measurements_families.json'
    families = json.loads((P.FAMILY_MEASUREMENTS if P.FAMILY_MEASUREMENTS.exists() else shared).read_text())
    options = vision.FaceLandmarkerOptions(base_options=mp_tasks.BaseOptions(model_asset_path=model),
                                           output_face_blendshapes=True, output_facial_transformation_matrixes=True,
                                           num_faces=1, min_face_detection_confidence=0.2,
                                           min_face_presence_confidence=0.2)
    with vision.FaceLandmarker.create_from_options(options) as landmarker:
        families[family] = P.measure_frames(landmarker, {n: P.ICONS / f'{family}{n:02d}.png' for n in range(1, 57)})
    P.FAMILY_MEASUREMENTS.write_text(json.dumps(families) + '\n')
    print(family, sum('shapes' in r for r in families[family].values()), '/ 56 faces')


def main():
    if sys.argv[1] == 'prepare':
        prepare(sys.argv[2])
    elif sys.argv[1] == 'measure-template':
        measure_template(sys.argv[2], sys.argv[3])
    else:
        P.main()


if __name__ == '__main__':
    main()
