#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator item 19): briefs for the plate-armoured woman rebuilt as a NEW model on Maestro's
slim figure (`rob_plate_woman_n_claude`; the installed R version `rob_plate_woman_claude` stays until this replaces
it). Writes references_hd/CODEX_BRIEF.md, TIERS.md, tier_b/TIER_BRIEF.md, tier_c/TIER_BRIEF.md and head/BRIEF.md.
Tier designs read from rise_of_baa/native/xm1055-xm1057 standing_views.png and attack_front.png.
"""
from pathlib import Path

P = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd")

BODY = """- A SLIM, athletic adult WOMAN of normal human proportions (head about one-eighth of body height), long legs, a
  narrow waist, a fit but feminine figure; light warm skin; a calm, firm face.
- The same body under every tier: the armour is close-fitting over it (a fitted bodysuit of scale or mail with plates
  on it), so the limbs and torso keep one shape."""

POSE = """A-pose: arms about 35 degrees out from vertical, elbows slightly bent. The LEFT hand open and EMPTY, five
separated relaxed fingers, palm toward the thigh. The RIGHT hand (on the IMAGE LEFT in the front view) closed round
the sword's grip, the sword held as Maestro shows it (right hand, blade up), but angled so it stays clear: the blade
rises from the fist upward and OUTWARD, about 30 degrees out from vertical, edge forward, never crossing the body,
the arm or the head. Legs straight, feet planted flat about shoulder width apart, toes forward. Head level, looking
forward."""

TIER_A = """- Helmet: a polished SILVER open-faced helmet (an open kettle helm: a rounded skull with a short flared brim
  all round and a low central ridge), thin GOLD trim at the brim; the face fully visible.
- Hair: long straight dark-BLOND hair falling from under the helmet over the shoulders to the upper chest in front,
  and down the back to the shoulder blades.
- Torso: a fitted bodysuit of SILVER fish-scale mail (small overlapping rounded scales) to a high collar; over it a
  polished SILVER breastplate shaped to the bust, a dark band at the waist, and a shield-shaped silver PLACKART over
  the belly with a faint engraved knot ornament.
- Shoulders: large rounded polished SILVER pauldrons of two or three lames each, with an engraved spiral on the top
  plate.
- Arms: silver scale mail sleeves; silver plate vambraces on the forearms; dark steel gauntlets with five fingers.
- Hips: a short flared skirt of overlapping vertical silver tasset bands, to mid-thigh.
- Legs: BLACK fitted leggings on the thighs; silver knee cops; silver plate greaves with dark straps and small gold
  buckles; dark steel sabatons with silver toe plates.
- Sword: a CURVED single-edged sword (a slim scimitar/sabre), polished steel blade about as long as her arm, a small
  dark steel guard, a dark brown grip."""

TIER_B = """- No helmet: bareheaded, with long straight GREY-SILVER hair (dark-grey roots, silver lengths), centre parted,
  falling over the shoulders to the upper chest in front and down the back to the shoulder blades; tanned skin.
- Torso: a fitted bodysuit of steel-BLUE scale mail (large rounded scales, a dark navy ground between them) to a high
  collar; polished BLUE plate cups over the bust; a small gold oval clasp at the collar.
- Shoulders: very large layered steel-BLUE pauldrons of scalloped, feather-like plates, wider than tier A's.
- Arms: bare upper arms showing tanned skin through cut-outs between the pauldron and the forearm; dark NAVY cloth
  wraps on the forearms with blue bracers.
- Hips and legs: a brown leather belt with a buckle slung low over the hips; no skirt; long BLUE plate tassets on the
  front and sides of the thighs over the blue scale mail; blue plate knee cops and greaves; plain BROWN leather
  shoes.
- Sword: a long WAVY-bladed sword (a flamberge with a serpentine blade), polished steel, an ornate GOLD cross-guard
  with curled ends, a dark grip, a gold pommel."""

TIER_C = """- Helmet: a CLOSED SILVER helm (a rounded skull and cheek plates) with a broad GOLD visor band across the eyes
  (a narrow dark eye slit in it, no eyes visible); below the visor only her mouth and chin show (dark brown skin,
  dark red lips), as Maestro shows; no hair visible; no plume.
