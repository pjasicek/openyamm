#!/usr/bin/env python3
"""Codex paint-over of a Kore game capture (lane T's tool; lanes D and P may run it on their own captures).

    kr_paintover.py <view id> <capture.png> ["<extra notes>"] [--out DIR] [--look-only] [--label NAME]

A paint-over repaints a capture as a finished painting while keeping its geometry, so a map lane can build to it.
The target look is the capture's intended view (views/raw/<view id>.png, index views/README.md; K-34: the view
wins over older concept paintings). The capture is cropped to its middle 3:2 (1350 by 900 of a 1600 by 900 frame,
the views' frame) and resized to 1536 by 1024; the brief goes to Codex through the shared slots with the capture
and the painting. Result: <out>/<view id>/<view id>_paint.png (default out: output/kore/T/paintovers; a result
becomes a target only when lane T accepts it into art/look/paintovers/, `kr_paintover.py accept <view id>`).
--label names the result when the capture is not of the view's own map (a proof map painted in a view's look):
<out>/<label>/<label>_paint.png, accepted as `kr_paintover.py accept <label>`.

    kr_paintover.py accept <view id> [--from DIR]      copy an accepted paint-over into art/look/paintovers/
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import yaml
from PIL import Image

REPO = Path(__file__).resolve().parents[6]
KORE = REPO / 'level_generation/projects/web_world2/kore'
VIEWS = KORE / 'views'
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'
DEFAULT_OUT = REPO / 'output/kore/T/paintovers'
ACCEPTED = KORE / 'art/look/paintovers'

BRIEF = """# Kore paint-over: {view}

Image 1 is a capture from the game engine (a Might and Magic VI-VIII style first-person RPG): a low-poly block-out
of a place on Kore, an Ancient nursery ship (the view "{title}" of {map}). It will be built to match your painting,
so your painting is a TARGET the map's builder can reach from this exact geometry.

Image 2 is the approved painting of this view, from the same camera: its look is the goal (light, colour, mood,
materials, what must read). Where image 1 and image 2 disagree about where things stand, image 1 is right.

Repaint image 1 as a finished painting in image 2's look:

- Keep the camera, the horizon line, the framing and every wall, floor, opening, platform and object exactly where
  and as large as in image 1. You may refine shapes a little (bevel an edge, round a corner, add a trim, a rib or a
  frame of the same kind where it reads better); never add, move or resize a room, a wall, an opening or a mass.
- It must show: {must}
- Materials as the game's textures on it already are, painted as image 2 paints them; detail lives in the
  textures, never in tiny geometry. Panels, tiles, plates and courses stay a regular repeating grid.
- Light and colour as image 2: {light}. Replace the capture's flat light.
- {notes}
- Paint the scene without the game's interface: no bars, no portraits, no minimap, no cursor.

The look (art/STYLE.md): matte gouache and oil, a hand-painted animation background, clean values, restrained natural
colour with one or two accents, quiet and slightly eerie, a place nobody lives in. Never: people, text, letters,
labels, a frame, a border, a watermark; candy or pastel colour, neon, glitter, lens flares, god-ray overload; fog
hiding the geometry; filigree no game could build; moving or resizing anything.

Generate ONE image with your built-in image generation tool, landscape 1536x1024, and save it as PNG to `{out}`.
Do not read or change any other file in the repository. When done, write `{done}` with one line on what you
changed.
"""


def view_entry(view_id):
    for name in ('decks.yml', 'dungeons_a.yml', 'dungeons_b.yml'):
        data = yaml.safe_load((VIEWS / name).read_text())
        for entry in data if isinstance(data, list) else data.get('views', []):
            if isinstance(entry, dict) and entry.get('id') == view_id:
                return entry
    return {}


def cmd_run(args):
    painting = VIEWS / 'raw' / f'{args.view}.png'
    if not painting.exists():
        sys.exit(f'no intended view {painting}')
    entry = view_entry(args.view)
    name = args.label or args.view
    folder = Path(args.out).resolve() / name
    folder.mkdir(parents=True, exist_ok=True)
    image = Image.open(args.capture).convert('RGB')
    w, h = image.size
    cw = min(w, round(h * 1.5))
    crop = image.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h)).resize((1536, 1024), Image.LANCZOS)
    capture = folder / f'{name}_capture.png'
    crop.save(capture)
    target = folder / f'{name}_target.png'
    Image.open(painting).convert('RGB').save(target)
    out = folder / f'{name}_paint.png'
    if out.exists():
        out.rename(folder / f'{name}_paint_prev.png')
    must = entry.get('checks') or 'what image 2 shows'
    if args.look_only:
        # A capture of other geometry (a stand-in map, a test field): only the view's light and materials carry.
        must = ("image 1's own rooms and objects, painted in image 2's materials and light; image 2's objects, rooms "
                "and layout are NOT to be copied")
    if isinstance(must, list):
        must = '; '.join(must)
    light = entry.get('light') or 'as image 2'

    def rel(path):
        try:
            return path.resolve().relative_to(REPO)
        except ValueError:
            return path.resolve()
    (folder / 'BRIEF.md').write_text(BRIEF.format(view=args.view, title=entry.get('title', args.view),
                                                  map=entry.get('map', 'its map'), must=must, light=light,
                                                  notes=args.notes or 'Nothing else changes.', out=rel(out),
                                                  done=rel(folder / 'DONE.md')))
    command = [str(SLOT), 'codex', 'exec',
               f'Follow the brief in {rel(folder / "BRIEF.md")} exactly. The attached images are its references in '
               'order. Produce the image with your built-in image generation tool and save it as specified.',
               '-c', 'model_reasoning_effort=medium', '-C', str(REPO), '-s', 'workspace-write',
               '--add-dir', str(Path.home() / '.codex/generated_images'),
               '-o', str(folder / 'codex_last_message.md'), '-i', str(capture), '-i', str(target)]
    with open(folder / 'codex_run.log', 'w') as log:
        code = subprocess.run(command, cwd=REPO, stdin=subprocess.DEVNULL, stdout=log,
                              stderr=subprocess.STDOUT).returncode
    print(name, 'rc', code, 'ok' if out.exists() else 'NO IMAGE', out)


def cmd_accept(args):
    source = Path(args.source).resolve() / args.view
    ACCEPTED.mkdir(parents=True, exist_ok=True)
    for suffix in ('_paint.png', '_capture.png'):
        shutil.copy2(source / f'{args.view}{suffix}', ACCEPTED / f'{args.view}{suffix}')
    print('accepted', ACCEPTED / f'{args.view}_paint.png')


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'accept':
        parser = argparse.ArgumentParser()
        parser.add_argument('command')
        parser.add_argument('view')
        parser.add_argument('--from', dest='source', default=str(DEFAULT_OUT))
        cmd_accept(parser.parse_args())
        return
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('view')
    parser.add_argument('capture')
    parser.add_argument('notes', nargs='?', default='')
    parser.add_argument('--out', default=str(DEFAULT_OUT))
    parser.add_argument('--label', default='', help='name of the result folder and files (default: the view id)')
    parser.add_argument('--look-only', action='store_true',
                        help='the capture is not the view\'s geometry: carry only its light and materials')
    cmd_run(parser.parse_args())


if __name__ == '__main__':
    main()
