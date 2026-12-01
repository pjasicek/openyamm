# Xeen Evil Archer (Evil Archer / Evil Ranger / Elite Ranger), N1, 2026-12-01

N1 of [MODEL_REMAKE_PLAN.md](../../../devdocs/xeen/MODEL_REMAKE_PLAN.md) §2, agent `xn-archer`
([brief](../xeen_model_audit_20261130/REMAKE_BRIEF.md)). A new human male bowman for the Evil rangers A–C (monsters
11130–11132, descriptors `Xeen Ranger A/B/C`), which wore MM6's female archer (`xeen_arc1`) until now. Barbarian
Archer D/E (`Xeen Barbarian D/E`) stay on `xeen_arc1` (Xeen's barbarians are women); their rows are untouched.

Route: [humanoid playbook](../CLAUDE_HUMANOID_NPC_PLAYBOOK.md) default route with the archer chain of
`mm7_m154_claude/` (MM7 Archer: bow in the right fist, mirrored Mixamo draw, bow/string/arrow bones) and the texture
route of `xeen_sorc_claude/` (one 4K paint on our PartUV layout giving a 1K body set and a 1K head set, region tiers).
Technical completion; **no user artistic review yet**. Polish pass (same day, coordinator): long cape on B/C,
bow clearance, hand twist smoothing, bowstring visibility and the shot's follow-through (sections below).

## Deliverables

| Item | Value |
|---|---|
| Body | `assets_source/worlds/xeen/models/xeen_archer.glb` (= `export/xeen_archer.glb`: LOD ladder r25_12, `floor_fix.py --raise Death`) |
| Attachments | `xeen_archer_bow.glb` (node `Bow`), `xeen_archer_arrow.glb` (node `Arrow`, scale 0 = hidden); tiers B and C only: `xeen_archer_hood.glb` (node `Hood`), `xeen_archer_capetop.glb` (node `CapeTop`), `xeen_archer_capelow.glb` (node `CapeLow`) |
| Binding | `integration/actors.yml`, merged by `integration/bind_archer.py` (targeted edit of `actors.yml` and the `evil_rangers` family of `source/monsters.yml`, under `bindings.lock`) |
| Triangles | body LOD0/1/2/3 **11,868 / 5,974 / 2,964 / 1,483** (+ shadow LODs); bow 972/486/174/58, arrow 378/189/67/24, hood 1,568/724/268/80, cape top 1,896/1,390/648/202, cape low 2,396/756/124/54; the bowstring (192) is copied into every colour LOD (`string_lods.py`). Smart Topology 15.5k -> 11.7k after weighting (head and hands protected) |
| Skeleton | 52 `B_*` bones from the humanoid set + forearm/upper-arm twist bones + `Bow`, `StringNock`, `Arrow`, `Hood`, `Socket_Arrow_Release` |
| Height / scale | 1.80 m; scale **100** units/m -> 180 units (descriptor height 161; the arc1 drew 181) |
| Textures | body 1K + head 1K sets (colour, normal, ORM: R baked AO, G roughness, B 0), merged at runtime (2080x1024); 1K RGBA region mask (R capelet, G jerkin, B breeches) |
| Meshy credits | **30 of 45**: Smart Topology 5 + 5, auto-rig 5 + 5, retexture 10 (below) |

## Model

- **HD masters** (`references_hd/`, Codex, from X43 only: `native/sheet_standing_front.png`, `sheet_attack.png`):
  short dark curly hair, tan suede capelet with a standing collar and a square-dagged hem, darker mottled leather
  jerkin with the teal hem band of the sprite, belt, bare arms with leather bracers, black breeches, bare shins, cuffed
  ankle boots, and a quiver on his back (the sprite hides his back) with its strap over the left shoulder. `bow.png`:
  a plain longbow and one arrow. Gated against the native frames; the primary's alpha hardened (raw kept as
  `00_three_quarter_raw.png`). Shas in `creature_3d_progress.json`.
