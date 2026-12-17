# Rise of Baa monster assets: orchestrator brief (2026-12-10)

You orchestrate this job end to end, with **up to eight subagents** (lanes, §6). The job is every 3D asset that the
Rise of Baa layer needs for its monsters: new models, variants, retextures, colour tiers, props, clips, and the
engine copies of bases from other worlds. This file is the whole job. Read it fully, then the documents in §2.

## 1. What the user asked, and what is settled

- 2026-12-08: rebuild Heroes of the Nexus's "Rise of Baa" natively in OpenYAMM, **3D only** (no billboards). Maestro,
  the mod's artist, agreed the same day that his art can be used or built on. See
  [devdocs/hotn/README.md](../../../devdocs/hotn/README.md), "Rights".
- 2026-12-10: "which NEW models we need, and which existing models just reuse and maybe new skins or tints: we need
  this pinned down in a table". The table is pinned in [MODELS_3D.md](../../../devdocs/hotn/MODELS_3D.md), "Rise of Baa
  families".
  - **That table is the work list.** §5 below repeats it, adding each family's sources, base files, route and outputs.
  - Do not re-decide a family's kind (N, V, R, T or X) unless its gate fails. In that case record why in the ledger
    and take the next kind up (T → R → V → N).
- 2026-12-10: "create an end-to-end doc for an Opus orchestrator to create ALL the assets needed for the Rise of Baa,
  including links to original assets for image generation of the Meshy masters, referencing the latest best 3D
  pipeline, with up to 8 subagents." This file is that doc.

**The quality bar** is MM9's models, textures, rigs and clips, the same bar as the
[2026-12-02 rework](../rework_20261202/ORCHESTRATOR.md). It is not "close enough to the sprite". Within that bar the
look is Maestro's: identity, colours, outfits and props come from his frames.

## 2. Read first, in this order

1. `AGENTS.md` and `CLAUDE.md` (the creature rules at the end), then
   [Asset generation](../../../devdocs/agents/ASSET_GENERATION.md).
2. [Model batch orchestration](../MODEL_BATCH_ORCHESTRATION.md). It covers workers, leases, spending, reduction,
   acceptance and install. This brief assumes it and does not repeat it.
3. [The 2026-12-02 rework orchestrator](../rework_20261202/ORCHESTRATOR.md) (§4 rules, §5 stream A route and targets,
   §7 worker brief template) and its [handoff](../rework_20261202/HANDOFF.md). They hold the newest experience with
   donor rigs, including what the user kept and what they reverted.
4. The production playbooks. Each lane reads the ones its families need:
   - [HD master references](../CLAUDE_HD_MASTER_REFERENCES.md): step 0, five Codex masters, the gate before Meshy;
   - [Humanoid NPC playbook](../CLAUDE_HUMANOID_NPC_PLAYBOOK.md), including its quick start and its "Arm and hand
     gate";
   - [Non-humanoid playbook](../CLAUDE_QUADRUPED_PLAYBOOK.md): the flyer, floating-head, winged-biped, multi-head
     and effect-body sections;
   - [Creature textures](../CLAUDE_CREATURE_TEXTURES.md): one shared set, region mask, palette ramps, the 1K head set,
     emission;
   - [Texture quality pass](../claude_shared/TEXTURE_QUALITY_PASS.md) §0: the default since 2026-11-12, with
     `uv_atlas.py` (PartUV, seam pass, sparrow), the 4K paint downsampled once, a gentle grade, `gutter_fill.py` last
     and the `texture_quality.py` gate;
   - [Modelling guidelines](../../GAME_ASSET_MODELLING_GUIDELINES.md),
     [LOD playbook](../LOD_PLAYBOOK.md), [retopology and reduction](../RETOPOLOGY_PLAYBOOK.md);
   - the MM9 routes for donor rigs: [MM9_HUMANOID_BRIEF.md](../claude_shared/MM9_HUMANOID_BRIEF.md),
     [MM9_ANIMAL_BRIEF.md](../claude_shared/MM9_ANIMAL_BRIEF.md);
   - [Xeen colour tiers on reused models](../xeen_tiers_claude/README.md): the T route and `add_region.py`;
   - `.agents/skills/creature-to-3d/SKILL.md`: scope, spending and resume rules;
   - [anim_library/README.md](../../../anim_library/README.md): check it before buying any clip.
5. [devdocs/hotn/MODELS_3D.md](../../../devdocs/hotn/MODELS_3D.md) and
   [RISE_OF_BAA.md](../../../devdocs/hotn/RISE_OF_BAA.md): the layer's design, the family list and where models live.
6. [Creature review](../../../tools/CREATURE_REVIEW.md): viewer shots and `check`.

## 3. Sources: where the original art is

### Maestro's frames (the identity authority)

The mod install is in `reference/hotn_mods/rise_of_baa_2.0/Rise_of_Baa_v2_0/`. It is git-ignored, and its README
covers the rights. Maestro's monster frames are pre-rendered 3D figures:
- about 140–420 px tall;
- five views (0 front, 1 three-quarter front, 2 side, 3 three-quarter back, 4 back);
- full animation sets: stand, walk, attack, shoot, stun, die, dead, fidget.

**Extract them with** `scripts/extract_native.py` in this folder. With no arguments it extracts every Rise of Baa set;
`--set xm1023 …` extracts only those sets. Output goes to `native/<set>/` here:

| File | Use |
|---|---|
| `standing_views.png` | the five views of the first standing frame, side by side: **the main Codex input** |
| `stand/<frame><view>.png` | every frame, every view, transparent background (palette index 0) |
| `attack_front.png` | view 0 of every attack frame: the attack's motion, the prop and the contact pose |
| `walk/`, `die/`, `fidget/`, … | gait, death and idle references for clip choice and timing |
| `info.json` | the monster rows of the set (ids, names), MonList tints, palette ids and frame counts |

