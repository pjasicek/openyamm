# MM6–MM8 model rework on MM9 and LoMM rigs, and the Xeen leftovers: orchestrator brief (2026-12-02)

You orchestrate this job. Agents run `codex exec` workers; you spawn them, review what they return, install, and
report to the user. This file is the whole job: what the user asked, what exists, the rules, the work list in order,
the procedure for each model, and what to bring back. Read it fully, then the documents in §2.

## 1. What the user asked

- 2026-12-02: "generate or regenerate other models/npcs which make sense and/or recreate the ones we have in poor
  quality", using Codex.
- After a first audit came back with almost nothing to do: "like from MM6-MM8 only the cleric? no peasants,
  humanoids, monsters, ... etc? using e.g. the rigs/anims from mm9 stuff (which is good)?"
- 2026-11-11 (still standing): donor skeletons and clips from MM9 **and** Legends of Might and Magic (LoMM) are
  approved for MM6–MM8 rebuilds, **except the MM9 Dragon**, whose clips do not fit
  ([REBUILD.md](../audit_mm678_20261111/fixes/REBUILD.md), [ANIM.md](../audit_mm678_20261111/fixes/ANIM.md)).

**The quality bar is MM9:** its models, textures, rigs and clips. The bar is not "close enough to the sprite".

## 2. Read first, in this order

1. `AGENTS.md`, then [Asset generation](../../../devdocs/agents/ASSET_GENERATION.md).
2. [Model batch orchestration](../MODEL_BATCH_ORCHESTRATION.md): workers, limits, spending, the reduction route,
   acceptance and Xeen rules. This brief assumes it.
3. [The 2026-11-11 audit README](../audit_mm678_20261111/README.md) (findings, method, fix-pass results) and
   [options_mm9_lomm.md](../audit_mm678_20261111/options_mm9_lomm.md). The second explains why MM9 looks better,
   which MM9 or LoMM skeleton fits which MM6–MM8 family, and what LoMM holds.
4. The 11-11 fix-pass rules. Their procedure still applies:
   - [fixes/COMMON.md](../audit_mm678_20261111/fixes/COMMON.md): leases, starting point, install and checks, limits;
   - [fixes/REBUILD.md](../audit_mm678_20261111/fixes/REBUILD.md): the donor route and the pilot order;
   - [fixes/LEDGER_rebuild.md](../audit_mm678_20261111/fixes/LEDGER_rebuild.md): what happened to each rebuild,
     including the Guard pilot's findings;
   - [fixes/ANIM.md](../audit_mm678_20261111/fixes/ANIM.md): clip fixes and attack donors.
5. [The 2026-12-02 re-audit queue](../audit_mm678_20261111/now_20261202/QUEUE.md): today's numbers, the reduction
   list, clip faults and the Xeen leftovers. §5 below takes them over.
6. The production playbooks your workers follow (each worker reads the ones its model needs):
   - [HD master references](../CLAUDE_HD_MASTER_REFERENCES.md): step 0, five Codex masters from the native sprites;
   - [Humanoid NPC playbook](../CLAUDE_HUMANOID_NPC_PLAYBOOK.md) with its arm and hand gate, and the
     [non-humanoid playbook](../CLAUDE_QUADRUPED_PLAYBOOK.md);
   - [Creature textures](../CLAUDE_CREATURE_TEXTURES.md) and the
     [texture quality pass](../claude_shared/TEXTURE_QUALITY_PASS.md);
   - [Modelling guidelines](../../GAME_ASSET_MODELLING_GUIDELINES.md),
     [LOD playbook](../LOD_PLAYBOOK.md) and [retopology / reduction](../RETOPOLOGY_PLAYBOOK.md);
   - MM9's own routes: [MM9_HUMANOID_BRIEF.md](../claude_shared/MM9_HUMANOID_BRIEF.md),
     [MM9_ANIMAL_BRIEF.md](../claude_shared/MM9_ANIMAL_BRIEF.md),
     [MM9_TEXTURE_PASS_BRIEF.md](../claude_shared/MM9_TEXTURE_PASS_BRIEF.md);
   - `.agents/skills/creature-to-3d/SKILL.md`: scope, spending and resume rules;
   - [anim_library/README.md](../../../anim_library/README.md): check it before buying any clip.
7. For Xeen items only: `devdocs/xeen/AGENT_GUIDE.md`, `devdocs/xeen/MODEL_REMAKE_PLAN.md` §8,
   `devdocs/xeen/DECISIONS.md` (D-243, D-244).

