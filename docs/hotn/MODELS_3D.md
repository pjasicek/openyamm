# The 3D delta

The family tables below record the pre-production design. For the shipped bindings see
[actors.yml](../../assets_dev/engine/layers/rise_of_baa/actors.yml), the
[art handoff](../../level_generation/creatures/rise_of_baa/handoff_20261212/RESUMED.md) and
[gameplay integration](RISE_OF_BAA.md).

Original design (2026-12-10). Part of [the HotN project](README.md). Every monster
these layers add is a 3D model; no sprites. This file maps each Rise of Baa family to the models we already have and
says what new 3D work each needs. The class pack and the mutators need almost none (end of file).

The source frames are in `reference/hotn_mods/analysis/rob_bestiary/sheet_01.png` to `sheet_07.png` (local only,
made by `reference/hotn_mods/tools/rob_bestiary.py`; `rob_monsters.tsv` lists every row with level, HP and attacks).
Most are Maestro's renders, which we may use and base our models on (README, "Rights"). They are the design source of
each family's look.

Maestro has offered his originals in HD: where his HD stills of a family exist, masters are made from those, and the
in-game frames are the fallback ([MAESTRO_REQUEST.md](MAESTRO_REQUEST.md) lists what is asked for, wave 1 first).

**Provenance check before a family starts** (item 1 of the request answers it for all sets at once): confirm its sprite set comes from Maestro's own mod (compare with his
release; Rise of Baa credits him for "most" sprites). A set that is not his gets our own design from a brief. The
droids are dropped either way.

## Kinds of work

| Kind | Meaning | Process | Cost per family |
|---|---|---|---|
| **T** tier | An existing model, new colour tiers only | New ramps for its region mask ([creature textures](../../level_generation/creatures/CLAUDE_CREATURE_TEXTURES.md)); a binding in the layer's `actors.yml` | data; about an hour, no credits |
| **R** retexture | Existing mesh, rig and clips; a new paint (livery, rot, corruption), maybe a prop swap | Codex front/back/left/right views from a render of our model, painted after Maestro's frames of the family; Meshy retexture at 4K on the model's UVs; mask and ramps; [texture quality pass](../../level_generation/creatures/claude_shared/TEXTURE_QUALITY_PASS.md) | about a day; one retexture job (10 credits) |
| **V** variant | Existing rig and clips plus new parts (wings, hood, armour, extra heads, a mount) | Parts modelled or generated, skinned to the existing rig in Blender, then as R; the [arm and hand gate](../../level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md) for humanoids | 2-3 days; one or two jobs |
| **N** new | No usable base | The full creature route: HD masters from Maestro's frames, Meshy model, our rig, library clips ([humanoid](../../level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md) or [quadruped](../../level_generation/creatures/CLAUDE_QUADRUPED_PLAYBOOK.md) playbook) | 3-5 days; several jobs |
| **X** drop | Not made | — | — |

Notes for every kind:

- **HD masters.** Step 0 of every MM6-8 creature ([HD master references](../../level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md))
  applies with Maestro's frames in place of the native bitmaps: Codex makes the five HD masters (three-quarter, front,
  back, left, right) from his standing and walking frames, which have five view angles each (`<set>sa0`-`sa4`), plus a
  render of the base model for R and V. As with native art, never send the frames themselves to Meshy. His frames are
  pre-rendered 3D figures at 140-400 px, so they hold more detail than native MM6 sprites.
- **Tiers.** One family is one model with A/B/C tiers as colour ramps. Rise of Baa gives every tier its own sprite
  set; where its tiers differ in shape (a helmet, a weapon), we use props on one model.
- **Where models live.** A layer may bind any installed model. Bases from MM6, MM7 and MM8 are always mounted; a base
  from MM9, Xeen or Hesper (marked † below) is only mounted with its world, so it is installed again as an engine
  model with `tools/install_model.py` when the layer needs it. New models are installed into the engine, so the
  Kreegan campaign can use the cult models too.
- **Budgets.** [Triangle budget](../../level_generation/GAME_ASSET_MODELLING_GUIDELINES.md): reduce until the look or
  the rig suffers; 15k is a ceiling.

## Engine feature: the actor colour overlay

A per-actor material overlay in the model shader: a tint, an emissive colour and a procedural pattern (sores, veins,
ash), set by the actor's tier or state. One feature serves three uses with no per-model work:

