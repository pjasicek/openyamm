# Xeen model remake, part C (agent `xr-rebind-c`, 2026-12-01)

R12, R11, T4, the Mad Dwarf's cloak and T3 of [MODEL_REMAKE_PLAN.md](../../../../devdocs/xeen/MODEL_REMAKE_PLAN.md)
§3–§4, under the run's [brief](../../xeen_model_audit_20261130/REMAKE_BRIEF.md). Every body is an installed model; the
helm and shield are Xeen copies of installed ground-item models, and the two capes are built here (no installed
cape fits, see below). **Meshy credits: 0.**

## R12 Water Dragon: kept on the dragon (evidence)

`water_check.py` (run from the repository root) reads each ODM's terrain tile and height under the points.

| Where | Count | Terrain | Height |
| --- | --- | --- | --- |
| X2, placed (Q-C13's three lake dragons, actors 44–46) | 3 | `7wtrtyl`, open water (all nine cells around each) | 576, the lake surface |
| X7, spawn points of slot 3 (`Xeen Dragon`, map_stats difficulty 5, group 1–2) | 18 | `7wastetile`, `7dirttyl` and dirt-to-waste edges; no water tile | 2,350–4,468, the mountain |

- X7's slot rolls the tier by difficulty 5 (`EncounterDifficultyTierWeights`: 10 % A, 50 % B, 40 % C). So about one
  dragon spawn in ten is a Water Dragon, standing on the mountain: about 2.7 a visit (18 points × 1.5 × 0.1).
- No other map places 11640 or names `Xeen Dragon` in a spawn slot.
- **How the sea serpent rows keep to water.** MM6's rows 625–627 (and Xeen's octopods since D-200) have Fly N and the
  `Swimmer` kind. The kind only lets the actor walk onto water tiles (`canMonsterWalkOnWater`); it does not keep the actor
  off land. Placed swimmers stay in their water only through the placement's leash. The water-only step rule
  (`outdoorSwimmerStepAllowed`, D-36) applies only to the MM9 `Swimmer` AI profile. That profile also flees from targets
  out of the water, and the octopods dropped it in D-200. Spawned actors have no leash.
- **Decision: keep `xeen_cdr1` `xcdr_water`.** A serpent body on the A tier would put about three sea serpents a visit
  on X7's mountain, sliding over rock with a waterline foam collar.
- **Possible split (needs A2 and A5, not done).** A new placed-only tier, such as 11646 "Water Dragon", on a Xeen copy
  of `mm6_seas` with a water-dragon skin, Fly N and `kind: Swimmer`. X2's three lake dragons (gen.py `LAKE_DRAGONS`)
  would move to that row, and 11640 would stay the flying dragon for X7. This changes Q-C13's fight: the dragons stop
  flying, and G's guide tip and the `lake_dragons` playtests change with it. That makes it a gameplay call.

## R11 Bat Queen (Night Bat A, 11310): harpy body

New Xeen copy **`xeen_hrp.glb`** of MM6's harpy (`mm6_hrp`), skin `xhrp_bq`, following Clouds 16:
- royal blue top, bodice, long gloves and back skirt;
- tan skin and face;
- royal blue hair, standing in for the spiked headdress;
- dark brown wings;
- black boots, the feathered legs and talons recoloured.

Changes from the source model:
- The harpy mask had one region per material (the top; the inner wing coverts).
- `add_region.py` adds three body channels, on the body material only:
  - 1: bodice and forearms (`body_hrp_dress.json`, bounds boxes);
  - 2: legs below the hips (`body_hrp_legs.json`);
  - 3: the remaining bare skin (`body_hrp_skin.json`).
- The wings and the head carry no region for their feathers and hair. `material_skin.py` gives each skin its own
  recoloured copy of those textures (`skin_hrp_textures.json`):
  - head skin: hue 0–21;
  - hair: hue 21–50, value 0.38 and above, with the mouth kept out of the hair rule;
  - wings: the whole texture, by luminance.

