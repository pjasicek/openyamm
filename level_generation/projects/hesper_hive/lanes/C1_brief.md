## Common rules for both C1 creature agents (lane C1 of the Hesper hive slice 1, repository /home/pjasicek/github/OpenYAMM)

Read first, fully: `level_generation/projects/hesper_hive/PLAN.md` (§4 quality bars, §6 rules), `DECISIONS.md` there
(H-3 palette, H-7/H-8 C1 decisions: descriptors, sizes, tiers), `lanes/W.md` (installer `--root`, later ids/monsters),
AGENTS.md and CLAUDE.md creature rules, then `level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (fully, incl.
quick start and the arm and hand gate), `CLAUDE_CREATURE_TEXTURES.md` (region masks + ramps, emission section),
`claude_shared/TEXTURE_QUALITY_PASS.md` §0, `LOD_PLAYBOOK.md` (far LODs from `lod_repair_claude/`),
`.agents/skills/creature-to-3d/SKILL.md` (+ references/full-production.md), `level_generation/creatures/ANIM_LIBRARY.md`,
`tools/CREATURE_REVIEW.md`, `engine/render/MODEL_RENDERING.md` (attachments, sockets, events, emission).
Reference projects: `mm6_gob2_claude/` (rig-first gated route on a non-human body, humanoid-set clips; copy its
`scripts/` and adapt), `mm6_bar1_claude/`, `mm6_natm_claude/`, `mm6_wdm_claude/` (winged demon: wing bones, flap),
`hes_crawler_claude/` (Kreegan emission per tier, `scripts/build_runtime.sh`), `mm9_imp_claude/` (imp, texpass UVs).

This is a NEW design from the Hesper concept, not an MM sprite: the authority is the concept crop
`source/concept_crop.png` and the gated HD masters in `references_hd/` (no native sprites, no native palettes:
ramps come from the concept and decision H-3/H-7). Materials: dark red flesh, purple-black chitin, bone horns/claws/
teeth, ember-orange cracks/veins that GLOW (emission mask from the painted cracks, per-tier factor, gentle pulse).

Deliver full production: Meshy model (Smart Topology already submitted by the lead, see below), fitted rig
(humanoid source-frame route; G1-G7 and the arm and hand gate on every clip), clips the engine binds for a monster
(`standing, walking, attack_melee, attack_ranged, hit, dying, dead, fidget` + `animation.run` and strides; read
actors.yml rows such as `BGoblin A` in `assets_dev/worlds/mm6/models/actors.yml` for the shape; clips from the local
anim library first: humanoid set / Mixamo, `meshy_anim_library.py check` before ANY paid animation), textures by the
current pipeline (UVs from `claude_shared/uv_atlas.py` defaults = PartUV + seam pass + sparrow, gate the layout
before paint; Meshy retexture `meshy-7`, `enable_original_uv: true`, `texture_resolution: "4k"` from the HD masters,
colour downsampled once to 2K (or 1K + 1K head set), gentle grade, `gutter_fill.py` last; `texture_quality.py`
targets met: atlas >= 65 % (about 70), spread <= 1.3, fragments <= 3 %, stretch p90 <= 1.5), region mask + ramps
for tiers A/B/C and the boss variant (KHR_materials_variants skins), emission, LOD0/1 then LOD2/3 via the
lod_repair route, `check_winding.py` 0 inverted, floor audit, viewer check.

Install: `python3 tools/install_model.py <export>.glb --world hesper --root output/hesper_hive/root` (lane W's
option; never install without `--root`, never write `assets_dev`). Name files `hh_*.glb`. Write a `binding.yml`
fragment in your project (actors.yml rows per tier and boss variant: descriptor, model path
`worlds/hesper/models/hh_<x>.glb`, scale, yaw_offset, animation block with run/strides/look/sockets/events, clips,
skin, attachments) for lane W to merge; do not edit `world/` or any other lane's files.

Captures: creature viewer through `python3 tools/run_creature_review.py` (see tools/CREATURE_REVIEW.md) and, once
lane W's root `output/hesper_hive/root` exists with your bound rows, the game (`SDL_AUDIODRIVER=dummy
./tools/run_game.sh --isolated c1-<name>-<n> --assets output/hesper_hive/root ...`, through
`level_generation/projects/hesper_hive/tools/slot.sh 6 ...`; binary `build-hesper/game/openyamm` when it exists,
else `build/game/openyamm`). If the root or the bound rows do not exist yet, do the viewer captures and say so.
LOOK at every capture you call done.

Rules: never git add/commit/stash/reset/restore; own files only (your project folder, `assets_source/worlds/hesper/
models/hh_<x>*.glb` through the installer, the root copies the installer writes); heavy jobs (Blender, game runs)
through `level_generation/projects/hesper_hive/tools/slot.sh <cap> <cmd...>` (Blender 16, game 6), which wraps
tools/heavy.sh; Blender through `tools/run_creature_blender.sh` (or `/snap/bin/blender --background` as the
playbook says) inside a slot; Meshy only through `./tools/run_creature_meshy.sh --project <P> --state
creature_3d_progress.json --token <T> ...`; log EVERY Meshy job in `level_generation/projects/hesper_hive/SPENDING.md`
(append a row `| date | C1 | <job> | <credits> | 0 | <running Meshy total of the whole table> | <ElevenLabs total> |`
under `flock output/hesper_hive/locks/spending.lock`). Your Meshy budget is the workspace budget (750); expect to
spend far less (Smart Topology 5, auto-rig 5 for joints, retexture 10 per set, props 5-30). Wait on your own PIDs,
never `pgrep -f`. Scratch under `output/hesper_hive/C1/`. Codex image generation (for prop/head references) through
`level_generation/creatures/claude_shared/codex_slot.sh codex exec ...` as in CLAUDE_HD_MASTER_REFERENCES.md.
Design questions: concept first; else the cheaper-to-undo option, and tell the lead (in your final report) so it gets
a DECISIONS.md row; do not edit DECISIONS.md yourself.

Keep `<P>/README.md` (route, numbers, gates, deviations) and `<P>/creature_3d_progress.json` current as you go, so a
fresh session can resume. Work until the creature and its boss variant are installed, bound in your binding.yml and
captured, or until you reach about 300k tokens of context; then stop with the README current.
Final message: DONE / STATE / REQUESTS (for lane W or others) / DECIDE / NEXT, with paths and gate numbers.
