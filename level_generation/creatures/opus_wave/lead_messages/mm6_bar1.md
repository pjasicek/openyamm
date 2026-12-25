# mm6_bar1, MM6 magyar swordswoman: messages of the lead

## Task (2026-12-24, lead D)

Brief: `astra_prompts/mm6/B06_mm6_bar1.md`. Project: `mm6_bar1_opus/`. Work up to STOP A. `../BATCH4_NOTES.md` is binding.
I looked at the native bitmaps enlarged (`mm6_bar1_opus/review/lead_native/`). Where this task contradicts the brief, this task wins.

1. **An adult, athletic warrior woman.** Strong shoulders, defined arms, firm belly, strong thighs. Half of what one sees is skin, so the anatomy carries her: collar bones, shoulder and armpit with the arm up, waist and hip, knee, back. No doll, no body builder. Costume exactly as covering as on the sprite,
   never less; all pieces stay in place on every frame. Tasteful poses and cameras, also for review pictures.
2. **Face:** calm and severe, long oval, straight nose, level brows, red lips. Circlet of small gold and turquoise stones on the forehead, choker with a stone. `BRIEF.md`, last section, on women's faces.
3. **Hair:** dark blood red, thick, side-swept fringe, over the ears, ends on the shoulder blades in a blunt uneven edge. Locks, no cap and no helmet. It moves over the shoulder plates when the head turns: check all corners.
4. **Armour of blue steel with gold edges:** two broad **shoulder plates that rise outwards**, joined to the breast pieces with rings; breast pieces with a round stud between them; behind a short plate closed with hooks in the middle. Painted sky reflections light and dark blue, not flat paint.
5. **Belt** broad gold with red stones. Below it front and back a hanging piece of **overlapping round pale-blue scales**, ending in a point, wider behind. A red strap across the hips.
6. **The two arms differ.** Her LEFT: long red-brown glove to the upper arm, wound with gold cord. Her RIGHT: short glove to mid forearm, gold ring on the bare upper arm.
7. **Boots:** dark brown, below the knee, laced and strapped, gold claws at the top, thick pale-blue fur cuffs.
8. **Gear:** long red scabbard with gold fittings at her LEFT hip, hanging nearly to the ankle; a second short red sheath at the right hip behind. Both follow hip and leg and stay out of them, and out of the floor in the fall.
9. **Sword:** long straight pale blade, large gold guard of pointed leaves, gold pommel. `mm6_bar1_sword.glb` hangs on four Xeen rows: new file `mm6_bar1_sword_opus.glb`. Right hand; in Standing it points forward and up in front of her.
10. **The user, binding** (`mm6_bar1_reduce_claude/README.md`): head and body skin did not match; a stray spike stuck out of the left hand. One skin colour everywhere, measured in the game; both hands looked at in every clip.
11. **Attack (sprite ATa-ATf):** sword up and back beside the head, then a fast cut from her upper right down across to the left, following through low. Blade crosses the middle in front of her at the hit and is directed at the victim. Tier C has an air missile as her second attack (today: Attack with sparkles on
    the left fingers): a push of the free left hand at the victim would be better; propose it at STOP A.
12. Stand: weight on one leg, knees loose, feet as wide as on the sprite. Death: sinks to the knees, folds forward over the sword, which lies flat.

## Review of STOP A (2026-12-24, lead D): a good base; second pass on shape, then STOP A2

I compared your boards with the sprite at full size. Good: proportions, athletic body, the two different arms, belt, breast pieces, straps, scabbards, walk and runs, the cut (tip on the middle line at the hit), grip. No UV freeze yet. **Shape, in this order:**

1. **Hair (weakest part).** Today a smooth bell, from behind a helmet with straight grooves, and the outline has corners. Sprite: thick, slightly wavy, heavy side-swept fringe from a side parting, wider at the shoulders than at the temples, uneven ends that fall on the plates and the back.
   Big overlapping locks with an S-curve, a few lying over the front of the shoulders, ends of different length. Take triangles from the gloves (1,694) and the hidden parts.
