#!/usr/bin/env python3
"""Hesper map-2 props (lane V-P, the K6 route of hh_kit2_claude): concept crops, Codex HD master briefs and runs, Meshy request files.

    kit.py master <prop>...        concept crop + CODEX_BRIEF.md in meshy/<prop>/references_hd/
    kit.py codex <prop>            run the Codex session for the brief (through codex_slot.sh); prompt on stdin
    kit.py st-request <prop>       meshy/requests/<prop>_st_v1.json (Smart Topology, untextured)
    kit.py retex-request <prop>    meshy/requests/<prop>_retex_v1.json (meshy-7, 4K, PBR, original UVs, views)
    kit.py sheet <out.jpg> <prop>... contact sheet of the masters (00 + the four views)
"""
import json
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(PROJECT, '..', '..', '..'))
CONCEPT = os.path.join(REPO, 'level_generation/projects/hesper_hive/concept/art/raw')
PROPS = json.load(open(os.path.join(PROJECT, 'props.json')))
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def rel(path):
    return os.path.relpath(path, REPO)


def folder(name):
    return os.path.join(PROJECT, 'meshy', name, 'references_hd')


def master(name):
    entry = PROPS[name]
    out = folder(name)
    os.makedirs(out, exist_ok=True)
    source, box = entry['crop']
    path = source if source.startswith('level_generation/') else os.path.join(CONCEPT, source)
    image = Image.open(os.path.join(REPO, path) if not os.path.isabs(path) else path).convert('RGBA')
    if box:
        image = image.crop(tuple(box))
    background = Image.new('RGBA', image.size, (24, 18, 20, 255))
    Image.alpha_composite(background, image).convert('RGB').save(os.path.join(out, 'concept_crop.png'))
    inputs = ['`concept_crop.png` (a crop of the approved Hesper concept painting: style, palette and materials; the '
              'design where it shows this object)']
    if entry.get('concept_extra'):
        extra_path, extra_box = entry['concept_extra'] if isinstance(entry['concept_extra'], list) else (entry['concept_extra'], None)
        extra = Image.open(os.path.join(REPO, extra_path)).convert('RGBA')
        if extra_box:
            extra = extra.crop(tuple(extra_box))
        bg = Image.new('RGBA', extra.size, (40, 40, 40, 255))
        Image.alpha_composite(bg, extra).convert('RGB').save(os.path.join(out, 'concept_extra.png'))
        inputs.append('`concept_extra.png` (' + entry.get('concept_extra_note', 'an earlier model reference of the '
                      'same kind of object: shape ideas only') + ')')
    style = os.path.join(CONCEPT, 's02_kit.png')
    if source != 's02_kit.png':
        Image.open(style).convert('RGB').save(os.path.join(out, 'style_kit.png'))
        inputs.append('`style_kit.png` (the approved Hesper architecture kit sheet: the house style of every Kreegan '
                      'prop: purple-black triangle-tessellated chitin, red veined flesh, ivory bone horns, ember glow)')
    brief = f"""# Codex brief: HD master views for the Hesper prop "{entry['title']}" ({name})

Scope: image generation only. Write ONLY into `{rel(out)}/`. Do not edit any other file, do not run builds, do not
call Meshy. Use your built-in image generation tool.

Attached inputs: {'; '.join(inputs)}.

## Deliverables (true transparent background, PNG, unresized returns)
1. `00_three_quarter.png`: the object from the front three-quarter (camera turned about 35 degrees to the right and
   raised about 25 degrees), so its full volume, depth and top are visible. Generate this one FIRST.
2. Then, using `00_three_quarter.png` as the input so the design stays IDENTICAL (same parts, proportions, colours,
   details), four orthographic views at eye level: `01_front.png` (front), `02_back.png` (from behind),
   `03_left.png` (from the object's left side), `04_right.png` (from its right side). Same scale and framing in all
   four, the object's base at the same height.
Also write `generation_runs.json` (one entry per image: prompt, inputs, output path, selected flag). At most one
corrective regeneration per image.

## Prompt content (for every image)
A high-definition model reference of ONE game prop for 3D modelling, in the style of the attached Hesper concept art
(dark Kreegan hive world of Might and Magic VI-VIII and the Heroes III Inferno). Centred, generous margins, the whole
object visible, near-orthographic camera, true transparent background, no floor plane, no cast shadow, no scenery, no
text. Even soft neutral studio light: NO dramatic lighting, no rim light, no coloured light falling on the surfaces,
so the colours are the materials' own (self-glowing parts may glow). Credible, fully three-dimensional,
semi-realistic game materials, sharp fine detail, big readable shapes.

Identity: {entry['identity']}

Materials: {entry['materials']}.
{chr(10) + 'Important for this object: ' + entry['brief_extra'] + chr(10) if entry.get('brief_extra') else ''}
Do NOT: add people, creatures, extra objects, text or symbols; no blue sky, no ivory porcelain shells, no
human/medieval props; do not crop the object.

Checks: one complete object; matches the identity and the concept's palette; the four views agree with the
three-quarter view; true transparent background; nothing cropped.
"""
    with open(os.path.join(out, 'CODEX_BRIEF.md'), 'w') as handle:
        handle.write(brief)
    print(rel(os.path.join(out, 'CODEX_BRIEF.md')))


