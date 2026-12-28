# mm8_m480 (MM8 troll peasant, also MM7 troll mm7_m461): hand-off

State 28 December 2026: **paused by the user in the reading stage, before any modelling.** It is a pause, not a rejection; the task stands as written. Next stop: STOP A.

## On disk

- Only `review/`, made by the lead: `lead_native/`, `lead_native_mm7/` (enlarged sprites, `raw/` = cut-out stand frames), `ingame/before`, `before_mm7`, `before_fight`, `lead_old/` (films of the installed clips). Nothing seen that is broken; not every file was opened (list below).
- Made by the worker: this file only. No `scripts/`, `work/`, blend, GLB or picture exists. No job was ever started, none is running. 0 Meshy credits, 0 Codex pictures used.
- Free on /home: 83 GB (98 % full).

## Read

- Fully: `opus_wave/` LEADI_NOTES, `lead_messages/mm8_m480.md`, `waves/RULES`, BRIEF, ASTRA_TIPS, ASTRA_FIXES, BATCH2 to BATCH7, CLAUDE_TOUCHUP, `motion_trace/README`, HEAD_BOB, REVIEW_PANEL; the brief `astra_prompts/mm8/D03_mm8_m480.md`, ANIM_LIBRARY, DONORS.md, PAINT_OVER_TEXTURING.
- Only the headings: `lead_messages/mm8_m440.md` and `mm8_m440_astra/CLAUDE_FIXES.md`. For this body read the entries F1, F2, F4, F14, F16, F20, F29, F30, F33.
- **Not read yet:** `lead_messages/ALL_dark_paint.md` (before painting), REDUCTION_BRIEF and REDUCTION_BATCH4 (before the reduction), `donors/lomm/TROLL.yml` and `ORC.yml`, histories `mm8_m480_*_claude/README.md` and `mm7_m461_*_claude/README.md`, any template script.
- Pictures opened: in `lead_native/` all eleven sheets; `ingame/before/01-close.png`; `lead_old/quarter/Attack_35.png`. **Not opened:** `lead_native_mm7/`, the other game pictures, the other old films, the HD masters.

## Findings (by eye from the sheets; nothing is measured yet)

Sprite, "left" and "right" are his own:
- Stand: feet apart, his left foot turned well out; knees slightly bent; seen from the side the right foot is in front, the left behind. Left arm hangs away from the body, hand half closed, claws down. Right hand holds the haunch by the lower bone in front of the thigh, haunch rising forward at roughly 40 degrees.
- Side view: face well in front of the chest, thin neck rising from behind; sagging breast, fold under it, belly furthest forward just above the wrap; several rib or skin folds at the flank; back nearly straight, rounded at the top.
- Head: V brows and lower lip with goatee are hair-coloured; hair starts behind the horns and is swept back, one peak behind the crown, ends in a ragged line at the nape; small tufts at ear tip and lobe.
- Navel is a dark slit right above the wrap. The wrap sits low in front and high at the hips; front tongue narrow and torn, back panel wide and torn; thighs bare at the side.
- The haunch: two-lobed knob at the held end, ball and small hook at the far end, thick meat towards the far end, a strip hanging from there.
- Attack frames: a, b, c = crouch and wind-up (haunch upright before the left shoulder, then behind the head line, left arm out behind); d = haunch level in front of the belly, passing the victim; e, f, g = right arm stretched out to his right at shoulder height, trunk open and leaning back; h = back in the stand. The left foot does not move visibly.
- Hit: head thrown back, right arm with the haunch goes up over the head (a to c), then he comes forward and down (d, e). Death: on his back, legs up, then flat; right arm bent beside the head with the haunch, left arm flat out, palm up; feet point up.
- Walk: back shin kicks up to level, front leg reaches out with the toes up, left arm swings from behind to stretched forward, haunch between level and upright. Fidget: bites into the haunch, wipes across the mouth, arm out to the side, back.

Installed model, to be beaten:
- In the game it reads as greyish, hair as wooden plates with a plait down the back, wrap as a flat triangle in front, haunch short with a small knob. Its face with the grin is recognisable at 6 m, so do not fall below it.
- Attack film (quarter): nearly still for about eleven cells, then trunk turned away within one or two cells, wrap stands out flat, jagged chest and shoulders in the third row.

## Ideas, not tried

- Body: MPFB start for skin, hands, feet and joints, then fit to the sprite from front and side; own sculpt for head, mane, ears, belly. Projects to look at for scripts: `mm8_ratman_opus/scripts/` (body, head, hair-free monster head, limbs, clips, gates) and the MPFB examples named in BATCH6_NOTES ("The body is not built from tubes"). Copy before changing.
- Attack A: the sprite's backhand (own path, keys for step, hips, chest), so the haunch is fastest when it points straight ahead. Attack B: mirrored left claw haymaker or the two-armed slam of `lomm/TROLL`. Attack C: a one-handed blow of `lomm/ORC`. Film all three beside the installed one from the victim's eyes.
- Other clips according to DONORS.md: `lomm/TROLL` for stand, taunt and both hits (its walk and deaths need floor work, its run is leaps); `lomm/ORC` for walk, run and a death.

## Next step

1. Read what is listed as not read (donor notes, the histories, the F entries), open `lead_native_mm7/*.png` and the masters in `mm8_m480_claude/references_hd/`.
2. Limb table of the sprite: write `scripts/measure_native.py` (own, does not exist yet) that reads `review/lead_native/raw/m480sa0_a.png`, `sa2`, `sa4` and prints width at 16 to 20 places and the heights of elbow, wrist, fingertips, knee, ankle as parts of the body height. Run it with
   `python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m480_opus/scripts/measure_native.py`
3. Then body, head, rig and donor audition up to STOP A. Heavy jobs: `/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/wave_heavy.sh i 6 <command>`; films: `opus_wave/leadi_film.sh mm8_m480 <body.glb> <out dir> <clips|all> [held.glb node]`.
4. Write `README.md` when the first script exists.

## Lessons for the other troll (`mm8_m476`)

None yet: no body has been built. The worker of `mm8_m476` can go on with everything except the body's shape, as LEADI_NOTES says.
