# Codex brief: HD modelling references for the Annihilator (World of Xeen)

Scope: image generation only. Write ONLY into `level_generation/creatures/xeen_annihilator_claude/references_hd/`. Do
not edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

This is the **Annihilator** of Might and Magic V: Darkside of Xeen (1993), a war robot rebuilt as a 3D creature for an
MM6-8-style first-person RPG. The original game drew it only from the FRONT, as small low-resolution sprites. Your job
is a faithful high-definition reconstruction of that machine as a 3D modelling reference, not a new design.

## Inputs (attached)

1. `native/sheet_codex.png`: two ORIGINAL frames, enlarged 4x with hard pixels, on flat grey (the grey is NOT part of
   the machine): standing (left) and firing with both gun muzzles turned toward the viewer (right; the orange discs
   are the gun muzzles seen end-on). Identity, proportion and colour authority.
2. (views 01-04 only) the selected `references_hd/00_three_quarter.png`.

## Deliverables

Five masters in `references_hd/`, one machine each, the whole machine (gun muzzles and blade feet included) inside the
frame with at least 60 px of margin on every side, unresized returns, **1536x1024 LANDSCAPE**, true transparent
background, no floor, no ground shadow, no text:

| File | View |
|---|---|
| `00_three_quarter.png` | front three-quarter: the machine faces image RIGHT and is turned about 35 degrees toward the camera (we see the face, the chest, both guns and the machine's RIGHT flank), camera a little above chest height so the leg layout reads |
| `01_front.png` | straight front: the face toward the camera, symmetric (the view of the original sprite) |
| `02_back.png` | straight back |
| `03_left.png` | the machine's LEFT side: strict 90 degree profile, the face toward image LEFT |
| `04_right.png` | the machine's RIGHT side: strict 90 degree profile, the face toward image RIGHT |

Run 1: generate `00_three_quarter.png` only, check it, at most one corrective regeneration, then stop.
Later runs: one view each (01, 02, 03 or 04, as the run's instruction names it), with the selected `00` as input 2.
At most one corrective regeneration per view.

## Prompt content (adapt per view)

TASK CONTEXT - GAME ASSET: a faithful high-definition 3D modelling reference of the Annihilator war robot from the 1993
game Might and Magic V: Darkside of Xeen, reconstructed from its original low-resolution front sprite. Not a new
design. Use case: 3D model reference sheet view. Near-orthographic camera, even soft neutral studio light (no dramatic
lighting, no rim light, no strong shadows: the light is baked into the texture), clean hard-surface game materials
with crisp panel edges, a credible fully three-dimensional machine.

Identity (from the original frames): a heavy WAR ROBOT about 2 m wide and 1.4 m tall: an armoured upper body carried
high on FOUR thin spider-like mechanical legs, with a heavy GATLING GUN for each forearm.
- COLOURS: glossy CANDY-RED painted armour plates; light SILVER-GREY steel for the frame, joints and limbs; dark
  gunmetal-black for the gun barrels, the face and the hip machinery; small accents only as listed below.
- HEAD: small, sunk between the shoulders: a pointed red ARMOURED HOOD shaped like a downward arrowhead (a wide V
  pointing down over the face), with two short PURPLE fins on top either side of a small red spike, and a thin row of
  tiny yellow lights across its brow. Under the hood a dark gunmetal robot FACE with a slit visor and tiny blue lights.
- CHEST: a broad red V-shaped chest plate; a glowing MAGENTA line runs down from the face and splits in a Y across the
  chest; at the bottom point of the chest a round glowing MAGENTA orb in a dark ring. One small round TEAL light on
  each side of the upper chest.
- SHOULDERS: two very large curved red SHOULDER PLATES (pauldrons), long and wing-like, sweeping out and down over the
  upper arms, with silver-grey joint pieces under them.
- ARMS: short silver-grey upper arms; each forearm IS a gatling gun: a red armoured housing (with one small round
  lime-green light on top and a black rectangular vent slot on its side), then a cluster of SIX long dark gunmetal
  BARRELS arranged in a ring around a central axis (clearly separate parallel tubes with gaps between them), held by a
  red band near the muzzle end. The barrels point FORWARD. The muzzle end shows the six barrel holes in a ring around
  a hub, a small lime-green light inside each hole.
- HIPS: below the chest a compact dark gunmetal and silver hip machine with one small red armour plate in front.
- LEGS: FOUR thin spider-like mechanical legs (two at the front corners, two at the rear corners), each a silver-grey
  steel tube with a thin BLUE cable running along it, a red cylindrical joint cap at the hip, a high KNEE raised above
  the hip level, and a lower leg that comes down to a long, curved, pointed silver BLADE foot (like a scythe tip) that
  touches the ground at its point.

Pose (identical in all five views): standing on its four legs on level ground in a neutral star pose: the body level,
held high (the hips about 0.7 m above the ground), the four legs splayed out to the four corners with their knees
raised, all four blade tips on ONE flat plane, clear air gaps between every leg, and between the legs and the body;
the two arms held out to the sides with the elbows bent so both gatling guns point straight FORWARD, level, side by
side at chest height, with a wide clear air gap between each gun and the body and between the guns and the legs.

Do NOT: add a humanoid lower body, wheels, tracks, wings, a tail, extra arms, extra guns, extra legs (exactly four),
hands, swords, rockets or missiles; make it cute, chibi or toy-like; change the colours (red armour, silver steel,
dark barrels, purple fins, magenta chest line and orb, teal chest lights, lime-green gun lights); let guns, legs or
shoulder plates touch each other; crop the guns, the shoulder plates or the blade feet; draw a floor, a ground shadow,
muzzle flashes, a background or text.

## Per-image checks (re-run before you select a view)

Whole machine inside the frame with margins (muzzles, pauldrons and blade tips included); red armour, silver frame,
dark barrels; pointed red hood with two purple fins over a dark face; magenta Y line and orb on the chest; two teal
chest lights; exactly TWO huge curved red shoulder plates; exactly TWO gatling-gun forearms, each with SIX separate
barrels in a ring and a red band, pointing forward; exactly FOUR thin legs with raised knees and curved blade feet, all
blade tips on one plane, air gaps everywhere; transparent background; landscape 1536x1024; for 01-04 the same machine,
pose, proportions and colours as the primary; side views: in `03_left` the face points to image LEFT, in `04_right` to
image RIGHT; the front view symmetric.

## Records

`references_hd/generation_runs.json` (run 1) or `references_hd/generation_runs_<view>.json` (view runs, which may run
in parallel): one entry per generation (id, view, prompt, input paths with sha256, output path, selected flag, reason,
superseded runs). Write only your own view's PNG.

## View runs notes (after run 1)

Claude accepted `00_three_quarter.png` (the corrective render of run 1) as the primary: candy-red armour, silver-grey
frame, pointed red hood with two purple fins and a row of yellow lights over a dark face with blue slit lights, the
magenta Y line and orb, two teal chest lights, two huge curved red pauldrons, two gatling forearms (red housing with a
lime-green light and a black vent, six dark barrels, a red band, green-lit muzzle holes) pointing forward, a compact
hip with a small red front plate, four thin silver legs with blue cables, red hip caps, raised knees and long curved
blade feet. In 01-04 keep exactly this machine: same proportions, colours, guns, pauldrons and legs, all four legs
clearly separated with every blade tip on one plane. `01_front`: straight on the face, symmetric, both guns pointing
at the camera (we see both muzzles end-on, side by side, left and right of the chest), the four legs splayed to the
corners. `02_back`: the back of the torso and pauldrons, the guns pointing away, all four legs visible. Side views:
strict profiles at chest height, the near gun in profile pointing toward the face's direction, both near legs with
air gaps, the far legs seen between them, the pauldron in profile. Keep at least 60 px between the machine and every
edge, and a clean transparent cutout (no glow or haze around the machine).