The extraction ran on 2026-12-10 (`native_extract.log`, plus `--set xm1002w`): 166 sets, about 1.7 GB, git-ignored
with the rest of the large files. Run the script again to rebuild it.

Mod tables, for reference only (never copied):
- `Data/Tables/MonList.txt` maps each monster to its frame groups, sounds, height and radius;
- `DataFiles/MONSTERS.txt` holds the stats;
- the bestiary contact sheets are `reference/hotn_mods/analysis/rob_bestiary/sheet_01`–`07.png`, with
  `rob_monsters.tsv` and `rob_sprite_sets.tsv`.

**Rule: the frames are Codex inputs only.** Never send them to Meshy, nor any enlargement of them (CLAUDE.md, the HD
master rule). Only gated Codex masters go to Meshy.

### Maestro's HD stills (when they come)

[MAESTRO_REQUEST.md](../../../devdocs/hotn/MAESTRO_REQUEST.md) asks Maestro for high-resolution renders, the wave 1 new
models and the Baa livery families first.
- What he sends is stored as delivered under `assets_source/hotn/maestro/<date>/`, with its `README.md`
  (MAESTRO_REQUEST.md, "When the art arrives"). Never edit the originals. Record in the ledger which family each
  still serves.
- From then on they replace the extracted frames as Codex's authority input for that family.
- **Meshy still gets only the Codex masters.** Those masters carry the A-pose, the even studio light, the transparent
  background and five consistent views; Maestro's renders carry scene lighting and his own pose.
- Do not wait for the stills. Work from the extracted frames, which are clean, five-view renders. Where a still
  arrives later, redo a family's masters only when the gate in §4.1 showed a gap that the still fixes.

### Our installed bases (the shape authority for V, R and T)

The model the game runs is `assets_source/worlds/<world>/models/<stem>.glb`. Every base in §5 exists there (checked
2026-12-10).
- Its masters are in the project that produced it: `level_generation/creatures/<stem>_*/references_hd/`.
- **Several bases were rebuilt by the 2026-12-02 rework.** Take the masters and scripts of the project whose export
  matches the installed GLB by sha256, never simply the oldest `<stem>_claude/`. The rework `LEDGER.md` says which
  project that is.
- `mm7_m461` shares its layout with `mm8_m480`, so its masters are in the `mm8_m480` project.

## 4. Routes by kind

The routes below are the shared playbooks applied to this job. Where a playbook and this section disagree, the
playbook wins; record the disagreement in the ledger.

### 4.1 Masters for every N, V and R family (Codex image generation, 0 Meshy credits)

Follow [HD master references](../CLAUDE_HD_MASTER_REFERENCES.md) exactly: five masters, `CODEX_BRIEF.md`,
`codex exec` with `-c model_reasoning_effort=medium`, run through `claude_shared/codex_slot.sh`. Inputs per kind:

| Kind | Input 1 (authority) | Input 2 | Input 3 |
|---|---|---|---|
| N new model | `native/<set>/standing_views.png` (each tier's set if the tiers differ in outfit) | `attack_front.png` (the prop and the stance) | — |
| V variant | the family's `standing_views.png` | the base's selected `00_three_quarter.png`, labelled "body shape and pose: keep" | for the new parts, the frames that show them best (wings: view 2 and view 4) |
| R retexture | the family's `standing_views.png` | **the base's own five masters, labelled "the exact body, pose and silhouette: keep; repaint only"** | `attack_front.png` when a prop is added |

- **For R, the masters must fit the base mesh.** A retexture projects the masters onto the base's geometry. A master
  whose shoulders or hem sit elsewhere paints in the wrong place.
- Ask Codex for the base's pose and proportions, with Maestro's outfit, colours, face and materials.
- Gate the masters at the same scale beside the base's masters, and also beside Maestro's frames.
- **Tiers.** Where a family's A/B/C sets differ only in colour, generate masters for tier A alone; B and C become ramps
  (§4.5).
  - Where they differ in outfit (helmet, hood, cloak, antlers), generate masters for each differing tier, and keep the
    tier-A body.
  - A differing tier is either a separate paint on the same mesh, or a part in its own region that the other tiers
    hide (the cloak on the Master Assassin). Choose per family and record the reason (CLAUDE_CREATURE_TEXTURES.md:
    "Bake a separate base colour for a tier only when it differs in pattern or detail").
- Large faces (N1–N4, the Archdevil, the Archpriest) also get the head turnaround (front, three-quarter, profile,
  back), generated from the accepted body masters.

**Gate before Meshy** (HD master doc, "Gate before Meshy"):
- identity and palette against Maestro;
- counts of horns, digits and wing segments;
- the same pose in all five views;
- left and right sides correct;
- true alpha and the right canvas.

The orchestrator reads every selected master sheet before any paid job. Record the selected sha256 values in the
project's `creature_3d_progress.json`.

**Three reviewers per master set (user, 2026-12-10):** "use the assets, lower res than Maestro's HD renders, as a
baseline and imagegen them to reference images for Meshy; you can use 3 subagents for each to gauge its quality before
submission". Before a family's first Meshy job, three fresh reviewer subagents (outside the eight lanes) each judge
its selected masters against Maestro's frames on the gate list above, without seeing each other's verdict or the
orchestrator's. A master set goes to Meshy only when at least two pass it and no reviewer finds a hard fault (wrong
count, wrong side, wrong identity, cropping, bad alpha); a failed view is regenerated once with the reviewers'
correction and reviewed again. Verdicts go to `<project>/references_hd/reviews/r<1-3>.md`, the outcome to the ledger.
At most two reviewer rounds per set (the user's Codex cost rule); after a failed second round the masters lane makes
one targeted fix pass and the orchestrator checks it at full size. Lessons from the first sets: for R and V bodies, ask
Codex for edits of the base masters from the start (it drifts off the outline otherwise); conform by elastic warp and
texture copy, never flat fills; mask the back part with part-shaped masks; parts drawn alone are placed in 3D by
crown/brim/foot landmarks, not by pasting them onto the body views.

### 4.2 N: new models

The full creature-to-3d production:
1. masters (4.1);
2. Meshy Smart Topology from `00_three_quarter.png`;
3. clean-up (no detached parts, closed soles, a face without holes);
4. a rig;
5. clips;
6. UVs and the paint (4.6);
7. tiers (4.5);
8. LODs;
9. runtime build;
10. gates;
11. install (4.8).

**Rig and clips: two candidate routes. Pick per model at the pilot, and record the reason.**
- **Donor rig (default for humanoids).** This is the rework's stream A route: an MM9 or LoMM skeleton of the same
  kind of body, joints moved to the new proportions, grafted MPFB five-finger hands (`graft_hands.py`), a head set,
  and the donor's clips mapped through `clips_mm9.py`. Native timings come from Maestro's frame counts in `info.json`.
  - The MM9 Dragon's clips are excluded (user, 2026-11-11).
  - The lesson from the rework: the donor route wins where the donor is the same kind of body.
- **Source-frame rig with library clips.** This is the humanoid playbook's default route (`mm6_bar1_claude/`, gates
  G1–G7), with clips from `anim_library/` and Mixamo.
  - Attack, cast and death come from library clips, never procedural ones.
  - Running is a real run (Mixamo "Standard Run").

