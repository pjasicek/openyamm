# Fifth batch (lead E), started 2026-12-26: Astra workers

Characters: `mm6_natf`, `mm8_m632`, `mm7_m214`, `mm7_7m452`, `mm7_m302`. Projects: `<model>_astra/`. Binding for their workers.
Lead F runs at the same time with `mm6_mer1`, `mm7_m470`, `mm7_m430`, `mm7_m438`, `mm8_m440`.

## What is different from the earlier batches

- **You are Astra (Codex), and the user asked for that by name (26 December).** "You are a Claude agent" and "do not start Astra" in `BRIEF.md`, and every "Claude subagent" line in the guides, do not apply to you. Everything else in `BRIEF.md` does.
  You do the work yourself: start no further agents and no further `codex exec` sessions, except the image generation calls that the briefs describe.
- **One session per character.** The lead resumes your session for every round. Keep `<P>/README.md` (state table, decisions, how to rebuild) and `<P>/HANDOFF.md` (what a cold session does next) current at every stop, as if the session could not be resumed.
- **All rules of [BATCH4_NOTES.md](BATCH4_NOTES.md), [BATCH3_NOTES.md](BATCH3_NOTES.md), [BATCH2_NOTES.md](BATCH2_NOTES.md), `ASTRA_TIPS.md` and `BRIEF.md` apply**, except their character lists, their "leave alone" lists and their install steps. Where they disagree, the later one wins.
- **Nothing goes into `assets_dev` or `assets_source`, not even for a test, and nothing is committed.** A finished candidate waits in `<P>/ready/` (GLBs, `actors_rows.patch`, checksums). In the game it is shown through a private copy outside `assets_dev`
  (`mm6_natm_opus/scripts/private_game.sh`; copy it into your project). `assets_dev` files are hard links: never edit one in place.
- **Leave alone:** lead F's five, every character of leads A to D, `attack_review/`, `motion_trace/`, the viewer and all shared scripts. Copy a script into `<P>/scripts/` before you run it, and change its paths first.

## Order of authority

What the user said (task, brief, project histories), then the raw bitmaps (`<P>/review/lead_native/`, enlarged by the lead, and `<model>/native/`), then the task in `lead_messages/<model>.md`, then HD masters, then the brief.
**Masters invent things.** Every task names what its masters invented. If you find more, the bitmap wins; say so in the report.

## Bar

Whole character: `mm7_m422_opus`, `mm7_m154_opus`, `mm8_m656_opus` (`review/stop_b*/`, `review/stopb/`). Materials: `mm7_m406_astra`. Attack: `mm8_m456_opus/review/attack2/`. Open these pictures before you start and again before each stop. The older models are not the bar.

## Stops

- **STOP A:** shape, rig and all clips on the exported GLB, before the UV freeze. **STOP B:** textured candidate with LODs, shadows, rows and game pictures, not installed. Stop there and report; do not go on without the lead's review.
- Report: what is done, a table of the gates with the exact numbers and the files they come from, the pictures with absolute paths, and **what you still see wrong**. A gate you skipped or that fails is reported as such.
- Pictures at STOP A: sprite and model at equal height side by side in five views; head front, three-quarter, profile, back; hands open and on the weapon; every clip as a film strip from the front and from the side; the attack also from the victim's eye height, straight ahead;
  head turn at all corners of the limits. Pictures at STOP B: the same textured, every tier or look, all far levels enlarged and at play size, old beside new, fight, death and corpse in the game.

## Clips

- Donors in this order: MM9 or Legends of Might and Magic (`anim_library/donors/DONORS.md`), the local RPG set, Mixamo, hand-made. **Audition at least two on your own body** before you take one, and keep a table in the README: clip, donor type, reason. Exact library clip names only in `<P>/work/`, never in tracked files.
- A donor's wrist is never copied. A clip whose weapon hand is not the sprite's hand is mirrored or solved, not accepted.
- **Attack:** hips, chest, arm and blade peak one after the other, the blade runs on after the hit; weapon on the line to the victim well before the hit; hand and forearm at least 8 cm from the head; the free elbow below the shoulder; knees over planted feet.

## Required on the final GLB (numbers in the report)

1. `claude_shared/postprocess/gait_gate.py --candidate` and `claude_shared/gait_gate.py` for every walk and run. 2. `attack_review/energy.py`. 3. Weapon at the victim (front film and angle per frame). 4. Hand and weapon mesh test on every frame of every clip, with `attack_review/arm_in_body.py`.
5. `motion_trace/`: `scan.py`, `cloth_motion.py`, `arm_spin.py`, `energy.py`, and `robe_wobble.py` for skirts. 6. Head-turn limits at every corner in every living clip. 7. `opus_wave/see_through.py`. 8. `opus_wave/check_glb.py`, `claude_shared/look_check.py`, `wax_probe.py` for skin.
Tools that write into their own folder are copied first. Passing numbers are not acceptance: open the film.

## Triangles ([REDUCTION_BATCH4.md](REDUCTION_BATCH4.md)), from the start

LOD0 at most 12,000; LOD1 about 3,400 to 4,000; LOD2 1,350 to 1,600; LOD3 700 to 900; shadows 1,200 / 1,000 / 600 / 350. Held things: 50 / 25 / 12 % of their LOD0. At most 110 bones, 4 influences. The larger number of a pair is for bodies that lose shape at the smaller one.

## Machine

