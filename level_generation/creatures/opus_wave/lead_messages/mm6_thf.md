# mm6_thf, MM6 thief in a hooded cloak: messages of the lead

## Task (2026-12-23, lead B)

Brief: `astra_prompts/mm6/B02_mm6_thf.md`. Project: `mm6_thf_opus/`. Work up to STOP A. `../BATCH2_NOTES.md` is binding for you too; only its list of characters is the
other lead's. Your siblings are `mm7_m294`, `mm8_m444`, `mm7_m226`, `mm8_m472`, `mm6_thf`; leave the folders of both batches alone.
Where this task contradicts the brief, this task wins: I looked at the native sprites enlarged.

- Weak today: cloak and hood hide most of him, and what one sees of the body has a weak texture.
- **Three body retextures were rejected by the user.** So show the paint on the model early: before you finish all maps, make one picture of the painted body in the game and look at it beside the sprite
  yourself. Codex paint-over of your own renders in sets (body without cloak, cloak alone) instead of a Meshy paint of the whole figure, which smeared belt and jerkin each time.
- Face from the sprite: a lean man of about forty with a moustache, small chin beard and brown strands hanging out of the hood on both sides. It must read inside the shadow of the hood at play distance.
- Outfit: worn green cloak with dark, star-shaped worn patches and a frayed hem; hood and shoulder mantle; dark red patterned jerkin with gold-coloured studs, slit skirt with green trim; narrow belt, pouch on one
  side, sheath on the other; leather bracers; tight black leather trousers with a soft sheen; brown ankle boots with a turned top. Tier colour: cloak, hood and green undershirt.
- Cloak: open in front, hanging over bent arms, with a lining and closed openings; folds fall from the shoulders. It tore in the sprint once. In the walk of the sprite it swings far back and shows the legs.
- **Decided by the user on 2026-10-14, binding:** the attack uses hips and legs, not only the arms; the hit is a real recoil; the death runs at double speed (about 1.1 to 1.3 s); the blades are steel, never tinted by the tier.
  Daggers show only in the attacks (as in the native). He accepted the shape of today's daggers: keep it, lighter far levels are allowed.
- Skeleton and clips of today come from an MM9 donor and passed the user's review: keep the clips where yours are not clearly better, seen side by side, and keep the names and roles (`Attack2`, `AttackRanged`
  with the thrown dagger leaving the left hand at the bound time, `Walk2`, `Jog`, `Running`). Today's walk is over the limit of `claude_shared/gait_gate.py`: calm it.
- 128 joints today, 48 of them in the cloak; the contract allows 110.
- **Xeen has its own copy** (`xeen_thf.glb`, listed in `worlds/xeen/source/monsters.yml`). It is not part of this job.
- **Native blow time: .375 s** (contact frame in `sprite_attack_timing.yml`, frames of 2/16 s). Blow of your clip at most 1.3 times that.

**Far levels (lead, 2026-12-24):** at LOD2 and LOD3 look at the face with forced LODs at two times size. On another character the mouth had become a dark blot like a beard there.

**Head turning (lead, 2026-12-24):** the game turns the head towards the party up to the look limits of your binding. Test Standing, Walking, the attack and the fidget with the head at the full limits, left, right, up and down: chin, hair, beard, hood and headgear against collar, shoulders, hands and weapon. Do it before the UV freeze; on another character the chin went into the hands and it was seen only after the paint. If it cannot be solved in the shape, propose smaller limits.

## Review of STOP A (2026-12-24, lead B): strong first version; seven points, then a short STOP A2

Accepted, do not rework: proportions, stance, jerkin, belt, pouch and sheath, boots, hands and daggers, blow and throw times, legs and hips in both attacks, recoil, fall, open cloak over bent arms.

1. **Hood.** Ours is a round helmet with a beak. Sprite and master: from front and back tall and narrow, rising to a soft point, sides falling almost straight to a gathered neck with two or three folds; from the side a high back, a crown
   that slopes forward, and an opening cut in one nearly straight line. The brim ends there and does not turn up like the peak of a cap. A crease or two on the side instead of the one round dent.
