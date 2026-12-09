# The 3D delta

Status (2026-12-08): design. Part of [the HotN project](README.md). Every monster these layers add is a 3D model; no
sprites. This file maps each Rise of Baa family to the models we already have and says what new 3D work each needs.
The class pack and the mutators need almost none (end of file).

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

Rise of Baa ids are the source rows (`rob_monsters.tsv`); our rows will be in 14000-14999. Wave 1 is the occupation
and the plague (RISE_OF_BAA.md); wave 2 the rest.

### Cult of Baa

| Family (Rise of Baa ids, levels) | Look | Base model | Kind | Wave |
|---|---|---|---|---|
| Servant / Devotee / Worshipper of Baa (685-688, 3-10) | robed acolytes | `mm6_sor1`, `mm7_m274` Mage | R | 1 |
| Ritualist / Apostle / Harbinger of Baa (689-695, 30-50) | robes with crescent wings or halo | `mm6_cle`, `mm7_m170`/`m174` clerics + wing and halo props | V | 1 |
| Prophet of Baa (693-699, 50) | gold-robed prophet with halo | `mm7_m174` Cleric Sun + halo | V | 1 |
| Archpriest of Baa (657-663, 50; boss) | winged high priestess | `mm7_m150` Angel + robe | V | 1 |
| Monk / Penitent / Flagellant of Baa (781-783, 10-30) | hooded monks | `mm9_monk`† | R | 1 |
| Coven Witch / Witch of Baa / Succubus (775-777, 25-50) | sorceresses; succubus horned | `xeen_witch`† (Succubus: + horns and wings) | R, V | 2 |

### Soldiers of Baa

| Family | Look | Base model | Kind | Wave |
|---|---|---|---|---|
| Recruit / Footman / Militia of Baa (700-702, 6-12) | leather, bare-armed | `mm6_fgt`, `mm7_m226` Fighter Leather | R | 1 |
| Soldier / Guard / Lieutenant of Baa (703-705, 11-33) | spearmen in Baa livery | `mm6_gua` Guard | R | 1 |
| Crossbowman / Veteran / Marksman of Baa (706-708, 9-29) | archers in livery | `mm6_arc1`, `mm7_m154` Archer | R | 1 |
| Swordsman / Templar / Crusader of Baa (720-722, 24-80) | knights in tabards | `mm7_m406` Swordsman, `mm6_kni` | R | 1 |
| Veteran / Zealot / Executioner of Baa (718-723, 24-80) | women in plate | `mm7_m230` Fighter Plate | R | 2 |

One "Baa livery" paint set (colours, sigil) is designed once and reused by every soldier family.

### Plague

| Family | Look | Base model | Kind | Wave |
|---|---|---|---|---|
| Infected peasants (820-909, 30 looks) | townsfolk, pale, sick | every peasant model: MM6 (10), MM7 (10), MM8 (8), MM9 (34)† | T + overlay | 1 |
| Infected Dead / Putrid Walker / Plague Zombie (772-774, 10-20) | rotting walkers | `mm7_m438` Zombie, `mm9_zombie`† | T + overlay; a rising clip | 1 |
| Plague / Rotting / Pestbringer Ghoul (745-747, 9-17) | gaunt ghouls | `mm7_m470` Ghoul | T | 1 |
| Blackfang / Blood / Plague Rat (727-729, 2-6) | giant rats | `mm6_rat`, `mm7_m382` | T | 1 |
| Night / Blood / Plague Bat (760-762, 3-9) | bats | `mm6_bat`, `mm7_m158` | T | 1 |

### Corrupted peoples

| Family | Look | Base model | Kind | Wave |
|---|---|---|---|---|
| Brute / Raider Goblin (796-797, 4-6) | big goblins with flails | `mm6_gob2`, `mm7_m246` | R | 1 |
| Wolf Raider (798, 10) | goblin riding a wolf | `mm6_gob2` + `mm8_wolf` on one rig | N | 2 |
| Corrupted Elf / Marksman / Sharpshooter (709-711, 11-35) | elf archers | `mm7_m214` Elf Archer | R | 2 |
| Corrupted / Blighted / Fallen Druid (712-714, 14-30) | tribal spearmen, leaf crowns, antlers | `mm7_m218` Elf Spearman + head props | V | 2 |
| Dwarf Brute / Raider / Warleader (715-717, 10-30) | horned-helmet dwarves | `mm7_m190`, `mm6_dwa1` | R | 2 |
| Outlaw / Cutthroat / Master Assassin (736-738, 8-18) | hooded rogues | `mm6_thf`, `mm7_m410`, `mm9_highwayman`† | R | 2 |
| Brute / Berserker / Bonebreaker Troll (742-744, 18-38) | trolls | `mm7_m461`, `mm8_m476` | T | 2 |
| Troglodyte / Infernal / Plague (730-732, 9-19) | troglodytes | `mm7_m418` | T | 2 |
| Blight Skeleton / Bone / Grave Knight (799-801, 6-14) | armoured skeletons | `mm6_ske`, `mm7_m398` | T | 2 |
| Blooddrinker / Crimson Lord / Ancient Vampire (739-741, 20-48) | vampires, one bat-winged | `mm7_m422`, `mm8_m468`, `mm9_nosferatu`† | R (Blooddrinker V) | 2 |
| Plague Wight / Fester / Tormented Wraith (769-771, 50-70) | robed wraiths | `mm7_m430` Wight | T | 2 |

