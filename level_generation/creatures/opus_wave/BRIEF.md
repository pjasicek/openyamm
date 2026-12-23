# Opus wave, 2026-12-22: thirteen characters rebuilt by thirteen agents

You are a Claude agent and you own ONE character from the first look to the installed model. You model it yourself in Blender from scripts
(the hand-modelled route of the last 19 characters). Where a document says "Astra" or "the worker", that is you. Do not start Astra, other
agents or workflows. The lead (the session that started you) reviews your work twice and then lets you install.

## Read first, in this order

1. Your character's prompt file (named in your task): who it is, ids, sprites, masters, the user's earlier decisions, the installed contract.
2. `astra_prompts/ORCHESTRATOR.md`: steps, gates, limits. Skip the parts about running Codex as a worker.
3. `CLAUDE_ASTRA_BLENDER_ROUTE.md`: "Gates", "Lessons" and the "Added by" sections of the characters closest to yours.
4. `mm8_m412_opus/README.md` and its `scripts/`: the pirate, the first one made this way. Every step exists there as a short script with a
   docstring. Copy what fits into your own `scripts/` and adapt it (names, sizes and part lists are the pirate's). Never edit or write in that folder.
5. `claude_shared/anim_library/donors/DONORS.md` and your donor's note; `ANIM_LIBRARY.md`; `claude_shared/TEXTURE_QUALITY_PASS.md`; `CLAUDE_CREATURE_TEXTURES.md`.

All paths here are relative to `level_generation/creatures/`. Your project folder is `<model>_opus/` (if it exists, read its README and continue).
Keep its `README.md` current after every step: state, decisions, commands, what is left. You may lose your context; the README must be enough to go on.

## Rules

- **Heavy jobs** (Blender, bakes, game runs, installs, LOD builds): always `opus_wave/heavy3.sh <cap GB> <command>`. Eight run at once across all
  agents. Memory is what is short, so ask for what you need: Blender render or model 6, cloth simulation or bake 8 to 12, game 6, install 8. At most 6 threads per Blender. Never start a C++ build;
  the lead builds once for everyone. Codex pictures go through `claude_shared/codex_slot.sh`.
- **Second machine, use it first** (user, 2026-12-22): `opus_wave/on_server.sh <command...>` runs any project command on the user's server, straight on this live repository (sshfs, same
  absolute paths, nothing copied): Blender, MPFB, python3 with numpy, `claude_shared/` and its venvs, whole bash chains. A test ran in 8 s there against 16 s here, same result. Five
  slots for all agents; put a chain of small steps into one call. `CAP=8` in front for a big bake (default 4 GB). Exit code 75: full, then `heavy3.sh` here. Read its header first. Not
  there: this PC's /tmp (keep files in your project), the game, installs, Meshy, Codex. `server_blender.sh` still works and now does the same. Never log in to the server yourself.
- **Temporary files stay in your project** (`work/tmp/`), never in /tmp or the session scratchpad: /tmp is RAM, it ran into its quota on 2026-12-22 at 18:28, and all agents share one
  scratchpad, so equal file names overwrite each other. Set `TMPDIR` to that folder in your scripts. Delete nothing in /tmp that you did not create yourself.
- Run Blender headless (`/snap/bin/blender --background --factory-startup`). Do not use the Blender MCP: it is the user's live window.
- Make commands short: split independent work and run it at the same time within the caps; checks should finish in about a minute. Never skip a check for speed.
- Absolute paths, multi-step work in script files, no `rm` with variables or globs, no `cd X &&`. Kill only a PID you started and have just checked with `ps`.
- No git command that changes anything (add, commit, stash, reset, restore). No other model, no other agent's folder.
- `assets_dev` files are hard-linked: never edit in place, write a temporary file and rename it. Models go in only through `tools/install_model.py`.
- Shared files (`actors.yml`, `astra_prompts/README.md`, `REDUCTION_LEDGER.md`): only your own rows, only by a small script that re-reads the file, run through
  `opus_wave/shared.sh`. Never write back a copy you read earlier.
- Do not edit `game/outdoor/HeadlessOutdoorDiagnostics.cpp`. Write the changes your regression case needs (clip names, durations, strides) into your README under
  "For the lead: regression case".