def codex(name):
    out = folder(name)
    if os.path.exists(os.path.join(out, 'codex_run.log')):
        # Another runner has this prop (V-P runs two queues from both ends of the list).
        print('SKIP', name, 'already started', flush=True)
        return
    images = [os.path.join(out, n) for n in ('concept_crop.png', 'concept_extra.png', 'style_kit.png')
              if os.path.exists(os.path.join(out, n))]
    arguments = [os.path.join(REPO, 'level_generation/creatures/claude_shared/codex_slot.sh'), 'codex', 'exec',
                 '-s', 'workspace-write', '-C', REPO, '--skip-git-repo-check']
    for image in images:
        arguments += ['-i', image]
    prompt = (f'Follow the brief in {rel(os.path.join(out, "CODEX_BRIEF.md"))} exactly. The attached images are its '
              'inputs (named as in the brief). Produce the images with your built-in image generation tool and save '
              'them as specified.')
    with open(os.path.join(out, 'codex_run.log'), 'w') as handle:
        result = subprocess.run(arguments, input=prompt, text=True, stdout=handle, stderr=subprocess.STDOUT)
    missing = [v for v in VIEWS if not os.path.exists(os.path.join(out, v + '.png'))]
    print('DONE', name, result.returncode, 'missing', missing, flush=True)


def meshy_image(name, view):
    image = Image.open(os.path.join(folder(name), view + '.png')).convert('RGBA')
    image.putalpha(image.split()[3].point(lambda value: 255 if value >= 100 else 0))
    path = os.path.join(folder(name), view + '_meshy.png')
    image.save(path)
    return f'@file:{name}/references_hd/{view}_meshy.png'


def write_request(name, tag, request):
    os.makedirs(os.path.join(PROJECT, 'meshy', 'requests'), exist_ok=True)
    path = os.path.join(PROJECT, 'meshy', 'requests', f'{name}_{tag}.json')
    with open(path, 'w') as handle:
        json.dump(request, handle, indent=1)
    print(rel(path))


def st_request(name, version='v1'):
    entry = PROPS[name]
    write_request(name, 'st_' + version, {
        'image_url': meshy_image(name, '00_three_quarter'), 'ai_model': 'meshy-t2', 'model_type': 'smart-topology',
        'target_polycount': max(3000, int(entry['tris'] * 1.5)), 'should_texture': False, 'target_formats': ['glb']})


def retex_request(name, version='v1'):
    views = [meshy_image(name, v) for v in ('01_front', '03_left', '02_back', '04_right')]
    write_request(name, 'retex_' + version, {
        'model_url': f'@file:{name}/upload_{version}.glb', 'ai_model': 'meshy-7', 'enable_original_uv': True,
        'enable_pbr': True, 'texture_resolution': '4k', 'target_formats': ['glb'], 'multiview_image_urls': views})


def sheet(out, names):
    cell = 300
    canvas = Image.new('RGB', (cell * 6, cell * len(names)), (40, 38, 40))
    for row, name in enumerate(names):
        for col, view in enumerate(['concept_crop'] + VIEWS):
            path = os.path.join(folder(name), view + '.png')
            if not os.path.exists(path):
                continue
            image = Image.open(path).convert('RGBA')
            image.thumbnail((cell - 6, cell - 6))
            bg = Image.new('RGBA', image.size, (40, 38, 40, 255))
            canvas.paste(Image.alpha_composite(bg, image).convert('RGB'), (col * cell + 3, row * cell + 3))
    canvas.save(out, quality=85)
    print(out)


def main():
    command, rest = sys.argv[1], sys.argv[2:]
    if command == 'master':
        for name in rest:
            master(name)
    elif command == 'codex':
        codex(rest[0])
    elif command == 'st-request':
        st_request(*rest)
    elif command == 'retex-request':
        retex_request(*rest)
    elif command == 'sheet':
        sheet(rest[0], rest[1:])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
