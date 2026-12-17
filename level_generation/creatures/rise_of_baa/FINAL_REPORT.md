# Rise of Baa 3D assets: final report (2026-12-11)

For later fixes, start from [HANDOFF.md](HANDOFF.md).

The job in `ORCHESTRATOR.md` is done under its §10: every asset family of §5 is installed as an engine model, or
reuses one (the Dire Wolf Yearling, on `mm8_wolf`, by the user's word). Each family has a draft binding in
`bindings_draft.yml`, an updated project README, a `LEDGER.md` line and a row in the composite viewer. The second
orchestrator session finished items 1-8 of `HANDOFF.md` §3, which this report closes.

## State

- **Installed:** 57 Rise of Baa families plus the Brown Bear (the Summoner's Beast Expert pet, built at that session's
  request). That is 94 `rob_*.glb` files under `assets_source/engine/models/` (bodies, per-tier files, weapons and
  attachments), every one installed with `tools/install_model.py --engine`, with cook sidecars where the model has
  normal maps. The full list with sha256s is at the end.
- **Finished in this session:**
  - Spider and widow texture polish.
  - Soldier chest emblem.
  - Archdevil Executioner, with a new head paint: orange glowing eyes, pointed ears, black crest and beard.
  - Corrupted Elf: new heads and a hair cap on A, hoods on B and C, a cloak on C.
  - Plate woman, as a new model that replaces the earlier retexture.
  - Crossbowman: per-tier helmets, a crossbow with two-handed crossbow clips, B's griffin shield, C's shoulder
    plates.
  - Wolf Raider: wolf and rider, scimitar, eight clips, LODs repaired.
  - Brown Bear.
- **Validation:** `--headless-validate-actor-models --all-worlds` after the last install (Wolf Raider): 1382
  descriptors on 420 models, 0 refused. No Rise of Baa monster row exists yet, so this proves nothing else broke. It
  checks the `rob_*` bindings only where the Summoner layer uses them (imp, devil, archdevil, bear).
- **Composite viewer:** `viewer/index.html` with 59 shown rows (57 families, the reused wolf, the bear; the superseded
  retextured plate woman is hidden). `check_composite.mjs`: every family ready, no console errors. Serve the repo with
  `python3 level_generation/creatures/claude_shared/serve_review.py 8912` and open
  `http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/`.
- **Triangles:** every body is under the 15k ceiling. The heaviest are the archpriest at 14,879, the hydra at 13,946
  (its base's), the manticore at 13,592 and the succubus at 13,184. The corrupted elf's file counts 17,160, but that
  sums tier-only pieces; one elf draws 9,920 to 12,553. Families on a base carry that base's reduction; the new
  Meshy models were reduced in their own projects. `../REDUCTION_LEDGER.md` has a row per model reduced in this job.

## Credits

| Service | Start of job | End | Spent | Cap |
|---|---:|---:|---:|---:|
| Meshy (primary account) | 8,542 | 7,177 | 1,365 | 5,000 |
| Meshy (backup account) | 100 | 100 | 0 | – |
| ElevenLabs | – | – | 1,020 | 20,000 |

- **Meshy in this session:** 55 credits: the executioner's head retexture 10, the Wolf Raider's paint 30 and the
  bear 15. The crossbowman, corrupted elf, plate woman and polish rounds spent none.
- **Codex:** image generation (the HD masters) is free.
- **Per family:** credits are in the Families table and in each project README.

## What waits on the engine or the layer

- **Engine colour overlay** (`ORCHESTRATOR.md` §4.5, out of scope): the infected peasants and the zombie tint.
- **The Rise of Baa layer (H3 in `devdocs/hotn/`)** owns everything in `assets_dev`: the monster rows, their bindings
  and the sound table. To bind the rows:
  - Copy each family's block from `bindings_draft.yml` into the layer's own `actors.yml`. GameDataLoader reads each
    layer's `actors.yml`, as the Summoner layer already does.
  - Rows that cast spells need `animation.cast`, or the validator refuses them. The Summoner uses
    `cast: AttackRanged`, with the same cast event as attack_ranged.
  - Don't reuse the Summoner's monster ids 949 (Bear), 952 (Imp), 955 (Pit Fiend) or 957 (Archdevil), or its
    descriptor names "Summoner …". Engine rows 901-906 (custom crusaders and mages) sit inside the planned 656-913
    range.
  - Binding heights for the layer to settle against the monster list: the Archdevil is 234 from its sprite against
    the list's 136, and the Executioner 269 against 200.
- **Sounds:** 56 WAVs for six families (ids 48000-48139) are staged in `audio/install/`, with
  `audio/sound_bindings.yml`. Nobody has listened to them. The devil's death sound distorts and the Horned Demon's attack
  sounds thin. Review page: `audio/review/index.html`.
- **First in-game tour:** look at the Vampire (normal strength ×3.0) and at the Troglodyte's jaw launch point
  (XhalfJaw) for ranged attacks and spells.

## Accepted departures and known small faults

Departures from Maestro's art are listed per family in the table below (the composite viewer shows the same text).
Small faults the orchestrator accepted at install:

- **Wolf Raider:**
  - In AttackMelee the arm turns fast (35° per frame) and the upper arm rolls 98°. The blade peaks early, and the
    hilt goes 8.7 mm into the right thigh at 0.73 s.
  - The left forearm sits 4-18 mm in the body while the hand holds the saddle horn.
  - The shared foot and palm gates don't apply to a mounted rider.
- **Bear:** a mild dark stretch under the right armpit at the attack wind-up, seen from the front; LOD3 at 0.125 of
  LOD0 (the ladder's floor; other models ship the same).
- **Crossbowman:**
  - No bolt case: it hits an arm or the thigh wherever it hangs.
  - C's far shoulder-plate tip shows behind the neck in the ready stance.
  - B's shield griffin is stand-in paint.
- **Corrupted Elf:** on A, a thin line under the eyes from the base's lid crease and a wedge in the braid; body atlas 62.2 %.
- **Soldier:** a sash corner and a pinkish patch, as in v3.
- **Plate woman:** A's skirt touches the leg by 2.9 cm in Walking.

## Uncommitted work

Everything is uncommitted; the user commits:

- the `rob_*.glb` sources and their `rob_*.cook.yml` sidecars, and the cooked copies in `assets_dev`;
- the project folders under `level_generation/creatures/rob_*_claude/` and `rise_of_baa/`;
- the shared tool changes (`tools/cook_models.py`, `tools/cook/model_textures.yml`) and `AGENTS.md` (helper process
  rule).

## Families

| Family | Kind | Lane | State | Meshy | Accepted departures from Maestro / the brief |
|---|---|---|---|---:|---|
| Imp | N | L3 | installed |  | Spine deformation in Hit2 and Fidget is above the 12 % target (partly the donor's own) · The 1K head set was painted from head crops of the four body masters (no head turnaround) |
| Pit Fiend and Pit Lord (Baa devil) | N | L2 | installed | 25 | The whip's flame is emission in the paint; no particle fire in this viewer · Maestro stands straighter than the donor's crouch; the posture layer brings it most of the way · The thumb wraps the handle and meets the index fingertip (the 4.6 cm handle in a 16 cm devil hand) · B and C are our choice: all four MonList rows share xm1023 and one tint |
| Archdevil (boss) | V | L2 | installed |  | The tabard is narrower than Maestro's and its sigil differs (accepted by the coordinator) · The paint gives him a black mane, which Maestro does not have · Maestro stands with his arms crossed; this model keeps the devil's MM9 stand · Maestro's death burns him to a horned skull; this model falls as the devil does |
| Archdevil Executioner | V | L2 | installed | 50 | Maestro holds the scythe in his left hand; the brief puts it in the right (as here) · Maestro floats with a raised knee; this model stands on both feet (the masters' choice) · The swing is a diagonal cut from high right to low left; Maestro's is a flat sweep at hip height · The flames' cores read light yellow-orange in this viewer (ACES tone mapping); the engine adds the emission untone-mapped, about sRGB 255,136,25 at the core |
| Horned Demon (A, B, C) | N | L3 | installed |  | Tiers B and C are our choice: all four MonList rows share xm1022 with no tint · A thin red-orange slit stays at each pauldron's inner top corner (a geometry gap) |
| Blackfang, Blood and Plague Rat | T | L8 | installed |  | Maestro's Plague Rat has small glowing blue flecks and spikes along the back and a blue band at the tail root; only its blue-black colour is carried over · Eyes are MM6's large eyeballs in Maestro's colours; his rats have small eyes · The neck where the collar sat shows MM6's seam as a slightly darker ring (it takes the fur colour) |
| Infected Dead, Putrid Walker, Plague Zombie | T (A, B) + V (C) | L8 | installed | 30 | Maestro's Putrid Walker holds a cleaver and has a bone peg leg; ours carries MM7's severed forearm prop (an attachment the binding can drop) and two legs · MM7's white rope belt stays on A and B; Maestro's zombies wear a red belt · Plague Zombie: the attack is a horizontal slash (the base's, mirrored to the right arm); Maestro chops overhead · Plague Zombie: the pickaxe head follows the HD master (pick and adze), not Maestro's broad flat head; the boot is black and its top about 10 cm higher than Maestro's; the trousers are dark olive-brown with tears (Maestro: tan with dark blotches); the cap is dark steel with goggles (Maestro: a plain bright dome) · Plague Zombie keeps the base's exposed red shin bones and red wrists, and a few light facets on the cheeks and boot (normal-map seams) · Plague Zombie gates: the pickaxe touches the right calf's bones in two frames of the unbound Walking (2.5 cm); the bound walk (Walk2) is clean (0.3 cm); the boot pokes 0.6-0.8 cm in the run clips; the thumb sits 7 mm off the haft |
| Plague, Rotting and Pestbringer Ghoul | T | L8 | installed |  | Hair: MM7's long mane stays a mane; Maestro's A and B wear a short white mohawk, C short black hair · Pestbringer: Maestro's black top is closed and has a shoulder pad; ours keeps the open V of MM7's suit, no pad · The forearm bracers take the suit colour on every tier (Maestro: only C has bracers) · A's skin-coloured lower legs and straps keep a faint trace of the suit's pattern |
| Monk, Penitent and Flagellant of Baa | T | L8 | installed |  | MM6's hood is a black void; Maestro's Monk and Flagellant show a face (the Flagellant blindfolded) · The Penitent's yellow shoulder trim and white emblem are not carried over (pattern) · Maestro's monks pray with joined hands; the pose comes from the base's clips |
| Night, Blood and Plague Bat | T | L8 | installed |  | Maestro's Plague Bat has large ears and dark veins on its membrane; ours keeps MM6's ears and membrane pattern · MM6's bat has red eyes on every tier |
| Hell Hound and Cerberus | R | L6 | installed | 10 | Shape (the base body stays): lean and hairless with three horns per head; Maestro's is heavy and maned with no horns · The fur is Meshy's rope-like banding; close up the head reads as fine bright strands in the viewer |
| Soldier, Guard and Lieutenant of Baa | R | L6 | installed | 60 | The helmets are ours: an open steel cap over a quilted (A), mail (B) or plated (C) coif; Maestro's C has a closed black visor · A short jagged edge where the coif meets the skin under the eyes; tier A has a small dark mark on the chin · The visible coif keeps Meshy's flat relief under the projected pattern · Tier A's Attack2 script clip is still the halberd's second chop |
| Serpentfly, Venom and Plague Serpentfly | T (base changed) | L8 | installed |  | No back spines: MM9's dragonfly has none (Maestro: pale green on A, red on B and C) · Wings keep MM9's dark oval spots; Maestro's are pale and finely veined. C's dark blue wing bands (a pattern) are missing: the wings are cyan throughout · Plague Serpentfly: the head and the tail end share one blue-violet (Maestro: a purple head, a deep blue tail and a purple tip) · The mouth shows MM9's pink on every tier (its region was freed for C's head and tail); the eyes are MM9's large orbs |
| Whispering, Tempest and Storm Elemental | T (base changed) | L8 | installed |  | Translucency is not reachable with ramps: the body is opaque cyan / teal · Storm Elemental's white, pink and blue lightning streaks are a pattern and are missing; its tail glows blue-white along MM6's swirl strands instead · MM6's tail curls to a point (Maestro: a straight tornado column); the topknot, pointed ears, beard and the arm, wrist and waist bands remain as relief in the body colour · Tempest Elemental: the bands, topknot and beard read a shade more cyan than its whitened skin; Maestro's B is about as cyan as A with white patches, ours is paler throughout · The tail glow (all tiers, pulse 0.2 / 2.5 s) needs a check in game with bloom on and off |
| Plague, Rotting and Doom Hydra | T | L8 | installed |  | Five heads kept (user, 2026-12-10): Maestro's Plague Hydra draws three · Doom Hydra: Maestro's dark red bat wings are a part the base lacks · Maestro's pale head fins (B, C) take the body colour; the base's cream horns stay · Back spikes are MM7's large ones (Maestro's are small), only tinted |
| Cracked, Blight Terra and Magma Elemental | T | L8 | installed |  | MM8's stone is large plates with thin cracks; Maestro's is pitted, slimmer stone · Magma: the veins follow MM8's even crack net over the whole body; Maestro's are wide uneven flows between big black plates · Magma: the glow covers about a quarter of the surface (Maestro's veins a third); to be checked in game with bloom |
| Venom, Frost, Inferno, Rotting, Void and Ashen Dragon | T | L8 | installed |  | Ashen: Maestro's dragon is longer and slimmer with one white and one black wing; ours keeps MM7's shape with pale grey membranes on both · Frost: the violet head frill shares a channel with the back spines (blue-violet on both) · MM7's back and tail spines are a tall frill (Maestro's are small spines); Venom's green tail tip is not separate · Eyes, horns and claws keep the source skin's (unmasked) |
| Corrupted Angel | T | L8 | installed |  | No lightning whip and no round blue shield: the base binding's attachments are a flamberge, a heater shield and a crested helmet (attachment colours unchanged) · Bind it without the base's crested helmet: Maestro's angel is bareheaded with dark hair, which the helmet would hide · The beard is a dark patch painted on the jaw skin (no beard geometry); it reads as a full beard at combat distance, flat close up · MM7's large gold shoulder plates and belt stay gold; Maestro has only thin gold trim on a plain blue cuirass · Maestro's white underskirt below the red skirt is not on the base; the skirt is one colour · Skin stays MM7's warm tan, a little lighter and more orange than Maestro's bronze (no channel left for it) |
| Blight Skeleton, Bone Knight and Grave Knight | T | L8 | installed |  | Blight Skeleton: the breastplate keeps its plate shape and rivets in shirt colour (Maestro: a torn cloth shirt); the helmet, gauntlets and boots stay as dull bone-coloured shapes (Maestro: bareheaded, bare bone feet, one bloody forearm wrap) · Bone Knight: MM7's round spiked cap stays (Maestro: a spiked open helmet over one eye); both legs keep boots (Maestro: one spiked greave) · Grave Knight: MM7's cap stays (Maestro: a horned helmet); no plate on thighs or upper arms, no pauldrons; the rags stay (Maestro: armoured hips) · The trousers' small holes show the base's blood spots (red) on every tier · Weapons are the base binding's attachments (sword, arrows); Maestro's Grave Knight carries a spiked mace |
| Corrupted, Fallen and Doom Titan | T | L8 | installed |  | Helmet stays MM7's dark steel with gold rim on every tier (Maestro: gold on A, gold-bronze on B, dark blue-violet on C; no mask channel left for it) · A and C: the chest armour drawn as skin keeps its shape (shoulder flaps, collar) and its gold trim; the scales are flattened (contrast 0.3) but faintly visible close up · A: the red-and-white striped loincloth is a red-pink scale skirt (no stripes by ramp); bracers share the skirt colour (Maestro: copper); the greaves are skin-coloured with their gold trim, so they read as sandal straps · B: greaves are gold like the armour (Maestro: dark bronze-black); C: greaves are blue skin (Maestro: violet) · The lightning sword is the base sword's shape glowing (rob_titan_sword.glb); Maestro's is a jagged bolt with sparks, and C's second bolt in the off hand is not there |
| Corrupted, Withered and Fallen Djinn | T | L8 | installed |  | Corrupted Djinn: Maestro's is female, with a huge dark blue beaded ponytail and a purple diadem; ours keeps MM6's male body, topknot and goatee, and the red top is the open vest shape (Maestro: a closed halter) · Withered Djinn: no brown cap and no yellow eyes; the gold armbands stand in for his forearm bracers · Fallen Djinn: Maestro sits cross-legged on a carpet in a red turban with a moustache; ours floats on the swirl tail coloured as his trousers, bareheaded · The tail keeps MM6's swirl pattern: A's clouds and B's flames are only their colour |
| Corrupted, Razorclaw and Fallen Griffin | T | L8 | installed |  | Maestro's tail tufts are dark grey on all three; ours take the feather colour (orange on A, white on B; black on C matches). The mask has no channel left for it · The Fallen Griffin's wing coverts carry white speckles; ours are plain black · Razorclaw's pink ear tufts and Maestro's folded-up wing pose are not carried over (MM7's griffin has no standing clip: Fly is its idle) |
| Plague, Carrion and Evil Harpy | T | L8 | installed |  | Hair stays MM7's long white-grey hair on all three: Maestro's A has a dark mohawk and C blond hair (shape and colour; the mask has no channel left) · Garments follow MM7's bikini: B's shorts and C's metal skirt are the hip feathers recoloured, not cloth shapes; A's top has no gold speckles · C's wings lack Maestro's bright yellow leading edge (one olive-yellow colour) · A small orange spot stays at each ankle spur (unmasked texels of the base) |
| Carrion, Corrupted and Fallen Roc | T | L8 | installed |  | The Fallen Roc's white, pink and blue lightning streaks across the wings and body are a pattern: not carried over (black-blue only) · The Corrupted Roc's golden spots on the body are not carried over |
| Plague, Venom and Black Drake | T | L8 | installed |  | The membranes keep MM8's vein texture, a little blotchier than Maestro's smooth membranes · MM8's red eyes stay on all three |
| Dire Wolf Yearling | Reuse (no model) | L8 | reuse |  | – |
| Apostle, Harbinger, Ritualist of Baa (winged priests) | V | L5 | installed | 30 | The left hand keeps the base's forward staff pose, now open and empty; spells leave the right palm · The banners use tier C's scalloped hem for both tiers; they carry base colour only (no normal map), and their texture stretches in the scallops · In Death the banners follow his back and lie draped over it in Dead |
| Magog King (A, B, C) | T | L2 | installed |  | No flame in this viewer: it is an engine clip effect on the palm socket (idle, walk, fidget) and the ranged charge · Maestro's skull crown spikes, spine, shoulder and hip spikes and the wrist and ankle cuffs are not modelled (new geometry, beyond a T); the devil's loincloth and necklace stay · B and C are our choice: all four rows share xm1077 and one tint |
| Archpriest of Baa (A, B, C) | N | L4 | installed | 55 | Maestro's wings close over her back to the knees; ours leave the back open (accepted with the masters) · Tiers B and C are our choice: B bronze wings and a cream gown, C ash-gold wings and silver hair · At close zoom: a faint darker band on the cheek's edge under the hair; the mouth corners are a little dark · In Death the left hand passes through the left wing for one frame mid-fall |
| Smoldering, Flame and Energy Elemental | N (new body in the base's flame cage) | L5 | installed | 45 | The flame-hair tip can peek a few cm out of the cage top · The palms are rolled about 65-70° from the base's · The legs trail out of the cage in the walk as on MM6's fire elemental |
| Crusader of Baa | R | L7 | installed | 10 | The plume is black, as the masters have it; Maestro's xm1063 has none · The engraving is the masters' (ornate filigree), toned down to sit just above the plate |
| Swordsman and Templar of Baa | R | L7 | installed | 20 | Accepted departures (the base's own): no plume, the skullcap helm with a face plate, bare arms on the Swordsman, no shield on the Templar |
| Veteran, Zealot and Executioner of Baa | N | L10 | installed | 45 | A's skirt: in Walking the thigh shows 2.9 cm through the slit between the front flap and the side tasset (accepted) · A and B: a small notch under the nose and the jaw edge in close light (accepted) |
| Dwarf Brute, Raider and Warleader of Baa | R | L7 | installed | 30 | The Warleader's horns are hidden through the skin rob_dwarf_c (a per-tier material on the horn primitive), not removed from the mesh |
| Corrupted, Blighted and Fallen Druid | R | L7 | installed | 30 | The spear is let go in Death and lies by the body in Dead, as in the base |
| Brute and Raider Goblin of Baa | R | L7 | installed | 20 | The chain is keyed, not simulated at run time: it swings the same way every time a clip plays · In Dead the ball rests on his chest |
| Brute, Berserker and Bonebreaker Troll | R | L9 | installed | 30 | B's belt is riveted bronze plates (the masters had a gold rope) · C's skull belt was cut back to the hips before the paint (it overhung them by 15-19 px) |
| Plague Wight, Fester Wraith and Tormented Wraith | R | L9 | installed | 30 | C's see-through robe holes are painted dark, not transparent · C's crown is a painted band only; its spikes are not modelled |
| Crimson Lord | R | L9 | installed | 10 | The masters' white belt, cuffs and buttons are toned down to charcoal and dull silver, as Maestro's lord has no bright band |
| Blight Gorgon, Gorgon Huntress and Gorgon of Baa | R | L9 | installed | 30 | B wears a gold bra where Maestro has a cuirass (accepted) · C's hair is graded to xm1102's dark grey-black (the paint came out pale silver) |
| Fallen Angel | V | L5 | installed | 10 | The thighs poke up to 4-5 cm through the robe in Attack, Fidget, Hit and Death · In Death's fall the robe's back opening shows the legs · The far LODs let the left arm into the body in Attack (accepted at those distances) |
| Ancient Vampire | R | L9 | installed | 20 | Maestro's spiked sleeves are not modelled: the base robe's shape is kept (base-shape departure) |
| Blooddrinker | V | L5 | installed | 25 | Dead: each wing has its own pose; the left one passes a less swept key late in Death so it clears the arm that lands on it · LOD1 keeps 2,113 of the wings' 3,000 triangles (LOD1 ratio 0.56) |
| Eye of Baa | V | L5 | installed | 20 | Death and Dead lie on the floor (-3 to +8 mm) · A's tentacle tips hook down (accepted) |
| Spiders: Wolf Spider, Dread Spider, Black Widow | N | L3 | installed |  | In Run2 and Sprint a rear leg brushes the femur in front of it near the hip in 2-5 frames (accepted) · In Death the leg tips touch in 3 of 25 frames during the roll · LOD1 keeps 45 faces off their charts (colour error 8.8); LOD2 and LOD3 are rebuilt with their own unwrap (0) |
| Outlaw, Cutthroat and Master Assassin | R | L9 | installed | 80 | A and B: the cloak removed, as Maestro's xm1208/xm1209 (the cape is hidden on every LOD and shadow mesh); C, the Master Assassin, keeps it · The painted sheath on A's masters ran past the mesh sheath; the overhang is filled with vest paint · A and B: a collar fill under the mantle hem (a closed band skinned to the neck and spine, painted as the vest) closes the background sliver the side views showed once the cloak was gone |
| Manticore | V | L5 | installed | 45 | Dead: one wing rests back over the tail, the other stands up off the body; neither touches the body, the tail or the floor · Running: the wing tips touch above the back at the top of the stroke (4 of 19 frames) · LOD1 keeps 0.76 of LOD0 (the mane's 1,586 UV islands; accepted) |
| Coven Witch, Witch of Baa (Baa witch A, B) | N | L4 | installed | 45 | Maestro's fur boot cuffs and pauldrons (A) and tiara (B) are not modelled; the masters had none (accepted) · The veil's inner side beside the cheeks keeps a flat paint without strands; visible only close up from below · In the casts the free hand passes 3 cm into the wand forearm for a few frames as the hands cross · Close up, the palm shows a sharp crease where the low-poly palm folds round the handle, a sharp point shows at the thumb-index web from the thumb side, and the wrist pinches in the attacks |
| Succubus (Baa witch C) | V | L4 | installed | 10 | The covered bodysuit follows the masters (accepted) · Close up, a faint line stays under the lower lip; a sharp point shows at the thumb-index web from the thumb side, and in the attacks' follow-throughs the lace cuff pinches into the palm · In the casts the free hand passes about 3 cm into the staff forearm for a few frames as the hands cross |
| Water spirit | V | L5 | installed | 30 | The tail tip lies on the floor in every clip, so the fluke stays upright there; its lower edge stays 2 mm above the floor (B's 29 mm) · B's hip fins point back and 22 degrees out (Maestro's stand further out): further out they go into the floor in Death · C's sash is paint only (no cloth geometry) |
| Servant of Baa | R | L6 | installed | 20 | The left hand closes round the staff in every clip (grip fix: finger weights, turned hand, solved fist; 129 joints) · In Walking the staff passes 5.4 cm through a robe flap (the base: 4.8 cm; accepted) |
| Recruit, Footman and Militia of Baa | R | L6 | installed | 60 | C keeps the base's open helmet (Maestro: closed face plate) · The sword hand's thumb sits 0.83 cm off the grip (gate limit 0.8; accepted) |
| Devotee and Worshipper of Baa | R | L6 | installed | 20 | The face is a little blotchy (light nose spot, darker cheek in profile) · Head paint touch: no gold left on the nose tip, lips or round the eyes; the irises are brown |
| Troglodyte of Baa, Infernal Troglodyte and Plague Troglodyte | R | L9 | installed | 60 | B: six bone-tan horn spikes on red-brown collars along the head and spine; C: eight green spines on orange collars with a head crest (built by script, rigid on the head, neck and spine joints; hidden on A) · Ranged attacks and spells play AttackMelee2 (jaws open) from the jaw: the MM9 throw clip drove the held spear 0.5 m into the floor · Dead troglodytes lie on their backs, so B's and C's spikes go into the ground, as in Maestro's death frames |
| Prophet of Baa | R | L6 | installed | 20 | Maestro's prophet wears no gold mask: the face paint lies on the base's face · Hair painted on the smooth skull; the halo is a flat disc on B_Head, no glow · The eyes stare a little (large irises; the sclera is already darker than the Servant's) |
| Corrupted Elf, Corrupted Elf Marksman and Sharpshooter Elf | R | L7 | installed | 35 | Tier A: a thin dark lower lid line under each eye remains (the base mesh's lid crease; accepted) · Tier A: one dark wedge where the braid band ends on the figure's left, front view only · Tier B: a small dark gap at the hood side; the crown plain red without spirals · Hood and cloak linings are fill colour (no master sees them); C's cloak shows broad fold bands |
| Crossbowman, Veteran Crossbowman and Marksman of Baa | R | L6 | installed | 60 | Maestro holds the crossbow hanging at his side; ours holds it in the set's two-handed ready idle (accepted) · No bolt case on B and C: a case rigid on the pelvis meets an arm or the thigh wherever it hangs on the right hip (skip accepted) · B's shield griffin is stand-in paint cut from the tier B master |
| Brown Bear (Summoner pet) | N | L11 | installed | 15 | No Maestro art: the look comes from the HD masters (a big brown bear) · A mild dark stretch under the right armpit at the attack wind-up, seen from the front only (accepted) |
| Wolf Raider | N | L3 | installed | 40 | Wall clipping side-on (about 35 units standing, 64 galloping, 74 attacking) accepted with Maestro's size · The left (horn) forearm touches the trunk 4-18 mm in the gaits: pushing the elbow out rolled the upper arm 115-138 deg, so it was kept (orchestrator: one try) · AttackMelee's upper-arm roll stays at 98 deg at the wind-up (the elbow-up cock pose) and its peak blade speed comes 0.13 s before the impact (accepted) |

## Installed files (`assets_source/engine/models/`)

| File | sha256 (first 16) |
|---|---|
| `rob_ancient_vampire.cook.yml` | `1ddccc8ce8889521` |
| `rob_ancient_vampire.glb` | `32d7fcca91cb3aee` |
| `rob_archdevil.glb` | `0f2756c4cd58c45f` |
| `rob_archpriest.cook.yml` | `1ddccc8ce8889521` |
| `rob_archpriest.glb` | `34d25526607e4032` |
| `rob_bat.cook.yml` | `32a5d93eb4c0268b` |
| `rob_bat.glb` | `361e9633d7712f4b` |
| `rob_bear.cook.yml` | `1ddccc8ce8889521` |
| `rob_bear.glb` | `a62b607908620774` |
| `rob_blooddrinker.cook.yml` | `1ddccc8ce8889521` |
| `rob_blooddrinker.glb` | `2d40c1245f026416` |
| `rob_brute_goblin.glb` | `deea339fee7a789e` |
| `rob_brute_goblin_flail.glb` | `28f3830589081057` |
| `rob_cerberus.cook.yml` | `1ddccc8ce8889521` |
| `rob_cerberus.glb` | `f0cd4dc9cd3407e1` |
| `rob_corrupted_angel.cook.yml` | `1ddccc8ce8889521` |
| `rob_corrupted_angel.glb` | `4a853269b7bfd81e` |
| `rob_corrupted_elf.cook.yml` | `6aa729af67bfd057` |
| `rob_corrupted_elf.glb` | `6c7ed9585c2bb80c` |
| `rob_crimson_lord.cook.yml` | `1ddccc8ce8889521` |
| `rob_crimson_lord.glb` | `d1faabb0bbddd508` |
| `rob_crossbowman.cook.yml` | `1ddccc8ce8889521` |
| `rob_crossbowman.glb` | `44975de9b94e77a3` |
| `rob_crossbowman_crossbow.glb` | `efa1f48cda0ee242` |
| `rob_crossbowman_helm_a.glb` | `94ed7184c932a6f1` |
| `rob_crossbowman_helm_b.glb` | `955e336dd85a1539` |
| `rob_crossbowman_helm_c.glb` | `a4dd46a0a0278639` |
| `rob_crossbowman_pltop_l_c.glb` | `e2947de5058f2e4b` |
| `rob_crossbowman_pltop_r_c.glb` | `df4ca61a92884f05` |
| `rob_crossbowman_shield_b.glb` | `7b78a01e3754a254` |
| `rob_crusader.cook.yml` | `1ddccc8ce8889521` |
| `rob_crusader.glb` | `6880206aadd6c83a` |
| `rob_devil.cook.yml` | `1ddccc8ce8889521` |
| `rob_devil.glb` | `6658adc536bc3449` |
| `rob_devotee.glb` | `29c601d6643fa30c` |
| `rob_djinn.cook.yml` | `1ddccc8ce8889521` |
| `rob_djinn.glb` | `0b87d4842a93870b` |
| `rob_dragon.cook.yml` | `1ddccc8ce8889521` |
| `rob_dragon.glb` | `92b0dd633d895d29` |
| `rob_drake.cook.yml` | `1ddccc8ce8889521` |
| `rob_drake.glb` | `bfb844de0c0578b4` |
| `rob_druid.glb` | `9ec319525de2fce7` |
| `rob_dwarf.cook.yml` | `1ddccc8ce8889521` |
| `rob_dwarf.glb` | `6d90e9d160810733` |
| `rob_dwarf_hammer.glb` | `fb500ec0baab74c5` |
| `rob_dwarf_mace.glb` | `41f6eccbdc8a2617` |
| `rob_earth_elemental.cook.yml` | `1ddccc8ce8889521` |
| `rob_earth_elemental.glb` | `29e700a0a2d61ba6` |
| `rob_executioner.cook.yml` | `1ddccc8ce8889521` |
| `rob_executioner.glb` | `f412a9ce22a2db63` |
| `rob_executioner_scythe.glb` | `7c4363f85f51e5bb` |
| `rob_eye.cook.yml` | `1ddccc8ce8889521` |
| `rob_eye.glb` | `eb717373c405abec` |
| `rob_eye_a.cook.yml` | `1ddccc8ce8889521` |
| `rob_eye_a.glb` | `66ed36ef274d0435` |
| `rob_fallen_angel.cook.yml` | `1ddccc8ce8889521` |
| `rob_fallen_angel.glb` | `93524bd2462e716d` |
| `rob_fire_elemental.cook.yml` | `1ddccc8ce8889521` |
| `rob_fire_elemental.glb` | `4debb7e2af7cda28` |
| `rob_ghoul.cook.yml` | `1ddccc8ce8889521` |
| `rob_ghoul.glb` | `0678d8a13eddda3d` |
| `rob_gorgon.cook.yml` | `1ddccc8ce8889521` |
| `rob_gorgon.glb` | `a15ff976741e61ee` |
| `rob_griffin.cook.yml` | `1ddccc8ce8889521` |
| `rob_griffin.glb` | `da596a9c40458753` |
| `rob_harpy.cook.yml` | `1ddccc8ce8889521` |
| `rob_harpy.glb` | `9b2d96b6c0c28099` |
| `rob_horned_demon.cook.yml` | `1ddccc8ce8889521` |
| `rob_horned_demon.glb` | `4f6c664341aa721c` |
| `rob_hydra.cook.yml` | `1ddccc8ce8889521` |
| `rob_hydra.glb` | `50099109c127698d` |
| `rob_imp.cook.yml` | `1ddccc8ce8889521` |
| `rob_imp.glb` | `ad9f48517b3109d2` |
| `rob_magog.cook.yml` | `1ddccc8ce8889521` |
| `rob_magog.glb` | `1aca69811175cbdd` |
| `rob_manticore.glb` | `621cabbf25a9ec29` |
| `rob_monk.cook.yml` | `1ddccc8ce8889521` |
| `rob_monk.glb` | `bc08596ceed8a839` |
| `rob_outlaw.glb` | `689e8f6b9b359591` |
| `rob_outlaw_dagger.glb` | `e3287ec37b359b20` |
| `rob_outlaw_dagger_left.glb` | `dcf8f0b34d289499` |
| `rob_plague_zombie.cook.yml` | `1ddccc8ce8889521` |
| `rob_plague_zombie.glb` | `9da4e6645a1b9d8c` |
| `rob_plague_zombie_pickaxe.glb` | `9eb6e9c281c39800` |
| `rob_plate_woman.cook.yml` | `1ddccc8ce8889521` |
| `rob_plate_woman.glb` | `96689e8e97800ae9` |
| `rob_plate_woman_b.cook.yml` | `1ddccc8ce8889521` |
| `rob_plate_woman_b.glb` | `e980e5281420d36b` |
| `rob_plate_woman_b_sword.cook.yml` | `1ddccc8ce8889521` |
| `rob_plate_woman_b_sword.glb` | `c3eb61536820087b` |
| `rob_plate_woman_c.cook.yml` | `1ddccc8ce8889521` |
| `rob_plate_woman_c.glb` | `21bade9f6bf0c924` |
| `rob_plate_woman_c_sword.cook.yml` | `1ddccc8ce8889521` |
| `rob_plate_woman_c_sword.glb` | `0d136a899efa0ba0` |
| `rob_plate_woman_sword.cook.yml` | `1ddccc8ce8889521` |
| `rob_plate_woman_sword.glb` | `02530f9e4bf88d6f` |
| `rob_prophet.glb` | `aee8d448156c8012` |
| `rob_prophet_halo.glb` | `2d212cbdd6f0a72a` |
| `rob_rat.cook.yml` | `1ddccc8ce8889521` |
| `rob_rat.glb` | `dc2e07932e316c0d` |
| `rob_recruit.glb` | `411fc7e36347b124` |
| `rob_roc.cook.yml` | `1ddccc8ce8889521` |
| `rob_roc.glb` | `2351d48dce3ea437` |
| `rob_serpentfly.cook.yml` | `1ddccc8ce8889521` |
| `rob_serpentfly.glb` | `da91db9260e21429` |
| `rob_servant.glb` | `863ea429d5b332cb` |
| `rob_skeleton.cook.yml` | `1ddccc8ce8889521` |
| `rob_skeleton.glb` | `cf3a4f7ae441ff26` |
| `rob_soldier.cook.yml` | `1ddccc8ce8889521` |
| `rob_soldier.glb` | `cb7016e2fec22054` |
| `rob_soldier_glaive.glb` | `4aeb19c5370ade4b` |
| `rob_soldier_spear.glb` | `9714ec26629b8a70` |
| `rob_spider.cook.yml` | `1ddccc8ce8889521` |
| `rob_spider.glb` | `12b797f68a4e47d5` |
| `rob_spider_widow.cook.yml` | `1ddccc8ce8889521` |
| `rob_spider_widow.glb` | `902b89efec577898` |
| `rob_storm_elemental.cook.yml` | `1ddccc8ce8889521` |
| `rob_storm_elemental.glb` | `c68884de7fb77f84` |
| `rob_succubus.glb` | `63136b0b8c6efb58` |
| `rob_succubus_staff.glb` | `6634ab46085cb429` |
| `rob_swordsman.cook.yml` | `1ddccc8ce8889521` |
| `rob_swordsman.glb` | `7c4ebb7e3cb7f2b7` |
| `rob_titan.cook.yml` | `1ddccc8ce8889521` |
| `rob_titan.glb` | `b0ba07ff3255502f` |
| `rob_titan_sword.cook.yml` | `1ddccc8ce8889521` |
| `rob_titan_sword.glb` | `b7de418def73aa8c` |
| `rob_troglodyte.glb` | `b7d5350a23e72ee8` |
| `rob_troglodyte_spear.glb` | `a17f19de896ac1da` |
| `rob_troll.cook.yml` | `1ddccc8ce8889521` |
| `rob_troll.glb` | `575dc6fd6c72b19e` |
| `rob_water_spirit_a.glb` | `9f62b3b957de79ba` |
| `rob_water_spirit_b.glb` | `269bc16a2e49f645` |
| `rob_water_spirit_c.glb` | `24bab0235a6f9592` |
| `rob_winged_priest.cook.yml` | `1ddccc8ce8889521` |
| `rob_winged_priest.glb` | `eb38a6fe3c6f217d` |
| `rob_winged_priest_bc.cook.yml` | `1ddccc8ce8889521` |
| `rob_winged_priest_bc.glb` | `df98075fcab552d5` |
| `rob_winged_priest_bc_crescent.cook.yml` | `1ddccc8ce8889521` |
| `rob_winged_priest_bc_crescent.glb` | `20d7bb2783ff765c` |
| `rob_winged_priest_crescents.cook.yml` | `1ddccc8ce8889521` |
| `rob_winged_priest_crescents.glb` | `df7297a78a5b0be4` |
| `rob_witch.glb` | `3738b4a3d03a3424` |
| `rob_witch_wand.glb` | `480b7ec1778a0770` |
| `rob_wolf_raider.cook.yml` | `1ddccc8ce8889521` |
| `rob_wolf_raider.glb` | `7d5403592b05f7c9` |
| `rob_wolf_raider_scimitar.glb` | `10ea55e7743b3bfa` |
| `rob_wraith.cook.yml` | `1ddccc8ce8889521` |
| `rob_wraith.glb` | `7ae2acb038f2ffa2` |
| `rob_zombie.cook.yml` | `1ddccc8ce8889521` |
| `rob_zombie.glb` | `51450853ff020fa2` |
| `rob_zombie_forearm.cook.yml` | `1ddccc8ce8889521` |
| `rob_zombie_forearm.glb` | `5b7788b795d2a344` |