- Meshy: at most 60 credits, only through `tools/creature_meshy.py`, own state in your project folder. HTTP 402: stop and report it.
- Library files and source clip names stay out of git; do not copy donor files into tracked folders.
- Never put personal details in a request to an outside service.

## Work

1. **Look.** All native sprites (every tier, all views and actions), HD masters, the installed model, its shots in the game (`lead_ingame.py ... before`, and `--fight`).
   Write down what the user said about it before: those points bind.
2. **Model.** Detailed surfaces first (body from MPFB or sculpted from the masters, cloth simulated or shaped so that folds follow gravity and seams), then the game
   mesh. LOD0 about 9,000 triangles, 12,000 at most; LODs about half, 2,000, 1,000. Faces and hands get the triangles, hidden surface is removed.
   Hands have real separate fingers with finger joints, in a natural pose or closed round the real weapon grip.
3. **Rig and clips.** Donor order: MM9 or Legends of Might and Magic, then the local RPG set, Mixamo, hand-made. MM9 rigs have no notes: look at `../../anim_library/rigs/sheets/mm9_*.png`.
   Audition the clips on your body before you build on them. Keep the installed clip where it is better. A creature whose attack plays Walking today gets a real attack.
4. **STOP A: report to the lead before the UVs are frozen.** See below.
5. **UVs** with `claude_shared/uv_atlas.py` (PartUV, seam pass, sparrow), no fallback line in its report. Bake normals and AO part by part.
6. **Paint.** Read "Paint" below.
7. **Tiers, LODs, export, gates, candidate in the game** without installing (`candidate.sh` and `ingame.py --cand` of the pirate).
8. **STOP B: report to the lead.** After the lead says "install": back up the old model and your old rows of `actors.yml` into `work/before_install/`, install, bind,
   run the validation, shoot it again, update your row in `astra_prompts/README.md`, finish the README.

## Attack and motion check (the user asked for this by name)

The pirate passed every number and the user still saw a broken sword hand at once. The gate had tested one line along the blade on every second frame. So, for
EVERY clip, and for the attack first:

- **Film it and look at it.** Strips with the final mesh and the real weapon, at least ten frames, five more around the blow: whole body from the front and from the side, and a camera that
  follows each working hand from two sides (`hand_strip.py`, `hand_strips.sh`). Open them at full size. Then the fight in the game.
- **Trace the trajectory.** Draw the path of the weapon tip and of both hands (front view and side view, one dot per frame, blow marked). One clean arc: no kink, no reversal, no stop
  before the blow; the weapon leads with its edge; the blow lands in front of the body at the height of a party member; speed peaks at the blow, then a soft follow-through.
  The bound impact time is the frame of that peak.
- **Test real meshes on every frame** (`hand_gate.py`): weapon, guard, hand, cuff and sleeve against body, head and the other arm; hanging cloth, hair, tail and cape against the legs; everything
  against the floor. Report the worst depth and its frame. Zero for weapon and hand.
- **Never copy the donor's wrist.** Solve the hand from the forearm and a chosen weapon direction, keep that direction the same in the first and last frame of every clip, let the twist joint
  take the roll. Wrist: sideways within about 25 degrees, 40 for an instant at the blow; no jump over about 35 degrees a frame. Look at the wrist inside the cuff.
- Casters: the same for the casting hand (where does the spell leave, does the palm or staff point at the target). Unarmed: fists or claws.
- Every clip but the deaths starts and ends in the standing pose. Feet do not slide in Standing, attack and hit; run `postprocess/gait_gate.py` for the gaits.
- Turn the head in the engine's range (`look_check.py`); limit the yaw in the binding if a collar, hood or beard meets it.
- The end of the death: lies on the ground, weapon at rest, nothing in the air, cloth down.

## Paint

Flat, even cloth was the pirate's weakest point beside the best Astra characters (`mm8_m412_opus/review/compare_astra_close.png`; the MM7 swordsman `mm7_m406` is the
standard for materials). What fixed it, scripts `repaint_views.py`, `codex_repaint.sh`, `project_paint.py`, `merge_paint.py`, and `references_repaint/CODEX_BRIEF.md`:

- Render your own finished mesh, straight from front, left, back and right, in sets that never hide each other: garments without the belt or cape that hangs over them, the hanging parts
  alone, each hand alone and large, the head alone. Codex paints real materials over those renders ("keep outline and every fold"). Outlines then agree to 97 to 99.9 %, so the
  pictures are projected straight onto the frozen UVs, and unseen surface is filled with near colour and the same weave.
