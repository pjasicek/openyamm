# Codex brief: HD masters for the MM6 Mage with staff (PeasantM2, Apprentice / Journeyman / Mage)

Scope: image generation only. Write ONLY into `level_generation/creatures/mm6_pmn2_astra/references_hd/`. No builds, no
Meshy, no edits elsewhere, no commits. Use your built-in image generation tool. The images are the modelling target and
texture source of a hand-built 3D character.

## Inputs (attached in this order)
1. `mm6_pmn2_astra/review/inputs/native_standing.png`: the ORIGINAL game sprite enlarged, five views (front,
   three-quarter, side, three-quarter back, back). **Identity authority**: face, hair, beard, costume, colours. The grey
   background and the staff are not part of the figure to draw.
2. `mm6_pmn2_claude/references/01_front.png`: an earlier HD painting of him. Use it for material quality and costume
   construction only. Its faults, which you must not repeat: legs too short, closed fists, angry frown.
3. Run B only: the accepted `00_three_quarter.png`, authority for everything.
4. Run B only: the accepted `06_head_front.png` once it exists, authority for the face.

## Run A: one image
`00_three_quarter.png`, 1024 x 1536.
## Run B: nine images (only after the lead accepted 00)
Body, 1024 x 1536: `01_front`, `02_back`, `03_left`, `04_right`.
Head and neck, square 1254 x 1254 (make `06` first, then the others from it): `06_head_front`, `07_head_three_quarter`,
`08_head_left`, `09_head_back`, `10_head_right`.

## How to tell left from right
- `00` and `07`: he faces toward image LEFT, so the camera stands in front of him and to HIS LEFT; his left shoulder is nearer.
  (Corrected by the lead after the runs, which were given "his right"; the returned pictures are consistent with this text.)
- `03_left`, `08_head_left`: the camera is on HIS LEFT side. Pure profile, his nose points to image LEFT.
- `04_right`, `10_head_right`: the camera is on HIS RIGHT side. Pure profile, his nose points to image RIGHT.

## The man (from the sprite)
A strong, imposing hedge mage of about 45, grave and calm. Realistic adult proportions: about **7.5 heads tall**, legs
(hip joint to sole) half of his height, broad shoulders, powerful but believable arms, not a comic figure or bodybuilder.
- **Face:** tanned warm brown skin, broad cheekbones, strong straight nose, deep-set dark brown eyes, thick dark nearly level
  brows, closed level mouth. Serious and watchful, NOT angry: no frown, no furrows between the brows, no forehead lines.
- **Hair:** dark brown, thick, combed back off the forehead, falling straight with a slight wave behind the ears to the nape in
  one full compact mass; ears partly covered at the top. No curls, no grey streaks, no loose strands.
- **Beard:** full, dark brown-black, rounded, two to three fingers below the chin, joined to the moustache and sideburns.
- **Mantle (tier colour, here GREEN):** a shoulder cape of coarse woven wool, with a low folded collar meeting in a shallow V at
  the throat. It covers both shoulders to the mid upper arm, its lower edge curves across the chest above the nipple line's
  lower end in front and falls longer at the back, in a rounded point reaching the lower shoulder blades. Soft real folds, thick
  clean hem.
- **Tunic:** sleeveless dark brown leather jerkin, close on the torso with a few soft horizontal creases, flaring below the waist
  to a skirt that ends at mid-thigh. Plain, clean hem. No slits, no front seam, no lacing.
- **Belt:** thin ochre rope round the waist, tied in front in a simple knot with two short hanging ends; on each side in front of
  the hip a small round GREEN cloth pouch, tied at the neck, hangs on a short cord from the rope.
- **Trousers:** GREEN wool, fitted on the thigh, bloused a little over the boot tops just below the knee.
- **Boots:** smooth black leather, knee-high, shaped to calf and ankle, real foot shape with a thin sole and a low heel.
- **Arms:** bare from mantle to bracer and at the hands. Plain black leather bracers from wrist to mid-forearm.

## Pose and picture (the same in every body view)
A-pose: arms straight, about 35-40 degrees from the body, **hands open, palms toward the thighs, five clearly separated relaxed
fingers**. Feet hip-width apart, toes nearly forward, legs straight with a gap between them. Head level, looking straight ahead.
Near-orthographic camera at chest height. Whole figure with margins, nothing cropped. Genuinely transparent background, no
floor, no shadow, no text. Even soft neutral studio light that shows form without dramatic shadows. Realistic, finely
detailed game-character quality.
Head views: head and neck like a bust without shoulders, neck cut straight a little below the beard, no clothing, head with
hair about 75 % of the frame height, camera at eye height.

Do NOT add: staff, weapon, hat, hood, jewellery, runes, glow, armour, sleeves, gloves, buckles, extra pouches, scars, grey hair.

## Checks before you select an image
Sprite identity; proportions (measure head height against body height, leg length); five fingers on each visible hand;
no frown; both pouches and the knot; left and right as defined above; alpha channel really transparent; nothing cropped; in run B
the same man, costume, pose and proportions as `00`, and the same face as `06`. At most ONE corrective regeneration per view.
Keep rejected returns in `raw/`. Write `generation_runs.json` (id, prompt, input sha256, output, selected, reason) and
`selected_views_review.png` (all selected views on mid grey). Then stop.

## Lead's gate on run A (accepted), and extra points for run B
`00_three_quarter.png` is accepted and is now the authority for body, costume, proportions and hair.
- Order: `06` first, then `07`–`10` from it; then `01`–`04` from `00`.
- `06`: the same man, but calmer than in `00`: brows level and relaxed, smooth skin between them, smooth forehead, upper lids
  visible, irises round and centred, mouth level. Hair and beard dark brown without grey streaks.
- The hair behind the ears reaches the collar, as in `00`. In the head views keep it whole and cut only the neck.
- Boots have a low heel and a thin sole, as in `00`. Hands: five separated fingers on each hand, also in `01` and `02`.
- `02`: the mantle hangs lower at the back, in one rounded point to the lower shoulder blades; rope round the waist; no pouches
  visible except where their outline shows at the sides.
- `03`, `04`: pure profiles; the arm hangs in the same A-pose, so it is foreshortened over the hip. Both sides of the costume are
  the same.