- **Smart Topology v1** (3/4 master, 5 cr) and its **rig v1** (5 cr) were dropped: the hands came back with a thumb and
  **three** fingers, and the head was turned about 40° to his left against the body (`scripts/head_yaw*.py`). A
  re-roll from the **front master** (`smart_topology_v2b`, 5 cr; `v2` was refused at 0 cr for a 20k polycount) gave
  five-fingered hands and a straight head. Parts (`scripts/step1_clean.py`): torso shell with the bare arms, head,
  legs, hair, hands, capelet, boots, quiver and 16 arrows, strap, eyes, buckle; one stray triangle dropped.
- **Rig** (`scripts/rebuild.sh` STAGE=rig): source-frame rig, Meshy joints for shoulders, elbows, wrists and ankles
  (`compose_joints.py`, `WRIST/ELBOW/ANKLE_FROM=meshy`; the ring fit was fooled by the bracers and boot cuffs), fingers
  by connectivity on the hand shells (5 per hand), frame error 0.
- **Weights** (`weights_fix.py`, garments in `garments.py`): skin = Meshy weights with the shoulder fade and the jaw
  rule; the jerkin skirt below the belt on the strip rule (pelvis -> thighs); the bare arms, which are part of the
  torso shell, are kept out of both torso rules (they first took the hanging wrists onto the pelvis); capelet = the
  playbook's mantle rule (skin copy, legs to the pelvis, arm share <= 0.25); hair and eyes rigid on the head;
  quiver and arrows rigid on `B_Spine2`; strap copies the skin without arm weight; buckle rigid.
- **Bow, string, arrow** (`make_bow.py` from `bow.png`, 1.46 m longbow, 23 cm brace; 0.78 m arrow): m154's
  `bow_tracks.py` (bow on the solved right fist, string nock and the arrow bone keyed per frame; the string is a
  6-sided tube in the body mesh sampling a pale fletching texel).

## Hood (the choice the task asked for)

Tier B's sprite (X35) is a figure in a purple hood; tier A (X43) is bare-headed. The hood is a **rigid attachment on
the bone `Hood`** (child of `B_Head`), bound only on `Xeen Ranger B` and `C`, so A shows his hair and B/C wear the
hood. It was built without Meshy (`scripts/make_hood.py`): a shell round the head whose radius per direction is the
outermost head/neck/hair surface plus 1.6 cm, a face opening from brow to under the chin, a soft back point, and a
drape that ends outside the capelet collar (so a head turn slides it over the collar), solidified to 7 mm cloth. Its
UVs sit in the largest capelet island of the body atlas and it uses the body material, so it takes the **capelet
region's tier colour** (B purple, C near-black violet) through the same variants. The capelet itself is part of the
body and is tiered with it (A tan suede, B purple, C dark). Hood and capelet together read as X35's hood and cape.

## Cape (polish pass, 2026-12-01)

X35's Evil Ranger wears a long purple cape to the knees. It is two rigid attachments shown on B and C only, built
without Meshy from the archer's own rest body (`scripts/make_cape.py`, `cape_tracks.py`, `compose_cape.py`):
- **CapeTop** (on bone `CapeTop`, child of `B_Spine2`, no keys): from just under the capelet's dagged hem down to 7 cm
  below the hinge, round the back within ±52° of straight behind, hanging straight from the shoulder blades. Where the
  quiver lies on the back the cloth is pressed in under it (softly, no crease) and never into the back, so **the
  quiver stays on top**; the draw hand reaches the arrow tops above the capelet and never meets the cape.
