# Monsters for a content mod

Back to the [modding root](README.md).

**What a mod carries.** A content mod places the game's own monsters: in its new maps (Studio `objects.yml`
`monsters`, outdoor `actors`) and on shipped maps, outdoor or indoor (`add: actor`, by the `Picture` name in
`assets_dev/engine/data_tables/monster_data.txt`), and names its unique ones with `placed_monster_names`. It also adds
monster kinds of its own: `monster_stats` and `monster_descriptors` rows (families of three, A, B and C, numbered
from one past a multiple of three inside its `monsters` range), `monster_drops`, and the `actor_models` binding that
draws them with the mod's own model or a game model ("Binding into a mod" below). The routes below make a new 3D
monster; check it in a development checkout first, then bind it into the mod.

For scripted spawns, declare `summons: 1` and use `evt.SummonMonstersById`. It returns the number
placed and their map actor indices. On a map you add, `map_objects: 1` lets you change an actor's
visibility or hostility with `evt.SetMonsterBit`. Revision 2 also supports `evt.DamageMonstersInBox`
for a physical hazard that hits one group. See [the Lua guide](LUA.md#stock-event-functions-in-a-mod).

For a new monster family, set the party relation explicitly on each map. The monster's `hostility` stat
alone does not make the family attack the party. In `studio/isle/sketch.yml` outdoors or `studio/house/objects.yml`
indoors, Bloodmoon Isle includes all three tiers in `relations`.

```yaml
relations:
  - {of: [20401, 20402, 20403], toward: party, relation: hostile}
```

A map's own row wins over the mod's [`relations` binding](#behaviours-the-mods-own-actor-scripts) on that map: with the
row above, a `medium` or `until_qbit` relation of `models/relations.yml` has no effect there. Use the binding for maps
whose project has no row for that monster, shipped maps among them.

Run `pack.sh` so Studio sees the mod's monster tables when resolving names and IDs. For manual builds pass the
mount from `oymap mod stage` to both `validate` and `build`. Check `actor_count` with `hostile: true` in a scenario.

**Name a placed monster.** Use `name` on an outdoor `sketch.yml` actor or an indoor `objects.yml` monster.
For example, with `{number: 2001, name: Abbot Corvin}` in the mod's
[placed_monster_names table](../../examples/mods/bloodmoon_isle/mods/bloodmoon_isle/tables/placed_monster_names.yml),
this outdoor sketch gives one cleric that name.

```yaml
actors:
  - {monster: Cleric of the Moon, name: Abbot Corvin, at: [66, 65]}
```

Declare the table and its `idRanges.placed_monster_names` range in `mod.yml`. Choose the range by hand (`oymap mod ids`
proposes none for this domain): numbers go up to 32767, the game uses those up to 162, and `oymap mod check` names a
clash with the other mods beside yours. Studio matches the first name
ignoring case and writes the table spelling and row number into the scene. If it warns that the name is missing,
check the table and staged mount. An unmatched name leaves `unique_name_index` at zero. With `count` above one,
every actor in that entry gets the name.

The game's own names Q, Lich King, Lurch, Old Loeb and Unicorn King come with a boss's hit points under Standard rules
([placed monsters with numbers of their own](../MONSTER_MODIFIERS.md#placed-monsters-with-numbers-of-their-own)). For an
ordinary monster choose another name.

Before modelling, look for a model that already fits: every shipped creature GLB is a source in
`assets_source/worlds/<world>/models/` (MM6, MM7, MM8, MM9, Xeen, Hesper), and one model can serve several
descriptors with other colour tiers, scale and stats. A mod may bind a game model under its own descriptor
(`model: worlds/mm7/models/mm7_m470.glb`), or cook a recoloured copy into its own folder.

## Common steps for every route

- **HD masters first**
  ([CLAUDE_HD_MASTER_REFERENCES.md](../../level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md)):
  five transparent views from Codex image generation, `references_hd/00_three_quarter.png`, `01_front`, `02_back`,
  `03_left`, `04_right` (1024 × 1536 upright, 1536 × 1024 for long or winged bodies), same pose in all five, gated
  against the inputs before any Meshy job. For an MM6–MM8 creature the inputs are its original sprite bitmaps (from
  your own game data; the `native/` folders of our projects are not in git). For a new creature they are your
  concept art. Never send Meshy a sprite or an upscaled sprite. The brief template is any tracked
  `references_hd/CODEX_BRIEF.md`, for example
  `level_generation/creatures/mm6_gua_rebuild_claude/references_hd/CODEX_BRIEF.md`.
- **Textures and tiers** ([CLAUDE_CREATURE_TEXTURES.md](../../level_generation/creatures/CLAUDE_CREATURE_TEXTURES.md)):
  one shared texture set, a region mask and per-tier colour ramps (A, B, C), a separate 1K head set for faces.
- **Sharp paint** ([TEXTURE_QUALITY_PASS.md](../../level_generation/creatures/claude_shared/TEXTURE_QUALITY_PASS.md),
  section 0): UVs from `level_generation/creatures/claude_shared/uv_atlas.py` (set up its `partuv_venv` and
  `sparrow_venv` as the pass shows, or it falls back to xatlas), gated by `claude_shared/texture_quality.py` (atlas at
  least 65 %, stretch p90 ≤ 1.5), frozen; Meshy retexture at 4K on those UVs; colour downsampled to 2K once;
  `claude_shared/gutter_fill.py <glb> <maps...> --in-place` last.
- **Modelling rules**: [GAME_ASSET_MODELLING_GUIDELINES.md](../../level_generation/GAME_ASSET_MODELLING_GUIDELINES.md),
  and the engine contract (LODs, attachments, merged head material, sockets, impact timing, head look):
  `engine/render/MODEL_RENDERING.md`.
- **Meshy with your own account.** `export MESHY_API_KEY=<your key>`. Every paid call goes through the job helper,
  which records requests, task ids, hashes and downloads in the project's progress file:

  ```sh
  python3 tools/creature_workspace.py claim --project <P> --identity <world>:<id> --owner <you> \
      --state creature_3d_progress.json --budget <credits>        # prints the lease JSON with its token
  ./tools/run_creature_meshy.sh balance
  ./tools/run_creature_meshy.sh --project <P> --state creature_3d_progress.json --token <T> \
      submit --job <name> --kind image-to-3d --request requests/<name>.json --credits 5
  ./tools/run_creature_meshy.sh --project <P> --state creature_3d_progress.json --token <T> poll --job <name> \
      --wait-seconds 600
  ./tools/run_creature_meshy.sh --project <P> --state creature_3d_progress.json --token <T> download --job <name>
  python3 tools/creature_workspace.py release --project <P> --token <T>      # at the end
  ```

  `--kind` is one of `image-to-3d`, `multi-image-to-3d`, `text-to-3d`, `rigging`, `retexture`, `animation`,
  `remesh`, `text-to-motion`. A request is the Meshy API body; `@file:<project-relative path>` uploads a local file.
  Our request JSON files are not in git; their form:

  ```json
  {"image_url": "@file:references_hd/00_three_quarter.png", "ai_model": "meshy-t2", "model_type": "smart-topology",
   "target_polycount": 15000, "should_texture": false, "target_formats": ["glb"]}
  ```

  ```json
  {"model_url": "@file:texturing/body_upload.glb", "ai_model": "meshy-7", "enable_original_uv": true,
   "enable_pbr": true, "texture_resolution": "4k", "target_formats": ["glb"],
   "multiview_image_urls": ["@file:references_hd/01_front.png", "@file:references_hd/03_left.png",
                            "@file:references_hd/02_back.png", "@file:references_hd/04_right.png"]}
  ```

  Check Meshy's current API documentation for options and prices before you submit. API notes from our runs:
  `level_generation/creatures/mm8_m436_claude/requests/API_SETTINGS.md`.

## Route A: Meshy model, own rig

The default route. The scope rules (what a complete creature includes, budgets, resume) are in the
`.agents/skills/creature-to-3d/SKILL.md` skill; the procedure is in the playbooks:

- **Humanoids** (two arms; peasants, guards, mages, goblins):
  [CLAUDE_HUMANOID_NPC_PLAYBOOK.md](../../level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md). Read it fully,
  including "Quick start (exact commands)" and the "Arm and hand gate". Gates G1–G7 run on numbers before any viewer.
  Script references (tracked): `level_generation/creatures/mm6_natm_claude/scripts/`,
  `mm6_bar1_claude/`, `mm6_gob2_claude/`. The playbook chooses clips from our private animation library first; you
  take them from the donors below instead.
- **Quadrupeds and other non-humanoids** (rats, wolves, bears, flyers, snakes, spiders, many heads):
  [CLAUDE_QUADRUPED_PLAYBOOK.md](../../level_generation/creatures/CLAUDE_QUADRUPED_PLAYBOOK.md). Reference project:
  `level_generation/creatures/mm6_rat_claude/` (`README.md`, `scripts/rig_rat.py`, `anim_rat.py`, `gait2_rat.py`,
  `build_runtime.sh`). Elementals and effect bodies use Blender shells, no Meshy (the playbook's elementals section).

Blender runs headless: `blender --background --factory-startup --threads 4 --python-exit-code 1 --python <script>
-- <args>`. Copy the closest reference project's `scripts/` and adapt the creature-specific parts. The reference
projects' `rebuild.sh` and `build_runtime.sh` (those named on this page) take Blender from `BLENDER=<path>`, else
`blender` on PATH, through `level_generation/creatures/claude_shared/toolpath.sh`; older projects still name
`/snap/bin/blender`: source `toolpath.sh` in your copy the same way. The humanoid `rebuild.sh` files stop at
`scripts/libpath.sh` without our private animation library: replace their clip lines with donor clips (below).

## Route B: Astra, a body modelled in Blender

[CLAUDE_ASTRA_BLENDER_ROUTE.md](../../level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md). For bodies Meshy
models badly: faces, hands, layered garments, hair, braids. A strong coding model (Codex `gpt-6.3` class at high
effort; we run `gpt-6.3-astra` with `model_reasoning_effort=xhigh`) writes Blender scripts that build the body from
the HD masters in an A-pose, facing −Y, in metres; then rig and clips; then UVs with `uv_atlas.py`, frozen; then Meshy
retextures those frozen UVs (`enable_original_uv`); then the runtime GLB with LODs. A lead agent writes a brief per
stage, reviews every full-size render beside the masters and resumes the same Codex session with numbered fixes:

```sh
codex exec -m <model> -c model_reasoning_effort=high -c approval_policy=never -s danger-full-access \
    -o <P>/astra_last_message_s1.md "Read <P>/BRIEF.md and do stage 1." > <P>/astra_run_s1.log 2>&1
codex exec resume <session id> "Read <P>/lead_briefs/LEAD_REVIEW_S1.md and do it." -m <model> \
    -c model_reasoning_effort=high -o <P>/astra_last_message_s1b.md > <P>/astra_run_s1b.log 2>&1
```

Template project: `level_generation/creatures/mm6_pfem_astra/` (`README.md`, `BRIEF.md`, `NOTES.md`,
`lead_briefs/`, `scripts/`, `research/AGENT_BLENDER_HUMANOID_PIPELINES.md`). Its `scripts/rebuild.sh` (stages 1 to 3
and, through `build_runtime.sh`, the runtime GLB) names nothing of our machine: Blender is `BLENDER=<path>`, else
`blender` on PATH, and its heavy steps go through our memory guard `tools/heavy.sh` only where the machine can
satisfy it (systemd and 40 GB of RAM); `HEAVY=off` never uses it and `HEAVY=<cap GB>` always does. The runtime stage
also wants the `gltf_venv` of "Donor animations" below. Per-creature prompts and the lead's
guide: `level_generation/creatures/astra_prompts/` (`README.md`, `ORCHESTRATOR.md`). Keep the route's added gates:
head IoU, finger separation, a closed hair shell, cloth in death, contacts on every clip at half frames.

**The template is a worked record, not a build you can rerun.** Its scripts reproduce our run only with files a
public clone lacks: the HD masters (`references_hd/*.png`), the saved Meshy downloads that stage 3 replays, and in
stage 2 two private donors: `scripts/source.py` loads the MM9 peasant woman from the untracked
`mm9_peasantf8_claude/source/mm9_lib/pfemale.glb` (its clip names and Bip01 joint numbers are written into
`audition.py` and `motion.py`), and `audition.py` our `anim_library/humanoid_set/Relax.glb`. Read the scripts and
the briefs for the method; for a creature of your own, have the brief's stage 2 take its skeleton and clips from a
tracked donor below (an MM9 humanoid such as `mm9_guard.glb`, through `clips_mm9.py`) and write your own audition and
motion scripts for that donor's joints and clip names.

## Donor animations

Take clips from shipped content first. Our animation library (`anim_library/`, humanoid set, Mixamo bulk download,
stored Meshy clips) is private and absent from your checkout; only its `README.md` is in git. Shipped GLBs carry
only retargeted clips under role names (Standing, Walking, Running, Fidget, Attack or AttackMelee, Hit, Death, Dead,
and extras).

1. **MM9 skeletons and clips** (tested route). `assets_source/worlds/mm9/models/mm9_*.glb` (not `mm9_deco_*`): each
   holds an MM9 skeleton and its role clips, for example `mm9_guard.glb` (humanoid, `Bip01` bones, 21 clips with
   AttackMelee, Cower, Backpedal, Taunt) and `mm9_cat.glb` (quadruped, 14 clips with LieDown and GetUp). Fit your mesh
   to the donor skeleton by **translating joints only** (keep bone names and rest rotations), weight it, then copy the
   clips with `level_generation/creatures/mm6_gua_rebuild_claude/scripts/clips_mm9.py <body.glb> <out.glb>
   <roles.json> [report.json]`. It needs NumPy and `pygltflib`, which the system Python usually lacks: make the
   virtual environment the projects' scripts expect, once, and run the script with its Python
   (`V=level_generation/creatures/claude_shared/gltf_venv; python3 -m venv $V; $V/bin/pip install pygltflib numpy
   scipy pillow pyyaml; $V/bin/python .../clips_mm9.py ...`). Its docstring gives the `roles.json` form (`root`,
   `sources`, `roles` with `src`, `clips`, `loop`, `ease`, `rate`, `trim`; `standing`, `dead_from`); with a shipped
   donor the clip names are the role names above. Five-finger hands on a donor without fingers:
   `mm6_gua_rebuild_claude/scripts/graft_hands.py`, a Blender script that needs Blender's MPFB extension (MakeHuman:
   `blender --command extension install --sync --enable mpfb`).
   Route and checks: `level_generation/creatures/audit_mm678_20261111/fixes/REBUILD.md`, "Route: MM9 donor skeletons
   and clips" (re-time to the creature's own timing, measure strides, `claude_shared/motion_audit.py`; the MM9 Dragon's
   clips do not fit). Projects: humanoids `mm9_yrsa_claude/`, `mm9_guard_claude/`, `mm9_highwayman_claude/`,
   `mm9_lizardorc_claude/`, and MM6 bodies on MM9 donors `mm6_gua_rebuild_claude/`, `mm6_thf_rebuild_claude/`,
   `mm6_mer1_rebuild_claude/`, `mm6_wwf_rebuild_claude/`; a non-humanoid on its MM9 skeleton `mm9_dfly_claude/` (all
   under `level_generation/creatures/`). Their READMEs cite raw MM9 clip names (`Hattack1`) from our private MM9
   extraction; use the role names of the shipped GLB.
2. **Fitting MM6–MM8 monsters** (`assets_source/worlds/mm6|mm7|mm8/models/`). Rigs differ: `B_*` bones (the humanoid
   set; `mm6_bar1.glb`, `mm6_gob2.glb`), `Bip01` (MM9 donors; `mm6_gua.glb`), own quadruped rigs (`mm6_rat.glb`,
   `mm8_wolf.glb`). `level_generation/creatures/mm6_natm_claude/scripts/retarget.py` copies world rotations from a GLB
   clip (`<glb>:<clip>:<Action>`) onto a rig whose frames were cloned from the `B_*` set; a shipped `B_*` model as the
   source is untested by us, so compare the result with the source clip frame by frame.
3. **Legends of Might and Magic** donors, if you own the game: extract with
   `tools/mm9_import_discovery/extract_rez.py` from its `Data/MODELS.REZ` (our copy under `reference/` is private). What each rig is
   good for: [donor index](../../level_generation/creatures/claude_shared/anim_library/donors/DONORS.md).
4. **Mixamo** with your own Adobe account: download FBX without skin, then
   `level_generation/creatures/mm6_natm_claude/scripts/retarget_mixamo.py`. Never "RelaxRunForward" or a jog as Running.
5. **Procedural clips** last (they lack sway and momentum): `mm6_rat_claude/scripts/anim_rat.py`, `gait2_rat.py`.

Whatever the source: the arm and hand gate on every humanoid clip, feet on the floor
(`level_generation/creatures/claude_shared/floor/README.md`, `floor_audit.py`), stride against the walk speed
(`claude_shared/postprocess/gait_gate.py --candidate`), no clip committed in its raw source form.

## Binding into a mod

The working fixture is `tests/scenarios/mods/fixtures/content_monster/fc_pit/` (played by
`tests/scenarios/mods/content_monster.yml`): copy its `mod.yml` entries, `tables/monster_*.yml` and
`models/actors.yml`.

1. **Cook the model into the mod** (never by hand):

   ```sh
   python3 tools/install_model.py --mod <mod repo>/mods/<id> <mod repo>/source/<name>.glb --world <world>
   ```

   It writes `assets/models/<name>.glb` with its textures in `assets/models/textures/`, served from the mod's own
   folder.
2. **Rows**: `tables/monster_stats.yml` and `tables/monster_descriptors.yml`, one record each per monster, numbered
   inside `idRanges.monsters` (a family is three numbers from 3k+1, named `<Family> A`, `B`, `C`). Copy a similar
   game monster's rows; a descriptor's `internal_name` equals the stats' `picture`, and its eight sprite names name a
   donor monster's sprites (they size the model and draw it when models are off). Drops: `tables/monster_drops.yml`.
   MAW keeps only one in five of these drops, even at a chance of 100 (one in 25 for a reagent): never put a quest
   item there, give it by an event ([MAW](RULESETS_MAW.md#what-happens-to-your-content)).
3. **Binding**: `models/actors.yml` in the `actors.yml` format, one entry per descriptor the mod adds, `model:
   assets/models/<name>.glb`, `scale` (no `scale_reference`), skins, clips and `animation` with its `run`
   clip and `stride_length` (a monster with a spell also names a `cast` clip; its attack clip will do); declared in `mod.yml` as
   `bindings: [{kind: actor_models, file: models/actors.yml}]` (and `actor_sounds`, `relations`, `modifiers`,
   `shields` and `behaviors` the same way). Copy an entry of a similar creature from `assets_dev/worlds/<world>/models/actors.yml`.
4. **Check**: `openyamm-studio/build/oymap mod check <mod> --assets assets_dev --mods <mods folder>` and the mod's
   scenario (the [root](README.md), steps 9 and 10). The check names a missing model, skin or clip, an event on a clip
   the binding leaves out, a missing stride and a spellcaster without a cast clip; the game refuses the mod for the
   same before play, and loads every texture too. A caster's hands may sparkle: in an attack's or the cast's event,
   `glow: [<socket>]` marks where and `glow_effect: openyamm:fx/casting_sparkles` replaces the round glow, tinted with
   the spell's colour (on `attack_melee` give `color` too). Neither checks node and socket names, effect ids or that an
   `impact` lies inside its clip: those stop the game as the map loads, so visit the monster's map once in the real
   game.

### Behaviours: the mod's own actor scripts

A behaviour is a Lua script that runs **on top of** the game's monster AI. The game still moves the monster, picks its
targets and times its attacks. The script decides when something special happens: a phase at half health, a ward, a
summon, a changed spell. It cannot replace the AI. Try the data first: `modifiers`
([every modifier](../MONSTER_MODIFIERS.md)), `shields` and `relations` need no Lua.

Declare the binding `{kind: behaviors, file: models/behaviors.yml}` and the feature
`lua_api: {version: "1.1", features: {behaviors: 1}}` in `mod.yml`.

```yaml
# models/behaviors.yml
schema: openyamm.actorBehaviors.v1
behaviors:
  my_mod/warden: assets/behaviors/warden.lua   # <mod id>/<name>: a Lua file under the mod's assets/
monsters:                                      # optional: every monster of the type runs it
  20101: my_mod/warden                         # one of the mod's own idRanges monsters
```

```lua
-- assets/behaviors/warden.lua
return Behavior.define{
    onHealthBelow = {
        [0.5] = function(self, s)
            self:say("The warden raises a ward!")
            self:addWard{id = "shell", radius = 400, seconds = 20}
            self:startTimer("call", 5)
        end,
    },
    onTimer = {
        call = function(self, s)
            s.calls = (s.calls or 0) + 1
            self:summon(20102, 2, 300)

            if s.calls < 3 then
                self:startTimer("call", 10)
            end
        end,
    },
}
```

- **Handlers**: `onStart`, `onLoad` (after a save or a return to the map), `onThink` (every `think_interval` seconds,
  0.5 by default), `onDamaged(self, s, amount)`, `onHealthBelow` (each fraction once), `onTimer`, `onWardBlocked`,
  `onWardExpired`, `onPerformDone`, `onChargeEnd`, `onTrigger(self, s, message)` and `onDeath`. A misspelt name
  refuses the mod.
- **`self`** has the functions in the [Lua reference](../plans/MOD_LUA_API.md#actor-behaviours-the-functions-of-self)
  (`oymap event-functions --mod --reference`). `self:summon` returns false when the map already has about 1000
  actors.
- **`s`** is saved with the map: booleans, numbers, strings and tables of them, at most 64 KiB. Keep nothing in the
  script's own variables between handlers, since a load starts them afresh. A release that changes the meaning of `s` raises
  the map's [local revision](README.md#updating-a-mod).
- **Other scripts**: a behaviour has no `evt` or `mod`. `self:runEvent(<event>)` runs an event that your mod's own
  script registered on that map, and `self:qbit(<id>)` reads a QBit. The other way, on a map your mod adds,
  `evt.TriggerActor(actor, "wake")` calls `onTrigger`, and `evt.SetActorBehavior(actor, "my_mod/warden")` gives one
  placed monster a behaviour that its type does not have.
- **Leaving**: `self:leave()` hides the monster at once and keeps it hidden, and its wards stop nothing any more. It is not
  a death: no kill, experience or loot. Its handlers still run: stop its timers and return early from `onThink`.
- **Limits**: 20000 Lua instructions a handler (keep `onThink` short, it runs for every such monster), 64 messages,
  sounds, effects and monsters a handler, 8 wards and 32 timers an actor, 16 MiB for all of a mod's behaviours.
  An error or a passed limit stops that monster's script until the map is loaded afresh, clears what the script had set (a ward, an
  invulnerability) and writes `Mod <id>: actor behaviour ...` to the log. The monster goes on with its own AI.
- **Example**: Abbot Corvin in Bloodmoon Isle
  ([corvin.lua](../../examples/mods/bloodmoon_isle/mods/bloodmoon_isle/assets/behaviors/corvin.lua)): a ward at half
  health, ghouls that answer him through `self:runEvent`, and a move back to his altar. The same mod's
  `models/modifiers.yml`, `shields.yml` and `relations.yml` change how its ghouls fight without a script.
- **Check**: `oymap mod check` loads each script as the game does and names unknown functions and wrong arguments.
  Then wake the behaviour in a scenario, as `tests/scenarios/mods/content_behaviors.yml` does with the fixture above.

Under the MAW ruleset the mod's monsters take the level of the map's band as the game's do; boss health and Beyond
Madness exclusions go in the mod's MAW balance file: [RULESETS_MAW.md](RULESETS_MAW.md).

## Binding and data (development checkout)

1. **Install** the accepted GLB (never copy it into `assets_dev`):

   ```sh
   python3 tools/install_model.py <P>/export/<name>.glb --world <world> [--name <world>_<name>.glb]
   ```

   It writes `assets_source/worlds/<world>/models/<name>.glb` and cooks the runtime copy into `assets_dev`.
2. **Descriptor row**: `assets_dev/engine/data_tables/monster_descriptors.txt`, a new `#` and `InternalName` (the
   descriptor, such as `Goblin A`), height, radius, speed, sounds, sprite names; copy a similar monster's row.
3. **Stats row**: `assets_dev/engine/data_tables/monster_data.txt`, the same `#`, `Name`, `Picture` = the descriptor,
   level, HP, AC, attacks, resistances.
4. **Model binding**: `assets_dev/worlds/<world>/models/actors.yml`, an entry with `descriptor:` (the InternalName),
   `model:` (`worlds/<world>/models/<name>.glb`), `scale` (native stand height / model height), `yaw_offset`,
   `animation` (strides, `events` impact times, sockets, `look`), `clips` (engine role → clip name) and
   `attachments`. Copy an entry of a similar creature; MM9's are in `assets_dev/worlds/mm9/models/actors.yml`.
   A new key in the format goes into two places: the loader (`WorldFxSystem::buildActorModelBinding`) and the rules
   that the game's preflight and `oymap mod check` share (`game/maps/ActorModelBindingCheck.cpp`). A key the rules lack
   refuses the binding; the unit test "actor model rules accept every shipped binding" finds it. Rebuild Map Studio too.
5. **Check**:

   ```sh
   ./build/game/openyamm --headless-validate-actor-models --all-worlds
   node level_generation/creatures/claude_shared/check_viewer.mjs http://127.0.0.1:8912/<P>/review/viewer/ 120
   ```

   The first builds the binding of every `actors.yml` entry of every world against the monster tables and the model
   files and lists each problem. The second loads a review viewer in
   headless Chrome and switches every tier and clip (exit 0 only without an error); serve the repository with
   `python3 -m http.server 8912 --bind 127.0.0.1`. Our per-project `review/viewer/` folders are not in git; a tracked
   viewer to copy is `level_generation/creatures/hh_overseer_claude/viewer/` (`index.html`, `review.js`, a manifest of
   models and clips). Then look in the game, indoors and outdoors, at the party's distance:
   `./tools/run_game.sh --isolated <name> --world <world> --map <map> --set video.vsync=true ...`; the humanoid
   playbook's "In-game test locations" give fixed cameras.
