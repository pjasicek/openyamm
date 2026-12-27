# mm6_natm, MM6 cannibal man with spear and shield: messages of the lead

## Task (2026-12-24, lead D)

Brief: `astra_prompts/mm6/B07_mm6_natm.md`. Project: `mm6_natm_opus/`. Work up to STOP A. `../BATCH4_NOTES.md` is binding.
I looked at the native bitmaps enlarged (`mm6_natm_opus/review/lead_native/`). Where this task contradicts the brief, this task wins.

1. **The user, binding: keep his face.** He compared two heads and rejected the one with pouting lips, broader nose and longer jaw. The installed head (`mm6_natm_reduce_claude/README.md`, round 3) is the accepted one: match its proportions view by view, in the same pictures, before anything else.
   A dignified warrior, strong cheekbones, bald, dark brown skin. No caricature of any feature, in shape or paint.
2. **Body:** tall, broad shoulders, narrow waist, defined chest and belly, long muscled legs. This is where today's model is weak (shoulders, knees). Chest, armpit and shoulder blade hold with the spear arm up and in the lunge. Skin with warm lights and dark folds: today's is too light and flat.
   The user once saw holes in the chest and pale patches under the necklace: closed skin under every hanging part, no necklace colour on the skin.
3. **Feather cape:** pale grey, begins as a rolled collar round the neck, **knotted in front**, falls to the waist behind as three or four overlapping layers of long pointed feathers. Clumps with thickness and separate tips, on own chains. No shards, no flat board.
4. **Necklace** of many thin pale bone rods, hanging like a bib over the upper chest. **Hip fur:** ragged pale strip, with thin dark cords and beads at both sides. **Long cloth between the legs**, dark with a green edge, in front to mid shin, behind likewise; he never looks naked, also in the raised-knee attack.
5. Green and yellow bands on the upper arms, shaggy pale fur leggings from below the knee to the ankle, **bare feet** with toes.
6. **Shield:** eight-cornered curved hide shield, tan, green edge, black inside, **two yellow straps** round the LEFT forearm; the left hand is open below it. **Spear:** thin shaft, green windings, long pale-grey point, two feathers and cords hanging near the grip. Right hand, level at the hip, point forward in
   Standing and walk. New files `mm6_natm_spear_opus.glb` and `mm6_natm_buckler_opus.glb` if you rebuild them.
7. **Attack.** History in `mm6_natm_claude/README.md`: the user found an earlier attack artificial and accepted an underhand lunge thrust at higher speed (1.0 s). Sprite: spear up, one knee high, shield arm swung across, then a deep lunge with the spear level at the victim. Audition donors with
   a spear, `mm7_m218_opus` among them, but note that its attack was rejected on 24 December because the spear pointed aside until just before the hit. The shaft is on the line to the victim well before the hit and moves along its length. Replace the accepted one only for something clearly better.
   Shield never through the body, the cape or the spear.
8. **The user, earlier, binding:** no broken armpit, forearm or wrist at the blow; feet planted and flat; head steady; the run is a real run with knee drive; no elbow jerk in the run.
9. Tier C (Witch Doctor) throws Fire Bolt: `Cast` with an open left hand under the shield, or the right with the spear. Look at the present one and at the live rows.
10. Death: thrown back with arms wide, lies on his back or front, spear and shield flat.
11. Regression case `mm6_peasant_m4_actor_model_tiers_share_the_native_height`: read what it checks.

## Review of STOP A (2026-12-24, lead D): clips nearly there, shape needs a second pass, then STOP A2

I compared your boards with the sprite at full size. Good: height and stance, spear line and thrust path (on the line from frame 5, moves along its length), walk and run legs, Hit, Cast, cape standing off the back, skin closed. No UV freeze yet. **Shape, in this order:**

1. **Feathers and fur (weakest part).** Cape, hip fur and leggings are all made of the same narrow, round, equally thick sticks: they read as icicles or fangs, and on the exported GLB (`13_culled_glb`) worst of all.
   Sprite: the cape is three or four overlapping rows of flat, broad, long feathers, each row's ragged edge lying on the next, a few tips spreading outwards. The hip strip and the leggings are soft fur: wide flat tufts of different width and length, close to the skin, only the edges ragged.
   Fewer, broader and flatter pieces; the fine strands belong in the detailed mesh and the paint. No bare smooth band between the tufts of the leggings, and no smooth tube under the collar at the nape.