### Demons and the fallen

| Family | Look | Base model | Kind | Wave |
|---|---|---|---|---|
| Imp (679, 16) | small imp | `mm9_imp`† | T | 1 |
| Horned Demon (670-678, 60) | goat-horned demon | `mm6_demon` | R | 1 |
| Pit Fiend / Pit Lord (664-680, 20-30) | red devils | `mm7_m178` Devil | T | 1 |
| Hell Hound / Cerberus (682-684, 19-25) | three-headed hound | `hh_cerberus`† (Hesper) | T | 1 |
| Magog King (673-681, 25) | fire-handed demon | `mm8_m612` Gog | T | 2 |
| Archdevil (672, 70; boss) | armoured devil lord | `mm7_m178` + armour and horns | V | 1 |
| Archdevil Executioner (667-671, 70) | devil with a scythe | `mm7_m178` + armour, scythe prop | V | 2 |
| Fallen Angel (656, 50), Corrupted Angel (658-660, 35) | dark-winged angels | `mm7_m150` Angel | R | 2 |

### Beasts and powers

| Family | Look | Base model | Kind | Wave |
|---|---|---|---|---|
| Dread / Wolf / Black Widow Spider (733-735, 5-12) | spiders | `mm6_spi1`, `mm7_m402` | T | 2 |
| Serpentfly, Venom, Plague (724-726, 2-8) | dragonflies | `mm6_drg1`, `mm7_m186` | T | 2 |
| Dire Wolf Yearling (910-912, 9) | wolf | `mm8_wolf` (Rise of Baa already uses the MM8 wolf) | T | 2 |
| Corrupted / Razorclaw / Fallen Griffin (784-786, 15-30) | griffins | `mm7_m258` | T | 2 |
| Plague / Carrion / Evil Harpy (787-789, 14-19) | harpies | `mm6_hrp`, `mm7_m262` | T | 2 |
| Carrion / Corrupted / Fallen Roc (793-795, 27-51) | rocs | `mm7_m390` | T | 2 |
| Venom / Corrupted / Dread Manticore (802-804, 18-36) | manticores | `mm7_m278` | T | 2 |
| Plague / Rotting / Doom Hydra (790-792, 45-65) | hydras, more heads at C | `mm6_hyd`, `mm7_m266` | T (C tier V) | 2 |
| Blight Gorgon / Huntress / Gorgon of Baa (805-807, 35-45) | snake-bodied archers | `mm6_med`, `mm7_m282` Medusa + bow | R | 2 |
| Corrupted / Withered / Fallen Djinn (766-768, 33-55) | djinn | `mm6_djn`, `mm7_m238` | T | 2 |
| Corrupted / Fallen / Doom Titan (757-759, 65-95) | titans with lightning | `mm6_ttn`, `mm7_m414` | T | 2 |
| Rotting / Plague / Eye of Baa (763-765, 30-50) | floating eye with tentacles | `mm9_eye`† + tentacles, or new | V or N | 2 |
| Plague / Venom / Black Drake (751-753, 19-37) | drakes | `mm7_m434`, `mm8_m560` Wyvern | T | 2 |
| Venom / Frost / Inferno Dragon (748-750, 80-100) | dragons | `mm7_m182`, `mm6_drag`, `mm8_m492` | T | 2 |
| Rotting / Void / Ashen Dragon (754-756, 90-100) | dragons | as above | T | 2 |
| Whispering / Tempest / Storm Elemental (817-819, 50-80) | air elementals | `mm6_aie1`, `mm8_m508` | T | 2 |
| Cracked / Blight Terra / Magma Elemental (814-816, 50-80) | earth elementals | `mm6_ert`, `mm8_m504` (Magma: emissive) | T | 2 |
| Smoldering / Flame / Energy Elemental (808-810, 50-80) | fire and energy | `mm6_fie1`, `mm8_m496`, `mm8_m528` | T | 2 |
| Murky / Abyssal Elemental, Sea Witch (811-813, 50-80) | mermaid-shaped water spirits | `mm8_m624` Naga, `mm8_m576` Triton | V | 2 |
| B1 Battle Droid, B2 Super Battle Droid, Droideka (778-780) | Star Wars droids | — | X | — |

### Totals

| Kind | Wave 1 | Wave 2 | All |
|---|---|---|---|
| T (tiers only) | 7 families + the infected on every peasant model | 21 | 28 |
| R (retexture) | 8 | 8 | 16 |
| V (variant) | 4 | 3 | 7 |
| N (new) | 0 | 1 (Wolf Raider) | 1 |
| V or N | — | 1 (the Eye: V if `mm9_eye` takes tentacles) | 1 |
| X (drop) | — | — | 1 |

Counted by family under its first kind ("R, V" counts as R). Three wave-2 families also hold one variant member: the
Succubus, the Blooddrinker and the Doom Hydra's extra heads.

Wave 1 needs no new mesh from scratch: 8 retextures, 4 variants (the winged cult, the prophet, the archpriest, the
archdevil), 7 tier families, and the colour overlay. Its Meshy cost is about 12-16 jobs.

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