## 3. Where things stand (2026-12-02)

- **Coverage.** All 655 MM6–MM8 monster rows have a 3D body: 185 models. None borrows another family's body.
  Where a family's tiers share one skin, the native tiers share one palette too.
- **Fix pass of 2026-11-11.** 66 models were retextured; clips were fixed on about 30; the 16 blandest attacks were
  re-animated.
- **The gap to MM9 now is motion and rig quality** (`now_20261202/scores.csv`):
  - 74 of 174 attacks are under 75 % of MM9's energy for the same body type, and 44 are under 60 %;
  - 114 models use procedural or hand-authored clips for at least one role.
- **On MM9 skeletons and clips today:** only the Guard (`mm6_gua`), the Thief (`mm6_thf`), the Merchant
  (`mm6_mer1`) and PeasantF1 (`mm6_pfem`), all rebuilt on 11-11.
  - Projects: `mm6_gua_rebuild_claude/`, whose `scripts/build_runtime.sh` is the whole chain; `mm6_thf_rebuild_claude/`;
    `mm6_mer1_rebuild_claude/`; `mm6_pfem_rebuild_claude/`.
  - The Guard and PeasantF1 each needed **4–5 follow-up rounds** after the user's review: hem bell, grip, torso shelf,
    head lean, face holes.
- **Rebuilds the user reverted** (LEDGER_rebuild.md):
  - the Werewolf (`mm6_wwf`, on MM9 BIGFOOT): "I preferred the old werewolf ... keep the model and anims as they
    were";
  - the lizardman peasant (on MM9 LIZARDORC): "definitely the older animations".

  The lesson: the donor route wins where the donor is the **same kind of body** (MM9 peasants for our peasants). For
  beasts with character, the user may prefer the original. Hence the per-family pilot and approval in §5.
- **Meshy:** primary account 9,232 credits on 2026-12-02 (backup 100). Run `tools/creature_meshy.py balance` before
  each paid job.

## 4. Rules (in addition to AGENTS.md and the batch page)

- No git commands. The user commits.
- Every heavy job goes through `tools/heavy.sh <cap>`. At most three agents run heavy jobs at once. Blender runs
  headless through `tools/run_creature_blender.sh`, at most two per agent, with `-t 4`. Never use the Blender MCP:
  it is one shared live session.
- Kill only PIDs you started and have just checked with `ps -o pid,ppid,cmd -p <pid>`.
- Codex workers run through `claude_shared/codex_slot.sh codex exec ...`, at most 16 at once.
  - Write each worker's prompt into its project as `BRIEF.md` (template in §7).
  - Fix the brief before launch; new rules apply only to workers not yet started.
  - First production runs at reasoning xhigh, review rounds at high. At most two review rounds per model, then the
    model goes to the user.
- **Leases:** one per installed GLB, through `tools/creature_workspace.py claim --identity <world>:<stem>` (COMMON.md).
  - MM7 copies of MM8 GLBs share one layout: claim both identities (m390 = m552, m434 = m560, m210 = m500,
    m461 = m480).
  - A failed claim means someone else owns the model: skip it.
- **Start from the installed GLB.** Compare `assets_source` with `assets_dev` by sha256. Back up the GLB and its
  `actors.yml` entries to `<project>/work/before_rework/`, so one copy reverts it.
- **Install** only with `tools/install_model.py` after `check_winding.py`. `assets_dev` files are hard links: edit by
  temp file and rename.
- **Bindings in other worlds.** Before changing a model, grep every `assets_dev/worlds/*/models/actors.yml` for it.
  - Xeen binds these MM6–MM8 files directly; a change there shows up in Xeen:
    - bodies: `mm6_bh`, `mm6_dru1`, `mm6_hyd`, `mm6_lch`, `mm6_pmn2`, `mm6_rob1`, `mm7_m258`, `mm7_m342`, `mm7_m352`,
      `mm7_m372`, `mm7_m479`, `mm8_m520`, `mm8_m544`, `mm8_m620`, `mm8_wolf`;
    - attachments: several weapons, and the `mm7_m438` forearm.
  - For those: keep every skin, node, socket and clip name that Xeen's bindings use, or update Xeen's bindings inside
    `flock output/xeen_locks/bindings.lock`. Then run `python3 tools/xeen/build_world.py --check` (0 differ) and
    Xeen's actor-model validation.
  - Xeen's own copies (`xeen_<stem>.glb`, 170 files) do not follow automatically. Re-deriving one, such as
    `xeen_cle` for 10 cultist rows, is a Xeen lane S item for a decider.
  - Xeen's street villagers are the stock MM6–MM8 townsfolk (D-96), so a peasant rebuild changes Xeen's towns too.
    That is intended; record it.