- Torso: an ornate SILVER cuirass shaped to the bust with GOLD edges and gold flame-like engravings (no strap: the
  dark diagonal across her chest in Maestro's front view is the sword blade); at the waist and hips a short skirt of
  fine pale GOLD chain mail.
- Shoulders: very large SPIKED SILVER pauldrons sweeping outward and up into three or four sharp points each, with
  GOLD flame engravings; wider than tier A's.
- Arms: dark maroon-brown leather upper sleeves; silver and gold plate vambraces and couters; silver gauntlets with
  five fingers.
- Hips and legs: silver hip tassets edged in gold over the mail skirt; silver cuisses; large rounded polished GOLD
  knee cops; silver greaves with gold edges; silver sabatons.
- Sword: a long STRAIGHT double-edged sword, a steel blade with a darker etched central fuller, a simple steel
  cross-guard, a dark grip."""

CODEX_BRIEF = f"""# Codex brief: HD master references for the plate-armoured woman, new model (`rob_plate_woman_n`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md`, coordinator item 19 (2026-12-11): the user
approved rebuilding the plate-armoured woman (Veteran 718, Zealot 719, Executioner 723) on Maestro's slim figures as a
NEW model. The installed R version (`rob_plate_woman_claude`, a repaint of the MM6 knight) stays until this replaces
it. Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_plate_woman_n_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy.

Base project: none (new model, not conformed to any base).

## Tiers

See `TIERS.md`. All three tiers are ONE body, built and posed alike; tier A's `00_three_quarter.png` becomes the Meshy
model input. Tiers B and C are later EDITS of tier A's selected masters (`tier_b/`, `tier_c/`, each with its
`TIER_BRIEF.md`): the same body, pose and limbs, with their own helmet or hair, pauldrons, hip armour, sword and
paint.

## Runs

