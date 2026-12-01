# Xeen model remake, part D: D-243's zero-credit work (agent `xr-rebind-d`, 2026-12-01)

The zero-credit parts of [D-243](../../../../devdocs/xeen/reviews/D243_DECISION.md) under the run's
[brief](../../xeen_model_audit_20261130/REMAKE_BRIEF.md). Every body is an installed model with new
`KHR_materials_variants` skins. **Meshy credits: 0.**

## 1. Darkside ogres (D42) on `xeen_ogr`

Darkside 42 (also drawn by Graalg, row 84): grey skin, yellow horns, blue chest armour, gold loincloth and belt plate,
blue trousers, a red cape, a wooden round shield and a spear.

`xeen_ogr`'s D-10 regions are 0 horns and wrist spikes, 1 armour plates, 2 cloth (loincloth, leg wraps, chest straps).
The skin was not a region, so **channel 3 (the bare skin) was added** with `add_region.py` (`body_ogres_skin.json`:
hue 12–48, saturation 0.22–0.75, value 0.28–0.86, channels 0–2 excluded). The claws, teeth, leather belts and the skull
buckle stay out. Every older skin (`ogr_a-c`, `xogr_a-c`) gets a fitted ramp and keeps its look: identity fit mean
1.7–1.9 of 255, p95 5.5–6.0.