- **CapeLow** (on bone `CapeLow`, child of `B_Pelvis`, hinge just below the quiver's bottom): to the knees, hanging
  from the buttocks with a 5 cm flare back and 40 % wider at the hem so it shows beside the legs. Per frame it swings
  back by the least angle that keeps the legs, boots and skirt 6 mm inside it, then a simple lag (rises at once, falls
  back 3°/frame, smoothed) plus a trail of 12° when running and 3° when walking. In the death fall the swing may also
  go forward and is chosen to keep the cape out of the floor, so the corpse lies on it.
  Swings: Standing/Attack/AttackRanged/Hit/Fidget 0°, Walking 3–21°, Running 13–52°, Death -6–79°.
- Colour: its own material `Cape_A` (a mirror-tiled crop of clean capelet suede, 512 px, the strap's painted shadow
  kept out) with the capelet's tier ramps: purple on B, near-black violet on C.
- Clearance (`work/cape_tracks.json`): no arm chain crosses either piece in any clip (arms swung back pass behind the
  side edges); the legs never cross the lower piece; the hips push up to 2.6 cm (Running) / 3.2 cm (Hit) / 10 cm
  (Fidget) through the bottom 7 cm of the top piece where it overlaps the lower piece; the bow's lower limb crosses the
  cape by up to 5.4 cm in Walking, 7.7 cm in Fidget, 5.3 cm in the fall. The seam between the pieces opens visibly in
  the Hit (chest and hips twist apart for a few frames). Renders: `review/cape_b_sheet.png`,
  `review/cape_close_sheet.png`, `review/cape_death_sheet.png`.
- Colour check (coordinator, 2026-12-01): an early `cape_b_sheet.png` showed tan capes with dark zigzags on B. That
  sheet predated two fixes: the first cape texture tiled a crop that held the strap's painted shadow (the zigzag;
  `compose_archer.py` now picks clean suede only), and the review bake (`review_tiers.py`) resized the cape's mask with
  alpha premultiplied, so its tier bake was a no-op (now NEAREST). The installed cape GLBs carry `xarch_a/b/c`
  variants with the capelet ramps on every primitive, and the engine gives attachments the actor's skin (as for the
  hood). In game, XD-21, B and C side by side from four sides (`review/tour_xd21_cape.yml`):
  `review/ingame_keep/xd21_cape_bc_behind.png`, `xd21_cape_bc_four_sides.png`, `xd21_cape_b_walking_away.png`:
  B purple, C near-black violet, no seam pattern.

## Tiers (one shared set, three regions; `scripts/tier_ramps_archer.py`, `textures/archer_ramps.json`)

| Skin | Row | Capelet + hood | Jerkin | Breeches |
|---|---|---|---|---|
| `xarch_a` | Evil Archer (X43, native) | tan suede (paint) | mottled brown leather (paint) | black (paint) |
| `xarch_b` | Evil Ranger (X35, native colours) | purple #6c18a8 | teal #2c6d78 | magenta #902090 |
| `xarch_c` | Elite Ranger (design: "darker than B") | near-black violet #2a1a36 | charcoal #2b2f33 | black #141218 |

A is the ramp fitted to the paint (mean error 1.6–1.7 of 255). B's colours are about 1.3x the X35 sprite's means.
Skin, boots, belt, strap, quiver, bracers, the teal hem band and the head set keep their paint in every tier.

## Clips (30 fps; binding events in `integration/actors.yml`)

| Clip | Source | Notes |
|---|---|---|
| Standing (3.0 s) | Mixamo Standard Idle | bow held low across the body in the right fist (as X43) |
| Walking (1.0 s) | Mixamo Walk | stride **1.792 m** (`stride.py`); `walk_bob.py` |
| Running (0.73 s) | Mixamo Standard Run + `run_fit.py` | stride **1.583 m** |
| Attack (1.67 s, melee) | Mixamo Sword And Shield Slash (2), planted + 20 % of its step | the bow swung like a club; **impact 0.817 s** (fastest bow-tip motion while it points at the target) |
| AttackRanged (1.57 s) | Mixamo Standing Draw Arrow + Standing Aim Recoil, **mirrored** (bow right, draw left as X43), side-on stance (`bow_stance.py`) | arrow taken from the quiver (0.43 s), nocked (0.67 s), drawn to the cheek, **released at 1.167 s** from `Socket_Arrow_Release` (1.47 m up, 0.93 m ahead at release = 147 units at scale 100); since the polish pass only 12 frames of the recoil are kept before the blend back to Standing (holding the empty bow up for 0.7 s read as aiming without an arrow) |
| Hit (0.5 s) | set Unarmed get-hit F1 | blends 0.2 / 0.2 s |
| Death / Dead | Mixamo Falling Back Death (travel halved) / last pose held | arrow hidden; `floor_fix.py --raise Death` on the export (dipped 12 cm at 27 keys) |
| Fidget (2.37 s) | Mixamo Sword And Shield Power Up, planted | |