- **RUN 1** (this brief + the inputs below): generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (later, after Claude's gate): generate `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`
  with the selected `00_three_quarter.png` as input 1, so all five show the same figure, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1:
1. `level_generation/creatures/rise_of_baa/native/xm1055/standing_views.png`: the ORIGINAL five-view sheet of tier
   A's first standing frame, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter,
   4 back. Transparent PNG: the transparent/empty area (palette index 0) is background, not figure.
   **Design, anatomy and palette authority** (not pose). In view 0 she faces the camera, so HER right side is on the
   IMAGE LEFT. Views 1-3 turn her RIGHT side toward the camera (view 2 faces image right).
2. `level_generation/creatures/rise_of_baa/native/xm1055/attack_front.png`: view 0 of every attack frame (face,
   helmet, armour and the sword's shape and grip again).

RUN 2: 1. the selected `references_hd/00_three_quarter.png`; 2. and 3. the two images above.

## Deliverables (transparent background, 1024 x 1536 portrait, unresized image-generation returns)

| File | View |
|---|---|
| `00_three_quarter.png` | front-right three-quarter (her right side turned toward the camera, like native view 1), camera at chest height, slightly above |
| `01_front.png` | straight in front; her RIGHT side (the sword hand) on the IMAGE LEFT |
| `02_back.png` | straight behind; her RIGHT side (the sword hand) on the IMAGE RIGHT |
| `03_left.png` | pure 90-degree profile of her LEFT side: she faces IMAGE LEFT |
| `04_right.png` | pure 90-degree profile of her RIGHT side (the sword side): she faces IMAGE RIGHT |

Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet of the five selected views. Keep raw drafts in
`references_hd/raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A faithful high-definition reconstruction of an EXISTING game
character, a slim armoured swordswoman, from the supplied original low-resolution pre-rendered sprites, as a 3D
modelling reference. Not a new design. ONE complete figure, whole body and the whole sword in frame, centred, generous
margins (at least 40 px), near-orthographic camera, transparent background, no floor, no shadow, no scenery, no text.
Even soft neutral studio light (no dramatic or coloured light, no rim glow) that still shows form. Credible, fully
three-dimensional sculpt with semi-realistic game materials (polished but not mirror-like metal) and sharp fine
detail.

Body (the same in every tier):
{BODY}

Tier A, Veteran of Baa (from the native frames):
{TIER_A}

Pose (identical in all five views): {POSE}

Do NOT: draw a cape, shield, scabbard, plume or any second weapon; draw glow, sparks or blood; bulk her up into a
broad male figure or give her heavy plate that hides the slim body; let the sword touch or cross the body, arm or head;
change the colours (silver armour, black leggings, blond hair, gold trim only on the helmet brim and buckles); crop the
sword tip, the hands or the feet.

Checks per image (re-run before selecting): a slim woman with the open silver kettle helm and her face visible; long
blond hair; silver scale mail with the breastplate, shield-shaped plackart and the flared tasset skirt; two rounded
pauldrons; black thighs, silver knee cops and greaves; the curved sword in her RIGHT hand, blade up and outward, clear
of the body; the left hand open and empty with five fingers; both feet flat and apart; whole figure inside the frame
with margins; true transparent background (no checkerboard, no grey card, no shadow); 1024 x 1536; for RUN 2, the same
pose, proportions and details as the selected 00, and the side views facing the stated direction.
"""

TIERS = """# rob_plate_woman_n tiers (lane L1, 2026-12-11, coordinator item 19)

- A: Veteran of Baa (718), Maestro `xm1055`, folder `references_hd/`
- B: Zealot of Baa (719), Maestro `xm1056`, folder `references_hd/tier_b/`
- C: Executioner of Baa (723), Maestro `xm1057`, folder `references_hd/tier_c/`

One body for all three (the coordinator's order): Maestro's three women share one slim figure, and the armour on the
torso, arms and legs is close-fitting, so it is paint on one mesh. Tier A's `00_three_quarter.png` is the Meshy model
input. Tiers B and C are EDITS of tier A's selected masters: the same body, pose and limbs; they differ in outfit
(their own masters, not colour ramps alone) in these places, which are separate parts on the mesh:

| Part | A Veteran | B Zealot | C Executioner |
|---|---|---|---|
| Helmet | open silver kettle helm, gold brim trim | none | closed silver helm, gold visor band (mouth and chin show) |
| Hair | long straight blond, under the helm | long straight grey-silver, bareheaded | hidden (none needed) |
| Pauldrons | large rounded silver, spiral engraving | very large scalloped blue plates | very large spiked silver, gold flames |
| Hip armour | short flared tasset skirt | none (long thigh tassets, low belt) | gold mail skirt and hip tassets |
| Sword (prop) | curved sabre | wavy flamberge, gold guard | long straight sword |

The hair is one long straight shape in A and B, so one hair part can carry both (blond and grey-silver paint). The
helmets, the three pauldron shapes, the hip armour and the swords are separate parts per tier. The swords are drawn in
the masters (the coordinator's order) as Maestro holds them, in the right hand, blade up, angled outward so the mesh
can separate them. Tier C's closed helm hides the face; A's and B's faces are on the 1K head views in `head/`,
`tier_b/head/` and `tier_c/head/` (front, left, back and right per tier, from the selected body masters).

Read from each tier's `standing_views.png` and `attack_front.png` in `rise_of_baa/native/xm1055`-`xm1057`.
"""

TIER_TEXT = """# Tier brief: {name} (`{setid}`), `rob_plate_woman_n` {sub}

An EDIT of tier A's selected masters in `references_hd/` (one mesh for all tiers): the SAME body, pose, proportions,
limbs, hands, feet, canvas, scale and position as tier A's same-named master. Change ONLY:
- the head: {head};
- the pauldrons, the hip armour and the sword, to this tier's (below; they may change the outline there);
- the paint of all the armour, read from Maestro's `rise_of_baa/native/{setid}/standing_views.png` and
  `attack_front.png`.
The arms, legs, torso and feet keep tier A's outline (close-fitting armour is painted on the same body; knee cops
may stand out a little). The sword stays in the RIGHT hand with tier A's grip and blade angle, clear of the body.
Follow `references_hd/CODEX_BRIEF.md` for everything else (views, canvas, records, do-not list, checks).

{mapping}
"""

HEAD_TEXT = """# Codex brief: 1K head views, `rob_plate_woman_n` tier {tier} ({name})

Lane L1, 2026-12-11 (coordinator item 19). Scope: image generation only. Write ONLY into
`level_generation/creatures/rob_plate_woman_n_claude/references_hd/{sub}head/`. No builds, no Meshy. Use your built-in
image generation tool. For the model's 1K head set.

## Inputs (attach, in order)
1. `raw/input_front_head.png`: the head of this tier's accepted front master (`{up}01_front.png`), enlarged 3x on grey.
2. `raw/input_three_quarter_head.png`: the head of the accepted three-quarter master, 3x on grey.
3. `raw/input_left_head.png`: the head of the accepted left profile, 3x on grey.
4. `{up}01_front.png`: the whole accepted front master (proportions, colours).
5. `level_generation/creatures/rise_of_baa/native/{setid}/standing_views.png`: Maestro's frames, identity only.

Inputs 1-4 are the face, hair, helmet and skin authority: the head views must be the SAME woman as the body masters.
Read the face from inputs 1-3, but deliver true transparency.

## Deliverables: 1024 x 1024, true transparent background
| File | View |
|---|---|
| `01_front.png` | straight front, head level |
| `02_back.png` | straight behind |
| `03_left.png` | pure 90-degree profile of her LEFT side: she faces IMAGE LEFT (only one eye visible) |
| `04_right.png` | pure 90-degree profile of her RIGHT side: she faces IMAGE RIGHT |

Bust only: {bust}, cut flat at the base of the neck just above the collar and the pauldrons. No pauldrons, no
breastplate, no sword.

Identity: {identity}

Camera: orthographic, even soft neutral studio light, no cast shadows, centred, the head {fill} filling about 70 % of
the image height and the same scale and the same head height in all four views. The head faces exactly along the view
(no turn, no tilt). No text, no floor.

Generate `01_front.png` first and use it as an input for the others. At most one corrective regeneration per view.
Keep raw returns in `raw/`. Write `generation_runs.json` and a contact sheet `selected_views_review.png`.

Checks: identical framing and scale; true 90-degree profiles facing the stated side; true transparency (alpha 0
outside, no faint aura); the same face, hair and helmet as inputs 1-4.
"""

TIER_ROWS = {
    "tier_b": ("Zealot of Baa (719)", "xm1056", "no helmet: her long straight GREY-SILVER hair (the hair is one shape "
               "with tier A's, only its colour differs) and her tanned face", "Tier B paint:\n" + TIER_B),
    "tier_c": ("Executioner of Baa (723)", "xm1057", "tier C's CLOSED silver helm with the gold visor band (only her mouth and chin show below it, no hair)",
               "Tier C paint:\n" + TIER_C),
}

HEADS = {
    "": ("A", "Veteran of Baa", "xm1055", "the head with the open silver kettle helm and the long blond hair, cut at "
         "the shoulders' top line", "light warm skin, a calm firm face, the open SILVER kettle helm (rounded skull, "
         "short flared brim, low central ridge, thin gold trim at the brim) sitting on the head, the face fully "
         "visible; long straight dark-BLOND hair from under the helm over the shoulders", "with the helm and hair"),
    "tier_b/": ("B", "Zealot of Baa", "xm1056", "the bare head and the long grey-silver hair, cut at the shoulders' "
                "top line", "tanned skin, a calm firm face, no helmet; long straight GREY-SILVER hair, centre parted, "
                "close to the skull on top and falling over the shoulders and down the back", "with the hair"),
    "tier_c/": ("C", "Executioner of Baa", "xm1057", "the closed helm and the neck below it",
                "the CLOSED polished SILVER helm: a rounded skull and cheek plates, a broad GOLD visor band across the eyes with "
                "a narrow dark eye slit (no eyes visible), gold flame engraving; below the visor only her mouth and chin (dark brown skin, dark red lips); no hair visible",
                "in its helm"),
}


def main() -> None:
    (P / "raw").mkdir(parents=True, exist_ok=True)
    (P / "CODEX_BRIEF.md").write_text(CODEX_BRIEF)
    (P / "TIERS.md").write_text(TIERS)
    for sub, (name, setid, head, mapping) in TIER_ROWS.items():
        d = P / sub
        (d / "raw").mkdir(parents=True, exist_ok=True)
        (d / "TIER_BRIEF.md").write_text(TIER_TEXT.format(name=name, setid=setid, sub=sub, head=head,
                                                           mapping=mapping))
    for sub, (tier, name, setid, bust, identity, fill) in HEADS.items():
        d = P / f"{sub}head"
        (d / "raw").mkdir(parents=True, exist_ok=True)
        up = "../" if not sub else "../"
        (d / "BRIEF.md").write_text(HEAD_TEXT.format(tier=tier, name=name, sub=sub, up=up, setid=setid, bust=bust,
                                                     identity=identity, fill=fill))
    for f in sorted(P.rglob("*.md")):
        print(f)


main()
