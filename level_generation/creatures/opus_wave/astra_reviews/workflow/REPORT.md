# Astra review — Opus workflow

## Verdict

The Opus route improves on the previous batch through stronger motion checks, projection painting and an in-game review before installation. Keep both stops, but recover Astra’s early face review and make texture acceptance measurable before spending time on LODs. The biggest remaining risks are duplicated scripts, silent export failures and candidates tested with outdated bindings.

Reviewed **22 December 2026, 19:34–19:45 CET**, while work was continuing.

## Ranked recommendations

### 1. Validate the exported geometry immediately

**Now · Small cost.** The goblin soldier’s textured LOD0 at 19:43 contained two zero-length normals. I traced them to an isolated, reversed triangle pair in `Boot.R`, source faces 867 and 1023, vertices 689–691. Normalization with an epsilon leaves both normals zero. The game can refuse this export.

Remove that isolated pair while preserving surrounding UVs. Check every exported primitive for finite, unit-length normals, duplicate faces and accidental disconnected fragments before cooking.

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/scripts/export.py:14–23`

### 2. Use the shared colour-mask writer

**Now · Minutes.** The lizardman downsamples an RGBA mask whose alpha is zero. I reproduced both dye channels disappearing with Pillow 12.1.1. The sorcerer already corrected this independently and its regenerated mask contains both channels.

Use `region_variants.write_mask()`, preserve independent channels, refill gutters at delivery resolution and reopen the saved mask. Check expected coverage, unchanged skin, trim separation and all three native palettes after GLB export.

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_lizardman_peasant_opus/scripts/compose.py:39–51`

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/region_variants.py:131–144`

### 3. Measure projection coverage before grading

**Now · Small cost, potentially another painted view.** The pirate’s outline agreement is encouraging. Measuring the saved projection weights against its own 0.35 cutoff, I found **33.9% of cloth, 26.3% of sash and 21.0% of hand texels** weakly observed. The collar reached 58.4%. These are exposure measurements, not visible defect rates.

Keep separated garment, head and hand renders. Share the depth-closing projector. Show weak and filled texels on the posed mesh, inspect eyes and trim alignment, and add an oblique view wherever an exposed cluster needs real paint. Reject a visible material with no valid source.

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus/scripts/merge_paint.py:16–27`

### 4. Make UV and bake acceptance explicit

**Now for checks, next unfrozen mesh for layout changes · Small cost.** The four incoming characters’ body/head sets measured 65.5–73.5% atlas use, stretch p90 ≤1.245 and zero collapsed UV triangles. Good. The lizardman body nevertheless has 16.25% fragmented surface, 13.2 percentage points from the fringe alone.

Report density and fragmentation by visible region, document lining and feather exceptions, and inspect mip transitions. Resolve the four-texel Sparrow default against the eight-texel 2K repository rule by using `margin_px=4` on new 2K layouts.

Bake tangent normals against matching isolated high parts, then restrained assembled AO. Fail unexpected `NO HIGH` entries. The lizardman’s first head bake missed a part, subsequently corrected to 21/21.

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/uv_atlas.py:26–27,961`

`/home/pjasicek/github/OpenYAMM/level_generation/GAME_ASSET_MODELLING_GUIDELINES.md:81`

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_lizardman_peasant_opus/work/logs/uvbake.log:33–43`

### 5. Restore Astra’s skin-detail check

**Now · Small cost.** Grade broad skin colour across face, neck and hands while retaining at least 85% of raw fine detail on cheek, nose, temple and lower lid. Compare raw colour, graded colour, relief and lighting separately. Use masked specular, roughness by material and metallic zero.

The ragged human’s first textured close-up shows conspicuous dark upper-arm bands. Establish their source before smoothing anything. Judge faces at one metre and 60–80 pixels under two game lighting conditions.

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md:187–196`

`/home/pjasicek/github/OpenYAMM/engine/render/MODEL_RENDERING.md:18–21`

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus/review/v1_close.png

### 6. Keep the two stops and strengthen their evidence

**Now · One additional early self-review.** The previous batch caught shape problems before rigging. This wave already records three recurring face failures.

- **Before rigging**, compare the perspective head, pupils, hair and silhouette with sprite and master.
- **Stop A**, show clay turnaround, head profiles, real grips, raised arms, culled openings, attack trajectory, contact depths, gait, corpse, part budgets and donor decisions.
- **Stop B**, add texture diagnostics, every tier, forced LOD0–3, head turns, fight and installed comparison. Include unresolved defects and credits.

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/BRIEF.md:108–124`

### 7. Consolidate LOD and opening checks

