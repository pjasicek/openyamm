# Xeen model remake, rebinds R1–R6 (agent `xr-rebind-a`, 2026-12-01)

Rebinds R2, R1, R3, R4, R5 and R6 of [MODEL_REMAKE_PLAN.md](../../../../devdocs/xeen/MODEL_REMAKE_PLAN.md) §3, by the
`xeen_tiers_claude` route (a Xeen copy of an installed model with new ramp skins; no new mesh). No Meshy credits.

## What was built

| # | Rows (descriptor) | Model (Xeen copy of) | Skin | Scale | Follows |
| --- | --- | --- | --- | --- | --- |
| R2 | Vulture Roc 11560 (`Xeen Roc A`) | `xeen_m390.glb` (MM7 roc `mm7_m390`) | `xroc_a` | 569 (as before) | Darkside 59: crimson body and coverts, black flight feathers, bald pink-red head, white neck ruff |
| R2 | Roc 11561 (`Xeen Roc B`) | `xeen_m390.glb` | `xroc_b` | 569, scale_reference Roc A (as before) | Xeen 66: bright blue body and head, navy-black flight feathers |
| R1 | Griffin 11562 (`Xeen Roc C`) | `xeen_m258.glb` (MM7 griffin `mm7_m258`) | `xgrf_a` | 80 (the Tethered Griffin is 62.7) | Darkside 27: golden-yellow feathers, darker gold flight feathers, tawny lion body |
| R3 | Tomb Guard 11261 (`Xeen Spirit B`) | `xeen_m242.glb` (MM7 hooded ghost `mm7_m242`) | `xghs_a` | 70 (drawn 130) | Xeen 33: small, black hood and cloak with grey folds, white skull |
| R3 | Tomb Terror 11262 (`Xeen Spirit C`) | `xeen_m242.glb` | `xghs_b` | 120 (drawn 222) | Xeen 51: large, speckled ash-grey shroud, teal skull and bones |
| R4 | Yak Master 11213 (`Xeen Yak Master`, boss) | `xeen_guardian.glb` (own model, installed copy extended) | `xgdn_yak` | 140 (the Guardian is 125) | Xeen 83: white skull, red forehead gem, green eyes (the guardian's own emission) |
| R4 | Power Lich 11284 (`Xeen Lich D`) | `xeen_guardian.glb` | `xgdn_lich` | 125 | Darkside 34: dark bronze skull, glowing pink-orange forehead, violet eyes (own emissive texture) |
| R5 | Ice Troll 11072 / 11692 (`Xeen Troll C`, `Xeen Warren Troll C`) | `xeen_bf.glb` (the Snow Beast's MM9 bigfoot copy, extended) | `xbf_b` | 95 (as the Snow Beast) | Xeen 53: ice-cyan fur, white-cyan highlights; the Snow Beast keeps grey-white `xbf_a` |
| R6 | Iguanasaurus, Great, Ancient 11510–11512 (`Xeen Iguanasaurus A–C`) | `xeen_basilisk.glb` (MM9 basilisk `mm9_basilisk`) | `xbas_a/b/c` | 125 (drawn 141, about 440 long) | Darkside 29: A bright green, dark-green frill; B (design) emerald with a yellow-green frill; C (design) moss green with a rust frill |

Region work:
- **Roc.** The MM7 roc's mask has only body (0) and flight feathers (1). `add_region.py` carves channel 2 (head,
  `body_rocs_head.json`) and channel 3 (neck ruff, `body_rocs_ruff.json`) out of region 0 by model-space boxes. This
  uses the new `include_channels` option (keep only texels already in a channel). The shader mixes the channels in
  order, so the later channel wins over region 0. The original `m390_a-c` skins keep their look through fitted ramps.
- **Hooded ghost.** Channel 1 holds the bones (`body_tomb_ghosts_bones.json`: everything outside the robe).
- **Guardian.** Its regions (skull, gem, eyes) were enough. The emission (red gem, green eyes) comes from one emissive
  texture, so `recolor_emission.py` gives the `xgdn_lich` materials their own copy, recoloured by dominant channel.
  `guardian_a` and `xgdn_yak` keep the original.
- **Bigfoot and basilisk.** Their existing regions were enough. The bigfoot's C head keeps its own image (no ramps), so
  the Ice Troll's face stays the yeti's pale blue-banded head.

Bindings (in `bindings/`, applied by `lock_apply.sh` inside `output/xeen_locks/bindings.lock`):
- The Rocs keep their bindings; only the model and skin changed.
- The Griffin copies the Tethered Griffin's binding (MM7 Griffin A: Fly, Attack, Hit, Death, Dead).
- The tomb ghosts copy MM7 Ghost A's binding (Standing, Walking, Attack, Hit, Death, Dead, Fidget).
- The skulls copy `Xeen Construct B` (Standing, Walking, Running, Attack, AttackRanged, Hit, Death, Dead, Fidget). Two
  changes: `cast: AttackRanged`, and a `cast` event that glows the eyes and gem and releases from `Socket_Gem`, as
  AttackRanged does. The Power Lich's `eye_color` is violet.
- The Ice Trolls copy the Snow Beast's binding (`Xeen Wolf C`: MM9 Bigfoot clips).
- The Iguanasaurus rows copy MM9 Basilisk A's binding (AttackMelee, AttackRanged with release at `Socket_Mouth`, and
  the script clips).
