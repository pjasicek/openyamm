#!/usr/bin/env python3
"""Codex briefs for the three creature masters (design references for the add-ons; the body is the existing
Kreegan rig and is never sent to Meshy).  creature_briefs.py write | run <creature>"""
import os
import subprocess
import sys

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(PROJECT, '..', '..', '..'))
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']

COMMON_HEAD = """Scope: image generation only. Write ONLY into `{out}/`. Do not edit any other file, do not run builds, do not
call Meshy. Use your built-in image generation tool.

The body already exists as a rigged 3D model: the Hesper Kreegan demon body (inputs 1-5 are its accepted HD views
in its modelling pose: maroon veined flesh, purple-black triangle-tessellated chitin, bone spikes, claws and two small
temple horns, a leather harness with a bone skull clasp). These new views are DESIGN REFERENCES for ARMOUR AND
EQUIPMENT ADD-ONS that will be modelled separately and mounted rigidly on that body. So the body's pose, anatomy,
proportions, colours and silhouette must match inputs 1-5 view for view; only the add-ons described below are new.

Attached inputs, in order:
1. `inputs/kreegan_00_three_quarter.png` - body authority, three-quarter view (same camera for 00).
2. `inputs/kreegan_01_front.png` - front view (match it for 01_front).
3. `inputs/kreegan_02_back.png` - back view (match it for 02_back).
4. `inputs/kreegan_03_left.png` - the creature's LEFT side (match it for 03_left; the face points to image-left).
5. `inputs/kreegan_04_right.png` - the creature's RIGHT side (match it for 04_right; the face points to image-right).
{extra_inputs}

## Deliverables (5 images, true transparent background, 1024 x 1536 portrait, unresized returns)
- `00_three_quarter.png` (same camera as input 1), `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`
  (cameras as inputs 2-5). Generate 00 FIRST; then 01-04 with your selected 00 as an extra input so all five show the
  same creature and the same add-ons. Also write `generation_runs.json` (id, prompt, inputs with sha256, output path,
  selected flag, reason, superseded runs) and a `selected_views_review.png` contact sheet of 00-04. At most one
  corrective regeneration per view.

## Prompt content (adapt per view)
TASK CONTEXT - FANTASY GAME 3D MODELLING REFERENCE: the exact body, pose and proportions of inputs 1-5, now equipped
as described. ONE complete creature, full body including every horn, spike, claw, both feet and the whole tail, and
every add-on uncropped, centred, figure about 75 % of the canvas height, generous margins, near-orthographic camera
at chest height, true transparent background, no floor, no shadow, no scenery, no text. Even soft neutral studio
light (no dramatic light, no rim light, no coloured light): colours read as albedo. Sharp fine surface detail.
Pose identical to the matching input view: symmetrical A-pose, arms angled down and out as in inputs 1-5, legs apart,
feet flat, tail hanging, head level.

Add-on rules (all views): every add-on is a separate rigid piece that sits ON the body with a small visible gap or
clear overlap edge, so it can be modelled apart: plates follow the body's shape loosely, never fuse with the flesh.
Palette (Hesper hive, MM6 Hive look): near-black chitin with a dark purple cast in triangle-tessellated bevelled
plates; weathered bone (warm off-white to tan, darker at the root) for horns, spikes and blades; a FEW thin glowing
ember-orange seams; no gold, no ivory porcelain, no blue light unless stated.
"""