2. **Face.** Skull and profile fit the accepted head. The mouth does not: yours is wider, with a thin straight line, and from above the corners curl up into a smirk. Bring width, lip fullness and corners back to the accepted head, neutral and calm. Eyes at least as open as there.
   Brow and temple: soften the corner in the outline. Compare again in the same five views, plus the accepted head WITH its texture beside yours in preview colours. Brows are paint, no flat bars.
3. **Muscles.** Belly and chest of the game mesh are nearly smooth; the detailed mesh is soft too. Sprite: heavy chest with a clear lower edge, three rows of belly muscles, ribs at the side, strong shoulders and thighs with a visible knee. Large forms in the game mesh, the rest in the detailed mesh.
4. **Shield.** Too large (about 34 % of his height, sprite about 28 %) and almost flat. Sprite: smaller and clearly domed. Smaller also helps the arm. Show that both strap ends reach the shield; in `4_hands` (Standing, left hand) one seems to end in the air.
5. **Necklace.** A wide bib of several rows over the whole upper chest; yours is small and half under the collar.
6. **Loin cloth.** The front one is about a third wider on the sprite and falls in folds. Do not shorten or narrow it.
7. **Hands.** Fingers end in points like claws, and there is light between palm and shaft; at the blow thumb and forefinger leave the shaft. Rounder tips, closed grip. In `4_hands` a thin spike stands at the left elbow in the blow and the cast: say whether that is only the camera cutting the arm.

**Clips:**
- **Attack** accepted in line and timing. The lunge may go deeper: pelvis lower, trunk further forward, as on the sprite, feet planted, head steady. The wrist at 28 degrees is fine.
- **Loin cloth in motion.** In Walk2 (frames 0 and 12) the hem kicks up to knee height like a hook; in a walk it only swings. In the runs no skin may show through the cloth and no more than 35 degrees a frame; the thigh pushes the cloth aside or carries it. The spear feather likewise, 35 a frame.
- **Death** looks like sitting down on a chair: both feet side by side, trunk upright, until frame 22. Sprite: thrown back, one leg off the ground, the shield arm flung up. Break the symmetry and let the trunk go first; no slow phase, no jumps.
- **Dead:** the cloth stands up as a stiff loop at the hips and its hem folds in zigzag. It lies over the thigh and on the ground, still covering him.
- **Fidget** is almost invisible. Compare with the sprite's own frames and give it a clear gesture (weight shift, a look to the side, the shield settling).

**Your questions:** head x 1.07: keep. Cloth: see above. Strides and hit times (.433, .500): fine; measure again if the walk changes.

**Then STOP A2:** the same boards. UV freeze after that. Nothing into `assets_dev`; heavy jobs through `heavy3.sh` or the server.

## Review of STOP A2 (2026-12-25, lead D): accepted; six small corrections, then freeze the UVs and go on to STOP B

A big step: cape, collar, necklace, muscles, shield, the deeper lunge, Death and Fidget now read like the sprite. Correct these first; no further stop before the freeze, put a before/after sheet into `review/stopB/`.

1. **Holes (magenta).** Under the first row of cape feathers, in the hip fur left of the front and at the back, and at the ankles one sees inner sides. The game hides them, so they are holes with the background or skin showing. Close them all, in Standing, Walk2, Sprint, Attack 13, Death and Dead, and also the 14 hole rays at the spine.
2. **Leggings.** They now read as smooth white leather boots with a cuff and a few cut-out flakes. Sprite: shaggy fur, tufts hanging over the edge below the knee, a frayed outline down both sides. Put the triangles into the upper edge and the outline, drop the single flakes on the shin.
3. **Hip fur.** The same: from the front like a smooth leather brief. Uneven upper edge, longer and shorter tufts below. The strands come from the detailed mesh.
4. **Eyes and mouth.** Eyes a little too round and staring: upper lid lower, as on the accepted head. The lips are right in width but look like a thin line from the front: show their fullness. Smooth the creases on both cheeks.
5. **Right hand** in Standing and Cast (`4_hands`, second picture): on the side of the little finger there is an open hollow, and I count three fingers on the shaft. Close the little finger round it.
6. **Collar from behind:** a straight cut edge with a dark slit at the neck. Let it lie on the nape with an uneven edge.

