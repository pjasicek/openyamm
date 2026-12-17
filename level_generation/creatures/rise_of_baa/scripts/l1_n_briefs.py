#!/usr/bin/env python3
"""Lane L1, batch 3: write CODEX_BRIEF.md and TIERS.md for the N (new model) families of wave 2. Tier A is a new
master set from Maestro's frames; a later tier that differs in outfit or pattern is an EDIT of tier A's selected
masters (ORCHESTRATOR.md §4.1: keep the tier-A body), run with the R scripts (l1_r_run.sh, base = tier A's masters).
Identities read from rise_of_baa/work_l1/b3/<family>.png (2026-12-10).

    l1_n_briefs.py [family ...]
"""
import sys
from pathlib import Path

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")

FAMILIES = {
    "witch": dict(
        title="Baa witch (Coven Witch 775, Witch of Baa 776)", code="N4", set="xm1220", canvas="1024 x 1536 portrait",
        tiers="Tier A, Coven Witch (`xm1220`): these masters. Tier B, Witch of Baa (`xm1221`), differs in outfit (a "
              "purple armoured top with green-gem pauldrons, a navy skirt, red hair): a later edit of tier A's "
              "selected masters into `tier_b/` (same body and outline, its own paint), a separate paint on the same "
              "mesh. The Succubus (`xm1222`) is a variant of this mesh with horns (ORCHESTRATOR.md §4.2 N4): the head "
              "must leave room for horns, so the hair stays close to the skull on top. The staff is a prop.",
        what="a sorceress",
        identity="""- A tall slim adult woman, normal human proportions (head about one-eighth of body height), light warm skin,
  a calm stern face, green-grey eyes, dark red lips.
- Hair: long wavy golden-BLONDE hair, centre parted, lying close to the skull on top and falling over the shoulders
  and down the back to the shoulder blades.
- Top: a fitted dark RED-burgundy armoured bodice (fully covering the chest, a modest fantasy-armour cut) with thin
  GOLD ornamental metal filigree lines like glowing cracks over it; small pointed dark red shoulder guards.
- Arms: long dark red gloves to above the elbow, overlaid with the same gold filigree lines; bare upper arms.
- Waist: a dark red belt with a gold clasp; from it a long dark RED skirt of two wide panels open at the front centre
  (a narrow gap showing the legs), falling to the floor, with a darker red damask pattern and black edges.
- Legs: dark red leggings with gold filigree lines; knee-high dark red boots.
- Hands: five fingers each, slim, separated, with dark red nails.""",
        pose="""A-pose: arms about 35 degrees from vertical, elbows slightly bent, both hands open and EMPTY with fingers
relaxed and slightly spread, palms facing the thighs; legs straight, feet about shoulder width apart (the skirt
panels hang straight down around them); head level, looking forward.""",
        dont="""draw the staff, the fire orb or any held object; draw any glow, sparks or fire; add a hood, hat, horns or a
cape; change the colours (blonde hair, dark red outfit, gold filigree); show more skin than the stated cut; crop the
hair, hands, skirt hem or feet.""",
        checks="""long blonde hair close on top; the red armoured bodice and shoulder guards; the gold filigree on bodice,
gloves and leggings; the two-panel floor-length skirt open at the front; five fingers per hand, empty and open""",
    ),
    "wolf_raider": dict(
        title="Wolf Raider (798)", code="N5", set="xm1075", canvas="1536 x 1024 landscape",
        tiers="One monster, one sprite set `xm1075`: one master set. Rider and mount are one model on one rig "
              "(MODELS_3D.md N5). The scimitar is a prop. ORCHESTRATOR.md §4.2: the mounted length is gated by L3 "
              "against the maps that place it before any modelling; these masters do not wait for that gate.",
        what="a mounted raider (an orc rider on a big wolf)",
        identity="""- Rider: a muscular ORC man, grey-green skin, a heavy brow, small tusks from the lower jaw, pointed ears,
  long dark hair tied back under a polished BRONZE spiked dome helmet; a single large BRONZE pauldron on each
  shoulder (studded rims) held by brown leather straps crossing the bare chest; brown leather bracers; a dark brown
  leather kilt with tassets over the thighs; bare grey-green lower legs and feet (no stirrups).
- Mount: a huge heavy WOLF, as big as a horse, built like a panther-wolf: a massive head with a snarling open mouth
  and long fangs, small yellow eyes, thick shaggy dark-GREY to black fur, a big chest, heavy paws with dark claws, a
  bushy grey-white tail hanging down; over its back and flanks a long blanket of fine silver CHAINMAIL barding to
  mid-belly, a brown leather saddle with a short horn on top.
- The rider sits upright in the saddle, legs down either side of the wolf's flanks.
- Rider's hands: five fingers each; the right hand in a loose open fist held out beside the thigh (an empty grip, the
  scimitar is added later), the left hand resting on the saddle horn.""",
        pose="""The wolf stands square on all four legs, head forward and level, tail hanging; the rider sits straight
in the saddle, head level, looking forward. Identical in all five views.""",
        dont="""draw the scimitar or any weapon; draw reins, a bridle, stirrups or bags; give the wolf armour on the head
or legs; make the wolf small or dog-like; change the colours (grey-green orc, bronze helmet and pauldrons, grey-black
wolf, silver mail); crop the ears, helmet spike, paws or tail.""",
        checks="""the orc rider with tusks, bronze spiked helmet and two bronze pauldrons; the huge grey-black wolf with
an open fanged mouth; the silver mail barding and brown saddle; four paws on the floor line; the rider's right hand an
empty grip, left on the saddle horn""",
        views_note="(for the profiles: the WOLF's left / right side; the whole mount and rider in frame)",
    ),
    "spider": dict(
        title="Dread, Wolf and Black Widow Spider (733-735)", code="N (coordinator, 2026-12-10)", set="xm1202",
        canvas="1536 x 1024 landscape",
        tiers="Tier A, Dread Spider (`xm1202`): these masters. Tiers B (Wolf Spider, `xm1203`: plain glossy black with "
              "a red mark under the abdomen) and C (Black Widow, `xm1204`: black with a shaggy hairy abdomen) have the "
              "same body and differ in pattern and surface: later edits of tier A's selected masters into `tier_b/` "
              "and `tier_c/`. The coordinator's call: Maestro's long arched legs make this an N (MM6's `mm6_spi1` "
              "has short legs). Lane L8 holds the project lease; L1 writes only `references_hd/`.",
        what="a giant spider",
        identity="""- A giant spider with a SMALL body carried high and EIGHT very LONG, thin, arched legs: each leg rises
  steeply from the body to a high knee well above the body (about twice the body's height), then falls almost
  straight down to a fine pointed tip on the ground; the legs spread wide in a ring, the span about four times the
  body length.
- Body: a small rounded cephalothorax in front with a cluster of small dark eyes and two short curved fangs
  (chelicerae) under it, and a large egg-shaped ABDOMEN behind, carried level.
- Tier A colours: the legs glossy BLACK, with the upper segment (from the body to the knee) pale CREAM-tan and a cream
  band near each tip; the cephalothorax pale cream with dark spots; the abdomen pale CREAM-yellow with bold dark
  PURPLE-black spots and blotches in a symmetric pattern, a dark purple underside.""",
        pose="""Standing level on all eight leg tips, the body raised high between the knees, the legs evenly spread
(front pair reaching forward, rear pair back). Identical in all five views.""",
        dont="""draw webs, silk, a floor or shadow; add hair or fur on tier A; shorten or thicken the legs; add extra
eyes on stalks, wings or a tail; change the colours; crop any knee or leg tip.""",
        checks="""exactly EIGHT legs, all long, thin and arched with high knees, tips on one floor line; the small body
raised high; cream upper leg segments and cream bands; the cream abdomen with purple-black spots; fangs under the
eyes""",
        views_note="(01 front = looking at its face; 03 faces IMAGE LEFT, 04 faces IMAGE RIGHT)",
    ),
    "fire_elemental": dict(
        title="Fire Elemental family (Maestro `xm1040`-`xm1042`)", code="N (coordinator, 2026-12-10)", set="xm1040",
        canvas="1024 x 1536 portrait",
        tiers="Masters of the humanoid FIGURE only: the flames come from MM6's fire shells (`mm6_fie1_claude`), so no "
              "flame, fire or glow is drawn. Tier A (`xm1040`): these masters, the charred woman with flame hair. "
              "Tier B (`xm1041`, a molten man in yellow fire) and C (`xm1042`, a dark blue man with violet lightning "
              "cracks) are men in Maestro; with one mesh they become later edits of tier A's selected masters into "
              "`tier_b/` and `tier_c/` (tier A's body, their own paint), a difference from Maestro for the "
              "coordinator to confirm. Lane L8 holds the project lease; L1 writes only `references_hd/`.",
        what="a fire elemental's body (a humanoid figure that burns)",
        identity="""- A slim athletic adult woman's figure, normal human proportions, smooth sculpted body without
  clothing detail or anatomical detail (like a statue: a smooth chest, no nipples, a smooth groin).
- Skin: CHARRED dark brown-black like cooling lava rock, with thin glowing ORANGE-red cracks in sparse swirling lines
  over the body (painted, no light cast), darker on the back.
- Head: a calm face with closed-looking dark eyes; HAIR of long swept-back RED-orange locks like flames, streaming up
  and back from the head to about one head-height above it (solid sculpted hair, no fire).
- Hands: five fingers each, slim, separated; feet: bare, toes pointed.""",
        pose="""Floating A-pose: arms about 35 degrees from vertical, elbows slightly bent, hands open and empty, palms
toward the thighs; legs straight and together-ish with a small gap, feet pointed DOWN (toes toward the floor, as if
hovering); head level, looking forward.""",
        dont="""draw flames, fire, sparks, smoke or glow around the body; add clothing or armour; add anatomical detail;
raise a knee; change the colours (charred dark skin, orange cracks, red flame hair); crop the hair tips, hands or
feet.""",
        checks="""a smooth charred woman's figure with sparse orange cracks; red flame-like hair streaming up and back;
five fingers per hand, empty and open; feet pointed down; no fire around the body""",
    ),
}