BRIEFS = {
    'pitlord': dict(
        title='Pit Lord (huge Kreegan brute)',
        extra=[('inputs/concept_pitlord.png', 'DESIGN of the add-ons (crop of the approved Hesper creature line-up '
                'painting: the Pit Lord). Copy its horns, chitin plates and bone scythe; its body pose is NOT the '
                'authority, inputs 1-5 are.')],
        body="""Add-ons of the Pit Lord (a huge, slow, horned brute that never staggers):
- HORNS: a massive pair of bone horns mounted on the head over the small temple horns, rising from the temples, curving
  out and up like a bull's then forward (as in the concept), each about 1.3 x the head's height, ridged, darker at
  the root, joined by a chitin brow plate over the forehead (the face stays visible).
- PAULDRONS: two huge spiked chitin shoulder plates (left and right mirrored), layered triangle plates with three to
  four curved bone spikes each pointing up and back, covering shoulder and upper arm top, standing a hand's width
  above the shoulder.
- CHEST PLATE: a chitin breastplate on the upper chest only (collarbone to the bottom of the ribs, nipple to nipple
  wide), triangle-tessellated, two ember seams; the leather harness straps pass over it; the belly stays flesh.
- BRACERS: chitin forearm guards (left and right mirrored) with a row of three bone spikes along the outer edge.
- GREAVES: chitin shin guards (left and right mirrored) from below the knee to the ankle, a bone spike at the knee.
- SCYTHE: held upright in the creature's RIGHT hand (image-left in the front view), the butt on the ground beside the
  right foot and the blade high above the head: a long bone haft (wrapped in dark sinew bands where the hand grips)
  with a huge curved bone blade at the top whose inner face is a lattice of bone ribs over dark red flesh, bone
  spines along its back edge (exactly as in the concept). The haft is about 1.25 x the creature's height.""",
        checks='two massive horns plus brow plate; two spiked pauldrons; breastplate; two bracers; two greaves; the '
               'scythe complete with the blade uncropped; the body matches inputs 1-5'),
    'tyrant': dict(
        title='Ossuary Tyrant (a Pit Lord in bone armour, boss)',
        extra=[('inputs/concept_pitlord.png', 'DESIGN of the Pit Lord (horns, scythe, proportions of the add-ons); '
                'the Tyrant replaces its chitin plates with BONE armour. Its body pose is NOT the authority.'),
               ('inputs/style_d07_ossuary.png', 'STYLE ONLY: the Ossuary of the Eaten (a fossil leviathan full of '
                'the bones of eaten races): its bone throne and skull niches show the bone material and mood.')],
        body="""Add-ons of the Ossuary Tyrant (boss: a Pit Lord who has armoured himself in the bones of eaten races):
- SKULL HELM: the huge skull of an eaten giant beast worn as a helm over the head, its upper jaw and eye sockets
  framing the demon's face (the face with its glowing ember eyes stays visible inside), two great curved horns rising
  from the skull's temples (bull-like then forward, like the Pit Lord's), a row of smaller teeth along the brow.
- BONE PAULDRONS: left and right mirrored: each a stack of shoulder blades and a small skull, bound with dark sinew,
  with three long rib spikes pointing up and back.
- RIBCAGE CUIRASS: a ribcage of a large eaten creature strapped over the chest and upper belly as armour (the ribs
  wrap from a breastbone down the middle round to the sides), the demon's flesh visible between the ribs, the leather
  harness straps over it.
- BONE BRACERS and BONE GREAVES: left and right mirrored: long bones and vertebrae bound along the forearms and
  shins with sinew.
- SCYTHE: as the Pit Lord's (concept), held upright in the creature's RIGHT hand, but bone-white and larger, its
  haft built of fused vertebrae.
Bone here: aged ivory to tan, cracked, darker in recesses, some ember-orange glow inside the skull helm's eye
sockets only. No chitin plates on the add-ons (the body's own chitin stays).""",
        checks='skull helm with two great horns and the face visible; two bone pauldrons; ribcage cuirass; two bone '
               'bracers; two bone greaves; the vertebra scythe uncropped; the body matches inputs 1-5'),
    'harvester': dict(
        title='Sin-Harvester (Kreegan noble-priest, final boss of the Hall of Sins)',
        extra=[('inputs/concept_harvester.png', 'DESIGN (crop of the approved Sanctum painting showing the '
                'Sin-Harvester): his horn crown, chitin mantle, four arms and two curved blades. Its pose is NOT '
                'the authority, inputs 1-5 are.')],
        body="""Add-ons of the Sin-Harvester (a Kreegan noble-priest who harvests implants from living champions):
- HORN CROWN: a tall crown of chitin plates rising to a central point over the head with a pair of long curved bone
  horns sweeping out and up from it (as in the concept), mounted over the small temple horns.
- MANTLE: a high-collared chitin mantle over both shoulders: big angular triangle-tessellated plates rising as a
  pointed collar behind the head, covering the shoulders and the upper back, ending at mid-back, with a short
  triangular chest piece in front; dark purple-black with thin ember seams. (No long robe: legs and tail stay free.)
- SECOND PAIR OF ARMS: a second, slightly smaller pair of demon arms grows from the sides of the ribcage just under
  the upper arms (same maroon flesh, chitin forearm plates and bone claws as the main arms), angled down and forward.
  The main (upper) arms keep the A-pose of the inputs with their claws open (spell-casting hands).
- SURGICAL BLADES: each LOWER hand holds a long curved surgical blade: a sickle-like bone blade (about the length of
  the forearm) set in a hilt of ANCIENT technology (smooth silver-grey alloy with thin cold-blue light lines and a
  small cold-blue glowing core), the blade pointing forward and down.
- On the belt line: a short row of small bone hooks and Ancient steel scalpels hanging from the harness (small).""",
        checks='horn crown with two long horns; high-collared mantle ending at mid-back; four arms (the lower pair '
               'from the ribcage sides); two surgical blades with silver-grey Ancient hilts and cold-blue light; the '
               'body otherwise matches inputs 1-5'),
}


