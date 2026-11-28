"""Write references_hd/<model>/CODEX_BRIEF.md and print the codex command for each model."""
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
ART = 'level_generation/projects/hesper_hive/concept/map2/art'
OLD = 'level_generation/creatures'
COMMON_LOOK = ('Kreegan hellworld war machine (Hesper, a demon hive planet; style of Might and Magic VI\'s Kreegan '
               'hive): armour and housing plates of near-black chitin with a deep purple cast (glossy, faintly '
               'veined, worn edges lighter purple-grey), structural spikes, fins, horns and barrel sleeves of worn '
               'dead bone (warm ivory to tan, cracked, darker in recesses), joints and cables of dark maroon '
               'sinew/flesh tubes, small blackened iron fittings. ')
SPECS = {
    'siege': dict(
        name='Siege Turret (Kreegan cannon on a chitin mount)', old=f'{OLD}/hes_sentinel_codex/references_hd/sentinel/00_three_quarter.png',
        paint=f'{ART}/l08_gun_ridges.webp',
        look=COMMON_LOOK + 'The dome base is a mound of overlapping near-black purple chitin plates; the head shell is '
             'chitin with its dorsal fins and spikes in bone; the twin barrels are bone sleeves with blackened iron '
             'bands; the muzzles, the side sensor eye and the thin energy slots glow Kreegan reactor green '
             '(acid-bright yellow-green, #9cff3a core). The old violet resin cables become dark maroon sinew.'),
    'bulwark': dict(
        name='Bulwark (four-legged Kreegan walking siege machine)', old=f'{OLD}/hes_bulwark_codex/references_hd/00_three_quarter.png',
        paint=f'{ART}/d13_c_bio_forge.webp',
        look=COMMON_LOOK + 'Chassis, hull and leg armour are near-black purple chitin plates; the dorsal fins, spikes, '
             'toe claws and barrel sleeves are bone; the hip/knee joints and the hoses are dark maroon sinew; the '
             'barrel cores, muzzles and the round chest core glow Kreegan reactor green (#9cff3a core). No gold, '
             'no ivory porcelain.'),
    'cannon': dict(
        name='Great Cannon (huge Kreegan siege cannon on a turntable)', old=f'{OLD}/hes_ion_cannon_codex/references_hd/00_three_quarter.png',
        paint=f'{ART}/l08_gun_ridges.webp',
        look=COMMON_LOOK + 'This is the gilded elite of the machines: the long slab head and barrel sleeves are pale '
             'bone plates with tarnished antique-gold trims and rivets; the six backswept fins are bone; the yoke, '
             'turntable base and under-structure are near-black purple chitin; the capacitor pods, the four barrel '
             'rings, the breech core and the muzzle crown are glass that glows Kreegan reactor green (#9cff3a core). '
             'No violet glow.'),
    'column': dict(
        name='Capacitor Column (Kreegan energy capacitor)', old=f'{OLD}/hes_machines_claude/references_hd/capacitor_column/00_three_quarter.png',
        paint=f'{ART}/d08_c_capacitor_bay.webp',
        look=COMMON_LOOK + 'As in the capacitor-bay painting: three stacked drum cells of glowing Kreegan-green glass '
             '(crackling lighter green-white lightning veins inside) held in near-black purple chitin clamps, ribs and '
             'bands; the four terminal posts on top and the clamp tips are worn bone; the root cables spreading over '
             'the floor are dark maroon sinew; the foot plates chitin. No gold, no violet.'),
    'conduit': dict(
        name='Throne Conduit (flesh-sheathed cable pylon of the Hierarch\'s throne)', old=f'{OLD}/hes_machines_claude/references_hd/throne_conduit/00_three_quarter.png',
        paint=f'{ART}/d13_c_bio_forge.webp',
        look=COMMON_LOOK + 'The Hierarch\'s colour: plum-black chitin (near-black with a stronger plum/violet cast) '
             'plates and bands; the crown of horns at the top is bone; the root cables are flesh-sheathed: dark '
             'maroon sinew with lighter red veins; the one continuous core tube and the crown node glow a pale '
             'violet-white (the Hierarch\'s shield link). No gold.'),
}