| # | Model | Body | Donor candidates | Reference projects | Lessons that apply |
|---|---|---|---|---|---|
| N1 | Baa devil (`xm1023`) | muscular humanoid, horns, loincloth, a burning whip in the right hand (coiled when standing; corrected 2026-12-10 from "rings in both hands") | MM9 GREATERDEMON, STAGE2DEMON (`mm9_greaterdemon_claude`, `mm9_stage1demon_claude`); or the source-frame route | `mm7_m178_rework_codex` (installed devil rework), `mm6_bar1_claude` | the whip is a held prop with a socket, a bone chain for its lash and emission (CLAUDE_CREATURE_TEXTURES.md, "Emission"); one mesh for four families (§5), so its rig must take the Archdevil's armour and the Magog King's tail |
| N2 | Horned Demon (`xm1022`) | goat head, digitigrade furry goat legs, burning chest | MM9 GEZZAMPT (digitigrade) | `mm9_gezzampt_claude`, `mm7_m178_rework_codex` (digitigrade gait) | fur by paint and normal, not cards; chest glow by emission |
| N3 | Archpriest of Baa (`xm1003`) | woman in a white gown, huge gilded wings | MM9 EBORA (winged, Castspell); PEASANTFEMALE for the body | `mm6_pfem_claude` (cloth skirt), `mm9_ebora_claude`, the playbook's "Winged bipeds" | the gown is cloth below the hips: lining replaced by an offset inner copy (memory "Meshy cloth lining"); wings get their own bones and a slow idle |
| N4 | Baa witch (`xm1220`, `xm1221`) | woman in an armoured top and long skirt, staff | MM9 EVILSORCERER, KIRA | `mm6_pfem_claude`, `mm9_evilsorcerer_claude` | the Succubus (V) adds horns to this mesh, so leave the head topology room for them |
| N5 | Wolf Raider (`xm1075`) | goblin rider with a scimitar on a black panther-wolf | the mount: MM9 WOLF (`mm9_wolf_claude`); the rider: `mm7_m246` | `xeen_rider_claude` (the failed mounted knight) | **gate the length first.** Xeen's mounted knight (250–300 long) poked 60–86 units through 384-wide corridors at radius 57. Measure against the Rise of Baa maps that place it (RISE_OF_BAA.md); if any is indoors, ask before modelling |
| N6 | Eye of Baa (only if its V fails, §5) | a brain-eye with thick hanging tentacles | MM9 EVILEYETERROR | `mm9_eye_claude`, the playbook's "Floating heads" | — |

Expected cost: about 40–60 credits per new model (Smart Topology, a 4K body paint, a 4K head paint, one retry);
more is fine where quality needs it (§9).

### 4.3 V: variants (new parts on a base's rig)

1. Lease the base (`tools/creature_workspace.py claim --identity <world>:<stem>`) only to read its project. You do
   not change the installed base.
2. Copy the base's export into the lane project as the starting point. Never edit, re-export or copy back from an
   `assets_dev` file.