- Rise of Baa's **infected**: every peasant model of every world gets an infected look (grey-green skin, dark sores)
  without retexturing about 60 peasant models.
- **Boss marking** for the mutators (a glow per affix kind; MUTATORS.md, M10).
- **"Plague" and "corrupted" tiers** of beasts below (T where the overlay is enough).

Size M: `engine/render/ModelRenderer.cpp` and the model shader; parameters in the binding (`actors.yml`) and from
`ActorMutatorFacts`.

## Rise of Baa families

Pinned 2026-12-10 by comparing every family's standing frame (`sheet_01`-`sheet_07`) with the HD masters and
review renders of our installed models (`level_generation/creatures/<model>*/references_hd/00_three_quarter.png`).
Maestro can supply his art for every family, so the bar is his look: a base is reused only where its silhouette
already matches (body type, clothing shape, wings, tail, legs); where it does not, the family is a variant or a new
model, not a stretched retexture.

Rise of Baa ids are the source rows (`rob_monsters.tsv`); our rows will be in 14000-14999. Wave 1 is the occupation
and the plague (RISE_OF_BAA.md); wave 2 the rest. † marks a base from MM9 or Hesper, which must be installed again as
an engine model (see "Where models live").

### New models (N): no installed model has the silhouette

| # | Family (Rise of Baa ids, levels) | Maestro sets | Look | Why no base fits | Reuse inside the family | Wave |
|---|---|---|---|---|---|---|
| N1 | **Baa devil**: Pit Fiend / Pit Lord (664-666, 680; 20-30) | `xm1023` | red, muscular humanoid devil, horns, loincloth | `mm7_m178` Devil is a spiky digitigrade lizard; `mm6_demon` a grey reptile; `hh_pyregog` a hulking beast | One mesh and rig for four families: Magog King (T), Archdevil (V), Archdevil Executioner (V) | 1 |
| N2 | Horned Demon (670, 676-678; 60) | `xm1022` | goat-headed demon, furry goat legs, burning chest | goat head and reversed goat legs: no humanoid or beast base has both | — | 1 |
| N3 | Archpriest of Baa (657, 661-663; 50, boss) | `xm1003` | priestess in a white gown, huge gilded wings | female, gown and wing silhouette; `mm7_m150` Angel is an armoured man | the wing rig can serve N1's variants if ever winged | 1 |
| N4 | **Baa witch**: Coven Witch / Witch of Baa (775-776; 25-35) | `xm1220`, `xm1221` | sorceresses in armoured bikini and long skirt, staff | `xeen_witch` is a robed hag; the female bases (`mm7_m230`, `mm7_m214`, `mm6_arc1`) are fully clothed fighters and archers | Succubus (777) is V of N4 (horns) | 2 |
| N5 | Wolf Raider (798; 10) | `xm1075` | orc rider with a scimitar on a black panther-wolf | a mount and its rider on one rig; mounted gait | rider from `mm7_m246`, mount from `mm8_wolf`, joined and re-rigged | 2 |

The Eye (below) becomes N6 if the tentacle variant of `mm9_eye` fails.

### Variants (V): a base with new parts on its own rig

| Family | Maestro sets | Look | Base model | New parts | Wave |
|---|---|---|---|---|---|
| Ritualist / Apostle / Harbinger of Baa (689-695; 30-50) | `xm1016`, `xm1017` | robed priests with crescent wings; Harbinger black, with a skull | `mm6_cle` Cleric (robe and cloak already match) | crescent-wing prop on the back (shared), Harbinger as its own paint. The Ritualist row has no sprite set in the mod: it takes the Apostle's look | 1 |
| Archdevil (672; 70, boss) | `xm1430` | N1's devil in black and red plate, big horns | N1 | armour pieces, larger horns | 1 |
| Archdevil Executioner (667-669, 671; 70) | `xm1024` | N1's devil in light armour with a scythe | N1 | armour (shared with the Archdevil), scythe prop | 2 |
| Fallen Angel (656; 50) | `xm1001` | angel in a long white robe with a shield sigil, sword | `mm7_m150` Angel | robe over the legs (cloth gate of the playbook) | 2 |
| Blooddrinker (739; 20) | `xm1217` | pale vampire in a white shirt with bat wings | `mm8_m468` Vampire | bat wings | 2 |
| Venom / Corrupted / Dread Manticore (802-804; 18-36) | `xm1097`-`xm1099` | lion or goblin-faced body, scorpion tail, bat wings | `mm7_m278` Manticore (tail already there) | wings; goblin face as a head paint on A/B | 2 |
| Murky / Abyssal Elemental, Sea Witch (811-813; 50-80) | `xm1046`-`xm1048` | mermaid-shaped water spirits | `mm7_m282` Medusa (two arms, snake tail) | fin at the tail end, fins on the head; water material (translucent, emissive veins) | 2 |
| Succubus (777; 50) | `xm1222` | N4 with tall black horns | N4 | horns | 2 |
| Rotting / Plague / Eye of Baa (763-765; 30-50) | `xm1013`-`xm1015` | one-eyed brain with thick hanging tentacles | `mm9_eye`† (round body; its thin tendrils go) | thick tentacles on a chain rig; N6 if that fails | 2 |