Binding:
- `Xeen Night Bat A` copies Xeen Harpy A's binding (MM6 harpy clips Standing, Walking, Running, Attack, Cast, Hit,
  Death, Dead, Fidget; all exist), at scale 95: about 167 tall, a woman's height.
- The row keeps the night bats' descriptor, collision height 52 and flight, and gets `model:` and `skin: xhrp_bq`.
- She is a melee flier like the bats, so `check_actor_heights.py` has nothing to launch.
- Vampire Bat and Beholder Bat stay on `xeen_bat`. Their `scale_reference: Xeen Night Bat A` uses the sprite frame
  scales, so it is unaffected.
- Placed: four in X3. Spawned in DD-02 (difficulty 1: 90 % A) and DD-10a/b (difficulty 5).

## T4 Skeleton A (11240): horned helm, round shield, purple cape

The helm and the shield ride bones of the body as rigid attachments. `make_attachment.py` writes each item's vertices
in the bone's bind-pose space (inverse bone world · placement), so the item follows the bone with no socket node.
The cape is cloth, part of the body (below, polish pass).

| Part | From | Where | Notes |
| --- | --- | --- | --- |
| `xeen_ske_helm.glb` | MM6's horned helm item `item_6helm4` (gold dome, cream horns) | attachment on `mixamorig:Head` | Recoloured to Clouds 8: silver dome, gold horns with bronze bands. The face guard below the brow is cut (`drop_boxes`) so the whole skull face shows, as on the sprite. Scale 0.31, tilted 8° forward |
| `xeen_ske_shield.glb` | The round steel knot shield `item_sshield3` (unchanged colours: Clouds 8's plain silver round shield) | attachment on `mixamorig:LeftForeArm` | Strapped to the outside of the forearm, facing out and a little forward. Diameter 0.5 m |
| the cape | Built here (`cloth_cape.py`, `cloth_ske.json`) | skinned primitive of **`xeen_ske_a.glb`** | Purple `#4c0c80` with a dark hem, from the shoulders to the hips, flaring |

Skeleton A binds `xeen_ske_a.glb`, a Xeen copy of `xeen_ske` with the cloth cape and its bones. It keeps the sword
and has the helm and the shield as attachments. Spirit Bones and Skeleton Lord stay on `xeen_ske`: they share the
picture, but their colours are designs, and the plan names only A.

**The helm on the corpse.** MM6's skeleton falls apart, and its skull lands face up with a horn of the helm pointing
down, 14 cm into the floor. `helm_rest.py` turns the skull 50° on its neck pivot in the corpse, the smallest turn
after which the helm and the skull clear the floor with the helm resting on it. Death eases the turn in from the
moment the head falls below 0.5 m (1.63 s), and Dead holds it. The head bone's Death and Dead channels are resampled
at 30 Hz with the turn. The lowest point of skull and helm is now +0.8 cm.

## Mad Dwarf green cloak (T2's remainder): **`xeen_dwa1_cloaked.glb`**

- A Xeen copy of `xeen_dwa1` with the cloth cloak (`cloth_cape.py`, `cloth_dwa.json`). It is draped over the shoulders
  and round the sides, and falls from the shoulders to the knees. It is wider at the shoulders (ring half-width 0.24)
  and at the hem (0.46), so it shows at both sides from the front, as on Clouds 7.
- The cloak has a colour per body skin (`KHR_materials_variants` on the cloak primitive):

  | Skin | Rows | Cloak | Follows |
  | --- | --- | --- | --- |
  | `xdwa_a` | Mad Dwarf A | bright green `#1c9412` | Clouds 7 |
  | `xdwa_b` | Clan Sergeant B | green `#1a7a14` | design |
  | `xdwa_c` | Clan Guard C and the Clan King | darker green `#126a0c` with a gold hem | the King's own picture, Clouds 75: green cloak, crown |
  | `xdwa_d` | Bosco's Guard D | deep red `#6a1616` | design, after its red trousers |

- Mad Dwarf A–D and the Clan King bind `xeen_dwa1_cloaked.glb`, with the axe. `xeen_dwa1.glb` stays installed and
  unbound, as the cloak's source.

### Polish pass: cloth capes in the body (`cloth_cape.py`)

The first pass hung both capes as rigid attachments on the upper spine, because the engine's attachments are
unskinned. They could not get out of the way of arms swung behind the back (up to 23 cm through) or kicking feet
(30 cm). The fallen dwarf kept a rigid hump, and the skeleton's cape and helm sank 16 cm into the floor. Now the cape
is a primitive of a copy of the body, skinned to cloth bones, and every clip carries its own simulated cloth.

- **Particles:** a 13 × 7 grid over the cape. The top row is the collar: it rides the upper spine, blending to the
  clavicle of each side towards the edges (`B_L/R_Clavicle`, `mixamorig:Left/RightShoulder`), so the cape sits on the
  shoulders and moves with them.
- **Simulation:** every clip of the model, verlet at 240 Hz, with:
  - gravity;
  - stiff constraints down each column and softer ones across each row;
  - a weak pull towards the designed shape, carried by the spine, which fades out over the death clip;
  - collisions against capsules fitted to the body's own bones (radius: the 85th percentile of each bone's vertices,
    plus a 4 cm margin; fingers and toes skipped);
  - the floor.
