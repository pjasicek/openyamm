# Astra brief: the MM6 swordsman with cape (nobl), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D model of MM6's
swordsman (`Nobleman A/B/C`: Swordsman, Expert Swordsman, Master Swordsman, monsters 586-588) for OpenYAMM, a Might and Magic 6-8 engine that draws skinned
glTF actors. The lead (Claude) reviews your work between stages. It replaces a Meshy-modelled swordsman that is in the game now: good design, but an angry
blurred face, rubber hands, melted buckles and collar, no scabbard and a stiff cape. In the game he stands beside your guard, peasants, mage, cleric and fighter.

Your folder: `level_generation/creatures/mm6_nobl_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, every helper you start (Chrome, server, Blender) ends on every exit
   path, no commits, no edits outside `<P>`. Other Astra sessions may be working in other `*_astra/` folders: read there, never write.
2. **Template projects** (`BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`): `mm6_gua_astra/` (armour, held weapon and grip, **MM9 skeleton with
   joints moved to the body**), `mm6_cle_astra/` (cloak, man's head with long hair, wrist gate), `mm6_figc_astra/` (one-handed weapon, plates, **MM9 clips retargeted**, swing
   speed curve), `mm6_pmn2_astra/` (old man, moustache, mantle over the shoulders, cloth grain), `mm6_pman_astra/` (man's face). Copy scripts into `<P>/scripts/` and adapt
   them. Their lead reviews list the faults found there: **each one counts as a gate here from the start.** "Gates carried over" and "How to work" of `mm6_gua_astra/BRIEF.md` apply.
3. `level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md` (all "Added by" sections), `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1-G7, arm and hand gate),
   `CLAUDE_CREATURE_TEXTURES.md`, `claude_shared/TEXTURE_QUALITY_PASS.md` section 0.
4. His history, for solved problems only, **no mesh from there**: `mm6_nobl_codex/README.md` and `source/ANIMATION_STUDY.md`, `mm6_nobl_reduce_claude/README.md` (what the user objected to:
   smeared collar, capelet and tabard, blur, "rivets" instead of a cord, a missing necklace, an asymmetric clasp).

## Inputs

- **HD masters (design authority), `<P>/references_hd/`**, alpha = silhouette. Body A-pose `00_three_quarter`, `01_front`, `02_back`, `03_left` (camera on HIS left, he faces image-left),
  `04_right`; head 1254² `06_head_front`, `07_head_three_quarter`, `08_head_left`, `09_head_back`, `10_head_right`. Lead rulings where views differ: `references_hd/MASTERS_READY`.
- **Original sprites (identity authority):** `mm6_nobl/native/` (`noblsta0-4` standing front ... back, `noblwa*` walk, `noblat*` attack, `noblfi*` fidget, `noblwi*` hit, `noblde*` death) and
  `mm6_nobl/native_variants/*_777|778|779.png` (tiers A, B, C). Enlarged sheets: `review/inputs/native_*.png`.
