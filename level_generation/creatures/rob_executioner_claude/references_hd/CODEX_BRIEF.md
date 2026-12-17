# Codex brief: HD masters for the Archdevil Executioner (`rob_executioner`, MonList 667-669 and 671, Maestro `xm1024`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind V, a variant of the Baa devil: the devil's
body and pose with new armour, horns, hair and beard; a NEW PAINT for all of it; plus the scythe's prop masters). Part
list from lane L2: `references_hd/BRIEF.md`. Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_executioner_claude/references_hd/` (and
its `prop_scythe/`). Do not edit any other file, do not run builds, do not call Meshy.

## Base (the body shape authority)

- The accepted devil masters: `level_generation/creatures/rob_devil_claude/references_hd/` `00_three_quarter.png` …
  `04_right.png` (sha256 00 `90c1fb02`, 01 `ad56d941`, 02 `2dcecaa8`, 03 `fb4ec66a`, 04 `1e0b5693`), 1024 x 1536
  portrait. The new parts are skinned to the devil's rig, so the figure under the armour is the devil's figure.
- The devil: a tall lean muscular crimson-red man, bald, pointed ears, two short dark curved horns, a bone-tooth
  necklace, a belt with a skull buckle and a long dark-brown loincloth front and back, bare arms and legs, bare feet,
  arms hanging down and slightly out with open five-finger hands.
- **The devil masters are "body shape and pose: keep".** Each new master is an EDIT of the devil master of the same
  view: same canvas, scale, position, stance, arm angle and open hands; the outline at the HANDS, FEET and HEAD (the
  skull, not the horns) stays within a few pixels of the devil's. **Standing on both feet** as the devil (Maestro's
  figure floats with one knee raised: do not copy that). **No scythe**: both hands empty and open.

## New parts (kind V)

Drawn in place on the devil's body (they replace the devil's horns, necklace, belt and loincloth). Lighter than the
Archdevil's armour: no pauldrons, no tabard, no chains.

- **Skin**: darker than the devil's crimson: a deep MAROON-brown red, everywhere.
- **Horns** (replace the devil's): ivory-white horns darkening to brown at the tips, from the temples sweeping out and
  back with ONE open twist, the tips turning up; open curves (not a closed spiral); each about the length of the head.
- **Hair, face**: black hair swept back; a black goatee; pointed ears; BURNING eyes: an orange-yellow fire glow
  covering the eye sockets.
- **Vest**: a sleeveless black vest of fine scale or studded leather, gold-yellow trim at the neck, armholes and hem; a
  gold skull at the top of the chest and a gold pentagram in a circle on the chest. Back: plain black with gold trim
  in a V.
- **Shoulders**: small black shoulder caps with gold trim, each with ONE curved bone-ivory spike pointing out and up.
- **Wrists**: black leather wristbands with a gold edge; the arms otherwise bare.
- **Skirt**: pteruges to mid-thigh: hanging strips alternating black and dark red, each with a gold rivet near its
  foot, over a short black scale underskirt. Small gaps between the strips, and between the strips and the thighs.
- **Legs**: bare to the knee; olive-gold metal greaves from the knee to the ankle with a gold skull on the shin, dark
  leather straps under them; bare maroon feet.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Archdevil A/B/C (667-669, 671) | `xm1024` | `references_hd/` |

One palette and one tint for every row: one master set; B and C become colour ramps.

## Runs

- **RUN 1**: ONLY `00_three_quarter.png`, an edit of the devil `00_three_quarter.png` with the new parts. Stop after it.
- **RUN 2 (after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png` (facing IMAGE LEFT), `04_right.png`
  (facing IMAGE RIGHT), each an edit of the devil master of the same name, with the selected 00 as the paint and parts
  authority.
- **PROP RUN (scythe, after RUN 1 passed)**: into `prop_scythe/`, 1254 x 1254 square, the scythe ALONE (no hand, no
  body), centred with at least 60 px transparent margins, near-orthographic:
  `00_three_quarter.png` (a three-quarter view, generated first), `01_face.png` (flat side view, the blade's face to
  the camera), `02_edge.png` (edge view, along the blade's plane), the last two with the selected prop 00 as an extra
  input. The scythe: a long straight dark red-brown wooden haft (in the body's scale about 0.95 of the figure's height),
  a red cloth wrap at the hand position in the upper third and another just under the head, three steel rings near
  the butt and a steel end cap; the head a long curved steel CRESCENT blade sweeping forward and down from the top,
  a few notches near its root, and a short hooked spike on the back side; polished grey steel with darker edges.
  Inputs: `native/xm1024/standing_views.png` and `native/xm1024/attack_front.png` (the scythe at every angle).
- At most ONE corrective regeneration per view. Keep each return's own alpha unchanged (do NOT threshold, key, copy or
  rebuild alpha).

## Inputs

RUN 1: 1. the devil `00_three_quarter.png` (**body shape and pose: keep**); 2.
`level_generation/creatures/rise_of_baa/native/xm1024/standing_views.png` (Maestro's ORIGINAL five-view sheet,
transparent PNG, palette index 0 is background; views 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter,
4 back; in view 0 the figure's right hand is on the IMAGE LEFT): **design, outfit and palette authority** (not pose:
he floats with a raised knee and holds the scythe there).

## Deliverables

Body: `00_three_quarter.png` … `04_right.png` (transparent, 1024 x 1536 portrait, unresized returns). Prop:
`prop_scythe/00_three_quarter.png`, `01_face.png`, `02_edge.png`. Per folder `generation_runs.json` and a
`selected_views_review.png`; raw drafts in `raw/`.

## Prompt content

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Dress an existing 3D game character's reference image (the supplied
devil) in the armour and look of an existing game unit (the supplied original low-resolution sprites), as a modelling
and texture reference for that SAME body. Keep the body, stance, arm angle and open hands of the base image exactly.
Transparent background, no floor, no shadow, no text, even soft neutral studio light, semi-realistic game materials
with sharp fine detail.

Do NOT: raise a knee or float; close the hands or hold anything; keep the devil's short horns, necklace, skull belt or
brown loincloth; add pauldrons, a tabard, chains, wings, a tail or a cape; crop the horns or feet.