**Your questions:** cloth between the legs in Dead: yes, it matches the sprite. The cloth's edge in the runs: accepted. Freeze: yes, after 1 to 6. At 11,994 triangles and 109 joints you have no reserve: take triangles from what is hidden.

**Then STOP B** as in `../BATCH4_NOTES.md`: Codex paint-over (Meshy only as a fallback, at most 60 credits), tiers, LODs, shadow meshes, candidate in the game from a private copy, deleted afterwards. Watch in the paint:
- **The user, binding:** the accepted face, now in paint too: same brows, eyes, lips and expression as the accepted texture. No pout, no broader nose, no longer jaw, no caricature. Closed skin on the chest, no necklace colour and no pale patches on it.
- Skin dark brown with warm lights and deep folds as on the sprite, not light and flat, not waxy (`wax_probe.py`). One colour on head and body, measured in the game in every tier.
- Cape pale grey with a violet tone, dark between the rows; fur warmer and yellower than the feathers. Shield tan with a green cast, green edge, black inside.
- Pictures at STOP B: the three tiers near and far beside the old model, face at 1:1 beside the accepted one, the thrust from the victim, walk, runs, death and corpse, every LOD.

The disk of this PC is at 98 % (74 GB free): keep the private game copy hard-linked, delete it at once after the pictures, no leftover bakes. Nothing into `assets_dev`, no test install, no git writes.

## STOP B: look, paint, tiers, LODs accepted; cloth motion goes back (lead D, 25 Dec)

Accepted: face, one skin colour, tiers, cape and fur, LODs, Attack and Cast of the body, corpse. The plainer thighs stay, no Meshy.

Measured by the lead with `cloth_motion.py` on ready/mm6_natm.glb (all points of the cape against B_Spine1, of the loincloth against B_Pelvis):

1. Walk2, loincloth: jumps at .200 and .600 s (95 % of the points up to 84 and 86 mm in one frame, max 110; 23 and 37 % turn back),
   the frames around it 17 to 51. Find the cause (likely the thigh collision letting go) and spread it.
2. Jog, loincloth: 52 % of the points turn back at .367 s, 16 to 20 % at .167, .200 and .300.
3. Attack, cape: up to 95 mm at .467 and 48 to 64 mm at .533 and .567 s, while the chest moves 3 to 28; again 74 mm at .733.
4. Cast, cape: 75 to 80 mm at .533 and .567 s while the chest moves 17 and 4; 80 mm at .700 s (chest 15).
5. Hit, cape: 64 % of the points turn back at .233 s.
6. Death: spin of the right upper arm at most 12 degrees per frame (now 15.5). The loincloth moves on at 38 to 59 mm (95 %) from .83 to 1.07 s
   while the body lies still: it should lie down with the body and be at rest 0.2 s after it.

Wanted: heavy cape and cloth. They follow the body with a small lag, swing once, come to rest about 0.2 s after it; no point faster than
about 1.5 times the part that drives it, except at the free tips; at most 10 % of the points turn back in one frame. Look at single feathers too:
the median of the cape is 1 to 10 mm, so the fast points are a few strips; find which. No new clipping: legs, back, layers.
Check ALL clips, Fidget, Sprint and Standing included. Only cloth tracks and the arm in Death change; meshes, UVs, textures, LODs frozen.

Film strips before above after to `review/user1/`, new file to `ready/`, sha256 in the README. No game run needed. Report what is still not good.

## Cloth repair accepted (lead D, 25 Dec)

Measured by the lead on the finished GLB (sha256 a4540ebe...), eight clips: at most 4 % of the points turn back in one frame (was 64 %);
fastest cape point 36 mm in Attack (was 95), loincloth 34 mm in Walk2 (was 110). Seen in the viewer from the side (Attack, Walk2, Jog, Sprint).
Left in: spear tassels whip with the spear, back flap streams stiffly in Sprint, plainer thighs, upper arm in the armpit in Cast.
Waits for the user's first look.