- **Sword:** `assets_source/worlds/mm6/models/mm6_nobl_sword.glb` (256 triangles, joint `Sword`, blade along the joint's +Y, tip at 0.785 m, guard 0.278 m wide). **The blade outline was
  chosen by the user from his own drawing and is binding:** (distance along the blade, half width, half thickness, metres) (.062,.024,.0045) (.115,.032,.005) (.19,.021,.0045)
  (.54,.0175,.0035) (.625,.021,.004) (.69,.035,.005) (.758,.022,.003), tip .785: small flare under the guard, narrow middle, broad diamond point, centre ridge.
- **Installed body** `assets_source/worlds/mm6/models/mm6_nobl.glb` (read only): grip frame, height, timing. **The game today:** `review/ingame/before/`, `before_fight/`, `before_look/`.
- **MM9 donors** (the user asked for MM9 as rig and motion source): strips in `review/mm9_donors/` (`dense.png` first, then `attacks.png`, `deaths.png`, `moves.png`), numbers in
  `review/inputs/donor_sweep.txt`, `donor_death.txt`, `motion_installed_and_donors.txt`. Files, read only: `assets_source/worlds/mm9/models/mm9_<name>.glb`.

## The character

A dignified, lean, upright nobleman of 55-60 who knows how to use his sword. Standing height floor to crown **1.700 m** (binding scale 109.874099 stays).

- **Face:** masters 06-08, 10. Long oval, high forehead, hollow cheeks with soft age lines, straight narrow nose, level light grey brows, pale green-blue eyes, level closed mouth. **Calm: no
  furrow, no scowl** (the old one glared). Round irises (24 segments or more) partly under the upper lid, lids with thickness. Firm jaw, narrow but square chin. Cheeks carry their width forward: gate the **face
  skin alone** 40-70 mm behind its front at cheek, mouth and jaw height (method in `mm6_fmp_astra/lead_briefs/LEAD_REVIEW_S4C.md`).
- **Moustache:** a full silver volume of its own that grows out of the upper lip, parted under the nose, ends drooping past the mouth corners. A few broad lock ridges, soft lower edge, no plank, no gap, no shards.
- **Hair:** silver grey, centre parting, combed back and down, covering the ears completely, ending on the collar; rounded like a long bob at the back (09). One smooth closed shell with broad, calm, rounded
  ridges that flow from the parting; tapered uneven ends; the hairline is highest at the parting and grows from the skin. No helmet, no sawtooth edge, no tooth over the forehead, no dark caves.
- **Collars:** charcoal undershirt collar closed up to under the chin; around it the stiff red standing collar with gold embroidery and gold edge, open in front, high behind. Real thickness, clean corners.
- **Capelet (tier colour):** wool over shoulders and upper arms, lying **on** round shoulders, hem at mid upper arm rising to the clasp in front. Along its whole lower edge a thick twisted **cord of white and
  black strands** (geometry: a rope with enough twist to read at 3 m; colour from the texture). Two or three soft folds over each shoulder.
- **Clasp:** one symmetric flat gold plate, wide above, tapering below, a small round gem at each upper end. Under it a thin gold chain in a V with a small round pendant, lying on the cloth.
- **Cape (tier colour):** from under the capelet to mid calf, about 100-110 cm wide at the hem, long **uneven** folds that start at the shoulder blades and open into rounded flutes, hem rising and falling with
  them, real thickness, lining a little darker, never black. It is what one sees from behind: master 02 and `noblsta2-4`. Not a cone, not a board, no torn slits.
- **Tunic (second tier colour):** sleeveless, over a real chest and waist, gathered at the belt with uneven folds that fade out; below the belt one long rounded front panel to just above the knee, open at both sides.
  The back panel ends at the seat under the cape.
- **Belts:** narrow brown belt with an oval gold buckle and one gem; a wider **sword belt** (third tier colour: A slate grey, B blue-violet, C dull red-brown, see the variants) with thin gold lines along both edges, slung from his right
  waist down to his left hip, buckle in gold outline; under it on his left a flat gold U-shaped fitting. Both lie on the cloth (gap 3 mm at most), with thickness.
- **Scabbard (new, the old model forgot it):** empty, dark brown leather, flat lens section, wide gold throat at his left hip, gold tip at mid calf behind the left leg, between leg and cape. Own joint, small lagging swing.
- **Sleeves and trousers:** charcoal cloth with the arm's and leg's form, a few diagonal folds at elbow, groin and knee.
- **Gauntlets:** dark brown leather, flared cuff to mid forearm, fitted hand: knuckles, seams, palm and thumb pads, five separate fingers. The right one is closed round the grip in every clip: fingers touching each
  other, thumb over the index, palm on the grip, no air, no finger in it.
- **Greaves:** silver steel with a raised gold edge, rising to a point over the knee, a slim red drop-shaped inlay with gold rim; brown leather boot behind; a steel instep plate with gold edge; brown shoe with rounded toe, sole and
  low heel. Plates are rigid with real rims and a dark gap behind them. Feet point nearly forward (12° at most).
- **Sword, improved in the same frame and outline** (`export/mm6_nobl_sword_astra.glb`, at most 700 triangles, own LODs as today): smooth forged guard with the sprite's swept-down, broad-ended arms, ribbed grip in the colour of the
  sword belt per tier, ball pommel, two thin gold lines along the blade's ridge (`noblsta1`), bright steel with a soft edge bevel. Blade outline within 0.5 mm of the list above.

**Tiers** (variants `nobl_a`, `nobl_b`, `nobl_c`; check every region against the native variants): capelet and cape olive / blue / magenta; tunic burgundy / blue-violet / dark brown; sword belt and sword grip as above; belt gem, clasp gems
and pendant as in the variants. Skin, hair, collar, cord, leather, steel, gold and charcoal cloth stay the same.

## Engine contract

- `export/mm6_nobl_astra.glb`: one skinned body mesh node named **`Swordsman`** plus head material set, metres, facing -Y in Blender, feet on z = 0, rest = bind, 30 fps from t = 0, three LODs plus shadow LODs.
- **Skeleton: the MM9 nobleman's** (`mm9_nobleman.glb`: `Bip01 *` names, hierarchy and rest rotations; move the joints to your body, as your guard does with MM9's GUARD). His clips then play unchanged; for the other donors convert
  through world space, since their rest rotations differ. Drop what the body does not need (`Finger0/01/1/11` proxies, `Bone*`). Add `Sword` under the right hand in the installed grip frame, the scabbard joint, cape chains (about 7-8 by 4),
  capelet where it needs it, 2 x 3 for the front panel. At most **110 joints**, at most 4 influences.