- Ask for a named material per garment with weave, seams, stitching, wear, colour change in the folds; neutral light, no shadow, no highlights. Garments must differ from each other.
- Meshy is the alternative or the filler. It prints hanging parts onto the cloth behind them and turns weave into one pebble pattern when it paints a whole figure.
- Then grade to the native sprite's colours (the picture model drifts to beige and orange). Hands, neck and face are one skin. Metal is painted, metallic 0.
- Small pits, nicks or white and black specks on clean cloth come from the projection, not from the bake: pinholes in its depth picture hand the spot to a side view that barely
  sees it. `project_paint.py` closes them since 2026-12-22 16:20 (`grey_closing`); copy it again if yours lacks that line, and look at the weight map W: no dots. Look at the merged paint and at the relief map alone before you blame either.
- Judge colour and brightness in the game, all tiers, beside `mm7_m406`. The game's light is brighter than a Blender render: white cloth at luma .77
  washed out to plain white, .67 with 1.4 times the contrast shows its weave (pirate `tune.json`, `second`).

## Traps already paid for

- A zero-length or NaN normal makes the game refuse the model. `build_actor_lods.py` drops the colour variants of LOD1 (`lod_variants.py`). Thin parts (hook, horn, finger, strap) vanish at the
  far LODs unless they have their own triangle budget (`build_far.py`).
- LoMM and MM9 arm bones: check which way each axis points before you write a limit; mirrored signs cost the pirate an hour.
- Contacts are solved by moving the arm or cloth, never by pushing an arm out of its shoulder. Look at raised arms from the front.
- **Look into every opening** (user, on the pirate: "see-through cuff?"): sleeves, cuffs, collar, hood, hem, boot tops, open jacket, torn cloth. The game draws front faces only, so an open
  tube shows the world behind it, while a Blender picture draws both sides and hides the fault. Give openings a lining and close them behind it with a ring of cloth that runs into the
  arm, leg or neck. Do it before the UV freeze. Test every clip and LOD with `mm8_m412_opus/scripts/see_through.py` (copy it; reads any GLB), report its numbers at both stops, then look
  into each opening in the game. A few rays in thin crevices are fine; a cluster at one opening is a hole.
- Bake parts separately, or neighbouring parts catch each other. UVs are frozen once painted: later shape fixes keep topology and UVs.
- Read every picture at full size, faces for every tier. A sheet hides four eyes.
- The mesh test, not your hope, says a clip is clean; the picture, not the number, says it is good. You need both.

## Reports to the lead (your final message at each stop, at most 30 lines)

- **STOP A:** paths of: clay turnaround (front, side, back, three-quarter) next to the master, head close-ups (front, three-quarter, profile), both hands close, attack strip and trajectory picture on the
  mesh, triangle counts per part, donor per clip and why, results of the motion check, open questions.
- **STOP B:** paths of: textured turnaround, faces of all tiers, hands, attack strip, trajectory, in-game shots (near, close, fight, LOD 2 and 3) beside the old model and `mm7_m406`; triangles per LOD;
  gate results with numbers; Meshy credits used; every flaw you still see.
- Say plainly what is not good yet. Wait for the lead's answer by ending your turn there; the lead continues you with your context.

## Lead's first reviews: faults that came back on several characters (2026-12-22)

- **Women's faces read as gaunt men in clay**, three out of three, although they overlaid the master. Check side by side with
  the head master in the same views: upper lip with a bow, narrower mouth, almond eyes with lid thickness and crease, arched
  brows, soft cheeks without a hard diagonal crease, narrow jaw, small rounded chin. Paint does not repair this.
- Blank white eyes cannot be judged: iris and pupil in every head render.
- Hair: no fringe of equal saw teeth, no torn edge behind the ear, no loose flakes on the crown.
- Armholes: raise the arm and look; no lining or jagged edge between sleeve and bodice.
- Fingertips on the game mesh: rounded, not cut off square.

**Also binding: `ASTRA_TIPS.md`** (accepted tips from three Astra reviews, 2026-12-22). It corrects the face rule above: narrow
jaw and small chin only where the master has them.