### Retextures (R): the base's silhouette matches, new paint and maybe a prop

One model per family with A/B/C tiers as colour ramps; where Maestro's tiers differ in outfit, the tier goes to the
base it matches (Swordsman and Crusader below).

| Family | Maestro sets | Look | Base model | Prop | Wave |
|---|---|---|---|---|---|
| Servant of Baa (685; 3) | `xm1094` | bearded mage in a red robe, staff | `mm7_m274` Mage | — | 1 |
| Devotee / Worshipper of Baa (686-688; 6-10) | `xm1019` | bald preacher in a turquoise robe with an ankh, flames at the hem | `mm6_sor1` Sorcerer | — | 1 |
| Prophet of Baa (693, 696-699; 50) | `xm1021` | gold robe, halo | `mm7_m174` Cleric Sun (gold robe, sun crown) | halo in place of the crown | 1 |
| Recruit / Footman / Militia of Baa (700-702; 6-12) | `xm1058`-`xm1060` | bare-armed men in leather harness | `mm7_m226` Fighter Leather | — | 1 |
| Soldier / Guard / Lieutenant of Baa (703-705; 11-33) | `xm1205`-`xm1207` | helmeted spearmen in the blue Baa tabard | `mm6_gua` Guard | spear | 1 |
| Crossbowman / Veteran / Marksman of Baa (706-708; 9-29) | `xm1004`-`xm1006` | helmeted bowmen in the blue tabard | `mm7_m154` Archer | — | 1 |
| Swordsman / Templar of Baa (720-721; 24-65) | `xm1061`, `xm1062` | tabard over plate (blue and white, magenta and white) | `mm7_m406` Swordsman (already a blue and white tabard) | — | 1 |
| Crusader of Baa (722; 80) | `xm1063` | full plate, no tabard | `mm6_kni` Knight | — | 1 |
| Brute / Raider Goblin (796-797; 4-6) | `xm1073`, `xm1074` | big grey-green orcs, bare chest, flail | `mm7_m246` Goblin | flail | 1 |
| Veteran / Zealot / Executioner of Baa (718-719, 723; 24-80) | `xm1055`-`xm1057` | women in full plate | `mm7_m230` Fighter Plate | — | 2 |
| Corrupted Elf / Marksman / Sharpshooter (709-711; 11-35) | `xm1049`-`xm1051` | male elf archers, the last hooded | `mm7_m154` Archer (`mm7_m214` Elf Archer is a woman) | pointed ears in the head set | 2 |
| Corrupted / Blighted / Fallen Druid (712-714; 14-30) | `xm1052`-`xm1054` | tribal spearmen, leaf crowns, antlers on C | `mm7_m218` Elf Spearman (vines and antlers already) | — | 2 |
| Dwarf Brute / Raider / Warleader (715-717; 10-30) | `xm1031`-`xm1033` | horned-helmet dwarves with hammers; C white-bearded | `mm7_m190` Dwarf | hammer | 2 |
| Outlaw / Cutthroat / Master Assassin (736-738; 8-18) | `xm1208`-`xm1210` | hooded, masked rogues; C in a black cloak | `mm6_thf` Thief | — | 2 |
| Brute / Berserker / Bonebreaker Troll (742-744; 18-38) | `xm1250`-`xm1252` | fat-bellied trolls in loincloths, clubs | `mm7_m461` Troll (same body) | — | 2 |
| Troglodyte / Infernal / Plague (730-732; 9-19) | `xm1214`-`xm1216` | upright fish-mouthed troglodytes with spears | `mm9_troglodyte`† (`mm7_m418` is a quadruped) | spear | 2 |
| Crimson Lord (740; 33) | `xm1218` | vampire in a black suit with a high collar | `mm7_m422` Vampire | — | 2 |
| Ancient Vampire (741; 48) | `xm1219` | bald nosferatu in a long robe | `mm9_nosferatu`† | — | 2 |
| Plague Wight / Fester / Tormented Wraith (769-771; 50-70) | `xm1223`-`xm1225` | robed wraiths with ghoul faces | `mm7_m430` Wight | — | 2 |
| Blight Gorgon / Huntress / Gorgon of Baa (805-807; 35-45) | `xm1100`-`xm1102` | snake-bodied archers in breastplates | `mm7_m282` Medusa | bow | 2 |