TEMPLATE = """# Codex brief: HD master references for the {title} (`rob_{fam}`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind {code}, a new model). Procedure:
`level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_{fam}_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy.

Base project: none (new model).

## Tiers

{tiers}

## Runs

- **RUN 1** (this brief + the inputs below): generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (later, after Claude's gate): generate `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`
  with the selected `00_three_quarter.png` as input 1, so all five show the same creature, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1:
1. `level_generation/creatures/rise_of_baa/native/{set}/standing_views.png`: the ORIGINAL five-view sheet of the
   creature's first standing frame, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter,
   4 back. Transparent PNG: the transparent/empty area (palette index 0) is background, not creature.
   **Design, anatomy and palette authority** (not pose). In view 0 the creature faces the camera, so ITS right side
   is on the IMAGE LEFT. Views 1-3 turn its RIGHT side toward the camera (view 2 faces image right).
2. `level_generation/creatures/rise_of_baa/native/{set}/attack_front.png`: view 0 of every attack frame (face and
   details again; any weapon or effect is reference only and is NOT drawn).

RUN 2: 1. the selected `references_hd/00_three_quarter.png`; 2. and 3. the two images above.

## Deliverables (transparent background, {canvas}, unresized image-generation returns)

| File | View |
|---|---|
| `00_three_quarter.png` | front-right three-quarter (its right side turned toward the camera, like native view 1), camera at chest height, slightly above |
| `01_front.png` | straight in front; its RIGHT side on the IMAGE LEFT |
| `02_back.png` | straight behind; its RIGHT side on the IMAGE RIGHT |
| `03_left.png` | pure 90-degree profile of its LEFT side: it faces IMAGE LEFT |
| `04_right.png` | pure 90-degree profile of its RIGHT side: it faces IMAGE RIGHT |

{views_note}

Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet of the five selected views. Keep raw drafts in
`references_hd/raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A faithful high-definition reconstruction of an EXISTING game creature,
{what}, from the supplied original low-resolution pre-rendered sprites, as a 3D modelling reference. Not a new
design. ONE complete creature, whole body in frame, centred, generous margins (at least 40 px), near-orthographic
camera, transparent background, no floor, no shadow, no scenery, no text. Even soft neutral studio light (no dramatic
or coloured light, no rim glow) that still shows form. Credible, fully three-dimensional sculpt with semi-realistic
game materials and sharp fine detail.

Identity (from the native frames):
{identity}

Pose (identical in all five views): {pose}

Do NOT: {dont}

Checks per image (re-run before selecting): {checks}; whole body inside the frame with margins; true transparent
background (no checkerboard, no grey card, no shadow); {canvas}; for RUN 2, the same pose, proportions and details as
the selected 00, and the side views facing the stated direction.
"""


def write(fam: str) -> None:
    f = FAMILIES[fam]
    ref = C / f"rob_{fam}_claude" / "references_hd"
    (ref / "raw").mkdir(parents=True, exist_ok=True)
    text = TEMPLATE.format(fam=fam, views_note=f.get("views_note", ""), **{k: v for k, v in f.items()
                                                                          if k != "views_note"})
    (ref / "CODEX_BRIEF.md").write_text(text)
    (ref / "TIERS.md").write_text(f"# rob_{fam} tiers (lane L1, 2026-12-10)\n\n{f['tiers']}\n\nRead from each "
                                  f"tier's `standing_views.png` (`rise_of_baa/work_l1/b3/{fam}.png`).\n")
    print(f"rob_{fam}: {f['code']} {f['set']} {f['canvas']}")


for fam in sys.argv[1:] or FAMILIES:
    write(fam)