2. **Face.** Wide open staring eyes, lips pushed forward in profile, a flat front. Upper lids lower over the iris, lips flatter and closed, longer oval with cheekbones, stronger straight nose, brows level. Calm and severe, not surprised.
3. **Fur cuffs.** Now a thin paper collar that stands off the leg and is open behind. Sprite: puffy fur tufts hugging the leg below the knee, all round or closed at the back by the lacing. Thick clumps with separate tips.
4. **Scale pieces.** The back piece sticks out behind her like a stiff board (side views of Standing, walk, runs, Dead). It lies on the seat and hangs from there, swings a little, and falls over the hip when she kneels. The front piece lies between the thighs with a soft fold. Same covering as now, not less, on every frame.
   The edge shows round scales, not a straight cut. Magenta spots on the front piece in Attack, Death and Sprint (`11_back_faces`): something comes through or is inside out; find it.
5. **Shoulder plates.** Now flat thin wings. Sprite: bowl-shaped, the outer edge curls up, thick round gold rim, real thickness.
6. **Boots.** The foot is a pointed wedge like an iron. Sprite: broad round toe, a clear ankle, instep strap with a buckle, sole.
7. **Sword guard.** Five separate spikes like a propeller. Sprite: a dense bunch of curved pointed leaves round the red stone. Up to about 700 triangles for the sword.
8. **Right elbow in the blow** (`4b`, frames 15 to 17): cut off square. Round it (weights, a corrective loop) and look at it from the victim's eye.

**Clips:** Cast accepted, with the left wrist at 45 degrees or less. Blow at .567 s: yes. Hit: hands below the chin is right, but the head and trunk give way more; now one hardly sees that she was hit. Fidget: the right elbow stays lower, as on the sprite.
Dead: bring both forearms in under and in front of the head as on the sprite, that also takes the stretch out of the armpit (3.95, aim below 2.5); if the hands then cut the hair or the sword, stop halfway and say so. Runs and walk stay.

**Then STOP A2:** the same boards, plus the head at 1:1 from front, three-quarter, side and back beside the sprite. UV freeze after that. Nothing into `assets_dev`; server first, heavy jobs through `heavy3.sh`.

## Review of STOP A2 (2026-12-24, lead D): accepted; six small corrections, then freeze the UVs and go on to STOP B

A big step: hair, face, shoulder plates, scale pieces, guard, Hit and Dead now read like the sprite. Correct these first; no further stop is needed before the freeze, put a before/after sheet into `review/stopB/`.

1. **Crown of the hair.** From above there is a hole at the crown and an open slit along the parting, and from the front a notch in the outline. Close both; the parting is a shallow groove.
2. **Boots.** From the side the foot is still a low pointed wedge. Sprite: a high, round toe cap, a clear step from instep to toes. The sole stays.
3. **Fur cuffs.** With the knee bent (Jog and Attack from the front, walk) the cuff is an open ring round the knee with a gap inside. The upper rim closes on the skin all round, also with the leg back. In the detailed mesh the tufts are big smooth leaves like an artichoke: break them into fine fur strands, that is what gets baked.
4. **Mouth.** From above, and a little in three-quarter view, the corners curl up into a smile. Lower them a trace: calm and severe.
5. **Front scale piece in Attack.** Halve its swing to her left thigh, so that it stays between the legs. A little dark cloth beside it is fine.
6. **Edge scales.** The magenta spots at her left hip and at the lower points show in the game as missing or flickering bits. Move the two faces apart or drop the inner one there.

The detailed mesh may also get more muscle (belly, thighs, upper arms): she is athletic on the sprite, and the belly is smooth now.