| Skin | Row | Skin / armour / cloth / horns | Follows |
| --- | --- | --- | --- |
| `xogr_e` | Ogre E 11066 (pass Ogre) | grey #808084 / blue #2a50d8 / gold #c8a020 / yellow #d8c818 | native D42 |
| `xogr_f` | Ogre F 11067 (pass Brute) | dark grey #626468 / navy #1a2a8c / bronze #9a6a22 / ochre #a88c1c | design: D42, darker |
| `xogr_g` | Ogre G 11068 (pass Chief) | light grey #96969c / azure #2a7ae8 / crimson #b01a1a (D42's cape) / gold #f0d828 | design |
| `xogr_d` | Ogre D 11065 (Graalg's Brute) | cool grey #747880 / indigo #3a2aa0 / dark crimson #701820 / ivory #d0c8a8 | design: Graalg's household |
| `xogr_graalg` | Graalg 11064 | charcoal #4e5056 / deep indigo #24189a / bright gold #e0b020 / gold #f4c400 | design: the pass's lord |

- Bindings: the skin changed, nothing else. The scale stays 115.279 and the MM6 ogre sword stays.
- Rows: each tier's `skin` in `monsters.yml`.
- The Clouds rows are untouched: Ogre A/B/C and the Chieftain keep `xogr_a/b/c` for `xn-ogre`.
- Built on the installed `xeen_ogr.glb`: `xeen_tiers.py` with `spec_ogres_d42.json`, then `add_region.py` with
  `body_ogres_skin.json`.

### The orc's spear and shield: skipped (grip gate failed)

`grip_gate.py` puts `xeen_orc_spear.glb` on the ogre's own fist grip. The shaft lies along the `Sword` node's +y (the
MM6 sword's axis through the fist), and the orc's grip point goes on the sword grip. It then measures every frame at
15 Hz of every bound clip. The shaft's depth inside the body ignores the right hand, the fingers and `Sword`.

| Clip | Depth, grip as the orc's (cm) | Frames over 3 cm | With the grip 0.35 / 0.55 higher on the shaft |
| --- | --- | --- | --- |
| Standing, Fidget | 0 | 0 | 0 |
| Walking | 3.7 | 9 of 13 | 5.6 / 4.1 |
| Sprint | 12.7 (butt through the loincloth) | 2 of 10 | 2.2 / 3.2 |
| Attack | 9.0 (butt through the right thigh and pelvis) | 15 of 35 | 7.0 / 5.4 (12–15 frames) |
| Hit | 4.7 (through the right calf) | 5 of 8 | 22.0 / 22.6 (the longer tip enters the body) |
| Death | 9.6 | 7 of 20 | 30.1 / 30.6 |

Why it fails:
- The MM6 ogre's clips are sword clips. Standing carries the blade level and forward, and Attack is an overhead chop
  (`grip_gate_spear_on_ogre.png`).
- The orc passes the gate because it has its own authored underhand thrust and spear carry (`xeen_orc_claude`). The
  ogre would need the same clip work, which is a rig and clip job, not a rebind.
- The fist itself holds: the finger joints stay 5.8 cm from the shaft axis in every frame.
- The shield is a 62 cm disc on the left forearm. The arm hangs beside the thigh, so 26 body vertices lie inside the disc
  in Standing and Walking, and 108 in Death.

**The ogres keep their sword and have no shield.** The gate data is in `gate/`.

## 2. Gamma Gazer (Eye C 11572) on `xeen_hyd`

- Skin `xhyd_gamma`, after Darkside 28 (`spec_hydra_gamma.json`, from `hyd_b`, every material group):
  - the ramp's dark stops are crimson (#900810–#a00c12) and its light stops orange (#ec8020–#f49428), at contrast 1.6;
  - so the heads and backs read red and the belly plates read as orange and red bands.
- The model has no free mask channel (four neck groups use RGBA), so the heads cannot be a region of their own.
- The binding copies Hydra C's (Hydra clips) and sets:
  - model `xeen_hyd`, scale **149.6**, with no `scale_reference`;
  - the attack missile and the cast (Implosion) both release from `head3`;
  - the cast glows heads 1–4 (the engine allows at most four sockets), and the missile glows `head3`;
  - the beholder's `death_effect: disintegration` is dropped.
- The drawn top is **154 = the row's box** (154/82), from `check_actor_heights.py`.
- The row is `fly: N`, as Xeen's own data has it (flying 0), with `model` and `skin`.
- The floor audit puts it on the ground at +0.7..+0.9.
- **DD-17's six placed actors (indices 24–27, 44, 60) carry no fly flag in the scene.**
  - Their `attributes` are 0, and the scene has no flight field.
  - The engine takes flight from the row's Fly column (`MonsterTable`: `canFly`).
  - Their height 154 and radius 82 match the row, so DD-17 needs no rebuild.
  - Their z is 640, 1,280 or 0. Grounded actors fall to the sector floor if a spot is above it. They were not seen
    in DD-17 itself.
- The eye spawn slots (D6, XD-12, DD-07, DD-10C, DD-16) can roll the C tier, so a walking hydra may appear there. At
  difficulty 2, D6 rolls it 10 % of the time.

## 3. Collision

### Rescaled bindings (applied)

| Descriptor | Scale | Drawn top | Row |
| --- | --- | --- | --- |
| Tomb Terror, `Xeen Spirit C` | 120 → **102.7** | 222 → **190** (Tomb Guard 130) | 180, unchanged |
| Ice Troll, `Xeen Troll C` | 95 → **78.2** | 243 → **200** | 160 → **200** (spawned only: X5, D2, XD-23, XD-07) |
| Ice Troll, `Xeen Warren Troll C` | 95 → **78.2** | 243 → **200** | stays 160 for now (see below) |

**DD-11C's ceilings** (`ceiling_check.py`):
- 2.3 % of the floor samples have under 200 clearance, against 2.1 % under 160 and 2.3 % under 245. The low samples are
  the cave rims, where a ceiling meets the floor at any height.
- Every sector's main floor has at least 256 of clearance.
- The four placed Ice Trolls stand under 473–547.
- DD-11A/B (6.1 %, 6.8 %) and XD-23 (4.5 %) show the same rim pattern.

### Rows applied now (no placed actors)

| Row | Height | Who meets it |
| --- | --- | --- |
| Troll C, Ice Troll 11072 | 200 | spawned |
| Great lizards A–C, 11510–11512 (family `height`) | 141 | spawned (D5) |
| Hornet Queen 11352 | 184 | neither placed nor in any spawn slot |

### Rows held for their map's rebuild (ready, not applied)

A placed actor is drawn at **its stored height over the descriptor's height** (`ActorModelManifest.cpp`
`drawnModelHeightRange`: `sizeScale = bodyHeight / pMonster->height`). So lowering a row before its map is rebuilt
draws every placed actor at its old collision height, and it undoes the rebinds' sizes until that rebuild:

| Row | New | Placed (map: count at stored height) | Drawn now | Drawn until the rebuild if applied now |
| --- | --- | --- | --- | --- |
| Tomb Guard 11261 | 130 | DD-03: 12 at 180 | 130 | 180, as big as the Tomb Terror |
| Gnome Vampire 11290 (radius 51) | 152 | DD-03: 4, XD-24: 16, at 176 | 152 | 176, which undoes remake_b's 0.75 |
| Hell Hornet 11350, Hornet Swarm 11351 | 141 | D3: 15 + 3 at 220 | 141 | 220 |
| Yak Master 11213 | 112 | XD-06: 1 at 154 | 112 | 154 |
| Power Lich 11284 | 100 | FD-04: 6 at 180 | 100 | 180 |
| Bat Queen 11310 | 160 | X3: 4 at 52 | 168 | **52**: a third of her size |
| Water Dragon 11640 | 352 | X2: 3 at 487 | 352 | 487 |
| Warren Ice Troll 11692 | 200 | DD-11C: 4 at 160 | 200 | 160 |

D-244 (2026-12-01, `devdocs/xeen/reviews/D244_DECISION.md`) adds four held edits. A row placed on several maps
goes in on all of them in one pass:

| Held edit | Row | Maps (one pass) |
| --- | --- | --- |
| `xd04_toad_c.yml` | Swamp Toad 11452: 160 → 102 | XD-04 |
| `dd18_dd20_sewer_stalkers.yml` | Sewer Stalkers 11401/11402: 160 → 90 / 102 | DD-18 + DD-20 |
| `dd02_x8_xd10_guardian.yml` | Guardian 11601: 160 → 100 | DD-02 + X8 + XD-10 |
| `x8_harpies.yml` | Harpies 11520-11522: 93 → 170 | X8 |

D-244 also changed some rows now: the radii, the zombie and Bosco's Guard bindings, Toads A/B and the Great Hydra.
Placed actors keep their stored radius until their map is rebuilt.

The deciders did not mention this side effect. Four of the rows (the hornets, Yak Master and Power Lich) have no
spawned actors, so applying them now would only make things worse until the rebuild. So each row change is a
ready-to-apply edit file in `bindings/held/<map>_<row>.yml`, to go in with its map's rebuild, as remake_b advised for
the Gnome Vampire. Apply one with:

```
level_generation/creatures/xeen_tiers_claude/remake_d/lock_apply.sh - \
    level_generation/creatures/xeen_tiers_claude/remake_d/bindings/held/<file>.yml "-"
```

This edits `monsters.yml`, runs `build_world.py` and the validation under the lock. Then rebuild the map.
`d3_hornets.yml` also sets the Hornet Swarm to 141, since D-243 says "hornets"; drop that edit if only the Hell
Hornet is wanted. Gnome Vampire: `check_actor_heights.py --all` confirms a drawn top of 152.

The tools say this:
- With the held rows, `check_actor_heights.py` prints no stale-map warning.
- If the rows were applied, it would print warnings, never errors: "places actors built at an old height ... rebuild
  the map".
- `build_world.py --check` does not look at scenes.
- No tool blocks the build.

## 4. Water Dragon split, model side

- `xeen_seas.glb` is the Xeen copy of `mm6_seas`, with skin `xseas_water` (`spec_seas_water_dragon.json`, from
  `seas_b`). It follows Clouds 59:
  - back scales teal #3a8e96;
  - spikes dark teal #24626a, so they recede;
  - belly sea green #5cb0ae;
  - the foam mesh keeps its source (`by_material: Foam: {}`).
- Installed. **Not bound and no row**: a binding for a descriptor without a row breaks the manifest.
- Model facts:
  - The body is 1.0 model unit tall in Standing, about 0.65 long and 0.3 wide.
  - The `Foam` collar sits on an unparented bone at the origin, which is the waterline.
  - Clips: Standing, Walk, Attack, Hit, Death, Dead, Fidget.
  - Death sinks the body to −0.67..−1.2, below the water.

### Spec for A2: a placed-only lake tier (at X2's next rebuild)

In `monsters.yml`, the `cloud_dragons` tiers, after D:

```yaml
      # D-243 (A2 + S remake_d): X2's three lake beasts draw Clouds 59, a serpent rising from the water: the Water
      # Dragon's numbers on S's xeen_seas, walking on the lake as MM6's sea serpents do (rows 625-627: Fly N, the Swimmer
      # kind; D-200's octopods); placed only (no spawn slot names it), kept on the lake by gen.py's leash
      E: {id: 11646, name: Water Dragon, level: 60, look: A, stand_in: "SeaSerpent A", model: worlds/xeen/models/xeen_seas.glb,
          skin: xseas_water, type: Water, missile: Water, spell: [IceBlast, M, 10, 25], resist: {water: imm},
          fly: N, kind: [Dragon, Swimmer], height: 352, radius: 120, corpse: dying,
          note: "X2 lake (Q-C13's three lake beasts, D-243), placed only"}
```

- **Height 352**: the dragon's drawn top today, so the encounter keeps its size. **Radius 120**: the coil's half
  length at that scale.
- **`stand_in: "SeaSerpent A"`**: the serpent's sprites, sounds and fallback. Its descriptor has no dead sprite, so
  gen_monsters requires a `corpse:` field.
  - `dying` keeps a body and the table loot (F54).
  - `none` vanishes as MM6's serpents do and loses the loot. That is A2's call.
  - Without the stand_in, `look: A` would keep the dragon's flying sprites.
- `kind: [Dragon, Swimmer]`. The Dragon kind keeps the slaying enchantments working. `hasKind` reads both columns.
- Fly N. The family's `ranged_flyer` does not apply to a walking tier.
- The new descriptor is `Xeen Dragon E`. After the row exists and `build_world.py` has run, append this block to
  `actors.yml`:

```yaml
- descriptor: Xeen Dragon E
  model: worlds/xeen/models/xeen_seas.glb
  scale: 352.0
  yaw_offset: -1.570796327
  animation:
    cast: Attack
    run: Walk
    stride_length: 0.6
    gait_rate: [0.8, 1.5]
    upper_body_root: Spine_06
    look:
      nodes: [Spine_13, Spine_14, Head]
      max_yaw_degrees: 45
      max_pitch_degrees: 30
    sockets:
      head: {node: Head, offset: [-0.0381, 0.1244, -0.0032]}
    events:
      attack_ranged: {impact: 0.555, glow: [head], release: head, glow_scale: 2}
      cast: {impact: 0.555, glow: [head], release: head, glow_scale: 2}
  clips:
    standing: Standing
    walking: Walk
    attack_melee: Attack
    attack_ranged: Attack
    hit: Hit
    dying: Death
    dead: Dead
    fidget: Fidget
  skin: xseas_water
```

This is MM6's `SeaSerpent A` binding with two additions: `release: head` on the attack, and a cast event for Ice Blast.
MM6 launches from the body height. Use remake_b's `bind_entries.py` or this folder's `lock_apply.sh`. Then run
`check_actor_heights.py` and `floor_audit.py --match "Xeen Dragon E"`. The audit may judge the sunk corpse. MM6's
serpents are its reference.

Water Dragon 11640: apply `bindings/held/x2_water_dragon.yml` (height 352) in the same pass. X2's dragons then leave
the row, and X7's spawns take 352.

### Spec for A5: X2's `gen.py`

At X2's next rebuild:
- `level_generation/projects/xeen/x2/gen.py`:
  - add `'lake_dragon': 11646` to `XEEN_ROW` (line 75);
  - make the `LAKE_DRAGONS` loop (line 1689) place `W_('lake_dragon')` instead of `W_('192')`, keeping group 80,
    the leashes and the notes. The `lake_beasts` event checks group 80, not the row.
- `gen_lake_dragons.py`: `DRAGON = 11640` → `11646` (the playtest asserts by monster id).
- The Swimmer kind lets the actor onto water but does not keep it off land. Only the leash keeps it in the lake. Check
  that each leash circle (768–1024 around the homes) is all water: remake_c's `water_check.py` found the nine cells
  around each home to be water, but a leash of 1,024 reaches two cells out.
- The fight changes: the beasts walk the lake surface and shoot instead of flying. Q-C13's guide tip (G) and the
  `lake_dragons` playtest change with it.

### Do the sea serpent rows need a special clip or behaviour?

No new clip. What they need:
- **Fly N and the Swimmer kind.** These are MM6 rows 625–627 and Xeen's octopods (D-200).
- **No MM9 Swimmer AI profile.** That profile flees from targets out of the water, and the octopods dropped it.
- **The placement's leash.**
- **The actor's feet at the water surface**, since the foam collar sits at the origin. Outdoors a Swimmer stands at
  the water tile's height, 576 on X2's lake.
- **No hover and no `fly: Y`**, which would lift the collar off the water.
- **Death sinks the body.** With `corpse: dying` the body lies under the surface.

## 5. Unbound models retired

- A repo grep found these names only in history comments, docs and the hornet project's own scripts. No binding, table,
  Lua, code or tool loads `xeen_m246`, `xeen_mnk1`, `xeen_m556`, `xeen_m556_sword` or `xeen_m556_shield`.
- Removed with plain `rm` from `assets_dev/worlds/xeen/models/`. They were hard links (link counts 50–110), so the
  snapshot copies survive.
- No `.cook.yml` or other stem-named sidecar existed.
- The `assets_source` GLBs are kept, as asked.
- The `actors.yml` history comments are marked "retired from assets_dev 2026-12-01, D-243".

**This does not stick by itself.** `tools/cook_models.py` (any full desktop or android cook, for example at release)
cooks every GLB under `assets_source/*/models/` of a mounted world. The kept sources would bring all five back into
`assets_dev`. There are also leftovers:
- 43 hash-named `.oytex` textures in `assets_dev/worlds/xeen/models/textures/` are used only by the five models
  (listed in `output/xr-rebind-d/retired_textures.txt`);
- the cook receipts in `assets_source/.cook-cache/models/{desktop,android}.json` still name them.

I left both alone. A full cook prunes unreferenced textures once the sources are gone. See USER.

## Scripts

| File | What |
| --- | --- |
| `spec_ogres_d42.json`, `body_ogres_skin.json` | D42 skins and the ogre's skin channel 3 |
| `spec_hydra_gamma.json` | `xhyd_gamma` |
| `spec_seas_water_dragon.json` | `xseas_water` on the Xeen copy of `mm6_seas` |
| `grip_gate.py` | spear depth, fist and shield disc over every clip of `xeen_ogr` (`--grip-y`, `--json`) |
| `ceiling_check.py` | ceiling clearance of a BLV for a height, and over the placed actors of given rows |
| `lock_apply.sh`, `bindings/recipe_*.yml`, `bindings/monsters_*.yml` | the binding steps under the lock (remake_b's `make_entries.py`, `bind_entries.py`, `edit_text.py`) |
| `bindings/held/*.yml` | the row heights held for each map's rebuild |
| `make_sheets.py` | before/after sheets |

Rebuild, from the repository root (T = `level_generation/creatures/xeen_tiers_claude`). The accepted GLBs are the
installed sources in `assets_source/worlds/xeen/models/`, and the exports were deleted after install:

```
python3 $T/xeen_tiers.py <xeen_ogr before D-243> o1.glb $T/remake_d/spec_ogres_d42.json
python3 $T/add_region.py o1.glb xeen_ogr.glb $T/remake_d/body_ogres_skin.json
python3 $T/xeen_tiers.py <xeen_hyd with xhyd_c> xeen_hyd.glb $T/remake_d/spec_hydra_gamma.json
python3 $T/xeen_tiers.py assets_source/worlds/mm6/models/mm6_seas.glb xeen_seas.glb $T/remake_d/spec_seas_water_dragon.json
check_winding.py (0 inverted on all three); tools/install_model.py <glb> --world xeen
```

## Checks (2026-12-01)

- Winding: 0 inverted closed parts on `xeen_ogr`, `xeen_hyd`, `xeen_seas`.
- `--headless-validate-actor-models`: 342 descriptors on 92 models, **0 refused** after every step. One step was
  refused once (a cast glow on five sockets) and fixed straight away under the lock.
- `check_actor_heights.py`: 128 ranged model rows, 0 launching above the drawn body, no stale-map warning. `--all`
  drawn tops:
  - Eye C 154 (h 154);
  - Spirit C 190 (h 180);
  - Troll C 200 (h 200);
  - Warren Troll C 200 (h 160);
  - Iguanasaurus A–C 141 (h 141);
  - Hornet Queen 184 (h 184);
  - Ogre D–G and Graalg 196 (h 177, unchanged).
- `build_world.py --check`: 0 differ, 0 stale.
- `floor_audit.py --world xeen` on every changed binding: 0 floor problems.
  - Ogre D–G and Graalg: ground, stand −0.1..+0.2, living −0.8, dead 1.34.
  - Eye C: ground, +0.7..+0.9.
  - Spirit C: flier, living −0.2.
  - Troll C and Warren Troll C: ±0.0.
- In game (XD-21, `ingame_xd21.jpg`):
  - the five Darkside ogres side by side, frozen and attacking;
  - the Gamma Gazer, friendly next to the Great Hydra and the Floating Eye, and hostile;
  - the tomb ghosts and the trolls, Troll B beside the two Ice Trolls.
  - The hostile Gazer moves off sideways at once (its ranged AI keeps its distance), so it is out of frame 0.4 s
    after spawning.
  - In the first all-hostile run, Floating Eye A, the Gazer and the Great Hydra together ended the immortal party (the
    death movie). Eye A paralyses, and the Gazer's Implosion and row are unchanged. This was not looked into further.
- Bestiary recaptured: 11064–11068, 11572, 11262, 11072, 11692. Sheets `before_after_darkside_ogres.jpg` and
  `before_after_gamma_tomb_ice.jpg`. The old captures were overwritten in place by the recapture, so "before" comes
  from other sources:
  - an offline render of the old skin for the ogres and the eye;
  - remake_a's capture for Tomb Terror and the Ice Trolls.

  The bestiary frames each monster to its size, so the rescales hardly show there.

## Open points

- Spear and shield on the Darkside ogres need ogre spear clips (an authored thrust and carry, as `xeen_orc_claude`
  did), or the ogres moved to a body that has them.
- The held row heights (§3) go in with their maps' rebuilds.
- The Water Dragon split waits for A2's row and A5's `gen.py` change at X2's rebuild (§4).
- The retirement needs the sources moved out of `assets_source` to stick (§5).
- The Gamma Gazer's heads share their neck's colour region (no free channel). D28's heads are red and its necks
  orange-banded. The ramp gives red heads and backs over banded bellies, which comes close.
