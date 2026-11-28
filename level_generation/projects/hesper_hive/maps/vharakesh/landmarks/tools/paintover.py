#!/usr/bin/env python3
"""Codex paint-over of a V-L block-out capture (MAP1_PLAN.md's paint-over loop; K8's tool for map 2).

    tools/paintover.py <shot name> <capture.png> ["<extra notes>"]

The target painting and the notes come from the shot's registry row (rows_<group>.py SHOTS). Crops the capture to
3:2, writes concept/<name>/BRIEF.md and runs Codex image generation (codex_slot.sh) with the capture, the map-2
painting and the MM6 Hive reference. Result concept/<name>/<name>_paint.png (the build target); the cropped capture
is concept/<name>/<name>_capture.png.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import registry  # noqa: E402

REPO = HERE.parents[5]
ART = REPO / 'level_generation/projects/hesper_hive/concept/map2/art'
HIVE = REPO / 'level_generation/projects/hesper_hive/concept/art/ref_mm6_hive.png'

BRIEF = """# V-L paint-over: {name}

Image 1 is a capture from the game engine (a Might and Magic VI-VIII style first-person RPG): a low-poly
block-out of a landmark on the Kreegan hell planet Hesper (the map Vharakesh), built from flat textured faces. It will
be modelled to match your painting, so your painting is a TARGET a modeller can build from this exact block-out.

Repaint image 1 as a finished concept painting:

- Keep the camera, the horizon line, the framing and every structure's position, size, silhouette and proportions
  exactly as in image 1. Every large mass, opening, tower, rib and horn stays where it is. You may refine its shape
  a little: sharpen facets, make horns and ribs curve more strongly and taper to points, add a few more plates, ribs
  or horns of the same kinds where they make it read better, and break boxy outlines into faceted ones. Nothing may
  read as a plain box. Do not add new buildings.
- {notes}
- Materials as in the game textures already on it (keep each surface's material): purple-black chitin plates
  tessellated in triangles, red flesh membrane veined with violet, bone and ivory horn, black basalt and black
  volcanic glass, pale Ancient alloy panels with cold blue window strips, glossy black resin paving with lava
  gutters, hammered black forge iron with red-hot seams. Big flat faces with crisp edges; detail lives in the
  textures, never in tiny geometry. Wall panels, plates and courses stay a regular repeating grid.
- Light and sky as in image 2 (the approved concept painting of this place, which also shows what this landmark
  should become): {sky}; light from below (lava, glowing slits, fire), warm uplight against cold violet shadow; most
  of the frame dark. Replace the capture's sky and flat grey light entirely.
- The ground: as in image 2 where the capture is level (cracked basalt, ash, sulphur crust), kept flat where the
  capture is flat.
- Paint the scene through the game's interface: no top bar, no portraits, no minimap, no cursor.

Never: people, creatures, text, letters, runes, labels, a frame, a border, a watermark; blue daylight sky; fog
hiding the building; fine filigree no game could model; moving or resizing the building.

Generate ONE image with your built-in image generation tool, landscape 1536x1024, and save it as PNG to
`{out}`. Do not read or change any other file in the repository. When done, write `{done}` with one line on
what you changed in the building's shape.
"""

SKY = {'shelf': 'a purple-black storm sky with green-white lightning, a dim eclipsed sun, ash in the air',
       'crown': 'a crimson sky with the huge black eclipsed sun and its ember corona, ash in the air',
       'hornholt': 'a crimson sky with the huge black eclipsed sun and its ember corona, ash in the air'}


def main():
    name, capture = sys.argv[1], Path(sys.argv[2])
    extra = sys.argv[3] if len(sys.argv) > 3 else ''
    s = next(x for x in registry.shots() if x['name'] == name)
    target = ART / s['painting']
    notes = (s['notes'] + ' ' + extra).strip()
    folder = HERE / 'concept' / name
    folder.mkdir(parents=True, exist_ok=True)
    im = Image.open(capture).convert('RGB')
    w, h = im.size
    cw = min(w, int(h * 1.5))
    crop = im.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h)).resize((1536, 1024), Image.LANCZOS)
    cap = folder / f'{name}_capture.png'
    crop.save(cap)
    tgt = folder / f'{name}_target.png'
    Image.open(target).convert('RGB').save(tgt)
    out = folder / f'{name}_paint.png'
    if out.exists():
        out.rename(folder / f'{name}_paint_prev.png')
    rel = lambda p: p.resolve().relative_to(REPO)  # noqa: E731
    (folder / 'BRIEF.md').write_text(BRIEF.format(name=name, notes=notes, sky=SKY[s['group']], out=rel(out),
                                                  done=rel(folder / 'DONE.md')))
    cmd = ['level_generation/creatures/claude_shared/codex_slot.sh', 'codex', 'exec',
           f'Follow the brief in {rel(folder / "BRIEF.md")} exactly. The attached images are its references in order. '
           'Produce the image with your built-in image generation tool and save it as specified.',
           '-c', 'model_reasoning_effort=medium', '-C', str(REPO), '-s', 'workspace-write',
           '--add-dir', '/home/pjasicek/.codex/generated_images', '-o', str(folder / 'codex_last_message.md'),
           '-i', str(cap), '-i', str(tgt), '-i', str(HIVE)]
    with open(folder / 'codex_run.log', 'w') as log:
        rc = subprocess.run(cmd, cwd=REPO, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT).returncode
    print(name, 'rc', rc, 'ok' if out.exists() else 'NO IMAGE')


if __name__ == '__main__':
    main()