2. **Hem.** The teeth are even like cut with pinking shears. Irregular: long shallow waves, a few deep tears of different depth, small frays between them (paint and alpha are not needed, geometry for the large ones, paint for the small).
3. **Cloak cloth.** Large and smooth like rubber. In the detailed mesh: folds from both shoulders and from the neck, finer ones where the mantle lies over the arm, slight sag between. On the game mesh only what the outline needs.
4. **Walk.** (a) The swing leg lifts too high: knee at hip height and the shin folded under it (first, third, fifth picture of the side row). The sprite keeps the foot low and the step long. (b) The cloak hangs plumb; in the sprite its rear
   lower corner trails far behind him and the front edge stays near the front leg, both hands mostly covered. More trail, calm, no flutter. Both gait gates again.
5. **Body through the cloak:** up to 30 mm in up to 29 frames is too much. Push the cloth joints out in Attack, Attack2, AttackRanged, Hit, Death and Walk2 until nothing shows in views from front, both sides, back and above at any frame;
   the rest below 5 mm. Cloak under the floor when dead: 0. See the frames yourself, not only the count.
6. **Collar at the throat** tears into strips when the head is raised and turned. Share the weights over hood, neck and mantle so that it stretches as one piece, and close it below the chin.
   **Look limits:** set yaw 40, up 20, down -8 (`min_pitch_degrees: -8`) and make Standing, Walk2, Fidget and all three attacks clean at them.
7. **Face and fringe.** The fringe is a comb of equal teeth: a few strands of different length and width, forehead partly free, longer strands beside the cheeks as in the sprite. Upper lids hang half over the eyes, so he looks sleepy; the
   sprite looks awake and wary. Jaw a little narrower. Then the game mesh must carry a hint of the moustache and beard in its shape, the rest comes with the bake.

**Answers:** 1. see 6. 2. The strides are fine if the feet do not slide; give me the playback factor of each tier for walk, jog and run. 3. Drop `Walking` only after you have searched `game/` and `tests/` for code or cases that ask for it
by name for this model; tell me what you found. 4. Keep the steel splint, the sprite shows it.

**STOP A2, short:** native beside model (five views), heads (master, high mesh, game mesh), walk side and back beside the native frames, both attacks and death from front and back at full size, look limits, gate output. No donor names in
tracked files. No UV freeze before my word. After that comes the early picture of the painted body in the game, because three body retextures were rejected by the user.

## Review of STOP A2 (2026-12-24, lead B): shape accepted, UV freeze allowed after five small fixes

Accepted: hood outline, folds, walk, collar, look limits 40 / 20 / -8, face and fringe, death, playback factors, `Walking` left out. The Death probe points of 7.6 mm and the parts hidden under folds stay as they are.

**Before the freeze, no new STOP for these:**
1. **See-through edges** at head and upper back: find and close them. Below the 1,290 of STOP A, and nothing visible in close-ups from behind and above.
2. **AttackRanged:** the thin spike of the cloak corner late in the clip (sixth picture). It must fall as cloth with some width.
3. **Attack2:** the right cloak edge stands up like a horn beside his head (fourth to sixth picture). Keep the swing, but let it rise to about elbow height at most and settle sooner. Same look at Walk2 from behind, second
   and fifth picture, where one corner curls into a thin tip. Then the body-through-cloak check again for the clips you touched.
4. **Hem on the game mesh** still reads as straight cloth with V-shaped notches. Sprite: long uneven waves, the lower edge itself goes up and down, one or two real tears. Turn most notches into waves; the paint does the frays.
5. **Hood top on the game mesh:** spend a few triangles on the crown line seen from the side and at three-quarter. Total stays under 12,000.

Look at your own pictures of 1 to 5 at full size, then freeze the UVs (`claude_shared/uv_atlas.py` with its defaults) and go on.

