#!/usr/bin/env python3
"""Codex paint-over of a K8 block-out capture (MAP1_PLAN.md's paint-over loop).

    tools/paintover.py <name> <capture.png> <target painting> "<what the building is and what to strengthen>"

Crops the capture to 3:2 (the paintings' frame), writes concept/<name>/BRIEF.md and runs Codex image generation
(codex_slot.sh) with the capture, the K2 target painting and the MM6 Hive reference attached. The result is
concept/<name>/<name>_paint.png; the cropped capture is concept/<name>/<name>_capture.png.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
HIVE = REPO / 'level_generation/projects/hesper_hive/concept/art/ref_mm6_hive.png'

BRIEF = """# K8 paint-over: {name}

Image 1 is a capture from the game engine (a Might and Magic VI-VIII style first-person RPG): a low-poly
block-out of a Kreegan building on the hell planet Hesper, built from flat textured faces. It will be modelled
to match your painting, so your painting is a TARGET a modeller can build from this exact block-out.

Repaint image 1 as a finished concept painting:

- Keep the camera, the horizon line, the framing and every structure's position, size, silhouette and proportions
  exactly as in image 1. Every large mass, opening, tower, rib and horn stays where it is. You may refine its shape
  a little: sharpen facets, make horns and ribs curve more strongly and taper to points, add a few more triangular
  chitin plates, bone ribs or horns of the same kinds where they make the building read better, and break boxy
  outlines into faceted ones. Nothing may read as a plain box. Do not add new buildings.
- {notes}
- Materials as in the game textures already on it: purple-black chitin plates tessellated in triangles, red flesh
  membrane veined with violet, bone and ivory horn, black basalt, pale Ancient alloy (image 3 is the material
  reference). Big flat faces with crisp edges; detail lives in the textures, never in tiny geometry.
- Light and sky as in image 2 (the approved concept painting of this place): low oxblood-to-charcoal overcast, a dim
  red sun, ash and embers; light from below (lava cracks, glowing slits, fire), warm uplight against cold violet
  shadow; most of the frame dark. Replace the blue sky and the flat grey light of the capture entirely.
- The ground: dark cracked basalt and ash with thin glowing lava cracks, as in image 2, kept flat where the capture
  is flat.
- Paint the scene through the game's interface: no top bar, no portraits, no minimap, no cursor.

Never: people, creatures, text, letters, runes, labels, a frame, a border, a watermark; blue sky or daylight; fog
hiding the building; fine filigree no game could model; moving or resizing the building.

Generate ONE image with your built-in image generation tool, landscape 1536x1024, and save it as PNG to
`{out}`. Do not read or change any other file in the repository. When done, write `{done}` with one line on
what you changed in the building's shape.
"""


def main():
    name, capture, target, notes = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    folder = HERE / 'concept' / name  # under concept/: look_metrics measures paintings whole
    folder.mkdir(parents=True, exist_ok=True)
    im = Image.open(capture).convert('RGB')
    w, h = im.size
    cw = min(w, int(h * 1.5))
    crop = im.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h)).resize((1536, 1024), Image.LANCZOS)
    cap = folder / f'{name}_capture.png'
    crop.save(cap)
    out = folder / f'{name}_paint.png'
    rel = lambda p: p.resolve().relative_to(REPO)  # noqa: E731
    (folder / 'BRIEF.md').write_text(BRIEF.format(name=name, notes=notes, out=rel(out), done=rel(folder / 'DONE.md')))
    cmd = ['level_generation/creatures/claude_shared/codex_slot.sh', 'codex', 'exec',
           f'Follow the brief in {rel(folder / "BRIEF.md")} exactly. The attached images are its references in order. '
           'Produce the image with your built-in image generation tool and save it as specified.',
           '-c', 'model_reasoning_effort=medium', '-C', str(REPO), '-s', 'workspace-write',
           '--add-dir', '/home/pjasicek/.codex/generated_images', '-o', str(folder / 'codex_last_message.md'),
           '-i', str(cap), '-i', str(target.resolve()), '-i', str(HIVE)]
    with open(folder / 'codex_run.log', 'w') as log:
        rc = subprocess.run(cmd, cwd=REPO, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT).returncode
    print(name, 'rc', rc, 'ok' if out.exists() else 'NO IMAGE')


if __name__ == '__main__':
    main()