- **Clip by clip:**
  - Looping clips run three times, and their drift is spread over the loop.
  - One-shot clips start from Standing and end back on it.
  - Each clip first lets the cloth settle on its own first pose for 0.4 s, so the first keys do not snap.
  - Death's last third is pulled into the settled corpse with the collisions still on. Dead holds the corpse: the
    death pose simulated with gravity and the floor until it rests, the cloth lying flat.
- **Bones:** 78 (one per particle with a particle below it, chained down each column; the collar bones' parent is the
  spine bone). The joints become 135 (dwarf) and 132 (skeleton), and the renderer's joint palette has no fixed limit.
  - A bone turns by the smallest rotation that takes its rest direction to the simulated one. No twist is taken from
    the row, because a strip crumpled on the floor flipped bones by up to 180° between keys.
  - The death clip is carried key to key (parallel transport) and baked at 60 Hz. At 30 Hz the interpolated cape
    dipped 11 cm into the floor between keys.
  - A cloth bone may turn at most 900°/s against its parent (2,400°/s in Death) as the cloth's lag. This is applied
    forwards from the first key and backwards from the last, then blended, so a clip still starts and ends on its own
    keys.
- **Mesh:** the closed 6 mm shell of `make_cape.py` (5,572 / 1,996 / 716 / 248 triangles over the four LODs, and in
  each shadow mesh). Every vertex blends the two nearest columns of its row segment. The painted cloth texture is one
  per skin.

### Why the capes are built, not reused

The search covered `assets_source` and `assets_dev`:
- The MM6 cape items (`item_6cape1-7`, `item_6nwcape`) lie folded on the ground.
- Hesper's `hh_hierarch_mantle` and `hh_harvester_mantle` are spiked red-gold demon mantles.
- `hh_kl_ashwing_cloak` is a folded item.

None is a worn plain cape, and the shape is simple, so no Meshy was used.

## T3 Xeen tiers on families in MM6–MM8 native skins