**Next stop, STOP P (early paint):** bake and a first complete paint of tier A only, then in the game as a private candidate, nothing installed: front, three-quarter, side, back beside the native sprite, the body with the cloak open at the
size of the screen, the face in the hood close and at play distance. Three body retextures were rejected, so the jerkin (dark red, pattern, gold-coloured studs, silver-grey edge), belt, green trim and the soft sheen of the trousers must be
clear and separate, without smears. The skin is pale in the sprite, not the brown of the preview. Dark star-shaped patches on the cloak. Blades and splints steel. Wait for my word before tiers B and C and the far levels.

## Review of STOP P (2026-12-24, lead B): paint good, the jerkin again, then STOP P2

Accepted: face, hair and beard, cloak with folds and star marks, hood, trousers, boots, belt, pouch, bracers, undershirt, blades. Skin stays as it is. The five shape fixes are accepted.

1. **Jerkin (my mistake in the task: "gold-coloured studs").** `mm6_thf_opus/review/inputs/lead_jerkin_native_vs_ours.png`, sprite left, ours right. The sprite has plain, worn, dark red-brown **leather**, slightly mottled, with faint horizontal seams; **no scales**.
   On it straight, even rows and columns of large round **pale steel studs** (light grey with a slight pink reflection, dark rim), about four or five across each front half and one row close above the hem; none gold. Same on the back. The pale edge is a
   thin flat piping, not a thick cord. Take the scales out of the relief too, not only out of the colour. The buckle in the sprite is pale steel; the sheath is belt-coloured with steel throat and tip. Everything else of the paint stays untouched.
2. **Death, frames 20 to 22:** 33 mm is more than I want to accept unseen. Film these frames from the three sides where the points stand out, close, at LOD0. If nothing can be seen, it stays and you show me the film sheet; if something can be seen, repair the cloak keys of these frames only.
3. **AttackRanged frame 11:** move the left dagger 5 mm out of the jerkin.
4. **Undershirt from behind:** find out what the black wedges are (flipped or doubled faces, normals, lining) and look at the same view in the game with the cloak away, in Attack2. No black there.
5. **Meanwhile, independent of the paint:** the shapes of LOD1 to LOD3 and the light shadow meshes, by the numbers in your `HANDOFF.md`. No far maps and no tiers B and C yet.

**STOP P2:** the jerkin beside the sprite in the game (front, three-quarter, back with the cloak away), the Death sheet, the undershirt, triangle numbers of the levels. The user sees tier A before B and C are made.

## Review of STOP P2 (2026-12-24, lead B): jerkin accepted; Death fold, LOD3, then tiers and far maps up to STOP B

Accepted: jerkin, buckle, sheath, dagger, undershirt, LOD1 at 4,799, LOD2, shadow meshes. The hidden points of Death 20 to 22 stay. The user is being shown tier A now; if a remark comes, you get it at once.

1. **Death fold, frames 16 to 29:** repair it; the black ragged patch is seen from above, where the party stands, and the dark hole near the hood also from the front (frames 19 to 22). One solve of the cloak for this clip with self-collision, or with the left front
   edge led so that it slides off the arm instead of folding over it. At most two attempts. If neither is clean, keep the better cloak motion and give the lining in the band along the front edge the green of the outer cloth, a little darker, so that a fold reads as cloth
   and not as a hole. Then film Death from front, both sides, behind and above again; body through cloak, floor and Dead (same last pose) checked again.
2. **LOD3:** the face is crooked in clay (brow, eye, nose). Give the head more triangles, symmetric, total up to about 1,300. Light slivers at the left shoulder and elbow in the clay picture: find out whether they are holes and close them.
3. **Corpse:** the slit of trousers through the jerkin below the pouch: a small push of the skirt in Dead and the last frames of Death.
4. Jerkin skirt lighter than the top from behind: leave it.
5. **Then** tiers B and C (cloak, hood and undershirt by the native palettes; jerkin, trousers, skin, metal the same in all), the far maps of LOD2 and LOD3, faces of LOD2/LOD3 at two times size (mouth and beard not one dark blot), and the full gates.

**STOP B:** all three tiers in the game (front, three-quarter, side, back), levels at the distances where the game shows them, both attacks, throw, hit, death, corpse, heads at full look; proposed `actors.yml` rows; values for the regression case. No install by you.
