# Codex brief: HD modelling references for the Orc (World of Xeen, Clouds image 6)

Scope: image generation only. Write ONLY into `level_generation/creatures/xeen_orc_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

This is the **Orc** of Might and Magic IV: Clouds of Xeen (1992), rebuilt as a 3D creature for an MM6-8-style
first-person RPG. The original game drew it only from the FRONT, as small low-resolution sprites. Your job is a
faithful high-definition reconstruction of that creature as a 3D modelling reference, not a new design.

## Inputs (attached in this order)

Run 1 and run 2 (the body):
1. `native/sheet_standing_front.png`: two ORIGINAL standing frames (front view), enlarged 4x with hard pixels. This is
   the identity, proportion and colour authority. The flat grey background and the black ground shadow are NOT part
   of the creature. The round silver shield and the spear are props: do NOT draw them on the body.
2. `native/sheet_attack.png`: two ORIGINAL attack frames (the green cloud is a spell effect: ignore it). The right one
   shows the face and the open hand more clearly.
3. (run 2 only) the selected `references_hd/00_three_quarter.png`.

Run 3 (the props, separate invocation):
1. `native/sheet_standing_front.png` (the spear and the round shield).
2. `native/sheet_d40_sword.png`: the Darkside Orc Guard's frames (the sword).
3. `native/sheet_d43_staff_helm.png`: the Darkside Orc Shaman's frames (the staff and the horned skull helm; the fire
   ring is a spell effect).

## Deliverables

Body (runs 1 and 2): 1024x1536 portrait, the whole figure inside the frame with at least 60 px of margin on every
side, unresized returns, true transparent background, no floor, no ground shadow, no text:

| File | View |
|---|---|
| `00_three_quarter.png` | the body in A-pose, front three-quarter: the face toward image RIGHT and turned about 35 degrees toward the camera (we see the face and the orc's LEFT side), camera at chest height, slightly above |
| `01_front.png` | straight front, symmetric A-pose |
| `02_back.png` | straight back |
| `03_left.png` | the orc's LEFT side: strict 90 degree profile, the face toward image LEFT |
| `04_right.png` | the orc's RIGHT side: strict 90 degree profile, the face toward image RIGHT |

Props (run 3), each the prop ALONE (no hand, no person), true transparent background, flat even light, no text:

| File | Canvas | Content |
|---|---|---|
| `05_spear.png` | 1536x1024 landscape | the spear lying horizontally, steel head to image RIGHT, seen from the broad side, full length uncropped |
| `06_shield.png` | 1536x1024 landscape | the round shield twice side by side: LEFT the outer face seen straight on, RIGHT the inner (back) face seen straight on with its arm strap and hand grip |
| `07_sword.png` | 1536x1024 landscape | the sword lying horizontally, point to image RIGHT, hilt LEFT, seen flat-on (broad side of the blade) |
| `08_staff.png` | 1536x1024 landscape | the staff lying horizontally, crystal head to image LEFT, seen from the side |
| `09_skull_helm.png` | 1536x1024 landscape | the horned skull helm twice: LEFT straight front, RIGHT strict side profile facing image RIGHT, no head inside |

Run 1: generate `00_three_quarter.png` only, check it, at most one corrective regeneration, then stop.
Run 2 (separate invocation): `01`-`04` with the selected `00` as input 3. At most one corrective regeneration per view.
Run 3 (separate invocation): `05`-`09`. At most one corrective regeneration per image.

## Prompt content for the body (adapt per view)

TASK CONTEXT - GAME ASSET: a faithful high-definition 3D modelling reference of the Orc from the 1992 game Might and
Magic IV: Clouds of Xeen, reconstructed from its original low-resolution front sprite. Not a new design. Use case: 3D
character modelling reference sheet view. Near-orthographic camera, even soft neutral studio light (no dramatic
lighting, no rim light, no strong shadows: the light is baked into the texture), painterly-realistic game materials,
sharp fine detail.

Identity (from the original frames): a squat, stocky, brutish orc about 1.6 m tall: a big barrel chest and round pot
belly, broad heavy shoulders, thick short neck, strong arms, short sturdy slightly bowed legs. SKIN: warm reddish
medium-brown (ochre-brown, like the sprite), smooth with muscle shading, no green.
HEAD: a pig-like face. A broad flat upturned PIG SNOUT with two big round nostrils in the middle of the face; small
deep-set glowing RED eyes under a heavy frowning brow; a wide downturned mouth with thick red-brown lips and a jutting
underbite; two short white tusks rising from the lower jaw at the mouth corners and a few blunt white lower teeth; a
short coarse greyish-white stubble along the jaw and chin. EARS: very large pointed ears sticking out sideways and up
from under the helmet, brown skin, longer than the head is wide.
HELMET: a plain round STEEL skullcap (polished silver-grey, slightly dented, a narrow rim) sitting low over the brow,
with a thin dark leather chin strap. No horns, no crest, no visor.
TUNIC: a single TEAL (turquoise-blue-green) coarse wool garment like a sleeveless leotard: a deep V neckline showing a
little chest, wide armholes leaving the shoulders and arms bare, baggy over the belly, and closed under the crotch
like short briefs; the thighs and legs are bare from the hip down. No belt, no armour plates.
ARMS: bare brown skin, both hands open, five thick fingers each with short dark nails, no gloves, no bracers.
LEGS AND BOOTS: bare brown thighs and knees; tan-brown soft leather boots from the mid-shin down, slouched in thick
folds around the shins, broad rounded toes, dark soles.

Pose for 00-04 (identical in all five): neutral A-pose standing, arms straight and about 35 degrees from the body,
both hands open with the fingers separated and visible, palms facing forward-down, feet about shoulder width apart
(not the original's wide crouch), legs straight, feet flat on one level. The orc holds nothing.

Do NOT: draw the shield, the spear or any weapon; add armour plates, a belt, a cape, gloves, sleeves, jewellery or
tattoos; change the colours (brown skin, teal tunic, silver helmet, tan boots, red eyes); make it green-skinned or
tall and lean; crop the ears, the hands or the boots; draw a floor, ground shadow, background or text.

## Prompt content for the props

TASK CONTEXT - GAME ASSET: production prop reference for a faithful reconstruction of the Orc's equipment in the 1992
game Might and Magic IV/V (World of Xeen), from the attached original sprites. Painterly-realistic game materials,
flat even studio light, no shadow, transparent background, no text, no hands. Plain, worn, functional, no added
decoration.
- `05_spear`: about 1.9 m long. A straight round shaft of golden-yellow wood (as the sprite's yellow shaft), 3 cm
  thick, a little worn, a dark leather grip wrap around the middle; a narrow leaf-shaped dull steel head about 20 cm
  long with a central ridge and a short socket; a small dark iron butt cap.
- `06_shield`: a ROUND convex steel shield about 70 cm across, plain polished silver-grey metal, dished like a
  shallow bowl with a slightly thicker rolled rim, a few dents and scratches, NO emblem, no boss spike, no studs on
  the face. Back face: the dark concave inside with a brown leather forearm strap and a hand grip near the rim.
- `07_sword`: the Orc Guard's sword: about 1.0 m long, a broad straight single-edged steel blade widening slightly
  toward a clipped point (a falchion-like broad sword), plain grey steel with a fuller, a simple iron crossguard, a
  dark leather-wrapped grip for one hand, a round iron pommel.
- `08_staff`: the Orc Shaman's staff: about 1.7 m long, a straight dark reddish-brown wooden staff, slightly knotted,
  with a pale cyan-blue faceted crystal (about 10 cm, pointed like a long gem) held at the top by a small three-claw
  wooden or iron mount, a thin leather wrap below the mount.
- `09_skull_helm`: the Orc Shaman's helm: the bleached skull of a horned beast (bull or ram-like) worn as a helmet,
  bone-white with grey shading, dark empty eye sockets, the upper teeth showing at its front edge; two horns curving
  out sideways and then up, bone-coloured with darker tips; a scrap of dark hide lining the inside; two small white
  feathers with red tips tied at the left side. Front and side views of the same helm.

Do NOT: draw a hand, a person, a background, a floor or text; add runes, gems (apart from the staff crystal),
emblems or gold.

## Per-image checks (re-run before you select a view)

Body: whole figure inside the frame with margins; squat stocky build with pot belly; brown skin; pig snout with two
nostrils; red eyes; lower tusks; big pointed ears; plain silver skullcap; teal sleeveless leotard-like tunic with V
neck, bare arms and bare thighs; tan slouched boots; A-pose with open hands, five separated fingers; nothing held;
transparent background; for 01-04 the same creature, pose, proportions and colours as the primary; side views: in
`03_left` the face points to image LEFT, in `04_right` to image RIGHT; the front view symmetric.
Props: the prop alone, full length, the stated orientation, transparent background.
Stop after one corrective regeneration per image and record what remains.

## Records

`references_hd/generation_runs.json`: one entry per generation (id, view, prompt, input paths with sha256, output
path, selected flag, reason, superseded runs). Append; never remove an earlier run's entries. Contact sheet
`references_hd/selected_views_review.png` (the five selected body images), written in run 2.

## Run 2 notes (after run 1)

Claude accepted `00_three_quarter.png` as the primary. In 01-04 keep exactly this creature: the same pig snout with
two round nostrils, glowing red eyes under the heavy brow, the two big lower tusks and the blunt lower teeth, the
greyish-white stubble along the jaw, the very large pointed brown ears, the dented steel skullcap with the brown
leather chin strap, the teal knitted sleeveless leotard with the deep V neck closed under the crotch, the bare muscular
brown arms and thighs, the tan slouched boots. Same A-pose, open five-fingered hands, proportions and squat build.
Side views: strict 90 degree profiles; front and back straight on. In `02_back` the leotard's back is plain, the ears
stick out on both sides of the helmet. Keep at least 60 px of margin and make sure no faint alpha pixels reach the
canvas edges.