- Clips, exact names: `Standing`, `Walking`, `Walk2`, `Jog`, `Running`, `Sprint` (loops, in place), `Attack`, `Hit`, `Death`, `Dead`, `Fidget`. One-shots start from and return to Standing frame 0.
- Variants through `KHR_materials_variants` on every primitive, one shared texture set plus region mask and ramps from the native palettes, separate 1K head set (face, hair, moustache, neck, both collars).
- LOD0 at most 12,000 triangles (a ceiling), LOD1 / 2 / 3 about 5,000 / 2,200 / 1,200 (cape and cord need more than a peasant), planned from LOD0.
- **No install** unless a lead review allows it by name: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code. List the binding values that must change.

## Stages (stop after each with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures), A-pose as 01. Body IoU 0.90 or better per view against 01-04, head 0.93 on 06/07/08/10; 30 landmarks per head view within 2.5 % of head height; feature-line overlays; finger separation and ratios; closed
shells; dihedral 35° at most on skin, hair and smooth cloth; triangles by part; non-manifold, zero-area and hidden-face counts. **Arm and torso are one welded surface under the capelet.** Trials on a temporary armature, with pictures:
- sword arm out to his right at shoulder height, and swung across the body until the hand is before the left breast (both are in the attack): whole armpit, round deltoid, capelet riding on it without spikes, cord unbroken;
- elbow 110°, knee 100°, kneeling on both knees, trunk bent 70° forward: greaves rigid, belts seated, no crease shards;
- head turned 60° and pitched 35° up and down: face, jaw, moustache and hair turn as one rigid piece; hair against the standing collar: no cut, no hole; trial fist round the real grip.
- Clay: five body views, three-quarter from behind with and without cape, five head views, hands (back, palm, side, fist), greave, shoe, belts, scabbard, clasp, 50 % overlays of every master; **`review/head_pairs.png`** (06-10, your clay beside the
  desaturated master); **`review/close.png`**: his head in perspective from 1.0 m and 1.5 m at eye height, front and 25° to both sides, beside `mm6_pmn2.glb` and `mm6_cle.glb`; `review/standing.png`: pose of `noblsta0/1` with sword and scabbard
  beside the sprite; a line-up with guard, mage, cleric, fighter, peasant and the installed swordsman at true scale. Ask yourself whether it is the man of the masters before you report.