The current rows' bindings used `Attack` for both melee and ranged (impact 0.8 s, arc1's clip). The new binding keeps
the role names and splits them: `attack_melee: Attack`, `attack_ranged: AttackRanged`, `cast: AttackRanged`; the
engine fits each wind-up to the native action time.

## Gates (`review/gates_final.txt`, final `work/rig_v5.blend`, after the polish pass)

- **Wrist swing** <= 58° in every clip except Fidget R 63° (frame 53: the second bow-clearance pass turns the bow fist)
  and Attack R 58°. **Hand twist steps** <= 15° in every clip except Death R 25° (`twist_smooth.py`; before the pass:
  AttackRanged L 46° at frame 16, where the draw hand turns the arrow out of the quiver, Death L 31°, Attack R 32°).
- **G4 arm stretch** p99 <= 1.97 (AttackRanged R at full draw; max 2.95), <= 1.68 elsewhere.
- **G5 hand stretch** max 3.37x (left, the draw hand) / 1.76x (right, the bow fist); limit ~4.5x.
- **G6 contacts** (half frames): Walking, AttackRanged (apart from the draw hand reaching into the quiver), Hit clean.
  The bow is clear in the melee blow (it went 5 cm through the body between two keys; `sword_clear.py` now also tests
  half frames, `SUB=0,0.5`, and runs a second pass); in Fidget its lower limb still grazes 4.2 cm at one half frame
  (48.5) of the arms-out battle cry (clearing it further pushes the wrist past the gate). Hand and bow lie in the body in
  the Death fall (as m154 and the fighters). The right fist "6 cm inside the skirt" in Standing is a false positive of
  the open hem: the flagged thumb vertex is 6 cm *below and outside* the jerkin's hem, behind its inner face
  (`review/` clay close-ups); nothing to clear.
- **Soles**: Standing -0.6 cm, Walking -0.9..+0.9, Attack/AttackRanged/Fidget within ±1 cm; Hit lifts 1.1 cm for 2 frames.
- **Floor audit** (installed, `--match 'Xeen Ranger*'`): stand -0.6, walk -0.9..+0.9, living -2.2, corpse +0.07 units,
  0 problems.
