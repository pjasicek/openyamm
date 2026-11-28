"""Codex briefs and runs for the weapon retexture masters (tp kit): guides from render_views.py of each weapon GLB
(references_hd/weapons/<w>/guides/mesh_*.png), masters painted onto them in the H-3/H-77 look.

    weapon_masters.py brief <w>...     write references_hd/weapons/<w>/CODEX_BRIEF.md
    weapon_masters.py codex <w>        run Codex through codex_slot.sh (blocking)
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(PROJECT, '..', '..', '..'))
STYLE = 'level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png'
WEAPONS = {
    'fang': ('the Noble fang, a one-handed curved sabre', 'blade of blackened bronze with a bright worn antique-gold '
             'edge bevel and engraved filigree, a thin ember-orange glowing line along the cutting edge; guard and '
             'pommel in antique gold with weathered bone spikes; grip wrapped in dark oxblood leather'),
    'sidearm': ('the Noble sidearm, a short ornate energy emitter carried in a holster', 'body of near-black chitin '
                'plates with a purple cast and antique-gold trims, a weathered bone grip, a small ember-orange glowing '
                'emitter crystal at the muzzle and a few thin ember seams'),
    'sfang': ("Lady Ssekh's fang, a long curved fang-shaped blade", 'blade of polished pale bone with a rose-carmine '
              'stain toward the root and a thin violet glowing line along the inner edge; guard of near-black chitin '
              'with rose-gold trims; grip wrapped in deep rose-carmine cloth'),
    'cleaver': ("Lord Mraal's phase cleaver, a huge two-handed cleaver", 'blade of obsidian iron (black-grey forged metal '
                'with a faint dark purple sheen, hammered texture, brighter worn grey edge bevel), deep violet glowing '
                'cracks across the blade, bone spikes on the back of the blade; long haft of black iron with bone bands'),
    'rifle': ("Lord Xith's storm rifle, a long two-handed energy rifle", 'gunmetal-black metal body and barrel with fine '
              'engraving, white-gold coil rings around the barrel, white-gold glowing capacitor slots and muzzle, '
              'weathered bone stock plates'),
}


def folder(w):
    return os.path.join(PROJECT, 'references_hd', 'weapons', w)


def brief(w):
    what, materials = WEAPONS[w]
    rel = os.path.relpath(folder(w), REPO)
    text = f"""# Codex brief: HD masters for {what} (Hesper, lane V-C2)

Scope: image generation only. Write ONLY into `{rel}/`. Do not edit any other file, do not run builds, do not call
Meshy. Use your built-in image generation tool.

These masters drive a Meshy RETEXTURE of an EXISTING 3D model whose shape is final. Show exactly the model's shape
(inputs 1-5) painted in the new material look.

## Inputs (attached, in this order)
1. `guides/mesh_front.png` (front), 2. `guides/mesh_left.png` (left side), 3. `guides/mesh_back.png` (back),
4. `guides/mesh_right.png` (right side), 5. `guides/mesh_tq.png` (three-quarter): renders of the existing model,
SHAPE AUTHORITY (their colours are the OLD look and are replaced).
6. `{STYLE}`: STYLE AUTHORITY (Hesper hellworld materials: tessellated chitin, bone, thin glowing seams).

## Deliverables (transparent background, 1024 x 1024, unresized returns)
`00_three_quarter.png` (matches input 5, generate FIRST), then with it as an extra input so the design is identical:
`01_front.png` (input 1), `02_back.png` (input 3), `03_left.png` (input 2), `04_right.png` (input 4). Same framing as
the inputs (the object at the same place and size as in its render). At most one corrective regeneration per view.
Also write `generation_runs.json` (prompt, inputs, output, selected flag).

## Prompt content
TASK CONTEXT - GAME ASSET TEXTURE REFERENCE: repaint the EXACT 3D object in the render (same silhouette, proportions,
parts in the same places) in a new material look. Not a new design. One object, centred as in the render,
transparent background, no floor, no shadow, no hands, no text. Even soft neutral studio light, no coloured light.
Semi-realistic hand-painted game materials with crisp fine detail, in the style of input 6.
Materials: {materials}.
Do NOT change the shape; do not add parts; no blue or cyan; no chrome; glowing parts only where named.
"""
    os.makedirs(folder(w), exist_ok=True)
    open(os.path.join(folder(w), 'CODEX_BRIEF.md'), 'w').write(text)
    print(os.path.join(rel, 'CODEX_BRIEF.md'))


def codex(w):
    g = os.path.join(folder(w), 'guides')
    images = [os.path.join(g, f'mesh_{v}.png') for v in ('front', 'left', 'back', 'right', 'tq')] + [os.path.join(REPO, STYLE)]
    args = [os.path.join(REPO, 'level_generation/creatures/claude_shared/codex_slot.sh'), 'codex', 'exec', '-s',
            'workspace-write', '-C', REPO, '--skip-git-repo-check']
    for i in images:
        args += ['-i', i]
    prompt = (f'Follow the brief in {os.path.relpath(folder(w), REPO)}/CODEX_BRIEF.md exactly. The attached images are '
              'its inputs 1-6 in order. Produce the images with your built-in image generation tool and save them as specified.')
    with open(os.path.join(folder(w), 'codex_run.log'), 'w') as log:
        r = subprocess.run(args, input=prompt, text=True, stdout=log, stderr=subprocess.STDOUT)
    print('DONE', w, r.returncode, flush=True)


if __name__ == '__main__':
    {'brief': lambda ws: [brief(w) for w in ws], 'codex': lambda ws: [codex(w) for w in ws]}[sys.argv[1]](sys.argv[2:])