**2. Rig and clips.** **Every action comes from the MM9 clips below; typed poses are forbidden.** Transfer pelvis travel and turn, whole spine, clavicles, neck and legs with foot locking, then fit sword, hands and cloth. At least 85 % of the donor's trunk travel and
shoulder twist must survive, scaled by leg length; low-pass jitter, not energy.

| Clip, length | First donor | Second, or mixed in | What must come across |
|---|---|---|---|
| `Attack` 1.02 s, blow at 0.60 s | **arm, sword and pose order: `highwayman` AttackMelee, right hand** (0.12-0.68 s): blade low at his right, arm out to the right, flat cut across, blade ends at his left, level to slightly raised, chest to waist height = `noblata0-f0` pose by pose | **body: `nobleman` AttackMelee** (same cut bare-handed; 138° shoulder twist, 90 % sideways, hand 19 m/s at 0.48 s, deeper knees) | one-handed forehand cut from his right to his left in front of the enemy |
| `Hit` 0.7 s | `nobleman` Hit (arms thrown wide, trunk back) | `nobleman` Hit2, first 0.7 s (folds, one knee gives) | `noblwib0-d0`: head bows, then both arms fly out; jolt within 0.12 s |
| `Death` 1.83 s | **`lichking` Death2** (2.1 s, wears a cape): drops to the knees, kneels, falls forward on his face, cape settles over him. Shorten the kneeling pause | `lizardorc` Death (1.37 s, keeps the sword in his right hand) for the arm | `noblde*`: bow, knees, face down with the head towards the viewer, sword flat on the floor beside him still in or at the hand |
| `Dead` 1.0 s | last pose of Death, held | | a heavy body under the cape, nothing below the floor |
| `Walking`, `Walk2` | `nobleman` Walking (1.37 s, 39° twist), about 1.0 s | `highwayman` Walking (sword in hand) for the right arm | upright, proud, purposeful; sword carried low at his right, left arm swings, cape trails |
| `Jog` | `nobleman` Running (1.0 s, 58° twist) at 0.66-0.75 s | | lean, push-off, drive |
| `Running`, `Sprint` | `clansoldier` Running (0.5 s, sword in hand) | `nobleman` Running, faster | |
| `Standing` 2 s | `nobleman` Standing with the sprite's stance: feet about hip width, knees straight, sword pointing forward and down as `noblsta1/2`, left hand relaxed | | small breath, the blade readable from the front |
| `Fidget` 2-3 s | `nobleman` Fidget2 or Taunt, or `highwayman` Fidget2: audition, choose the calmest with intent | | no hand through cape, belt or hair |