- Every clip each row names exists in its model; the actor-model validation refuses none.

Rows (`rows/*.json`, targeted text edits of `source/monsters.yml`):
- Great birds: `stand_in: Roc` becomes `sprites: Roc`, with model, skins, and the Griffin's own model.
- Spirits: `stand_in: BGhost` becomes `sprites: BGhost`. A and D are recorded as `mm6_gst` `gst_a` and `gst_b`; B and
  C are on `xeen_m242`.
- Yak Master and Power Lich: model, skin, and `fly: Y` (both originals fly). Each also gets `ranged_flyer`, which
  gen_monsters asks for when a flier has a missile.
- Trolls and Warren Trolls C: model and skin.
- Great lizards: `sprites: Thunder Lizard`, model, skins.

Bindings were written with `bind_blocks.py` (new). It replaces only the named descriptors' text blocks, where `bind.py`
re-dumps the whole file. Where a replaced block defined a YAML anchor, it expands the aliases of the entries that used
it (Troll C's anchors, used by `Xeen Hobstadt`). Then it checks that every other entry parses to the same value as
before.

## Decisions

- **Collision heights unchanged.** I first gave the Tomb Guard and Tomb Terror heights of 130 and 220.
  `check_actor_heights.py` then warned that DD-03's placed actors keep the height their scene was built with, so the
  map would need a rebuild. I reverted both. The descriptor heights stay as borrowed:
  - Spirits: 180 against drawn 130 and 222.
  - Yak Master: 154 against drawn 112.
  - Power Lich: 180 against drawn 100.
  - Ice Troll: 160 against drawn 243.
  - Iguanasaurus: 160 against drawn 141.

  The skulls and the Iguanasaurus release from sockets, and the trolls and ghosts are melee only, so no launch point
  is affected. If the map owners rebuild DD-03 and FD-04 anyway, the Spirits B/C heights could become 130 and 220.
- **Sizes.**
  - Griffin at 80: the wild Griffin C is about 1.3 times Ambrose's tethered mount, near the Roc C descriptor's 240.
  - Yak Master at 140: X83 is the same picture as the Guardian, so the boss is only a little larger, to mark him.
  - Ice Troll at 95, Snow Beast size: about the trolls' 252 drawn height. Its sprite (121 px) is a little shorter than
    the Snow Beast's (140), but it is a troll tier.
  - Iguanasaurus at 125: a long, low lizard about 440 long; Darkside 29 is the widest sprite in its frame.
- **Yak Master and Power Lich fly** (`fly: Y`), as the Xeen originals do (flying flag 1). They keep their distance
  and cast. In XD-21 the Yak Master cast Fireball from the gem and the Power Lich cast Dragon Breath; the casts and
  energy missiles hit the party.
- The Tethered Griffin (11913) stays on MM7's `mm7_m258` `m258_a`: it is not in R1, and it is Ambrose's mount.
- `xeen_m476`'s `xtrl_a` (the former Ice Troll skin) is now unbound but left in the model.

## Shared tools changed

- `xeen_tiers_claude/add_region.py`:
  - New `include_channels` option.
  - Bug fix: the region mask is resized band by band. PIL resizes RGBA premultiplied, so an RGBA mask whose alpha
    channel is still 0 came out black whenever the mask and the base colour differ in size (LOD0: a 1024 mask on a
    2048 base). `exclude_channels` was then silently ignored on LOD0. Models built before keep their installed masks;
    a rebuild of one that used `exclude_channels` on such an atlas now excludes as intended.
- `claude_shared/floor/floor_audit.py`: `standing_sprite_scales(world)` also reads the world's own
  `monster_descriptors.txt`. Before, every Xeen binding with a `scale_reference` crashed with a KeyError.

## Scripts

- `build_all.sh`: rebuilds all six exports from their sources in order. The guardian builds from
  `xeen_guardian_claude/export/xeen_guardian.glb` and the bigfoot from `xeen_tiers_claude/export/xeen_bf.glb`. Since
  this run, `assets_source/worlds/xeen/models/xeen_guardian.glb` and `xeen_bf.glb` are this folder's exports.
- `spec_*.json`, `body_*.json`: the tier and region specs.
- `recolor_emission.py`: one skin's own emissive colours.
- `mesh_axes.py`: mesh-space views with a grid, for choosing `bounds` boxes.
- `bind_blocks.py`, `lock_apply.sh`, `rows_only.sh`, `rows/edit_rows.py`: targeted binding and row edits inside the
  lock.
- `make_tour_a.py`: XD-21 check tour with frozen and live frames, and an optional `--y` spawn row.
- `make_sheets.py`: the before/after sheets.

## Checks

- `check_winding.py`: 0 inverted closed parts on all six exports. Installed with `tools/install_model.py --world xeen`.
- `--headless-validate-actor-models`: 342 descriptors on 88 models, 0 refused, after each family.
- `check_actor_heights.py`: 0 launching above the drawn body, and no stale-map warning after the height revert.
- `floor_audit.py --world xeen`: every changed binding passes.
  - `Xeen Roc A-C`, `Xeen Spirit A-D`, `Xeen Yak Master` and `Xeen Lich D` are fliers.
  - `Xeen Troll C`, `Warren Troll C` and `Iguanasaurus A-C` are ground actors, standing at ±0.0.
  - Not mine: `Xeen Tethered Griffin` (MM7 griffin on the ground, the Fly clip lifts it +10.8) was already flagged.
- `build_world.py --check`: 0 differ.
- In game (`output/xr-rebind-a/tours/`):
  - D5 outdoors: the placed Griffins plus spawned Rocs and Iguanasaurus (`d5/`, `d5b/`).
  - XD-21: the ghosts, the skulls and their casts, and the trolls beside Troll A and the Snow Beast (`xd21a/`,
    `lich/`).
- Before/after sheets (original sprite | old bestiary capture | new capture): `sheets/*.jpg`.

## Open points

- In XD-21's dim light the Tomb Terror's grey shroud reads dark slate, and the Power Lich's bronze is dark (as its
  sprite is). Both read clearly in daylight and the bestiary hall.
- The Ice Troll's head stays the yeti's (no ramps on that image), so the face is pale, not cyan.
- The Iguanasaurus B and C colours are designs: all three tiers share Darkside 29's sprite.