3. Model the new parts in Blender headless (`tools/run_creature_blender.sh`): wings, a fin tail, armour, horns, a
   robe. Use a Meshy Smart Topology of the part when it is complex (wings, armour), from masters that show the part
   alone.
   - **Rigid parts** (a scythe, a halo, crescent wings that do not flap) are attachments with a socket
     (`actors.yml` attachments, as the goblin's sword).
   - **Moving parts** (bat or manticore wings, the fin tail, a robe over the legs) get bones and weights on the base
     rig. Their motion is layered onto every base clip: a procedural flap or a follow-through, run through the
     playbook's floor, arm and cloth gates.
4. Paint the whole variant once on new UVs (4.6), so the new parts and the body match. Never paste the base's old
   paint next to a new part (memory "Retexture: no old paste").
5. Write a new file, `rob_<family>.glb` (§5). The base stays untouched for every world that binds it.

Expected cost: about 15–30 credits per variant.

### 4.4 R: retextures (a new paint on a base's mesh)

1. Copy the base export into the lane project, and check its UVs with `texture_quality.py`.
   - If atlas use is under 65 %, fragments over 3 % or stretch p90 over 1.5, re-lay the UVs with `uv_atlas.py`
     first (section 0), and lock them. A new LOD0 layout needs new far LODs (LOD playbook §7).
   - The copy is a new model, so changing its UVs touches no other world.
2. Meshy retexture of the body: `ai_model: meshy-7`, `enable_original_uv: true`, `enable_pbr: true`,
   `texture_resolution: "4k"`, and `multiview_image_urls` from the R masters in the order front, left, back, right.
   Then the same for the head set from the head masters, where a 1K head set exists.
3. Post-process per the texture pass: colour 4K → 2K once, gentle grade, region mask and ramps, `gutter_fill.py` last.
4. Props: Codex masters of the prop alone, then Meshy Smart Topology. Reuse an installed weapon where its shape fits:
   grep `actors.yml` attachments for spears, flails, hammers and bows first.

Expected cost: about 20 credits per family (body 10, head 10), 30 with a prop.

### 4.5 T: colour tiers (0 credits)

These follow the [Xeen tiers route](../xeen_tiers_claude/README.md):
1. `preview_tiers.py --mask` to learn the base's regions;
2. a `spec_<family>.json` with colours from Maestro's frames: the region's mean colour in `standing_views.png` × about
   1.3, since the renders carry baked light;
3. `xeen_tiers.py <base> export/rob_<family>.glb spec_<family>.json`;
4. `add_region.py` where the base's mask misses the body;
5. preview, winding check, install (4.8).

Skins are named `rob_<family>_a`, `_b` and `_c`. Rule D-10 applies: tier the whole body when the tier colours cover
less than about a quarter of the front silhouette.

**The colour overlay is not this route.** The infected peasants, and the overlay on the zombies, need the engine's
actor colour overlay (MODELS_3D.md, "Engine feature"). That is engine work outside this job: their rows in §5 are
marked "overlay" and need no asset.

### 4.6 UVs and paint for everything Meshy paints

This is [TEXTURE_QUALITY_PASS.md](../claude_shared/TEXTURE_QUALITY_PASS.md) §0, in its order:
1. final geometry in bind pose, welded;
2. `uv_atlas.unwrap()` with the defaults (PartUV, seam pass, sparrow);
3. the `texture_quality.py` gate: atlas at least 65 %, stretch p90 at most 1.5, density spread at most 1.3, fragments
   at most 3 %;
4. lock the layout;
5. a 4K Meshy paint;
6. 2K colour, one downsample;
7. the gentle grade;
8. `gutter_fill.py` last on every map.

**Tiers by region mask and ramps, never a baked colour per tier** (CLAUDE_CREATURE_TEXTURES.md). Faces seen up close
get the 1K head set.

### 4.7 Clips for all kinds

- V, R and T keep the base's clips. Re-run the gates whenever a part was added: the arm and hand gate on every clip,
  the floor and gait audit, `motion_audit.py` before and after.
- New clips in this job:
  - **Rise from the ground** for the zombies and ghouls (T): a library clip played backwards, or a stand-up from
    `anim_library`. Not procedural.
  - **Mounted gait** for N5.
  - **A cast** for the Prophet (R) and the Archpriest (N3), where their base or donor lacks one.
  - The **Magog King's** fire-in-hand cast: a cast socket and the emission per the
    [charge sockets](../timing_review/README.md) section.
- Attack contact frames come from `attack_front.png`'s frame count and Maestro's attack timing: the frame where the
  weapon lands, entered through `timing_review` (memory "Attack contact frames").

### 4.8 Acceptance and install

Per [batch orchestration §5](../MODEL_BATCH_ORCHESTRATION.md#5-acceptance-and-install):
- **Viewer shots, not Blender:** `tools/run_creature_review.py --project <p> shots` at the user's angles, every skin,
  Standing, Walk, Attack, Hit and Die.
  - Read them yourself, including close-ups and every tier's head at full size.
  - `node claude_shared/check_viewer.mjs <url>` must exit 0 before anyone gets a link.
- Gates run through `claude_shared/gates/run_gates.sh` with a `gates.json` per project.
- `check_winding.py` must report 0 inverted.
- **Install into the engine:** `python3 tools/install_model.py export/rob_<family>.glb --engine`. That puts the source
  in `assets_source/engine/models/` and a cooked runtime copy in `assets_dev`. The layer's monsters and the Kreegan
  campaign both bind from there (MODELS_3D.md, "Where models live").
- **Bases from other worlds** (`hh_cerberus`, `mm9_eye`, `mm9_troglodyte`, `mm9_nosferatu`): their tiered or
  retextured `rob_<family>.glb` copy is the engine install. The world's own model stays as it is.
- The triangle budget is the batch page's §4. Reduce until the look or the rig suffers; 15k is a ceiling. Record each
  reduction in `REDUCTION_LEDGER.md`, and run `reduction_uv_audit.py` (0 faces off the charts).

**Not possible yet: in-game checks.** No monster row binds these files until the layer exists (README H0 and H3). The
review viewer is the acceptance for this job.
- Write each family's binding as a draft into `bindings_draft.yml` here: skins, attachments, sockets, scale, and
  height and radius from MonList.
- Whoever builds H3 turns the drafts into the layer's `actors.yml`, then runs `--headless-validate-actor-models` and a
  tour.

### 4.9 Sounds (ElevenLabs where needed)

Each Rise of Baa monster names four sounds in MonList: attack, die, get-hit and fidget (`info.json` keeps the row).
Most of them are MMMerge sound ids that the engine already has. The mod adds no monster sounds.

1. **Map first.** For every family, list its four sound ids and the engine sound names they resolve to
   (`assets_dev/engine/data_tables/sounds.txt`). Write the list into `audio/SOUNDS.md` here.
2. **Keep** a reused sound where it fits the new body: soldiers, peasants, beasts, undead and elementals mostly keep
   theirs.
3. **Generate** only where nothing fits: the new bodies (the devil, the Horned Demon, the Archpriest, the witch, the
   Wolf Raider's mount), and a family whose reused sound clearly belongs to another creature (a goblin's grunt on a
   goat demon).
   - Use `tools/run_elevenlabs.sh` (`tools/audio/README.md`) with a job file `audio/jobs.yml` here, with
     `budget: 20000`, the sfx kind, three variants per sound and `channels: 1`.
   - Use `pitch` derivations for the B and C tiers instead of new generations.
   - Templates: Hesper's `design/kreegan_world/audio/jobs.yml` and `devdocs/xeen/briefs/AU_REMAKE_VOICES_20261202.md`.
   - Prompts describe the sound and never name a game, film or artist.
4. **Choose** with `process` and `review` (the review page), and read the metrics.
5. **Install** the picked WAVs under the engine audio names that the draft bindings will use. Add each sound's row to
   `bindings_draft.yml`, beside the model, for H3.

L1 owns this step once the masters are done.

## 5. The work list

Wave 1 is the occupation and the plague (RISE_OF_BAA.md); finish it before wave 2 starts, except for masters, which
L1 may run ahead. Output names are `rob_<family>.glb`, installed with `--engine`. "Maestro" is the set in
`native/<set>/`.

### Wave 1

| Family (Rise of Baa ids) | Kind | Maestro | Base: installed source, masters | Route | Output | Lane |
|---|---|---|---|---|---|---|
| Baa devil: Pit Fiend, Pit Lord (664-666, 680) | N1 | `xm1023` | — | 4.2 | `rob_devil.glb` | L2 |
| Horned Demon (670, 676-678) | N2 | `xm1022` | — | 4.2 | `rob_horned_demon.glb` | L3 |
| Archpriest of Baa (657, 661-663) | N3 | `xm1003` | — | 4.2 | `rob_archpriest.glb` | L4 |
| Archdevil (672, boss) | V of N1 | `xm1430` | `rob_devil` | 4.3: armour, larger horns | `rob_archdevil.glb` | L2 |
| Ritualist, Apostle, Harbinger (689-695) | V | `xm1016`, `xm1017`, `xm1018` (the Ritualist's own set) | `worlds/mm6/models/mm6_cle.glb`; `mm6_cle_*` masters | 4.3: crescent wings (attachment) | `rob_winged_priest.glb` | L5 |
| Servant of Baa (685) | R | `xm1094` | `mm7_m274` | 4.4 | `rob_servant.glb` | L6 |
| Devotee, Worshipper (686-688) | R | `xm1019` | `mm6_sor1` (masters `mm6_sor1_codex`) | 4.4 | `rob_devotee.glb` | L6 |
| Prophet of Baa (693, 696-699) | R | `xm1021` | `mm7_m174` | 4.4, halo attachment, cast clip | `rob_prophet.glb` | L6 |
| Recruit, Footman, Militia (700-702) | R | `xm1058`-`xm1060` | `mm7_m226` | 4.4 | `rob_recruit.glb` | L6 |
| Soldier, Guard, Lieutenant (703-705) | R | `xm1205`-`xm1207` | `mm6_gua` (the MM9-rig rebuild is installed) | 4.4, spear | `rob_soldier.glb` | L6 |
| Crossbowman, Veteran, Marksman (706-708) | R | `xm1004`-`xm1006` | `mm7_m154` | 4.4 | `rob_crossbowman.glb` | L6 |
| Swordsman, Templar (720-721) | R | `xm1061`, `xm1062` | `mm7_m406` | 4.4 | `rob_swordsman.glb` | L7 |
| Crusader of Baa (722) | R | `xm1063` | `mm6_kni` (masters `mm6_kni_codex`) | 4.4 | `rob_crusader.glb` | L7 |
| Brute, Raider Goblin (796-797) | R | `xm1073`, `xm1074` | `mm7_m246` | 4.4, flail | `rob_brute_goblin.glb` | L7 |
| Infected peasants (820-909) | T + overlay | `xm1115`-`xm1184`, `xm1232`-`xm1247` | the 10 MM7 peasant models | none: the overlay is engine work | — | — |
| Infected Dead, Putrid Walker, Plague Zombie (772-774) | T + overlay (A, B); V for C (user, 2026-12-10: shirt, helmet, boot, pickaxe, repaint) | `xm1229`-`xm1231` | `mm7_m438` | 4.5, rising clip | `rob_zombie.glb` | L8 |
| Plague, Rotting, Pestbringer Ghoul (745-747) | T | `xm1256`-`xm1258` | `mm7_m470` | 4.5, rising clip | `rob_ghoul.glb` | L8 |
| Monk, Penitent, Flagellant (781-783) | T | `xm1106`-`xm1108` | `mm6_mnk1` | 4.5 | `rob_monk.glb` | L8 |
| Blackfang, Blood, Plague Rat (727-729) | T | `xm1187`-`xm1189` | `mm6_rat` | 4.5 | `rob_rat.glb` | L8 |
| Night, Blood, Plague Bat (760-762) | T | `xm1007`-`xm1009` | `mm6_bat` (keep its `cook.yml` for two-sided wings) | 4.5 | `rob_bat.glb` | L8 |
| Imp (679) | N (was T; user, 2026-12-10: Maestro's Imp is a squat, tailed gargoyle, `mm6_wdm` a slender flier) | `xm1076` | — | 4.2 | `rob_imp.glb` | L3 |
| Hell Hound, Cerberus (682-684) | R (was T; user, 2026-12-10: repaint as shaggy black, keep the horns) | `xm1078` | `worlds/hesper/models/hh_cerberus.glb` † | 4.5, black | `rob_cerberus.glb` | L8 |

### Wave 2

| Family (Rise of Baa ids) | Kind | Maestro | Base | Route | Output | Lane |
|---|---|---|---|---|---|---|
| Baa witch: Coven Witch, Witch of Baa (775-776) | N4 | `xm1220`, `xm1221` | — | 4.2 | `rob_witch.glb` | L4 |
| Wolf Raider (798) | N5 | `xm1075` | — | 4.2, length gate first | `rob_wolf_raider.glb` | L3 |
| Archdevil Executioner (667-669, 671) | V of N1 | `xm1024` | `rob_archdevil` | 4.3: lighter armour, scythe | `rob_executioner.glb` | L2 |
| Magog King (673-675, 681) | T of N1 | `xm1077` | `rob_devil` | 4.5 plus a tail (V if the tail needs bones), fire socket | `rob_magog.glb` | L2 |
| Succubus (777) | V of N4 | `xm1222` | `rob_witch` | 4.3: horns | `rob_succubus.glb` | L4 |
| Fallen Angel (656) | V | `xm1001` | `mm7_m150` | 4.3: robe over the legs (cloth gates) | `rob_fallen_angel.glb` | L5 |
| Blooddrinker (739) | V | `xm1217` | `mm8_m468` | 4.3: bat wings with bones | `rob_blooddrinker.glb` | L5 |
| Venom, Corrupted, Dread Manticore (802-804) | V | `xm1097`-`xm1099` | `mm7_m278` | 4.3: wings with bones; goblin face as a head paint | `rob_manticore.glb` | L5 |
| Murky, Abyssal Elemental, Sea Witch (811-813) | V | `xm1046`-`xm1048` | `mm7_m282` | 4.3: tail fin, head fins, water material | `rob_water_spirit.glb` | L5 |
| Rotting, Plague, Eye of Baa (763-765) | V (N6 if it fails) | `xm1013`-`xm1015` | `worlds/mm9/models/mm9_eye.glb` † | 4.3: thick tentacles on a chain rig | `rob_eye.glb` | L5 |
| Veteran, Zealot, Executioner of Baa (718-719, 723) | R | `xm1055`-`xm1057` | `mm7_m230` | 4.4 | `rob_plate_woman.glb` | L7 |
| Corrupted Elf, Marksman, Sharpshooter (709-711) | R | `xm1049`-`xm1051` | `mm7_m154` | 4.4, ears in the head set, a hood on C | `rob_corrupted_elf.glb` | L7 |
| Corrupted, Blighted, Fallen Druid (712-714) | R | `xm1052`-`xm1054` | `mm7_m218` | 4.4 | `rob_druid.glb` | L7 |
| Dwarf Brute, Raider, Warleader (715-717) | R | `xm1031`-`xm1033` | `mm7_m190` | 4.4, hammer | `rob_dwarf.glb` | L7 |
| Outlaw, Cutthroat, Master Assassin (736-738) | R | `xm1208`-`xm1210` | `mm6_thf` (MM9-rig rebuild) | 4.4, cloak on C | `rob_outlaw.glb` | L7 |
| Brute, Berserker, Bonebreaker Troll (742-744) | R | `xm1250`-`xm1252` | `mm7_m461` (= `mm8_m480`, its masters) | 4.4 | `rob_troll.glb` | L7 |
| Troglodyte, Infernal, Plague (730-732) | R | `xm1214`-`xm1216` | `worlds/mm9/models/mm9_troglodyte.glb` † | 4.4, spear | `rob_troglodyte.glb` | L7 |
| Crimson Lord (740) | R | `xm1218` | `mm7_m422` | 4.4 | `rob_crimson_lord.glb` | L7 |
| Ancient Vampire (741) | R | `xm1219` | `worlds/mm9/models/mm9_nosferatu.glb` † | 4.4 | `rob_ancient_vampire.glb` | L7 |
| Plague Wight, Fester, Tormented Wraith (769-771) | R | `xm1223`-`xm1225` | `mm7_m430` | 4.4 | `rob_wraith.glb` | L7 |
| Blight Gorgon, Huntress, Gorgon of Baa (805-807) | R | `xm1100`-`xm1102` | `mm7_m282` | 4.4, bow | `rob_gorgon.glb` | L7 |
| Corrupted Angel (658-660) | T | `xm1002w` | `mm7_m150` | 4.5 | `rob_corrupted_angel.glb` | L8 |
| Blight Skeleton, Bone, Grave Knight (799-801) | T | `xm1199`-`xm1201` | `mm7_m398` | 4.5 | `rob_skeleton.glb` | L8 |
| Dread, Wolf, Black Widow Spider (733-735) | T | `xm1202`-`xm1204` | `mm6_spi1` | 4.5 | `rob_spider.glb` | L8 |
| Serpentfly, Venom, Plague (724-726) | T | `xm1028`-`xm1030` | `mm6_drg1` | 4.5 | `rob_serpentfly.glb` | L8 |
| Dire Wolf Yearling (910-912) | T | `m513` (MM8's own) | `mm8_wolf` | 4.5 | `rob_dire_wolf.glb` | L8 |
| Corrupted, Razorclaw, Fallen Griffin (784-786) | T | `xm1082`-`xm1084` | `mm7_m258` | 4.5 | `rob_griffin.glb` | L8 |
| Plague, Carrion, Evil Harpy (787-789) | T | `xm1085`-`xm1087` | `mm7_m262` | 4.5 | `rob_harpy.glb` | L8 |
| Carrion, Corrupted, Fallen Roc (793-795) | T | `xm1193`-`xm1195` | `mm7_m390` | 4.5 | `rob_roc.glb` | L8 |
| Plague, Rotting, Doom Hydra (790-792) | T | `xm1088`-`xm1090` | `mm7_m266` | 4.5 | `rob_hydra.glb` | L8 |
| Corrupted, Withered, Fallen Djinn (766-768) | T | `xm1067`-`xm1069` | `mm6_djn` | 4.5 | `rob_djinn.glb` | L8 |
| Corrupted, Fallen, Doom Titan (757-759) | T | `xm1211`-`xm1213` | `mm7_m414` | 4.5, emissive lightning sword if it has none | `rob_titan.glb` | L8 |
| Plague, Venom, Black Drake (751-753) | T | `xm1226`-`xm1228` | `mm8_m560` | 4.5 | `rob_drake.glb` | L8 |
| Venom, Frost, Inferno Dragon (748-750) | T | `xm1025`-`xm1027` | `mm7_m182` | 4.5 | `rob_dragon.glb` | L8 |
| Rotting, Void, Ashen Dragon (754-756) | T | `xm1431`, `xm1432`, `xm1262` | `mm7_m182` | 4.5: skins on `rob_dragon.glb` | `rob_dragon.glb` | L8 |
| Whispering, Tempest, Storm Elemental (817-819) | T | `xm1034`-`xm1036` | `mm6_aie1` | 4.5 (effect body: ramps on its shells) | `rob_storm_elemental.glb` | L8 |
| Cracked, Blight Terra, Magma Elemental (814-816) | T | `xm1037`-`xm1039` | `mm8_m504` | 4.5, magma emission | `rob_earth_elemental.glb` | L8 |
| Smoldering, Flame, Energy Elemental (808-810) | T | `xm1040`-`xm1042` | `mm6_fie1` | 4.5, energy as blue | `rob_fire_elemental.glb` | L8 |

Unless the table says otherwise, a base without a world is `assets_source/worlds/<mm6|mm7|mm8>/models/<stem>.glb`.
Its masters are in the project whose export matches it (§3).

Dropped: the droids (778-780), which are Star Wars designs.

## 6. Lanes (up to eight subagents)

Each lane is one Agent subagent with its own brief: `lanes/L<n>.md`, written by you from this section and the §7
template. One project folder per model: `level_generation/creatures/rob_<family>_claude/`. A lane may run Codex image
workers through `codex_slot.sh` (16 slots shared by everyone). Heavy jobs go through `scripts/heavyslot.sh <cap>`,
which gives three slots for all lanes together, inside `tools/heavy.sh`'s memory guard.

| Lane | Work | Order | Meshy (rough) |
|---|---|---|---|
| L1 Sources, masters, sounds | the extraction check; masters (4.1) for every N, V and R family, wave 1 first; the head turnarounds; one master sheet per family for your gate; then the sounds (4.9) | starts at once; hands each family's gated masters to its lane | 0 (ElevenLabs: up to 20,000) |
| L2 Devil family | N1, then the Archdevil (V), then the Executioner (V) and the Magog King (T) | N1 is the **first pilot** | 120–180 |
| L3 Beasts and riders | N2, then N5 (after its length gate) | N2 is a pilot | 80–120 |
| L4 Winged and robed women | N3, then N4, then the Succubus | N3 is a pilot | 100–150 |
| L5 Variants on bases | winged priests, then the Fallen Angel, Blooddrinker, manticores, water spirits, the Eye | winged priests are the V pilot | 120–200 |
| L6 Cult and soldier retextures, wave 1 | Servant, Devotee, Prophet, Recruit, Soldier, Crossbowman | the Soldier is the R pilot (Baa livery) | 120–150 |
| L7 Other retextures | Swordsman, Crusader, Brute Goblin (wave 1), then wave 2's eleven R families; the props they share (spear, flail, hammer, bow) | after the R pilot is approved | 250–350 |
| L8 Tiers and clips | every T family, the rising clip, the composite viewer (§8) | the Imp and the Rats as the T pilot; 0 credits | 0 (clips: library first) |

**Pilots and the user.** These follow the rework's pilot rule:
- Run one pilot per kind: N1 (and N2, N3 in parallel), the winged priests (V), the Soldier (R), the Imp and the Rats
  (T).
- Show the user each pilot with the viewer link, shots, numbers and credits (§9), and roll out a kind only after they
  approve its pilot.
- The masters lane and the T lane may work ahead of approval, since they spend nothing and change nothing installed.
  Nothing is installed before its pilot is approved.

**Order of work.** Start L1 at once, and L8's T pilot with it. Start L2, L3 and L4 as soon as L1 hands over their
gated masters. Start L5 and L6 next. L7 starts after the Soldier pilot is approved.

## 7. Lane brief template (`lanes/L<n>.md`)

```
# Rise of Baa, lane L<n>: <work> (orchestrator: level_generation/creatures/rise_of_baa/ORCHESTRATOR.md)

Repo /home/pjasicek/github/OpenYAMM. Read AGENTS.md, CLAUDE.md, then ORCHESTRATOR.md §2 items 2, 4 (the
playbooks your families need), §3, §4 (the routes of your kinds) and your rows in §5. Never run git commands.

Families, in order: <rows from §5: family, kind, Maestro sets, base, route, output>.
Sources: level_generation/creatures/rise_of_baa/native/<set>/ (standing_views.png, attack_front.png, info.json);
Maestro HD stills in assets_source/hotn/maestro/ if the ledger lists them; base masters: <project>/references_hd/.
Project per model: level_generation/creatures/rob_<family>_claude/ (scripts, work files, review sheets; never /tmp).
Leases: tools/creature_workspace.py claim for each project, and for a base you read (do not modify bases).

Masters: <from L1 at <path> | make them per §4.1>. Do not submit a paid job before the orchestrator gated the masters.
Credits: the job cap is 5,000 (ORCHESTRATOR.md §9), no per-model limit; tools/creature_meshy.py balance before
each job; Meshy only through tools/run_creature_meshy.sh; anim_library check before buying any clip; never
resubmit an uncertain job; record every job in your report.
Heavy jobs: rise_of_baa/scripts/heavyslot.sh <cap> <command>; Blender only headless (tools/run_creature_blender.sh,
-t 4, at most one per model); never the Blender MCP. Kill only PIDs you started and checked with ps.
Gates: §4.8 (viewer shots read by you, check_viewer.mjs, run_gates.sh, winding, arm and hand gate on every clip,
floor and gait audit, texture_quality.py, reduction_uv_audit.py).
Pilot: stop after the candidate and report; install only when the orchestrator says "install rob_<family>".
Install: python3 tools/install_model.py <project>/export/rob_<family>.glb --engine. Add the family's draft binding
to rise_of_baa/bindings_draft.yml. Update the project README.

Report (under 300 words, per model): numbers (triangles LOD0, atlas, stretch, worst motion region), gates, credits,
absolute paths of the viewer and sheets, what is open.
```

## 8. Ledger, viewer, status

- **[LEDGER.md](LEDGER.md)** here, one row per family: kind, lane, masters (gated, sha256 recorded), Meshy jobs and
  credits, gates, pilot verdict, installed (date, `assets_source` path), open points.
  - It is the only memory that survives a restart. Update it after every lane report.
  - On resume, read it first. Then read `creature_3d_progress.json` in each project, and reconcile any Meshy job
    whose outcome is unknown before submitting anything.
- **One composite viewer**, `viewer/index.html` here (L8 builds it from `claude_shared/mm9_overview/index.html` as the
  template). It shows every installed `rob_*` family in its tiers and clips, beside Maestro's standing frames.
  - Give the user this page, never a per-model viewer.
  - `check_viewer.mjs` must exit 0 on it before every hand-out.
- **`bindings_draft.yml`**: §4.8.
- Files go in the repo, never in `/tmp`: briefs, scripts, sheets and the ledger. After creating projects, run
  `python3 level_generation/update_gitignore.py`.

## 9. Spending, limits, rules

- **Meshy: the user's cap for this job is 5,000 credits (2026-12-10: "make Meshy unlimited, like 5000").**
  - The primary account had 8,542 credits on 2026-12-10; the backup had 100.
  - The estimate is roughly 800–1,200 credits for the whole job: N 5 × 40–60, V 9 × 15–30, R 20 × 20–30, T 0, plus
    retries. Wave 1 is about 400.
  - No go is needed per wave or per model. Spend where quality needs it: a second draw, an 8K hero paint for N1–N3,
    a remodel.
  - Record every job in the ledger. Stop and ask only if the job's total would pass 5,000.
- **ElevenLabs: the user's cap is 20,000 credits for this job's sounds (§4.9, 2026-12-10).** Run it only through
  `tools/run_elevenlabs.sh`, with `budget: 20000` in the job file. Its ledger is the record of what was spent.
- **Codex:** at most 16 sessions at once (`codex_slot.sh`). Masters at reasoning medium (HD master doc), production
  briefs at xhigh, review rounds at high. At most two review rounds per model, then the model goes to the user.
- **Machine:** `tools/heavy.sh` caps (Blender bake 16, a game run 6), at most three heavy jobs at once (the
  heavyslot). Never run a C++ build beside an MM9 conversion.
- **No git commands.** The user commits.
- **Never edit an installed base or anything under `assets_dev`.** Every Rise of Baa file is a new `rob_*` model.
- **When to ask the user:**
  - the pilot gates (§6);
  - a Meshy total that would pass 5,000, or an ElevenLabs total past 20,000;
  - a family whose kind must change (T → R → V → N);
  - the Wolf Raider's length gate if a map places it indoors;
  - a `BLOCKED: <question>` row in the ledger.

  Decide everything else within these rules, and record why.

**Report at each gate:**
- the composite viewer link (after `check_viewer.mjs`);
- the shots;
- the numbers before and after;
- the credits spent and the credits left;
- the open points.

## 10. Done

- **A family** is done when:
  - its `rob_<family>.glb` is installed with `--engine`;
  - its gates pass;
  - you have read its viewer shots;
  - its draft binding is in `bindings_draft.yml`;
  - its ledger row and project README are updated.
- **The job** is done when:
  - every family of §5 is done, or marked "kept" or "dropped" with the user's word;
  - the composite viewer shows them all;
  - the final report lists the installed files, the credits and what waits on the engine (the colour overlay, the
    layer's bindings).

**Out of scope:**
- the engine's colour overlay;
- the layer mechanism and the monster rows (README H0, H3);
- voiced lines (the monsters have no speech);
- portraits;
- the Summoner's pets (they use installed models; CLASSES.md);
- Doomfall (it needs no models).