def write(model):
    s = SPECS[model]
    d = PROJECT / 'references_hd' / model
    d.mkdir(parents=True, exist_ok=True)
    guides = [f'level_generation/creatures/hh_machines2_claude/references_hd/{model}/guides/clay_{v}.png'
              for v in ('three_quarter', 'front', 'back', 'left', 'right')]
    (d / 'CODEX_BRIEF.md').write_text(f"""# {s['name']}: hellworld HD masters (lane V-C2, hh_machines2_claude)

Scope: image generation only. Write only into `level_generation/creatures/hh_machines2_claude/references_hd/{model}/`.
No builds, no Meshy, no other files.

This is a repaint reference for an existing, accepted 3D game model: the SHAPE is fixed and must be copied exactly from
the clay guides; only the materials and colours are new. Meshy will project these images onto the existing mesh from
the same cameras, so silhouette, proportions, part positions and camera must match the clay guide of each view.

## Inputs (attached in this order)
1. `{guides[0]}`: clay guide, three-quarter view (camera for 00).
2. `{guides[1]}`: front (01). 3. `{guides[2]}`: back (02). 4. `{guides[3]}`: creature's left side (03).
5. `{guides[4]}`: creature's right side (04). Green clay faces are the glowing parts.
6. `{s['old']}`: the old accepted illustration of this machine: mechanical detail only (panel lines, bolts, part
   shapes). Its colours (ivory porcelain, gold, violet, blue) are the OLD look and must NOT be used.
7. `{s['paint']}`: the world painting: palette and material mood only.

## Look
{s['look']}
Even, soft, neutral studio light from the front-top; no dramatic light, no coloured rim light, no cast shadows (Meshy
bakes light into the paint). Crisp hand-painted game-texture detail: panel seams, scratches, chitin veining, bone cracks.

## Deliverables (1024x1024, transparent background, no floor, no shadow, no text, whole machine with margins)
| File | View | Camera |
|---|---|---|
| `00_three_quarter.png` | front three-quarter | exactly the clay guide 1 |
| `01_front.png` | front | clay guide 2 |
| `02_back.png` | back | clay guide 3 |
| `03_left.png` | its left side | clay guide 4 |
| `04_right.png` | its right side | clay guide 5 |
Generate 00 first and freeze it; then each other view from its clay guide plus 00, so all five show one machine.

## Do NOT
Change the silhouette, add or remove parts, add weapons, banners, glyphs, text, floors, effects or lightning bolts outside
the body, use gold except where the look says so, use violet glow except where the look says so, crop any part.

## Per-image checks (re-run before selecting each view)
Silhouette overlays its clay guide; asymmetric parts on the same side as in the guide; glowing parts where the guide
is green; transparent background.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and `selected_views_review.png`
(the five selected views next to their clay guides).
""")
    inputs = ' '.join(f'-i {p}' for p in guides + [s['old']])
    png = d / 'paint_ref.png'
    from PIL import Image
    im = Image.open(REPO / s['paint']).convert('RGB')
    im.thumbnail((1536, 1536))
    im.save(png)
    inputs += f' -i level_generation/creatures/hh_machines2_claude/references_hd/{model}/paint_ref.png'
    print(f'cd {REPO} && level_generation/creatures/claude_shared/codex_slot.sh codex exec "Follow the brief in '
          f'level_generation/creatures/hh_machines2_claude/references_hd/{model}/CODEX_BRIEF.md exactly. The attached '
          f'images are its inputs in order (input 7 is the painting as paint_ref.png). Produce the five reference images '
          f'with your built-in image generation tool and save them as specified." -c model_reasoning_effort=medium '
          f'-C {REPO} -s workspace-write --add-dir ~/.codex/generated_images '
          f'-o level_generation/creatures/hh_machines2_claude/references_hd/{model}/codex_last_message.md {inputs} '
          f'< /dev/null')


for m in sys.argv[1:]:
    write(m)