- **The Attack's timing is the user's decision:** quick into the stance (the old clip's first 0.4 s play double speed), then the cut, blow at 0.60 s, 1.02 s in all. Measured on the old clip: shoulder twist 192°, right hand 34 m/s, deep lunge. **Yours must not look weaker at 4-6 m:** hand 20 m/s
  or more, blade tip 35 m/s or more, shoulder twist 120° or more, hips drop 8 cm or more and turn with the cut; if the two donors together do not reach it, add the stride from the old clip's lower body. No dip in the speed curve before the blow.
- **Edge:** the flat blade's edge leads, at most 15° off its path from 0.45 to 0.70 s; the tip passes in front of him at 0.60 s at the enemy's chest height, not at the floor; blade never through his own body, cape, capelet or left arm. After the blow it points to his left, as in the sprite,
  then comes back in one arc. Use `mm6_figc_astra/review/motion_fault/axe_path.py` and `axe_edge.py`. Wrist limits: `mm6_cle_astra/scripts/lead_wrist_gate.py`, up to 35° for 0.1 s around the blow.
- **Cape:** simulated or solved per clip, damped, with weight: it opens in the turn of the Attack, lags and settles, streams in Jog and Sprint, trails calmly in the walk, lies over the body in Death. No flapping, no ringing in Standing, loops seamless. At half frames no leg, boot, arm, scabbard or sword
  through cape or panel; cape and capelet stay on both shoulders; the front panel follows the thighs, 5 cm off them at most.
- **Gates:** arm and hand gate on every clip; grip in every clip; raised arm grows out of the shoulder (joints are exempt from the zero-contact rule); floor ±2 cm; no sliding foot; `claude_shared/look_check.py`; Death and Dead from nine eye-level views at 3, 4 and 5 m without a view into empty clothes.
  Strength table (`review/inputs/motion_strength.py`): installed, donor, yours. Strides measured from planted feet: today Walk2 1.75 m in 0.82 s, Jog 2.8 m in 0.66 s, Sprint 4.1 m in 0.56 s; speeds close to that, lengths may change with the cycle; `claude_shared/postprocess/gait_gate.py --candidate`.
- Deliver strips of every clip (12 frames, front and side; gaits and Standing also from behind) in rows sprite / donor / installed / yours, an mp4 per clip, the Attack from the player's eye (1.5 m, straight ahead) at 0.30, 0.45, 0.53, 0.60, 0.67, 0.80 s, a turntable, the line-up, impact time.

**3. UVs and textures.** Clay close-up of head and hands first. `uv_atlas.unwrap`, `texture_quality.py` (atlas 65 % or more, stretch p90 1.5 at most, fragments 3 % at most), then frozen. Claim with `tools/creature_workspace.py claim --project <P> --identity mm6:nobl_astra --owner astra --state
creature_3d_progress.json --budget 60`; one body and one head retexture (meshy-7, 4K, original UVs, PBR) through `tools/run_creature_meshy.sh` (body 01, 03, 02, 04; head 06, 08, 09, 10), 60 credits at most, release at the end, stop on HTTP 402. Correct the paint locally; do not replace it by formula colours. Traps:
- calm painted face, no furrow, brows light grey, eyes clear and green-grey, age lines soft, one skin colour; hair and moustache silver with strands, not white, not blue;
- collar embroidery and clasp relief crisp; cord black and white; gold with metallic 0 and the gold painted into the base colour; steel dull silver with a spread of values, not plastic, not mirror;
- capelet and cape one wool of one brightness with visible grain (3-8 mm fibres, 4-6 % fine grain in the game), folds at 0.70-1.20 of the median, no clouds, no black dots; tunic finer cloth; tier colour on hem insides and lining too, no tier colour on cord, belts, gold or skin (the old model has blue specks on its collar).

**4. Runtime GLB and review.** Export, LODs (`lod_repair_claude` chain), variants, floor audit, gait gate, reimport parity, viewer with the sword on its joint checked with `claude_shared/check_viewer.mjs`, proposed binding. Far levels use area-averaged maps, mean per region within 3 % of LOD0; cord, gold edges and
sword belt stay readable. **Brightness in the game decides**, installed model at the camera of `before/01-close.png` (Rec.709 Y, `review/inputs/luma_before.py`): B capelet 85, tunic 86; A capelet 100, tunic 87, face 118 in the sun, hair 130; C capelet 48, tunic 41; sleeves 32-37, gloves 44, greaves 104. Keep these within 10 %, lift
sleeves, trousers and gloves by a quarter to a half, they read nearly black. The lead measures again in the game and gives exact targets per tier.

## How to work

- Blender 5.3.1 `/snap/bin/blender` headless through `tools/heavy.sh 16 ... --background --factory-startup --threads 4 --python-exit-code 1`, everything from scripts in `<P>/scripts/`, `rebuild.sh` replays the chain, causes fixed and replayed, never a hand-patched export.
- **Passing numbers do not mean a good model.** Open every review picture at full size beside the master and the sprite before you call a step done, and fix what you see.
- Keep reports short: what you did, gate numbers, pictures, open problems. Keep `NOTES.md`.