- **Files:** keep scripts, work files and sheets in the project folder, never in `/tmp`.
- **Ledger:** [LEDGER.md](LEDGER.md) beside this file, one row per model and stream. It is the only memory that
  survives a restart.
- **When to ask the user:** only the gates in §6, spending beyond the caps in §8, and real blockers (a
  `BLOCKED: <question>` row). Decide everything else within these rules and record why.

## 5. The work, in order

### Stream A: rebuilds on donor rigs (the main job)

**Route.** It is REBUILD.md's "MM9 donor skeletons and clips", the Yrsa route that MM9's own humanoids used:
- the mesh comes from the creature's MM6–MM8 HD masters; reuse the gated masters and the cleaned Smart Topology of
  its existing project where they are good (0 geometry credits);
- it is fitted to the donor skeleton with joints translated to the new body's proportions;
- humanoids get grafted MPFB five-finger hands (`graft_hands.py`) and a head set;
- weights are diffused from the nearest chain;
- the donor's clips are mapped through `clips_mm9.py`: re-timed to native action lengths, with stride gain for MM6–MM8
  speeds (Guard pilot: Walk2 = walk x1.3, Jog = run x0.83, MM9 run as Sprint), and contact times taken from the clip
  events;
- texturing is the texture quality pass: `uv_atlas.py`, 4K Meshy body and head paints (about 10 credits each),
  gentle grade, ramps per tier.

MM9 donor ABCs are in `mm9/extracted/MODELS/MODELS/` (read with `tools/mm9_import_discovery/convert_abc_model.py`).
LoMM's are in `reference/legends_of_mm/Data/MODELS.REZ` (extract with `tools/mm9_import_discovery/extract_rez.py`;
the LoMM README is `devdocs/lomm/README.md`). Copy scripts from the reference projects named below, never edit them
in place.

