## Common rules for the V-C2 creature agents (lane V-C2, Hesper map 2; repository /home/pjasicek/github/OpenYAMM)

You are a production sub-agent of lane V-C2 (map-2 reworked creatures). The lead keeps `lanes/V-C2.md`; you keep your
own project's `README.md` and `creature_3d_progress.json` current at every step so a fresh session can resume.

The K7b brief [K7b_brief.md](K7b_brief.md) applies to you unchanged (read sections "Read first", "Route and quality
bars", "Install and data", "Process rules") except where this file says otherwise. Replace "K7b" by "V-C2" in owner
names, scratch paths and SPENDING rows.

### Read first (fully, in addition to K7b_brief's list)
- `MAP2_PLAN.md` (rules: stopping processes, decisions, H-77 colours, KS death rates, H-72 levels).
- `DECISIONS.md` H-3, H-4, H-47, H-72 to H-77.
- `maps/MAP2_CREATURES.md`: your families' rows and the **Boss silhouettes** table; your dungeons' `maps/dNN/PLAN.md`
  "Monsters" sections and boss fights.
- `level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md` fully, including the **Arm and hand gate** (run it on
  every bound clip before you show or install anything).
- `lanes/C2.md`, `lanes/K7a.md` (how the Kreegan bodies were reworked: new UVs, one new 4K paint, add-ons fitted to bone
  rest frames on the MM6 Demon bodies), `lanes/KC.md` + `tools/kc_apply.py` (H-77 colours), `lanes/KS.md` (death_rate).
- Your old `hes_*` projects' READMEs and the reworked sister project of your body (below).

### Route (lead decisions, cheaper to undo; recorded in lanes/V-C2.md)
1. **Body set carried over, not repainted.** The old Lancer and Harrower bodies are the MM6 Demon body of
   `hes_kreegan_claude` (= `hh_drudge.glb`'s source); the old Noble, Conductor and Hierarch bodies are the winged
   `hes_kreegan_winged` (= `hh_overseer.glb`'s source). Those bodies already have an H-4 layout and a new 4K hellworld
   paint: `hh_kreegan_claude` (`work/uv_v1.npz`, composed body maps, HSD region mask) and `hh_overseer_claude`
   (`work/uv_body.npz`, `work/uv_head.npz`, composed body and head maps). Carry the layout and maps onto your body
   triangles (match triangles in the rest pose; split vertices along the new seams; skin removed under armour stays
   removed). Gate: `texture_quality.py` on your body set matches the sister's numbers; a rendered close-up shows no
   seam or smear. Only if a body does not match (topology changed beyond cuts) does it get its own layout and paint.
2. **Every other texture set gets H-4:** new `uv_atlas.py` layout (gated), new Codex HD masters in the hellworld look
   (H-3; masters painted onto rest-pose guides of the actual part, as hh_overseer_claude's `render_views.py` did), one
   4K `meshy-7` retexture, compose, ramps, emission, gutter fill last. Merge small parts into one atlas where density
   allows (fewer credits). Meshes, rigs, clips, grips and event times are kept.
3. **Silhouettes (H-73).** Before any paint, render each named boss of yours in black silhouette (front, side,
   three-quarter, at its scale, next to its family's A tier) and compare with its line in MAP2_CREATURES.md "Boss
   silhouettes". Build what the line asks for and the old model lacks (horns, crests, collars, aprons, tail-cloth,
   pauldrons, weapons, wing pose) as rigid add-ons by K7a's kit route (Codex part master, Smart Topology 5, 4K paint
   10, `fit_parts.py`-style bake into the bone's rest frame, contact/floor gates), or by scale/wing pose/clip choice
   where that is enough. Put the silhouette sheet (before/after) in your `review/`.
4. **Colours (H-77)** from the palette table in `lanes/V-C2.md` (tiers apart by value: A mid, B dark, C pale or
   gilded; glow ember / yellow-hot / white-gold; violet glow only for uniques). Add your models to
   `tools/kc_apply.py` `SOURCES`/`SKINS` (and `HSD_MODELS` for an HSD-mask body) with targeted Edit calls touching only
   your lines (other lanes edit the same file), then `kc_apply.py build <model>` and `kc_apply.py install <model>`; a
   plain install turns tiers red.
5. **Death rates (KS):** measure each bound death clip; set `death_rate` in your binding so the death lands near the
   MM median (about 1.3 s; bosses about 1.6 s to keep weight). Burn-away deaths stay at 1.
6. **Gates on every bound clip:** `claude_shared/gates/run_gates.sh` with your `gates.json` (arm and hand gate:
   contacts, wrist swing, forearm twist, hand stretch, soles), floor audit, winding (0 inverted), detached parts, viewer
   check. Old projects left some numeric fails: fix every fault visible at fighting distance (hand or prop through the
   body, prop through the floor, a floating or sunk corpse) and list the rest with numbers.
7. **LODs:** LOD2/3 through `lod_repair_claude/scripts/repair.py --world hesper` after the texture change; shadow LODs.
8. **Data:** `binding.yml` in your project with the descriptors below; `proposal_monsters.yml` with rows in
   `world/source/monsters.yml`'s family shape (levels from the dungeon plans and H-72) for lane V-W. Do not edit
   `world/` (no map-2 rows exist yet; build_world.py leaves unknown descriptors out with a warning, which is expected).
   Never bind a descriptor another fragment binds (build_world.py fails on a double binding).
9. **In-game capture:** rows do not exist yet, so capture on a scratch hard-link root (as K7a's
   `hh_kreegan_lords_claude/scripts/capture_ingame.py` did: a copy of `output/hesper_hive/root` with hard links and an
   actors.yml that binds your models to existing Hesper rows) under `output/hesper_hive/V-C2/<you>/`. Capture outdoors
   on Kreegfall (`hh_kreegfall.odm`, as `tools/kc_capture.py outside`) and indoors in a built dungeon (`hh_d04.blv` or
   `hh_d08.blv` if it exists), every tier and boss at fighting distance. LOOK at every capture.

### Process
- Heavy jobs only through `level_generation/projects/hesper_hive/tools/vc2_heavy.sh <cap> ...` (Blender 16, game run 6):
  MAP2_PLAN.md "Two slots per lane", at most two heavy jobs running or queued for the whole lane; at most one of
  yours at a time; batch several parts into one Blender run. Stopping processes: never kill a parent/grandparent PID or any PID you have
  not just checked with `ps -o pid,ppid,cmd -p <pid>`; kill only your own saved worker PIDs, or use `timeout`.
- Meshy lease: `python3 tools/creature_workspace.py claim --project <P> --identity hesper:<project> --owner V-C2-<you>
  --state creature_3d_progress.json --budget <your budget>`; one submission in flight at a time; every job logged in
  `SPENDING.md` under `flock output/hesper_hive/locks/spending.lock` with lane `V-C2` (read the last row's running
  totals inside the lock). Release the lease when done.
- Design questions: concept and MAP2_CREATURES.md first, else the cheaper-to-undo option; list it under DECIDE.
- Work until your creatures are installed through kc_apply, bound (binding.yml), gated and captured, or until about
  300k tokens of context; then stop with README current. Final message (under 400 words): DONE / STATE / CREDITS /
  GATES (numbers) / SHEETS (paths) / INSTALLED (paths) / REQUESTS (V-W rows, Lua, behaviours) / DECIDE / STUBBED / NEXT.