**Your questions:** freeze: yes, after 1 to 6. Armpit 3.05 only in Death and Dead: accepted, likewise the neck at 2.78 and the front piece's hidden corners. Dark cloth: see 5.

**Then STOP B** as in `../BATCH4_NOTES.md`: Codex paint-over (Meshy only as a fallback, at most 60 credits), tiers, LODs, shadow meshes, candidate in the game from a private copy, deleted afterwards. Watch in the paint:
- **The user, binding:** head and body skin did not match before. One skin colour, measured in the game on face, neck, chest, arms, thighs, in every tier.
- Skin with warm lights and dark folds as on the sprite, not flat and waxy; measure it (`wax_probe.py`).
- Steel with strong light and dark blue reflections, gold with dark edges, scales readable from a distance. Hair dark red with strands, no stripes across. No preview hatching left anywhere.
- Pictures at STOP B: the three tiers near and far, beside the old model, face at 1:1, the blow from the victim, walk, runs, death and corpse, every LOD.

Nothing into `assets_dev`, no test install, no git writes.

## Review of STOP B (lead D, 25 Dec): accepted, one short finishing round

Accepted: shape, skin (one colour on head and body in all three tiers), face, armour, attack, corpse, far levels, the
open points in your HANDOFF "Known faults". Meshy stays at 0 credits. Finishing round, textures only, UVs stay frozen:

1. **Sword colour per tier: yes, in ONE sword file.** `game/fx/WorldFxSystem.cpp` (attachments): an attachment without
   its own `skin` takes the material variant with the same name as its carrier's skin. So give
   `mm6_bar1_sword_opus.glb` the `KHR_materials_variants` `bar1_a`, `bar1_b`, `bar1_c`, with the default material equal
   to `bar1_a`. Blade colours measured on the raw bitmaps: A rosy grey, B the present steel blue, C warm white.
   The stone in the guard follows the tier too (A violet, B red-brown, C blue). Share normal and ORM maps; only the base
   colour differs. No line in `actors.diff` changes for this.
2. **Boot toes:** in the game the round toe caps shine like lacquer (pink in B, green in C). Less gloss and a softer
   highlight there; the sprite's shoes are dull leather. No change of the mesh.
3. **Plate under the fur, front of the boots:** the sprites show a small shield-shaped plate below the cuff, violet in
   A, bright blue in C, leather-coloured in B. Paint it (base colour and region) if the frozen UVs allow it without
   mirroring onto the calf; otherwise leave it out and say so.
4. **README:** a section "Ready to install" with the order (sword, body, rows), commands, scale, strides, blow and
   release times, sha256 of both GLBs, and what was not run because it needs `assets_dev`.

Then `check_final.sh`, one game run from a private copy (three tiers close and from the front, sword flat to the
camera, boots visible), delete the copy, new files in `ready/`. Pictures into `review/final/`. Nothing into
`assets_dev`, no commit.

## Finished (lead D, 25 Dec)

Finishing round accepted from the game pictures in `review/final/`: blades rosy grey / steel blue / warm white from one
file, dull boot toes, plates under the fur. The toes are a little darker than on the sprite; left so. Install files in
`ready/`, sha256 in the README checked. Waits for the user's word; nothing in `assets_dev`.

## User's review in the viewer (25 Dec): back to work, energy of Attack and Cast

The user's words: "trace the 'energy' behind her attack and check if intended, this low energy? same with cast". Not
intended, and the lead missed it. Top speed of the hand in body heights (floor to head joint) per second, `motion_trace/energy.py`:

| clip | top hand speed | hips travel | feet |
|---|---|---|---|
| her Attack now | 3.2 | 12 % | 12 % |
| her installed Attack | 5.4 | 8 % | 10 % |
| dwarf / mercenary mm8_m656 / cutpurse | 6.6 / 5.9 / 5.7 | 11-18 % | 11-19 % |
| her Cast now (left hand) | 1.9 | 6 % | 0 % |
| lich, cast (left hand) | 7.8 | 22 % | 2 % |