**Now · Moderate shared-tool cost.** The pirate’s variant repair assumes exactly two variant-bearing primitives. The ragged human has a plain head. Apply the shared variant writer after building LOD1, then verify every intended mapping through the far rebuild. Protect fingers, weapon silhouettes, fringe and straps with explicit budgets.

The generic opening test samples only 25% and 75% of each clip in multi-clip mode. Add impact, maximum extension, raised arms and final death poses, including interpolated positions.

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus/scripts/lod_variants.py:4–7`

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus/scripts/see_through.py:19,37`

### 8. Test the actual installation contract

**Now · Small cost.** Adopt the sorcerer’s candidate approach, cooking the new body and attachments with proposed bindings. The pirate example copies installed bindings. Check every world and layer, including Rise of Baa’s nine additional rows each for m312 and m442.

The ragged human regression explicitly rejects Attack and requires the old node, Walk2 and seven clips. Give the lead exported node names, roles, durations, strides and impacts before Stop B. Preserve behavioural assertions.

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m274_opus/scripts/candidate.sh:4–6`

`/home/pjasicek/github/OpenYAMM/game/outdoor/HeadlessOutdoorDiagnostics.cpp:13721–13738`

### 9. Stop copying infrastructure

**Now and next wave · Moderate one-time cost.** I counted 13 native-sheet scripts, 12 shot scripts, 11 strip scripts and ten opening-test scripts, seven identical. Share these, projection, bake validation and candidate cooking. Keep modelling, rig fitting and art direction local.

Ten distinct Sparrow jobs consumed about 54 worker-minutes. Use quick trials, freeze once and cache unchanged sets. Share the server runner, honour six threads, retry locally only on exit 75 and collect each background check’s exit status individually.

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus/work/logs/uv_Body.log:101–105`

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/scripts/gates3.sh:6–9`

## Per character

| Character | Priority |
|---|---|
| MM8 pirate | Revisit documented foot sliding and sash penetration. |
| MM7 goblin soldier | Remove boot fragment and reconcile conflicting stride records. |
| MM7 sorcerer | Strong new paint. Confirm staff contact and separate cast timing. |
| MM8 ragged human | Diagnose arm bands and update regression contract. |
| MM8 lizardman | Fix dye resizing and verify distant fringe. |
| MM7 goblin woman | Preserve striped sash, check sickle clearance and layer bindings. |
| MM7 Moon cleric | Retain gold rays, crescent silhouette and readable casting hand. |
| MM8 dark elf man | Separate white lapels from dyed vest and verify dagger release. |
| MM8 dark elf woman | Check bodice lacing and slit during death. |
| MM7 dwarf woman | Preserve apron, scissors and striped sleeves across layers. |
| MM8 vampire woman | Preserve silver embroidery and hand-at-hip clearance. |
| MM6 lich | Investigate dark lower cuirass patch and recover bat emblem. |
| MM7 dwarven soldier | Protect beard braids and check shared axe bindings. |
| MM6 archer | Verify string-hand release and quiver clearance. |
| MM7 swordsman | Keep as material and follow-through reference. |

## What must stay

Sprite-first judgement, separate head textures, frozen UVs, native tier ramps, real weapon meshes, full-size hand films, trajectories, candidate game shots and lead-controlled installation. The pirate’s improved cloth and m406’s differentiated steel, mail and tabard demonstrate the value of material-specific treatment.

## Where I disagree

Choose motion before detailed modelling, then audition it again on the fitted body. Standing endpoints apply to returning one-shots. Locomotion needs continuous loops. Bind cuts at aimed peak speed, thrusts at contact, projectiles and spells at release.

The brief should explicitly supersede the older mandatory Meshy route, blanket specular-off guidance and worker-owned regression builds. Require every available LOD at each stop. Far LODs do not yet exist at Stop A.

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md:31,182–189`

## Proposed checklist

1. Inspect sprites, masters, installed shots, bindings and regressions.
2. Audition motion with a proxy. Model and review head, hands and silhouette.
3. Rig, film, measure contacts, gait, openings and death. **Stop A.**
4. Validate geometry, unwrap, measure, freeze and verify bakes.
5. Project, inspect coverage, grade, verify skin and saved tier masks.
6. Build and validate every LOD. Cook proposed bindings and props. **Stop B.**
7. After approval, coordinate an installation window, lock shared edits, reread and back up sources and rows, check winding, install through `install_model.py`, atomically bind and reshoot.
8. Validate all worlds. Lead builds once, runs affected cases and the full actor suite, then records results.

**Review limits:** Read-only inspection of saved pictures, scripts, logs and geometry. No fresh Blender or game runs. The active exports may have changed since inspection.