def brief(name):
    b = BRIEFS[name]
    out = os.path.join(PROJECT, 'references_hd', name)
    rel = os.path.relpath(out, REPO)
    extra_inputs = '\n'.join(f'{6 + i}. `{p}` - {d}' for i, (p, d) in enumerate(b['extra']))
    text = f"# Codex brief: HD design views of the Hesper {b['title']}\n\n"
    text += COMMON_HEAD.format(out=rel, extra_inputs=extra_inputs) + '\n' + b['body'] + '\n\n'
    text += ('Do NOT: change the body pose, arm angle, proportions, head shape, finger or toe count; add wings, '
             'capes or long robes; crop any horn, blade, foot or the tail; light the scene dramatically.\n\n')
    text += f"Checks per image: {b['checks']}; correct facing for 03/04; true transparent background.\n"
    with open(os.path.join(out, 'CODEX_BRIEF.md'), 'w') as handle:
        handle.write(text)
    return out


def run(name):
    out = brief(name)
    images = [os.path.join(out, 'inputs', f'kreegan_{v}.png') for v in VIEWS]
    images += [os.path.join(out, p) for p, _ in BRIEFS[name]['extra']]
    args = [os.path.join(REPO, 'level_generation/creatures/claude_shared/codex_slot.sh'), 'codex', 'exec',
            '-c', 'model_reasoning_effort=medium', '-s', 'workspace-write', '-C', REPO, '--skip-git-repo-check',
            '--add-dir', os.path.expanduser('~/.codex/generated_images'),
            '-o', os.path.join(out, 'codex_last_message.md')]
    for image in images:
        args += ['-i', image]
    prompt = (f'Follow the brief in {os.path.relpath(os.path.join(out, "CODEX_BRIEF.md"), REPO)} exactly. The attached '
              'images are its inputs in order. Produce the five reference images with your built-in image generation '
              'tool and save them as specified.')
    with open(os.path.join(out, 'codex_run.log'), 'w') as handle:
        result = subprocess.run(args, input=prompt, text=True, stdout=handle, stderr=subprocess.STDOUT, cwd=REPO)
    missing = [v for v in VIEWS if not os.path.exists(os.path.join(out, v + '.png'))]
    print('DONE', name, result.returncode, 'missing', missing, flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'write':
        for n in BRIEFS:
            print(brief(n))
    else:
        run(sys.argv[2])