### Tiers (T): the base already looks right, colour ramps only

| Family | Maestro sets | Base model | Note | Wave |
|---|---|---|---|---|
| Infected peasants (820-909; 30 looks) | `xm1115`-`xm1184`, `xm1232`-`xm1247` | the 10 MM7 peasant models, one for one: Dwarf M/F `mm7_m302`/`m312`, Elf F/M `m322`/`m332`, Human1 F/M `m342`/`m352`, Human2 M/F `m362`/`m372`, Goblin F/M `m442`/`mm7_7m452` | Rise of Baa's 30 looks are MMMerge's MM7 peasant categories (`BPeasant Dwarf FemaleA` = `Peasant Dwarf FemaleA`), and our models carry exactly those descriptors. Maestro's renders look healthy: the sickness is the colour overlay. Other worlds' peasants can take the overlay later | 1 |
| Infected Dead / Putrid Walker / Plague Zombie (772-774; 10-20) | `xm1229`-`xm1231` | `mm7_m438` Zombie | + overlay; a rising clip | 1 |
| Plague / Rotting / Pestbringer Ghoul (745-747; 9-17) | `xm1256`-`xm1258` | `mm7_m470` Ghoul | — | 1 |
| Monk / Penitent / Flagellant of Baa (781-783; 10-30) | `xm1106`-`xm1108` | `mm6_mnk1` Monk (hooded robe; Penitent is its blue) | no MM9 base needed | 1 |
| Blackfang / Blood / Plague Rat (727-729; 2-6) | `xm1187`-`xm1189` | `mm6_rat` | — | 1 |
| Night / Blood / Plague Bat (760-762; 3-9) | `xm1007`-`xm1009` | `mm6_bat` | — | 1 |
| Imp (679; 16) | `xm1076` | `mm6_wdm` DemonFly (winged imp; `mm9_imp` has no wings) | red ramp | 1 |
| Hell Hound / Cerberus (682-684; 19-25) | `xm1078` | `hh_cerberus`† | black ramp | 1 |
| Magog King (673-675, 681; 25) | `xm1077` | N1 Baa devil | orange ramp, tail, fire in the hand (cast socket) | 2 |
| Corrupted Angel (658-660; 35) | `xm1002w` | `mm7_m150` Angel (armoured, skirt, wings: the same figure) | — | 2 |
| Blight Skeleton / Bone / Grave Knight (799-801; 6-14) | `xm1199`-`xm1201` | `mm7_m398` Skeleton Warrior | — | 2 |
| Dread / Wolf / Black Widow Spider (733-735; 5-12) | `xm1202`-`xm1204` | `mm6_spi1` | — | 2 |
| Serpentfly, Venom, Plague (724-726; 2-8) | `xm1028`-`xm1030` | `mm6_drg1` | — | 2 |
| Dire Wolf Yearling (910-912; 9) | `m513` (MM8's own sprite) | `mm8_wolf` | no Maestro art needed | 2 |
| Corrupted / Razorclaw / Fallen Griffin (784-786; 15-30) | `xm1082`-`xm1084` | `mm7_m258` | — | 2 |
| Plague / Carrion / Evil Harpy (787-789; 14-19) | `xm1085`-`xm1087` | `mm7_m262` | — | 2 |
| Carrion / Corrupted / Fallen Roc (793-795; 27-51) | `xm1193`-`xm1195` | `mm7_m390` | — | 2 |
| Plague / Rotting / Doom Hydra (790-792; 45-65) | `xm1088`-`xm1090` | `mm7_m266` (five heads; the mod's C has seven, not needed) | — | 2 |
| Corrupted / Withered / Fallen Djinn (766-768; 33-55) | `xm1067`-`xm1069` | `mm6_djn` | Fallen Djinn sits cross-legged in his frames; ours floats | 2 |
| Corrupted / Fallen / Doom Titan (757-759; 65-95) | `xm1211`-`xm1213` | `mm7_m414` | lightning sword as an emissive prop if the titan has none | 2 |
| Plague / Venom / Black Drake (751-753; 19-37) | `xm1226`-`xm1228` | `mm8_m560` Wyvern | — | 2 |
| Venom / Frost / Inferno Dragon (748-750; 80-100) | `xm1025`-`xm1027` | `mm7_m182` | — | 2 |
| Rotting / Void / Ashen Dragon (754-756; 90-100) | `xm1431`, `xm1432`, `xm1262` | `mm7_m182` | — | 2 |
| Whispering / Tempest / Storm Elemental (817-819; 50-80) | `xm1034`-`xm1036` | `mm6_aie1` | — | 2 |
| Cracked / Blight Terra / Magma Elemental (814-816; 50-80) | `xm1037`-`xm1039` | `mm8_m504` | Magma emissive | 2 |
| Smoldering / Flame / Energy Elemental (808-810; 50-80) | `xm1040`-`xm1042` | `mm6_fie1` | Energy as a blue lightning ramp | 2 |

### Dropped (X)

B1 Battle Droid, B2 Super Battle Droid, Droideka (778-780, `xm1190`-`xm1192`): Star Wars designs.

### Totals

| Kind | Wave 1 | Wave 2 | All |
|---|---|---|---|
| N new model | 3 (Baa devil, Horned Demon, Archpriest) | 2 (Baa witch, Wolf Raider) | 5 (6 if the Eye fails as V) |
| V variant | 2 (winged priests, Archdevil) | 7 | 9 |
| R retexture | 9 | 11 | 20 |
| T tiers only | 8 (+ the overlay on 10 peasant models) | 18 | 26 |
| X dropped | — | 1 | 1 |

Bases from other worlds that need an engine install: `hh_cerberus` (wave 1), `mm9_eye`, `mm9_troglodyte` and
`mm9_nosferatu` (wave 2).

**Production brief:** [level_generation/creatures/rise_of_baa/ORCHESTRATOR.md](../../level_generation/creatures/rise_of_baa/ORCHESTRATOR.md) builds every family below end to end (sources,
masters, routes, eight lanes, ledger); Maestro's frames are extracted to `rise_of_baa/native/<set>/`.

Wave 1 Meshy cost, roughly: 9 retexture jobs, 2-4 jobs for the two variants, and 3-4 jobs for each new model
(model, tier retextures), about 20-25 jobs. Maestro's HD stills are wanted first for the three new models and the
Baa livery families (MAESTRO_REQUEST.md, item 2).

Changed from the 2026-12-08 draft after the render comparison: the Pit Fiend, Magog King and both Archdevils share one
new devil (not `mm7_m178` and `mm8_m612`); the Horned Demon is new (`mm6_demon` is a reptile); the Archpriest is new
(not a robed `mm7_m150`); the witches are new (`xeen_witch` is a hag); the Imp uses `mm6_wdm` and the monks `mm6_mnk1`
(no MM9 base); the troglodytes use `mm9_troglodyte` (`mm7_m418` is a quadruped); the corrupted elves use the male
`mm7_m154`; the water elementals use `mm7_m282`; the manticores need wings; the infected peasants map one for one onto
the MM7 peasant models.

## Animation

- Base models bring their clips. Variants keep the rig, so the clips still fit; new parts (wings, capes, scythes) need
  the clip gates of the playbooks (no clipping, arms clear).
- New clips: a "rise from the ground" for zombies and ghouls (library clip played backward or a procedural stand-up,
  per [library clips over procedural](../../level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md)); a mounted
  gait for the Wolf Raider; a cast for the prophet and archpriest if the cleric clips lack one.

## Class pack and mutators

- **Summons** use existing families (goblins, pirates, elementals, beasts, troglodytes, demons, mercenaries, ghosts),
  all with models today. Check each pool against the installed bindings when the summon table is written.
- **Kobold** (Elder's summon, three tiers): a new small creature, N, with masters from the pack's `kob632*` frames
  if they are Maestro's (provenance check); or a T of `mm6_gob2` if a kobold-like goblin is acceptable.
- **Ability effects**: the net is a projectile model (3D, like every projectile since 2026-10-16), blink and push are
  effects from the effect library; the class pack's sword-swing sprites are not needed (our view model swings).
- **Mutators**: no models. Bosses use the colour overlay, badges, scale and aura ground effects.
