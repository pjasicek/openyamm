# Codex brief: HD masters for the Archdevil (`rob_archdevil`, MonList 672 "Arch A", Maestro `xm1430`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind V, a variant of the Baa devil: the devil's
body and pose with new armour, horns, hair and beard; a NEW PAINT for all of it). Part list from lane L2:
`references_hd/BRIEF.md`. Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_archdevil_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy.

## Base (the body shape authority)

- The accepted devil masters: `level_generation/creatures/rob_devil_claude/references_hd/` `00_three_quarter.png` …
  `04_right.png` (sha256 00 `90c1fb02`, 01 `ad56d941`, 02 `2dcecaa8`, 03 `fb4ec66a`, 04 `1e0b5693`), 1024 x 1536
  portrait. The new parts are skinned to the devil's rig, so the figure under the armour is the devil's figure.
- The devil: a tall lean muscular crimson-red man, bald, pointed ears, two short dark curved horns, a bone-tooth
  necklace, a belt with a skull buckle and a long dark-brown loincloth front and back, bare arms and legs, bare feet,
  arms hanging down and slightly out with open five-finger hands.
- **The devil masters are "body shape and pose: keep".** Each new master is an EDIT of the devil master of the same
  view: same canvas, scale, position, stance, arm angle and open hands; the outline at the HANDS, FEET and HEAD (the
  skull, not the horns) stays within a few pixels of the devil's. **Do not copy Maestro's crossed arms**: the arms stay
  down as the devil's. **No whip, no prop**: both hands empty and open.

## New parts (kind V)

Drawn in place on the devil's body (they replace the devil's horns, necklace, belt and loincloth):

- **Horns** (replace the devil's): large pale grey-ivory RAM horns, ridged; from the temples they curl back, down and
  forward into a full spiral beside each side of the head; each coil about two-thirds of the head's height. No crown of
  small spikes.
- **Hair, face**: black hair swept straight back to the nape; a long thin black chin beard (goatee); pointed ears;
  YELLOW glowing eyes with orange flame marks rising over the brows; the same crimson skin as the devil.
- **Pauldrons**: wide black leather pauldrons in layered ridges, edged in orange-gold, sweeping out and up to a point
  past each shoulder; rigid, riding the collarbone and the upper arm.
- **Cuirass**: a black glossy leather vest from chest to waist, orange-gold trim. On the chest a large RED circular
  sigil (a figure in a ring); on the back a red winged sigil with a skull-like crest; a round red pentagram buckle at
  the waist.
- **Bracers**: silver chain wrapped round both forearms, wrist to elbow.
- **Tabard**: a long black leather FRONT panel and BACK panel from the waist to the knee, orange-gold edges, a red
  sigil on the panel's right half (front and back). A clear gap between each panel and the thighs at the sides.
- **Tassets**: at each hip, layered short brown-tan leather strips with small silver pendants hanging from them.
- **Legs**: black tight leggings from the waist to the knee; black shin greaves with orange-red flame filigree and a
  pointed knee cap, on the front of the shins only; the bare red calves behind them wrapped with silver chains; bare
  red feet as the devil's.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Archdevil (672, boss) | `xm1430` | `references_hd/` |

One tier: no B/C masters.

## Runs

- **RUN 1**: ONLY `00_three_quarter.png`, an edit of the devil `00_three_quarter.png` with the new parts. Stop after it.
- **RUN 2 (after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png` (facing IMAGE LEFT), `04_right.png`
  (facing IMAGE RIGHT), each an edit of the devil master of the same name, with the selected 00 as the paint and parts
  authority.
- At most ONE corrective regeneration per view; pick the draft whose hands, feet and head lie closest to the devil
  master. Keep each return's own alpha unchanged (do NOT threshold, key, copy or rebuild alpha).
- Later, after the body masters pass review: a head turnaround (Claude's separate brief).

## Inputs

RUN 1: 1. the devil `00_three_quarter.png` (**body shape and pose: keep**); 2.
`level_generation/creatures/rise_of_baa/native/xm1430/standing_views.png` (Maestro's ORIGINAL five-view sheet,
transparent PNG, palette index 0 is background; views 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter,
4 back; in view 0 the figure's right hand is on the IMAGE LEFT): **design, outfit and palette authority** (not pose: his
arms are crossed there). RUN 2 adds 3. `native/xm1430/attack_front.png` (arms uncrossed: the chest sigil, bracers and
pauldrons seen clearly).

## Deliverables (transparent background, 1024 x 1536 portrait, unresized returns)

`00_three_quarter.png` … `04_right.png`, `generation_runs.json` (id, prompt, inputs with sha256, output, selected flag,
reason, superseded runs), and after RUN 2 a `selected_views_review.png`. Raw drafts in `raw/`.

## Prompt content

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Dress an existing 3D game character's reference image (the supplied
devil) in the armour and look of an existing game unit (the supplied original low-resolution sprites), as a modelling
and texture reference for that SAME body. Keep the body, stance, arm angle and open hands of the base image exactly.
Transparent background, no floor, no shadow, no text, even soft neutral studio light, semi-realistic game materials
with sharp fine detail.

Do NOT: cross the arms or close the hands; draw a whip, weapon or any held object; keep the devil's short horns,
necklace, skull belt or brown loincloth; add wings, a tail, a cape or a crown of spikes; crop the horns or feet.