The cut has no snap (speed 4.2, 4.7, 3.5, 2.8 m/s over eight frames, no peak) and then she takes 0.8 s to drift back.

1. **Attack.** A trained swordswoman's cut: short clear lift, a moment of tension, then hips, chest, shoulder, hand one after
   the other, the cut itself in 3 to 4 frames with a top hand speed of 5.5 or more, a real step or push onto the front
   foot, the blade braked by the body and not by nothing (follow-through low on her left), quick recovery to guard. Blade
   still crosses the middle at the hit and points at the victim. Take another clip of a trained sword fighter from the donor library if
   this one cannot carry it; a mere speed-up of the present one is not enough. The blow time may change (rows and README).
2. **Cast.** Now a slow push with a still lower body. Wanted: draw the left hand back with the chest, a short hold with the glow,
   then a hard throw of the open hand towards the target with hips and a half step behind it, top hand speed 4.5 or more,
   the sword arm as counterweight, short recovery. Left wrist 45 degrees or less as before. Release at the fastest moment.
3. Skirt pieces, hair and scabbard react to the faster body without jiggling (cloth settles within about 0.2 s) and without
   passing through the legs; knees over feet, no foot sliding. Look at Hit again too: it may be stronger.
Send me the film strips and the numbers of Attack and Cast before the final export.

Common rules: clips (and joint weights of the cloth, if really needed) only; UVs, textures and LOD meshes stay as they
are. Measure before and after with `opus_wave/motion_trace/` (copy a script into your project before changing it):
`cloth_motion.py` (speed of the visible cloth per 1/30 s against the body), `arm_spin.py` (spin of the upper arm about
its own axis), `energy.py` (hand speed, hips, chest against other attacks). Check ALL clips for the same fault, not only
the one the user named. Then film the clip from the front and the side at every frame and look at it yourself at normal
speed in the viewer (`viewer/index.html?set=leadd`, reads your `ready/`). Gates as before (`check_glb`, gait, see_through),
new files into `ready/`, new sha256 in the README, film strips before/after into `review/user1/`. Nothing into
`assets_dev`, no commit. Heavy jobs only through `heavy3.sh`, small ones first through `on_server.sh`.

## New Attack, Cast and Hit accepted for the export (lead D, 25 Dec)

Seen frame by frame from front, side and victim: real lift, lunge and snap. Before the export:

1. Weights of the breastplate edge and the skin under it (371 vertices): yes, take the trial; the same weights on LOD1 to LOD3
   and the shadow meshes. Close the small gap at the top of the left glove (Cast 13-14) the same way.
2. Attack 7 to 11: hand and blade stand frozen for five frames. The tension should be alive: hand and chest creep on back a little
   (2 to 4 cm over the hold), the weight already goes forward.
3. The roll of the sword by about 75 degrees and back after the hit: at most about 25, the edge stays in the plane of the cut.
4. Cast, draw-back: spin of the left upper arm at most 15 degrees per frame (now 21).
5. Throwing elbow 10 cm above the shoulder and 12 mm of hair in the body: leave.

Then the full export with new rows (blow .50 s, clip lengths), all gates on the export, the three motion checks on all clips, `ready/`, sha256 in the README.
No game run now; the lead looks in the viewer.

## New Attack, Cast and Hit accepted on the export (lead D, 25 Dec)

Measured by the lead on the finished GLB (sha256 b61d0aab...): top hand speed 9.5 body heights per second in Attack, 7.7 in Cast,
pelvis travel 23 and 18 %. Seen in the viewer from front and side. The sword roll of 47 degrees on the way home stays: it no longer
reverses. Left in: edge about 30 degrees off the cut at the hit frame, right wrist bent back up to 49 degrees on the way home,
stretch at the armpit of the corpse, front scale piece in the hip of the corpse. Waits for the user's second look.