- **Texture quality** before the paint (`scripts/uv_gate.py`, PartUV + seam pass + sparrow, no fallback): body atlas
  **76.4 %**, spread 1.13, fragments 0.0 %, stretch p90 1.21; head atlas **75.3 %**, spread 1.18, fragments 0.8 %,
  stretch p90 1.20. (The painted pre-split export measures the body set with the hood's re-used capelet texels too.)
- **LODs**: playbook ladder r25_12 accepted, `verify_far_only.py` OK; the bowstring copied into LOD1-3
  (`string_lods.py`: the builders had reduced it to nothing). Winding: 0 inverted parts on the body and all five
  attachments.
- **Bindings**: `--headless-validate-actor-models` 342 descriptors on 93 models, 0 refused;
  `check_actor_heights.py` 11130–11132 ok (socket); `build_world.py --check` 0 differ.

## Shot check (X2 report, 2026-12-01)

The X2 map check saw the archer pull an arrow, then aim with no arrow and no string, and no arrow in flight. Findings
on the polished install (`review/tour_x2_shot.yml` at the X2 camp, `review/ingame_keep/x2_shot_sequence.png`,
`x2_shot_sheet.png`, `xd21_tiers_cape.png`):
- **Bowstring**: the 1.1 mm tube was sub-pixel at play distance and the LOD builders had removed it from LOD1-3 (0
  string vertices), which the game draws from a few metres. Now 3 mm and copied into every colour LOD: it shows in
  Standing, walking and while nocking.
- **Arrow attachment**: on the bow from the nock (0.67 s) to the release (1.167 s; node scale keys checked in the
  installed GLB), visible in hand and on the string. At full draw aimed straight at the party the bow, string and arrow
  are seen end-on, so the string lies behind the limb and the arrow is a point: that is the view, not a missing part.
- **"Aiming with no arrow"**: after the release the clip held the empty bow up in the recoil pose for 0.7 s; the
  follow-through is now cut to 12 frames before the blend back to Standing (AttackRanged 1.87 -> 1.57 s, release time
  unchanged).
- **Missile**: a streak leaves the bow at the release frame from `Socket_Arrow_Release` (frame 08 of the sequence).

## Review

- Textured renders (`scripts/review_render.py`, attachments placed by the skin's rest node frames, tiers baked by
  `scripts/review_tiers.py`): `review/r1_a_sheet.png` (A: Standing, draw, full draw, melee), `review/r1_bc_sheet.png`
  (B and C with the hood), `review/hood_b_close.png`, `review/r2_sheet.png` (release follow-through, death).
  `review/tiers_v1.png`: the three skins and the region mask from four sides.
- In game (XD-21, `build-xeen`, `review/tour_xd21.yml`, `tour_xd21_v2.yml`): A, B and C side by side, walking,
  dying; a hostile Elite Ranger drawing, at full draw and loosing an arrow (`review/ingame_keep/`,
  `review/ingame_sheet_*.png`). The melee clip was not caught in game (archers keep their distance); it is in the renders.
- Bestiary: `output/xeen_site_monsters/11130-11132.png` recaptured; before/after sheet **`review/before_after.jpg`**
  (original sprite, the old `xeen_arc1` capture, the new capture).

## Replay

```sh
P=level_generation/creatures/xeen_archer_claude   # token in output/xn-archer/token while the lease is held
# one-off: make_cape.py on work/rig_v5.blend (rest body); examine_parts.py (HEIGHT=1.8, st_v2), export_clean.py -> requests/rig_v2.json, meshy_joints.py, fit_joints.py,
#          source_rest.py + proportions.py source (Unarmed.glb), grip_from_source.py (Armed.glb ArmedIdle:8),
#          python3 make_bow.py then Blender make_bow.py
STAGE=rig $P/scripts/rebuild.sh
STAGE=anim DEATH_UNTIL=12 $P/scripts/rebuild.sh        # twice on a fresh project (the second pass uses the solved grip)
$P/scripts/gates.sh > $P/review/gates_final.txt
# textures (once, layout locked): uv_archer.py -> uv_gate.py + texture_quality.py -> requests/retexture_v1.json;
#          dump_uv_sets.py, bake_ao_archer.py
$P/scripts/build_runtime.sh        # compose, grade, ramps, gutter fill, hood, cape, export, LODs, skins, splits, merge
$P/scripts/finish_install.sh       # LOD ladder (delete lodrepair/work/xeen_archer first), string_lods.py, floor_fix,
                                   # winding, install of the body and its five attachments
flock output/xeen_locks/bindings.lock python3 $P/integration/bind_archer.py   # then build_world.py and the validation
```

Blender steps go through `scripts/step.sh` (lease + `output/xeen_model_remake/heavyslot.sh 16`).

## Known limits / open

- No user artistic review. B's colours follow X35; C's are a design choice.
- The cape is two rigid pieces (no cloth bend): it reads as a stiff panel when it swings out running (up to 52°) and
  in the fall; the seam between the chest-carried top and the hip-carried lower piece opens for a few frames in the Hit;
  the hips push up to 10 cm through the top piece's overlap strip in the Fidget's arched back; the bow's lower limb
  crosses the cape by 5–8 cm in Walking, Fidget and the fall. It covers the back only (±52°), so from straight ahead
  only the flared hem beside the legs shows.
- The hood is rigid on the head (no cloth motion); with the head thrown back (Fidget) its front drape lifts off the
  collar. 39 points of its inner 7 mm surface sit inside the nape skin at rest (not visible outside).
- Fidget: the bow's lower limb grazes the body 4.2 cm at one half frame; the bow fist's wrist swings 63° (gate 60) at
  frame 53.
- Run stride (1.58 m) is shorter than the walk stride (1.79 m): measured, as the clips cover the ground.
- The melee clip was checked in renders, not in game.

LOD0 reduced post-install on 2026-12-01 by `xeen_archer_reduce_claude` (body, capetop, capelow, hood); a rebuild from this project must re-run that reduction.
