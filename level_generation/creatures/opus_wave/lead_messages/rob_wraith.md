# rob_wraith: the three Rise of Baa wraiths on the new wight (lead F, 28 December 2026)

User, 28 December: "rise of baa - sure" to the question whether the three wraiths get the new wight too.

`C` = `/home/pjasicek/github/OpenYAMM/level_generation/creatures`, project `<P>` = `C/rob_wraith_opus`. One Claude worker, alone, to the end.

## Goal
One new `engine/models/rob_wraith.glb` (skins `rob_wraith_a`, `_b`, `_c`) on the installed new wight `assets_source/worlds/mm7/models/mm7_m430.glb`: same
body, rig, ten clips, dagger, far levels and shadows. **The clips and the accepted shape of the body stay as they are.** Only what sets each wraith apart is new.
References: `<P>/work/lead_reference.png` (all three at full size), `C/rise_of_baa/native/xm1223|xm1224|xm1225/` (A, B, C; standing views, attack, die, dead, fidget),
HD masters `C/rob_wraith_claude/references_hd/{,tier_b/,tier_c/}`. The Maestro pictures win over the masters and the old model. The old model for comparison:
`assets_source/engine/models/rob_wraith.glb`, rows BaaWraith A to C in `assets_dev/engine/layers/rise_of_baa/actors.yml`.

## What a player must recognise
| | A Plague Wight | B Fester | C Tormented Wraith |
|---|---|---|---|
| Robe | dark bottle green cloth, torn hem | violet-blue satin with a dark ring/check pattern and white sheen, torn hem | grey coarse wool, **brown sleeves from the elbow down, brown hem band** |
| Collar | small brown turned-down collar | **high standing collar, plain violet, dark edge**, broad points on the shoulders | broad flat black collar with points on the shoulders |
| Chest | rust-brown bare skin in a deep V | the same | pale cloth or skin in the V |
| Head | brown-grey mummy, dark sockets, **white hair at sides and back** | **bald, no hair**, brown-grey, **white glowing eyes** | pale grey-white face, white hair, **red glowing eyes, spiked iron crown** |
| Hands | brown | brown | pale grey-white |
The rope belt of the wight is not in these three; hide it or let it go under the cloth if that is simple, else colour it like the robe.

## How (proposal; better ways are welcome)
- Copy the scripts you need from `C/mm7_m430_astra/{claude,scripts}/` into `<P>/scripts/` and work from its `work/claude/` data (read-only). Never run `mesh.py 0`,
  `hidden.py` or `uv.py` there. UVs of the near model stay.
- Differences by texture: own body and head base colour per wraith is allowed here, because pattern and materials differ, not only colour (look at how
  the old rob_wraith did it); masks and ramps where a ramp is enough. Watch the memory: normal and ORM maps shared.
- Pattern of B: laid over the robe in rest-pose space so that it runs across UV seams, following the folds, not stretched. The sheen belongs into the roughness, painted highlights only faint.
- Collar and crown are real geometry. They may be part of the body mesh in their own primitives (a variant that does not wear them gets a material that draws
  nothing) or attachments on a node of the body. Choose what works in engine, far levels, shadow and death; the engine must not pay for hidden parts more than needed.
- B without hair: the skull behind the hair must be closed and painted.
- Glowing eyes: look how other installed creatures do it (emissive or the engine's eye glow) and use that way.
- Paint-over with Codex pictures (`C/PAINT_OVER_TEXTURING.md`) where new surfaces need it: faces, collars, crown, chest, wool. No Meshy.
- LOD0 at most 12,500 triangles for each wraith including collar and crown; LOD1 3,400 to 4,100, LOD2 1,350 to 1,650, LOD3 700 to 950. The far atlases need the three looks too.

## Rules
`C/opus_wave/lead_messages/leadf_workers_20261227.md` (all of "Rules") and `leadf_faster_20261227.md` (what is worth repairing; at most two tries per fault) hold here. The first list under
"Read first" is not needed in full: read `BATCH7_NOTES.md`, `PAINT_OVER_TEXTURING.md`, the README and newest HANDOFF section of `mm7_m430_astra`, and `C/rob_wraith_claude/README.md`.
Heavy jobs: `C/opus_wave/leadf_heavy.sh rob_wraith <cap GB> <command...>`.

## Steps
1. New geometry and first paint of all three, near model, in the game beside the Maestro pictures. No stop; go on when it holds your own look at full size.
2. Far levels, shadows, gates (walk, contacts of collar with chin, hair and raised arms, corpse, holes, `check_glb.py`, texture quality, game by day, in a dungeon, in a fight).
3. **STOP:** `<P>/ready/` with `rob_wraith.glb`, attachments if any, `actors_rows.patch` against today's live `rise_of_baa/actors.yml` (impact `.600`, the new dagger
   `worlds/mm7/models/mm7_m430_dagger_astra.glb`), the cook settings file if one is needed (`assets_source/engine/models/rob_wraith.cook.yml` exists), `sha256.txt`, `INSTALL.md`; boards: `all_three.jpg` (Maestro, old, new
   side by side), `heads.jpg`, `game_day.jpg`, `game_dungeon.jpg`, `attack.jpg`, `death.jpg`, `far.jpg` in `<P>/review/stop/`.
Keep `<P>/README.md` and `<P>/HANDOFF.md` short and up to date.