| Family | Done? | Body | Skins | Follows |
| --- | --- | --- | --- | --- |
| Harpies A–C (11520–11522) | yes | `xeen_hrp` (above) | `xhrp_a` blue-teal face and skin, brown feathered breast and bodice, slate wings; `xhrp_b` (Hag) green-grey skin, dun feathers, ash wings, grey hair; `xhrp_c` (Queen) deep blue skin, golden hair, chestnut breast, blue-slate wings | Clouds 20 (both the Harpy and the Harpy Queen rows draw it); B and C are designs |
| Barbarians A–C (11100–11102) | yes | `xeen_bar1` (remake_b's copy for Yog, rebuilt with two more channels) | `xbar_a` magenta skin, black hair, dark grey top and loincloth, navy gloves and boots; `xbar_b` teal skin, grey hair, red top, blue gloves and boots; `xbar_c` plum skin, black hair, gold top, black leather | A: Clouds 45 (the magenta barbarian). B, the Sardaj Warrior of D1's camp: Darkside 6, the Darkside barbarian, which Yog's row also draws. C: design |
| Snake men A–C (11500–11502) | yes | new `xeen_m524` (Xeen copy of MM8's serpentman) | `xsnk_a` stone grey, pale belly; `xsnk_b` dark slate; `xsnk_c` steel grey-cyan | Clouds 30: a stone-grey scaled body with cyan trim. B and C are designs |
| Wolf A, Dark Wolf | skipped | MM8 wolf `wolf_a` | – | Darkside 66 is a grey wolf, and the MM8 wolf is grey already |
| Liches A–C | skipped | `mm6_lch` | – | No Xeen picture: the names are invented. The Yak Lich draws X83, the skull (R4); the Power Lich and Skeletal Lich have their own. Kept by name |
| Eyes A–B | skipped | `mm6_bh` | – | No Xeen picture: only the Gamma Gazer (C, D28) has one, and that is N9 |
| Polter-Fool, Ghost Rider | not touched | – | – | An open question for the user (plan §8) |

The barbarian regions on `xeen_bar1`:
- 0: top, loincloth front, boot cuffs;
- 1: gloves, loincloth back, boots;
- 2 (`body_bar_hair.json`): the red hair, by hue and saturation inside boxes for the crown, the back and the side locks.
  The lips stay out.
- 3 (`body_bar_skin.json`): the skin, by hue 10–34. The gold shoulder guards (hue 40–45) stay gold.

Yog's `xbar_yog` keeps its look through fitted ramps (fit error mean 3–5, p95 13 of 255).

The `monsters.yml` rows:
- harpies, barbarians and snake men: `stand_in` became `sprites`, with the same borrowed descriptors (so
  `build_world.py` changed 0 tables), plus `model` and each tier's `skin`;
- the Bat Queen's tier: `model` and `skin`.

## Clips and clearance

- Every clip each changed binding names exists in its model. The cloth models keep every body clip and add the cloth
  channels to each, and the actor-model validation checks names.
- **Shield** (`clearance.py`, every frame at 30 Hz): body vertices inside the shield disc, not counting the carrying
  forearm and hand.
  - 0 in Standing, Walk2, Jog, Sprint, Hit, Fidget, Death and Dead.
  - Attack 0.77 s: 3 vertices, at most 2.5 cm.
- **Cloth capes** (`cloth_clearance.py`, every frame at 30 Hz of every clip; `cloth_dwa_clearance.txt`,
  `cloth_ske_clearance.txt`). A cape vertex counts as inside the body when at least 6 of its 8 nearest body vertices
  face away from it.

  | Clip | Mad Dwarf | Skeleton A |
  | --- | --- | --- |
  | Standing, Walking, Walk2 | 0 | 2.8–3.2 cm (thin ribs, under 10 vertices) |
  | Hit | 0 | 2.8 cm (was 23 cm with the rigid cape) |
  | Attack | 1.7 cm | 2.9 cm |
  | Running, Jog | 2.4 cm | 2.7–3.0 cm |
  | Run2 | 1.2 cm | – |
  | Sprint | 4.7 cm (45 vertices, the turn limit's lag) | 2.2 cm |
  | Fidget | 2.0 cm (was 25 cm) | 2.5 cm |
  | Death | 2.2 cm | 2.3 cm (was 6 cm) |
  | Dead | 2.8 cm (the cloak lying on the body) | 0 |
  | Collar band, on the shoulders by design | 0 | up to 2.7 cm |

- **Floor** (`fine_floor.py`, 240 Hz, between keys too):
  - Dwarf cloak: Death +0.7 cm, Dead +0.7 cm.
  - Skeleton cape: Death -1.1 cm at worst, for a moment as it lands; Dead +0.9 cm.
  - Helm: +0.8 cm.
- **Keys** (`seam_check.py`, `*_keys.txt`):
  - Looping clips meet their start within 1.1° (skeleton Running 0.7°).
  - The largest key-to-key turn is 35° in living clips (the turn limit at 30 Hz) and 41° per 1/60 s in Death.

**Reductions (2026-12-01):** LOD0 of `xeen_dwa1_cloaked` reduced post-install on 2026-12-01 by
`xeen_dwa1_reduce_claude`, and LOD0 of `xeen_ske_a`, `xeen_ske_helm` and `xeen_ske_shield` by `xeen_ske_reduce_claude`
(cloak/cape cut, helm and shield given LOD1-3); a rebuild from this project (`build_cloth.sh`, `make_attachment.py`)
must re-run that reduction.

## Checks (2026-12-01)

- Winding (`check_winding.py`): 0 inverted closed parts on every export.
- Installed with `tools/install_model.py --world xeen`:
  - `xeen_hrp`, `xeen_bar1`, `xeen_m524`;
  - `xeen_ske_helm`, `xeen_ske_shield`;
  - the polish pass's `xeen_ske_a` and `xeen_dwa1_cloaked`.
- The first pass's rigid `xeen_ske_cape.glb` and `xeen_dwa1_cloak.glb` were removed from `assets_source` and
  `assets_dev`: they were unbound and nothing referred to them.
- Bindings (`lock_apply.sh`, inside `output/xeen_locks/bindings.lock`, with remake_b's `make_entries.py` and
  `bind_entries.py`): 16 entries replaced, 342 descriptors on 89 models, **0 refused**.
- `build_world.py`: 0 changed; `--check` 0 differ.
- `check_actor_heights.py`: 128 ranged model rows, 0 launching above the drawn body.
- `floor_audit.py --world xeen`: 0 floor problems on every changed binding.
  - Night Bat A and the harpies are fliers (+0.3 living, corpse -0.08).
  - Barbarians A–C: walk dip -2.2, within the tolerance, as Yog's.
  - Snake men: +0.2–0.3. Skeleton A: ±0. Mad dwarves and the Clan King: ±0.0–0.2.
- In game: an XD-21 tour (`ingame_xd21.jpg`; frozen left, live right). It showed:
  - the barbarians beside Yog;
  - the Bat Queen beside the Vampire Bat and the Beholder Bat;
  - the five dwarves (A–D, the Clan King);
  - the harpies;
  - Skeleton A beside Spirit Bones and Skeleton Lord;
  - the snake men;
  - a friendly skeleton and dwarves wandering, which shows the capes from behind.

  The Bat Queen's blue face in that run came from an ordering fault in `material_skin.py`: a later rule picked up the
  texels an earlier rule had already recoloured. It was fixed (the selection is read from the original image) and the
  harpy model reinstalled before the bestiary capture.
- Offline sheets of the cloth bodies:
  - `pose_skeleton_a.png`: Standing, Walk2, Attack, Hit, Death and Dead;
  - `pose_mad_dwarf.png`: Standing, Walk2, Run2, Sprint, Attack, Fidget, Death and Dead.
- Bestiary recaptured for the 16 ids, and once more for the five dwarves after the cloak was widened. Before/after
  sheets: `before_after_*.jpg` (original | before | after).
- **Polish pass (2026-12-01, the user's request), checks:**
  - Bindings (`lock_apply.sh` with `bindings/recipe_polish.yml` and `monsters_edits_polish.yml`): the dwarves and the
    Clan King moved to `xeen_dwa1_cloaked`, and Skeleton A to `xeen_ske_a`. Actor-model validation: 342 descriptors
    on 93 models, **0 refused**. `build_world.py --check` 0 differ; `check_actor_heights.py` 0 launching above the body.
  - `floor_audit.py`: 0 problems.
    - Mad Dwarf A–D and the Clan King: walk -0.0, corpse +0.2.
    - Skeleton A: walk ±0, corpse +0.1. The first build showed "dying sinks to -14.1", the cape dipping between 30 Hz
      keys; that is why Death is baked at 60 Hz.
    - Harpies and the Bat Queen unchanged.
  - Cloth gates: see Clips and clearance.
  - XD-21 look: `ingame_xd21_polish.jpg` (the five dwarves, Skeleton A beside Spirit Bones, friendly ones wandering,
    the Bat Queen and harpies after the hairline fix).
    - The cloaks read from the front at the shoulders and sides, and the capes show from behind.
    - The tour's `actor kill` leaves loot bags, not corpses, so the corpses were checked offline (`pose_*.png`, Dead
      rows).
  - Bestiary recaptured for 11240 and 11050–11054, plus 11310 and 11520–11522 for the hairline.
    - `before_after_skeleton_mad_dwarves.jpg` is now original | first pass | after.
    - The first pass's sheet is kept as `before_after_skeleton_mad_dwarves_first_pass.jpg` (original | before the
      run | first pass).
    - The harpy and Bat Queen sheets still show the first pass. The new captures are in
      `output/xeen_site_monsters/`.

## Scripts

| Script | What |
| --- | --- |
| `water_check.py` | R12: terrain tile and height under X2's lake dragons and X7's dragon spawn points (run from the repository root) |
| `scene_lib.py` | GLB nodes in the bind pose or at a clip time, the skinned LOD0 body, attachments carried by a node, the orthographic raster |
| `pose_sheet.py` | body with attachments, bind pose and clip frames, four views, `--focus` close-ups |
| `make_attachment.py` | item → attachment on a bone (`att_ske_helm.json`, `att_ske_shield.json`): placement, recolour, `drop_boxes` |
| `make_cape.py` | the cape's surface, shell mesh and cloth texture (used by `cloth_cape.py`) |
| `cloth_cape.py` | the cloth cape in a copy of the body (`cloth_dwa.json`, `cloth_ske.json`; `cloth_*_report.json`) |
| `helm_rest.py` | the skeleton's corpse: the skull turned so the helm rests on the floor |
| `build_cloth.sh` | rebuilds both cloth bodies and runs the cloth gates |
| `cloth_clearance.py`, `fine_floor.py`, `seam_check.py` | cloth gates: the cape inside the body per frame, the lowest points between keys, loop seams and key-to-key turns |
| `clearance.py`, `floor_attach.py` | rigid attachment clearance over all frames (the shield), the lowest point of each attachment |
| `material_skin.py` | a skin's own recoloured base texture on chosen materials (hair, head skin, wing feathers), with HSV selection and keep-out boxes |
| `build_hrp.sh`, `build_bar1.sh` | rebuild `export/xeen_hrp.glb` and `export/xeen_bar1.glb` from their installed sources |
| `lock_apply.sh`, `bindings/recipe*.yml`, `bindings/monsters_edits*.yml` | the binding step under the lock (first pass; `_polish` for the cloth bodies) |
| `before_after.py` | the before/after sheets |

`xeen_m524`: `python3 ../xeen_tiers.py assets_source/worlds/mm8/models/mm8_m524.glb export/xeen_m524.glb
spec_snakemen.json`. The attachments: `python3 make_attachment.py att_ske_*.json`; the cloth bodies:
`./build_cloth.sh`, run from this folder.

## Shared tools changed

- `xeen_tiers_claude/add_region.py`:
  - **`material_prefixes`**: only atlases of materials named so get texels. Other materials get the channel empty,
    with a ramp. This keeps the harpy's body channels off its wings.
  - **An RGB mask read as RGBA**: the harpy's LOD2/3 masks have alpha 255 everywhere. They now count as having a free
    alpha channel when channel 3 is added, instead of stopping with "already used".

## Open points

- **R12 split** (above): the user's or A2/A5's call; the model work for it is about an hour.
- The cloth is baked per clip, so a clip switch the engine does not blend can show a small jump in the cape. The one-shot
  clips start and end on Standing's cloth, and loops meet their own start.
- The cloth bones twist minimally: the pleats do not follow a twisting strip.
- The Bat Queen keeps the night bats' collision height 52 (drawn about 167). Placed actors carry the height they were
  built with, so changing it needs X3's map rebuilt, as with remake_a's heights.
- The harpy hairline (polish pass): a second hair rule with a looser colour range, limited to the crown and the back of
  the head (`only_boxes`), took the brown hairline strands. A few blue specks remain on the Bat Queen's forehead.
- Snake Man A and B had no bestiary capture before this run (the sheets show "no before capture").