- **Every heavy job (Blender, bakes, game, large Python) goes through `opus_wave/lane_e.sh server|local <cap GB> <command...>`**, never directly through `on_server.sh`, `heavy3.sh` or `heavy.sh`: it lets three jobs of our five run at once, uses the bench server first and falls back to this PC.
  `local` only for the game and for what cannot run on the server. Caps: Blender 4 on the server, a bake 16, a game run 6. Put a chain of small steps into one script, so that you wait for a place once.
  Scripts copied from other projects call `heavy3.sh` or `on_server.sh` themselves: change those calls to `lane_e.sh`.
- The disk is 98 % full: **one reused film folder, `<P>/work/film/`**, overwritten each time; no `.blend1` files, no copies of old rounds. Temporary files in `<P>/work/tmp/`, not `/tmp`.
- Game runs minimized, `video.vsync=true`, HUD off in pictures. No builds. Meshy only if the painting route fails, at most 60 credits per character, after a line to the lead in your report.
- Delete only by absolute literal paths inside `<P>`. Never kill a process that you did not start.

## Learned in this batch

- **Hands are one closed skin** with palm, ball of the thumb, knuckles and jointed, round-tipped fingers (start from the MPFB hand, `mm7_m190_opus/review/stopa_hands.png`). Separate finger pieces stuck into a block are sent back. The thumb closes round the grip.
- **The detailed mesh for the bake is part of STOP A:** same views as the game mesh, with folds, wool, hair strands, leather creases and the lines of the face.
- **An attack needs a real wind-up:** weapon back behind the shoulder or head, elbow bent, chest turned away. A nearly stretched arm that goes up in front and drops reads as knocking on a door, and `energy.py` passes it.
- **One-shots at their own pace:** a fidget of about 1 s and a fall of about .75 s look rushed; accepted characters have 2 to 3 s and 1.2 to 1.5 s.
- **Film cells at least 320 px high,** at most eight per row, one row per view. A strip 4,600 px wide cannot be judged.
- **Gear lies on the body.** No pegs or spacers to win clearance for a quiver, a plate or a bag: change the arm path or accept a smaller head turn. Gear stays on the body in the death unless the sprite drops it.
- **Loose cloth is loose.** Trousers and skirts have the sprite's width, not the leg's. Hair is a shape with locks, not a cap with spikes on the rim.
- **No wrung sleeves.** When the forearm turns fast in a blow, spread the turn over twist joints; the narrowest section of elbow and forearm stays at about 80 % of its rest width on every key. No gate measures this unless you write it.
- **Folds in the detailed mesh are irregular.** Lattices, hatching and even waves read as a pattern once the light falls on them.
- **A free hand at rest is loosely half closed,** not spread.
- **Skirts of mail, leather or heavy cloth hang.** At rest the hem is hardly wider than the belt; in a gait no part stands flatter than 45 degrees unless it lies on a thigh.
- **Wrist angle is the whole angle** between hand and forearm, not only the sideways part: at most 45 degrees in a carry that lasts.
- **A gripping thumb** bends at both joints and lies on the shaft or on the forefinger; straight across the shaft it looks like a peg from the victim's eyes. Look at the hand from the victim's side during the blow, not only at rest (dwarf, STOP B).
- **Hair and beard** must not read as wood: strands run from root to tip, no rings, no cross grain, uneven locks, soft grooves. A beard covers the jaw from the ear down. **Fleece and fur** must not read as gravel: soft curls or tufts, warm shadows, no hard grey spots.
- **First glance test.** Put the installed model, yours and the sprite side by side in the game's light at the same height. If the old one looks better at first glance, you are not finished, whatever the gates say. Usual reasons: feet side by side and locked knees where the sprite has a stance, a bland or boyish face, baked shadow that reads as stubble or dirt, one stripe pattern on hair, wood, feathers and wool alike (elf archer, STOP B).
- **Which look belongs to which row** comes from the tables, never from the order of a list: row id in `monster_descriptors.txt` gives the sprite name, `rendering/sprite_frames/monsters/<name>.yml` (or `sprite_frame_data_common.yml`) gives its `palette_id`. Compare with the installed model row by row. The dwarf had four looks on wrong rows although every picture matched "its" bitmap (STOP B2).
- **Women's faces:** measure cheekbone, jaw and chin width on the sprite and match the ratios before the freeze. A jaw as wide as the cheekbones, a shelf for a mouth and folds beside it read as an old man (natf STOP A3, m214 STOP B). Compare with the installed model's face at STOP A already.
- **The stance belongs to STOP A.** Measure on the bitmaps how far apart and how far ahead the feet are, how much the knees bend and where the weight is, and match it. Feet side by side with locked knees is the default of a rig, not of a sprite (elf archer and goblin, both passed by the lead by mistake).
- **Head and neck are one form.** No ledge round the neck under the skull; the jaw starts with a corner below the ear.
- **Metal needs a metal map.** A character with mail, plate, a helmet or a blade follows `mm7_m406`: metallicFactor 1 with a painted metal and roughness map, 0 on skin, hair, cloth and leather. With factor 0 armour looks like printed cloth in the game (dark dwarf, STOP B). Check by day, in shade and in a dungeon that it does not go black.
- **No common noise layer.** One grain, weave or hatching laid over all materials makes helmet, hide, fur and cloth look the same. Every material gets its own detail, and its own size of detail.
- **Horns** are not striped, **veins** are not lines, **bronze or rust** does not lie in islands.
- **Faces and hair are painted, not computed.** Procedural strands came out as wood or marble three times (elf archer). The proven way is views of your own render, painted by Codex image generation and projected onto the frozen UVs: `mm6_thf_opus` (README 3d, 3e) and `mm6_mfp_opus` (step 7). Neutral grey hair, so that the ramps can colour it. After two failed tries tell the lead.
- **Do not soften a stern face away.** Brows, lid line and mouth line carry the expression at ten metres; correct their shape and keep their strength.
