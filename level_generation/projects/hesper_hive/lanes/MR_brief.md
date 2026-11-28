# Lane MR: Hesper monster triangle budgets (2026-11-27)

The user: "OK for the hesper monsters - One-off monsters can be (bosses) can have up to 25k tris count, otherwise aim
for 10-15k for like "regular" mobs. we have a very good tris reduction pipeline, including like good lods from it and
everything, so use that."

Repo /home/pjasicek/github/OpenYAMM. Read AGENTS.md first: heavy jobs (a Blender bake is `tools/heavy.sh 16`, a game
run cap 6), game runs, process killing, no git, models installed only with `tools/install_model.py` from
`assets_source`.

## The pipeline

Read these before starting and follow them; don't invent a new route:
- `level_generation/creatures/RETOPOLOGY_PLAYBOOK.md`, the default route: texture-aware reduction, fix teeth and horns,
  review, install;
- `level_generation/creatures/LOD_PLAYBOOK.md` (`build_lods.py`, far UVs and textures, shadow LODs, its gates);
- `level_generation/creatures/REDUCTION_LEDGER.md`: add a row per model;
- `claude_shared/reduction_uv_audit.py` and `reduction_uv_closeups.py`. Reductions can push UVs off the painted charts:
  12 MM9 installs were rolled back for that.
- `claude_shared/TEXTURE_QUALITY_PASS.md` and `check_viewer.mjs`.
- `level_generation/GAME_ASSET_MODELLING_GUIDELINES.md` section 8.

Memory notes that apply:
- reduce until visuals or the rig suffer;
- monsters first;
- install reductions that look the same without asking;
- run the UV audit and read close-ups before every install;
- check the viewer yourself before calling anything ready;
- the arm-and-hand gate for humanoid clips;
- Hesper's creature projects have their own gates (lanes/V-C2.md: the arm and hand gate, the Gatekeeper horns,
  etc.). A reduction must not break them. Re-run the gate on every clip of a reduced humanoid or demon.

## Budget

The count is what the game draws at LOD0: body plus every attachment (weapons, armour, mantles, horns, crests) for
that descriptor.

| Kind | Budget |
| --- | --- |
| Bosses and uniques, used by one descriptor only (Hive Queen, Ossuary Tyrant, Sin-Harvester, Gatekeeper, Hierarch, Conductor, Lords Mraal/Xith/Lady Ssekh, Cinder Matriarch, Gullet Maw, Forgemaster, Vreth, Three-Jaws, Kennelmaster Vharg, Ashjaw, High Pyre, Crucible Mother, Brood Mother, The Swollen, Grafted Custodian/Ruin Warden, other named rows) | at most 25,000 |
| Regular mobs, every tier | aim for 10,000-15,000 |
| Immobile actors and machines (pods, hearts, turrets, columns, conduits, egg clusters, the Great Cannon, Bulwark) | regular budget |

- **Shared models:** where a boss shares a body model with regular tiers (`hh_noble` is used by the Noble tiers and
  the Lords; `hh_cerberus` by Three-Jaws and the Hound D / Hound II C tiers; `hh_pitlord` by the Pit Lords and the
  Ossuary Tyrant; `hh_overseer` by Kreegan C and Vharg), the body meets the regular budget. A boss's extra
  attachments may take it up to 25k.
- **Attachments must get LODs too.** Today the attachments of the Pit Lords (34k), the Ossuary Tyrant (46k) and the
  Sin-Harvester (22k) draw at full detail at every distance. Build their LOD ladders with the LOD playbook.
- **Overseer** (`hh_overseer.glb`): its LOD0 is 38,907 against an LOD1 of 8,120, so its LOD0 looks unreduced. Check
  whether a reduced export exists before reducing again.

Current counts per descriptor are in the orchestrator's table. Recompute them from
`output/hesper_hive/root/worlds/hesper/models/actors.yml`, parsing the GLBs for LOD0-3 per mesh plus attachments.
Models already inside budget (Harrower about 14.4-15k, Brood 13.9k, the machine drone, the ganglion, the egg
clusters, the conduit and the column) stay as they are unless a rule above says otherwise.

## Order and coordination

- **Common monsters first** (largest gain in play): Pit Lords, Overseer/Kreegan C, Kreegan Trooper, Ashkite, Hound,
  Lancer, Pyre-Gog, Cinderling, Gloamer, Bile Bloat, Crawler, the Sentinel machines and turrets, the pods and hearts,
  Bulwark, Siege Turret, Great Cannon. Then the bosses over 25k.
- **Installs:** do them through each creature project's own install path (`binding.yml`, `install_model.py`), so the
  Hesper world build picks them up.
- **Lane HR** is moving Hesper into `assets_dev` right now (`lanes/HR.md`; the shared root may link to `assets_dev`
  once it mounts). Its model and texture cooks (its step 6) wait for this lane. Install under
  `flock output/hesper_hive/world_install.lock`, and write each install into `lanes/MR.md` so HR knows what changed.
  Tell the orchestrator when you are done: HR's cooks start then.
- Run at most two heavy jobs at once, and up to two sub-agents of your own.
- After installing:
  - windowed loads of maps that place the reduced monsters, with 0 load failures;
  - `tools/item_model_shapes.py` if it applies;
  - the Hesper suite;
  - an in-game capture sheet of the reduced families beside their old versions (same tier and pose), so the
    orchestrator can check that they look the same.
- Review page: `output/hesper_hive/MR/review/index.html` with before/after per model (viewer shots, close-ups,
  triangle counts per LOD). The orchestrator publishes it.

## Report (under 350 words)

- per model: before, after and LODs;
- what you skipped and why;
- gate results;
- the install time;
- the review page path.