**Targets** (motion ratio against MM9 ≥ 0.9 for the attack; no region more than 12 % bad beyond Standing; arm and
hand gate clean; atlas ≥ 55 %, fragments under 5 %; LOD0 within the
[triangle budget](../MODEL_BATCH_ORCHESTRATION.md#4-triangle-reduction-the-default-route-for-existing-models)).

**Pilot, then approval, then rollout.** For each group below:
1. Build **one pilot model**, the one marked ★.
2. Show the user a before/after view: the compare viewer
   (`audit_mm678_20261111/compare_viewer/build.py` beside the installed file and HEAD; read its README), plus
   in-game screenshots. Use identical cameras for every tier and the Standing, Walk, Attack and Hit clips.
3. Roll out the rest of the group only after the user approves the pilot. If the user prefers the old one, revert the
   pilot from `work/before_rework/` and mark the group "keep" in the ledger.

Pilots of different groups may run in parallel. Within an approved group, one worker per model.

| # | Group | Models (installed stems) | Donor | Reference projects |
|---|---|---|---|---|
| A1 | Human and elf townsfolk | ★ `mm7_m352`; `mm7_m342`, `m362`, `m372`, `m322`, `m332`; `mm6_pman_v2`, `mm6_fmp`, `mm6_mep`, `mm6_mfp`, `mm6_nobl`, `mm6_pmn2`; `mm8_m424`, `m428`, `m444`, `m620` | MM9 PEASANTMALE (43 clips: idles, talk, cower), PEASANTFEMALE, NOBLEMAN | `mm9_peasantm1_claude` … `m8`, `mm9_peasantf1_claude` … `f8`, `mm9_nobleman_claude`; `mm6_pfem_rebuild_claude` (MM6 on PEASANTFEMALE) |
| A2 | Dwarf and half-orc townsfolk | ★ `mm7_m302`; `mm7_m312`, `mm7_7m452`, `mm7_m442` | PEASANTMALEDWARF, PEASANTFEMALEDWARF, PEASANTHOMALE, PEASANTHOFEMALE | `mm9_peasantdm1_claude` …, `mm9_peasantdf_claude`, `mm9_peasanthom1_claude`, `mm9_peasanthof_claude` |
| A3 | Fighters and soldiers | ★ `mm7_m406`; `mm6_fgt`, `mm6_figc`, `mm6_kni`, `mm7_m222`, `m226`, `m230`, `mm8_m656`, `m432`, `m412`, `mm7_m410` (thief) | GUARD, CLANSOLDIER, FIGHTERBASE / HIGHWAYMAN, KIRA, DOOKMILITIA; LoMM SOLDIER, BANDIT | `mm6_gua_rebuild_claude`, `mm6_thf_rebuild_claude`, `mm9_guard_claude`, `mm9_clansoldier_claude`, `mm9_highwayman_claude`, `mm9_kira_claude` |
| A4 | Casters | ★ `mm6_cle`; `mm6_sor1`, `mm6_dru1`, `mm6_mnk1`, `mm7_m170`, `m174`, `m274`, `m426`, `m290`, `m294`, `m475`, `mm8_m472`, `m460`, `m420` | EVILSORCERER, SCHOLAR, MONK, LICH, EBORA (Castspell); LoMM PLAYER BASE (wand, staff) | `mm9_evilsorcerer_claude`, `mm9_scholar_claude`, `mm9_monk_claude`, `mm9_ebora_claude` |
| A5 | Dwarves (fighters) | ★ `mm7_m190`; `mm6_dwa1`, `mm8_m632` | MM9 DWARF; LoMM DWARFKING (cape and beard chains) | `mm9_dwarf_claude` |
| A6 | Undead humanoids | ★ `mm7_m398`; `mm6_ske`, `mm8_m628`, `mm7_m438` (zombie), `m470` (ghoul), `mm6_lch`, `mm7_m270`, `m422`, `mm8_m468`, `m464` (vampire peasant), `mm7_m430` (wight), `mm8_m604` (ether knight) | SKELETON, SKELETONWARRIOR, ZOMBIE, GHOUL, LICH, LICHKING, NOSFERATU; LoMM WIGHT | `mm9_skeleton_claude`, `mm9_skeletonwarrior_claude`, `mm9_zombie_claude`, `mm9_ghoul_claude`, `mm9_lich_claude`, `mm9_lichking_claude`, `mm9_nosferatu_claude` |
| A7 | Archers | ★ `mm7_m154`; `mm6_arc1`, `mm7_m214`, `mm8_m416` | no MM9 bow clips: LoMM PLAYER BASE (`Wattack_bow1`, `Reload_bow`, `Wattack_Crossbow1`) on a fighter body | `mm6_arc1_codex` (bow, arrow, sockets); the Xeen archer `xeen_archer_claude` |
| A8 | Brutes: ogres, trolls, titans, cyclops, gog | ★ `mm8_m440`; `mm6_ogr`, `mm8_m540`, `m436`, `mm7_m461` = `mm8_m480`, `mm8_m476`, `mm6_ttn`, `mm7_m414`, `mm8_m520`, `m612` | MM9 GIANT, BIGFOOT, TRELLBORG, THRALL; LoMM TROLL, TITAN, TITANGRAND, ORC | `mm9_giant_claude`, `mm9_bigfoot_claude`, `mm9_trellborg_claude`, `mm9_thrall_claude` |
| A9 | Lizardmen | ★ `mm8_m404`; `mm6_lzd`, `mm7_m418` (troglodyte) | LIZARDORC, TROGLODYTE; LoMM LIZARDWARRIOR | `mm9_lizardorc_claude`, `mm9_troglodyte_claude`. The user reverted the lizardman peasant: the pilot must keep the original's personality |
| A10 | Winged bipeds | ★ `mm6_hrp`; `mm7_m262`, `mm6_gar`, `mm7_m234`, `mm7_m150` (angel), `mm8_m584` (raven man), `mm6_wdm` | LoMM HARPY, GARGOYLE; MM9 WINGEDMUTANT, EBORA | `mm9_wingedmutant_claude`, `mm9_ebora_claude` |
| A11 | Demons | ★ `mm7_m178`; `mm6_demon` | STAGE1DEMON, STAGE2DEMON, IMP, GREATERDEMON | `mm9_stage1demon_claude`, `mm9_imp_claude`, `mm9_greaterdemon_claude` |
| A12 | Goblins (fighters) | ★ `mm7_m246`; `mm6_gob2` | LoMM GOBLIN (WAttack, thrown Rattack, Threat) | `mm6_gob2_claude` (installed goblin, weapons) |
| A13 | Beast-headed bipeds | ★ `mm7_m286`; `mm6_min1`, `mm8_m484`, `m488`, `mm6_jak1`, `mm8_ratman` | GEZZAMPT (digitigrade), BIGFOOT, TROGLODYTE; LoMM ORC, TROLL | `mm9_gezzampt_claude`. **Last of the humanoid groups:** the Werewolf revert came from this kind of body |
| A14 | Wyverns | ★ `mm7_m434` = `mm8_m560` | MM9 WYVERN (not built in MM9 yet: convert the ABC first) | `mm9_crow_claude` (air set, fall), `mm9_dragonking_claude` (wing chains) |
| A15 | Eyes | ★ `mm6_bh`; `mm7_m166` | EVILEYETERROR | `mm9_eye_claude` |
| A16 | Ghosts and genies | ★ `mm7_m242`; `mm6_gst`, `mm6_djn`, `mm7_m238`, `mm8_m536` | BANSHEE, GHOST | `mm9_banshee_claude`, `mm9_ghost_claude` |
| A17 | Canines and cat | ★ `mm8_wolf`; `mm7_m509` (dog), `mm7_7m500` (cat) | WOLF, DOG, CAT | `mm9_wolf_claude`, `mm9_dog_claude`, `mm9_cat_claude` |
| A18 | Sea monster, couatl | ★ `mm7_m394`; `mm8_m408` | SEAMONSTER; DRAGONFLY (a snake with four wings) | `mm9_seamon_claude`, `mm9_dfly_claude` |
| A19 | Bats | ★ `mm6_bat`; `mm7_m158` | LoMM BAT | `mm6_bat_claude` (flyer pilot) |
| A20 | Spiders | ★ `mm6_spi1`; `mm7_m402` | LoMM SPIDER, SPIDER2 | `mm9_nagate_claude` (six-legged rig) |
| A21 | Birds | ★ `mm7_m390` = `mm8_m552`; `mm8_m572`, `mm6_ckt`, `mm7_7m504` | CROW (fliers), HEN, ROOSTER (ground) | `mm9_crow_claude`, `mm9_hen_claude`, `mm9_rooster_claude` |
| A22 | Golems and earth elementals | ★ `mm7_m254`; `mm6_ert`, `mm8_m504` | LoMM GOLEMSTONE; MM9 COLLOIDALWARRIOR | `mm9_colloidalwarrior_claude` |

**Not in stream A:**
- **Keep their own rigs** (reduction and clip fixes only):
  - dragons: `mm6_drag`, `cdr1`, `drg1`, `wyrm`, `mm7_m182`, `mm8_m492`, `m548`, `m616`; the MM9 Dragon is excluded;
  - hydras;
  - snake-bodied humanoids: medusas, naga, serpentmen, salamander;
  - elementals and effect bodies, machines, oozes, the boulder, the juggernaut, the crystal walker, the nightmare,
    fish, the treant, the dragon turtle and the centaur;
  - griffin, manticore, unicorn, gorgon and rats.
- **The user's calls, untouched until the user says:**
  - `mm6_pfem` and `mm6_mer1`: faces under review;
  - `mm8_lizardman_peasant` and `mm6_wwf`: reverted on purpose;
  - `mm6_gua` and `mm6_thf`: already on MM9;
  - the Guard's coif.

**Order of pilots.** Start A1, A6, A14 and A4 first: the most visible, with the closest donors, and the Cleric is the
weakest installed model. Then A3, A2, A5, A15, A16, A17, A18. Then A8, A9, A10, A11, A12, A19–A22. A7 and A13 come
last.

### Stream B: second triangle-reduction pass (no Meshy, in parallel with A)

These are the 15 models in `now_20261202/QUEUE.md` §1: 10–14k LOD0, which the Xeen route took to 6–9k. Skip any model
that stream A will rebuild: its rebuild sets the new count. That leaves:
- the Hydra `mm7_m266`;
- the Naga `mm8_m624`;
- the Behemoth `mm7_m162`;
- the Manticore `mm7_m278`;
- the Treant `mm7_m479`;
- the Dragon `mm8_m492`, which also carries 5 Xeen dragons;
- any stream A group the user keeps.

Route and gates: [batch page §4](../MODEL_BATCH_ORCHESTRATION.md#4-triangle-reduction-the-default-route-for-existing-models),
with `xeen_reduce_20261201/BRIEF.md` as the worker template. Install when your own sheets show no visible change.
Record each model in `REDUCTION_LEDGER.md`.

### Stream C: clip and weight fixes (no Meshy, for models stream A does not rebuild)

Use QUEUE.md §2's list and ANIM.md's procedure. Of those faults, these stay with stream C:
- the Unicorn's Running (legs 34 % bad);
- the Dragon Hunter `mm8_m456`'s left hand inside the thigh in Walking, unless A3 takes it;
- the robes of any caster the user keeps.

### Stream D: two reworks

- **MM8 Fire Elemental** `mm8_m496` (also MM7 Elemental Fire): rework it as an effect body, 0 credits. The routes are
  `mm6_fie1_claude` and the Efreeti `mm8_m536`'s flame body. Its appearance was never approved.
- **Unicorn** `mm8_m544`: after the stream C fix, check the horn against the native frames. Rebuild (about 20 credits)
  only if it still reads as a plain grey horse. Xeen binds it for Lacey.

### Stream E: Xeen leftovers (a decider first; Xeen rules apply)

These are QUEUE.md §5:
- a gremlin model (§5 of the remake plan keeps them: a decider's yes first);
- authored spear clips for the Darkside ogres;
- an outdoor mounted knight for X4's jousters;
- polish: the archer's cape, the giant's fist, the Clouds ogre's jaw, the jester's check pattern.

Write a decider brief like `devdocs/xeen/reviews/DECIDER_BRIEF_20261201b.md` (three deciders, one convergence
round), record the result as the next D-n in `DECISIONS.md`, then build. Do not force map rebuilds.

## 6. Gates where the user decides

1. Each stream A pilot (§5): approve, ask for changes, or keep the old.
2. Before rolling out a group: the group's Meshy estimate. Report it and wait for a go when it would spend most of
   what is left under §8's caps.
3. Anything that changes a creature's identity beyond its sprite, and any `BLOCKED` row.

Bring a short report for each gate:
- the viewer link, after `check_viewer.mjs` exits 0;
- in-game screenshots;
- the numbers before and after (motion ratio, worst region, atlas, triangles);
- the credits spent;
- the open points.

## 7. Worker brief template (`<project>/BRIEF.md`)

```
# <stem> <name>: rework on <donor> (orchestrator: level_generation/creatures/rework_20261202/ORCHESTRATOR.md)

Repo /home/pjasicek/github/OpenYAMM. Read AGENTS.md, then ORCHESTRATOR.md §2 items 4 and 6 that apply to this
body, then the reference projects below. Never run git commands.

Model: assets_source/worlds/<w>/models/<stem>.glb (installed), bindings in assets_dev/worlds/<w>/models/actors.yml
(<descriptors>). Other worlds binding it: <list or none>.
Existing project(s): <old project dirs: masters, Smart Topology, history, the user's past verdicts>.
Donor: <ABC name> (<path>); reference projects: <list>.
Project folder: level_generation/creatures/<stem>_rework_codex/. Lease identity <w>:<stem>.

Do: the stream A route (ORCHESTRATOR.md §5), reusing the old gated masters and mesh where good.
Keep: skin names, node names, sockets and clip names that any binding uses; the native look and tier colours.
Targets: ORCHESTRATOR.md §5 "Targets". Gates: COMMON.md "Install and checks" 1-6, arm and hand gate on every clip,
floor and gait audit, motion_audit before/after.
Credits: at most <N> Meshy credits; tools/creature_meshy.py balance before each job; anim_library check before any
clip purchase.
Heavy jobs: tools/heavy.sh; at most 2 headless Blenders, -t 4. Kill only your own checked PIDs.
Pilot: stop after the candidate and report; do not install until the orchestrator says "install <stem>".
Rollout: install when every gate passes, keep work/before_rework/, update the ledger row and the project README.

Report (under 300 words): numbers before/after, gate results, credits, sheet and viewer paths (absolute), what is
open.
```

## 8. Budget

- **Meshy:**
  - pilots up to about 45 credits each, about 22 pilots: up to about 1,000;
  - a rollout group runs about 20–35 per model (body and head 4K paints, new geometry only where the old mesh is
    unusable);
  - the whole of stream A is roughly 2,000–3,000 credits against the primary account's 9,232.
  - Stop and ask before the total passes 3,000.
- **Codex:** the user has a large free allowance. The limits are the 16 Codex slots and the machine: CPU and memory
  through `heavy.sh`, and three heavy agents at once.
- **Animations:** library first; buy only what neither MM9, LoMM, the anim library nor Mixamo has.

## 9. Done

A model is done when:
- it is installed;
- its gates pass;
- the actors regression passes (COMMON.md step 5), and `build_world.py --check` passes for models Xeen binds;
- you have read its viewer shots yourself;
- its ledger row and README are updated.

A group is done when its pilot is approved and every model in it is done, or when it is marked "keep".

Report to the user at each gate and at the end of each stream. List what was installed, what was kept, and the
credits.
