# Humanoid rebuild: handoff of the lead

## Start here (2026-12-23, evening)

A new session needs only this section, then the files named under "To continue". Everything below the line is the log of the first wave.

**State.** The wave of 14 characters is finished: rebuilt, reduced, installed, reviewed by the user, committed and pushed. So are the calmer walks of 14
earlier characters and the casting sparkles. No agent is running. Done and missing: [HUMANOID_LEDGER.md](../HUMANOID_LEDGER.md) (33 done, 86 missing).

**Goal (user, 2026-12-23):** in the end every MM6-MM8 creature "hand-made" in Blender like these, at most 15 per day. That is 152 more: the 86 human-shaped ones,
sections C and E included, and 66 others without a brief (ledger, "Other creatures"). The method is unproven on bodies that are not human: do one pilot per body type
(four legs, wings, no legs) and let the user see it before a batch. `mm6_demon` and `mm6_wdm` carry other work (Hesper, Kreegan campaign): keep skeleton, clip names and scale.

**To continue.** The next ones are section B, in the ledger's order: MM7 archer with horned helmet (`mm7_m154`), MM7 vampire (`mm7_m422`), MM8 pirate woman
(`mm8_m416`), MM7 elven warrior (`mm7_m218`), MM8 mercenary (`mm8_m656`).

1. Read [the lead guide](../astra_prompts/ORCHESTRATOR.md) and [BRIEF.md](BRIEF.md); each character's own brief is linked in the ledger.
2. **Workers are Claude subagents, not Astra, unless the user says otherwise** (user, 2026-12-23). One per character; the start prompt is in the lead guide, step 3.
3. Take 3 to 5 characters per session, at most three subagents with heavy jobs at once, and close the session once they are installed and committed: long
   sessions cost more with every message.
4. The lead looks at every character at STOP A and STOP B ("How the lead reviews" below) before anything is installed. "Traps" below is worth reading once.
5. Required now: `claude_shared/gait_gate.py` on every walk and run (sway, head bobbing), sparkles on casting hands (playbook), light far levels from the start
   ([REDUCTION_BRIEF.md](REDUCTION_BRIEF.md)), and one reused folder for test films, deleted after the install.
6. After an install: change the State in `../astra_prompts/README.md`, run `../astra_prompts/build_ledger.py` and `cooked_check.py`.
7. Commit and push only when the user asks; only our own files, `assets_source` first. Other sessions have uncommitted work in the same tree.

**Astra-built characters get a Claude round before the user sees them again (user, 26 Dec): [CLAUDE_TOUCHUP.md](CLAUDE_TOUCHUP.md).**

**Leads G, H, I, J, planned 2026-12-26 (Claude workers; rules: [waves/RULES.md](waves/RULES.md), review: [REVIEW_PANEL.md](REVIEW_PANEL.md); start: [waves/README.md](waves/README.md)).** G and H start at 14:00, I and J when both have finished. CLAIMED:
G `mm7_m398`, `mm6_ske`, `mm8_m628`, `mm7_m270`, `mm8_m468`; H `mm8_ratman`, `mm8_m604`, `mm7_m254`, `mm8_m612`, `mm8_m520`; I `mm8_m540`, `mm6_ogr`, `mm8_m436`, `mm8_m480` (with `mm7_m461`), `mm8_m476`; J `mm6_min1`, `mm7_m286`, `mm8_m484`, `mm8_m488`, `mm8_m576`.
Each lead adds its own state table here.

**LEAD J IS PAUSED (user, 28 Dec, 14:22). Go on with [lead_messages/leadj_resume_20261228.md](lead_messages/leadj_resume_20261228.md), only on the user's word.**
**Lead J, started 2026-12-28 14:14 (Claude workers; rules: [waves/RULES.md](waves/RULES.md), [REVIEW_PANEL.md](REVIEW_PANEL.md), [LEADJ_NOTES.md](LEADJ_NOTES.md); tasks and reviews: `lead_messages/<model>.md`).** CLAIMED: `mm8_m488`, `mm6_min1`, `mm7_m286`, `mm8_m484`, `mm8_m576`, projects `<model>_opus/`.
Heavy jobs: `wave_heavy.sh j`. Nothing is installed or committed until the user says so. Own scripts: `leadj_*.{py,sh}`. m488 goes first of the minotaurs. Worker ids: `waves/state/leadj_agents.txt`.

| Project | State (lead J) |
|---|---|
| `mm8_m488_opus` | paused while reading; nothing built. Next: measure, then STOP A (first of the minotaurs) |
| `mm6_min1_opus` | paused before STOP 0: sprite height, skeleton and axe frame measured; no axe, no audition |
| `mm7_m286_opus` | paused before STOP 0: first landmarks measured; no axe, no audition |
| `mm8_m484_opus` | paused before STOP 0: landmarks by eye; no axe, no attack study; size question open |
| `mm8_m576_opus` | paused at the start of the work to STOP A: widths measured, scripts copied, nothing modelled |

**Lead I, started 2026-12-28 14:20 (Claude workers; rules: [waves/RULES.md](waves/RULES.md), [REVIEW_PANEL.md](REVIEW_PANEL.md); tasks and reviews: `lead_messages/<model>.md`).** CLAIMED: `mm6_ogr`, `mm8_m540`, `mm8_m436`, `mm8_m480`, `mm8_m476`, projects `<model>_opus/`.
One Claude subagent per character, resumed for every round. Heavy jobs: `wave_heavy.sh i`. Nothing is installed or committed until the user says so. Own scripts: `leadi_*.{py,sh}`.

| Project | State (lead I) |
|---|---|
| `mm6_ogr_opus` | PAUSED by the user 28 Dec 14:24, task written, nothing built yet; go on from lead_messages/leadi_resume_20261228.md |
| `mm8_m540_opus` | PAUSED by the user 28 Dec 14:24, task written, nothing built yet; go on from lead_messages/leadi_resume_20261228.md |
| `mm8_m436_opus` | PAUSED by the user 28 Dec 14:24, task written, nothing built yet; go on from lead_messages/leadi_resume_20261228.md |
| `mm8_m480_opus` | PAUSED by the user 28 Dec 14:24, task written, nothing built yet; go on from lead_messages/leadi_resume_20261228.md |
| `mm8_m476_opus` | PAUSED by the user 28 Dec 14:24, task written, nothing built yet; go on from lead_messages/leadi_resume_20261228.md |

**Lead G, started 2026-12-26 14:00 (Claude workers; rules: [waves/RULES.md](waves/RULES.md), [REVIEW_PANEL.md](REVIEW_PANEL.md); tasks and reviews: `lead_messages/<model>.md`).** CLAIMED: `mm7_m398`, `mm6_ske`, `mm8_m628`, `mm7_m270`, `mm8_m468`, projects `<model>_opus/`.
Heavy jobs through `wave_heavy.sh g <cap GB> ...`. Nothing is installed or committed until the user says so. Order of the skeletons: m398 to STOP A first. Workers since 27 December: ids in `waves/state/leadg_agents.txt`.
**Reviewers for these five (user, 27 December): three times Astra 6.3 xhigh, no Opus:** `leadg_review.sh <model> <round>`.

| Project | State (lead G) |
|---|---|
| `mm7_m398_opus` | **INSTALLED 28 Dec** on the user's word, LOD0-3 11,995 / 3,579 / 1,350 / 889; cooked_check 3,422 ok, gait gate passes, seen in the game by the lead. Back: `mm7_m398_opus/work/before_install/` |
| `mm6_ske_opus` | **INSTALLED 28 Dec** on the user's word, LOD0-3 12,000 / 3,712 / 1,406 / 767; cooked_check 3,422 ok, gait gate passes, seen in the game by the lead. Back: `mm6_ske_opus/work/before_install/` |
| `mm8_m628_opus` | **INSTALLED 28 Dec** on the user's word, LOD0-3 11,964 / 3,885 / 1,563 / 774; cooked_check 3,422 ok, gait gate passes, seen in the game by the lead. Back: `mm8_m628_opus/work/before_install/` |
| `mm7_m270_opus` | **INSTALLED 28 Dec** on the user's word, LOD0-3 11,932 / 3,397 / 1,348 / 699; cooked_check 3,422 ok, gait gate passes, seen in the game by the lead. Back: `mm7_m270_opus/work/before_install/` |
| `mm8_m468_opus` | **INSTALLED 28 Dec** on the user's word, LOD0-3 11,986 / 3,512 / 1,357 / 698; cooked_check 3,422 ok, gait gate passes, seen in the game by the lead. Back: `mm8_m468_opus/work/before_install/` |

**Lead H, started 2026-12-26 14:00 (Claude workers; rules: [waves/RULES.md](waves/RULES.md), [REVIEW_PANEL.md](REVIEW_PANEL.md); tasks and reviews: `lead_messages/<model>.md`).** CLAIMED: `mm8_ratman`, `mm8_m604`, `mm7_m254`, `mm8_m612`, `mm8_m520`, projects `<model>_opus/`.
One Claude subagent per character, resumed for every round. Heavy jobs: `wave_heavy.sh h`. Nothing is installed or committed until the user says so. Own scripts: `leadh_*.{py,sh}`. **All three reviewers of lead H's five are Astra (`gpt-6.3-astra`, xhigh), not two Opus and one Astra (user, 27 December 2026).** Started together with `opus_wave/leadh_review.sh <model> <round>` as one background command: `astra1` goes deepest into D, `astra2` into C, `astra3` into E; the same three sessions are resumed for a recheck. Workers and fixes stay Claude.

| Project | State (lead H) |
|---|---|
| `mm8_ratman_opus` | FINISHED, new attack accepted by the user (28 Dec); ready/, not installed, waits for the word to install |
| `mm8_m604_opus` | FINISHED with the new head on all levels (28 Dec); ready/ renewed, not installed, waits for the word to install |
| `mm7_m254_opus` | FINISHED with gold G3 (picked by the user, 28 Dec); ready/ renewed, not installed, waits for the word to install |
| `mm8_m612_opus` | FINISHED: calm skin without splotches (28 Dec), ready/ renewed, not installed; the user has not yet seen the final picture |
| `mm8_m520_opus` | FINISHED, accepted by the user (28 Dec); waits in ready/, not installed |

**Lead E, since 27 Dec 2026 the shorter way, asked for by the user: one review pass, High and Medium only, far levels in the same round: [leade_shorter_20261227.md](lead_messages/leade_shorter_20261227.md).**

**Lead E, started 2026-12-26 (Astra workers, asked for by the user; rules: [BATCH5_NOTES.md](BATCH5_NOTES.md); tasks and reviews: `lead_messages/<model>.md`).** CLAIMED: `mm6_natf`, `mm8_m632`, `mm7_m214`, `mm7_7m452`, `mm7_m302`, projects `<model>_astra/`.
One Codex session per character; its id is in the project README and is resumed for every round. Nothing is installed or committed until the user says so. Lead F has `mm6_mer1`, `mm7_m470`, `mm7_m430`, `mm7_m438`, `mm8_m440`. **Since 26 Dec midday: no new Codex round after the running one; then one Claude worker per character ([BATCH8_NOTES.md](BATCH8_NOTES.md)).** **A model is done only after [FINAL_REVIEW.md](FINAL_REVIEW.md): three fresh reviewers, fixes, the same three again; LOD1 to LOD3 are reduced after that (user, 26 Dec).** **Lead E's three reviewers are Astra 6.3 xhigh (user, 27 Dec): `leade_review.sh`.**

| Project | State (lead E) |
|---|---|
| `mm6_natf_astra` | INSTALLED 28 Dec 2026 on the user's word: body 3cbfe09f with far levels, shadows and rows; old weapon files removed where new ones replace them; back-up in work/before_install |
| `mm8_m632_astra` | INSTALLED 28 Dec 2026 on the user's word: body 49774924 with far levels, shadows and rows; old weapon files removed where new ones replace them; back-up in work/before_install |
| `mm7_m214_astra` | INSTALLED 28 Dec 2026 on the user's word: body e36afca9 with far levels, shadows and rows; old weapon files removed where new ones replace them; back-up in work/before_install |
| `mm7_7m452_astra` | INSTALLED 28 Dec 2026 on the user's word: body 5c0ea84f with far levels, shadows and rows; old weapon files removed where new ones replace them; back-up in work/before_install |
| `mm7_m302_astra` | INSTALLED 28 Dec 2026 on the user's word: body 393f3854 with far levels, shadows and rows; the club keeps its file name; back-up in work/before_install |

**Lead F, started 2026-12-26 (Astra workers, asked for by the user; rules: [BATCH6_NOTES.md](BATCH6_NOTES.md); tasks and reviews: `lead_messages/<model>.md`).** CLAIMED: `mm6_mer1`, `mm7_m470`, `mm7_m430`, `mm7_m438`, `mm8_m440`, projects `<model>_astra/`.
One Codex session per character, started and resumed with `leadf_run.sh`; id in the project README. Heavy jobs through `leadf_heavy.sh`. Nothing is installed or committed until the user says so.

**Reviewers of lead F are Astra (user, 27 Dec: "make the reviewers be astra 6.3 xhigh"): `leadf_review.sh <model> <scope> <pass>`, all three scopes at once, same sessions resumed in the next pass. The workers stay Claude.**
**27 Dec: taken over by a new lead F on account `claude3d` after the weekly limit stopped the old session.** Start from [leadf_resume_20261227.md](lead_messages/leadf_resume_20261227.md). One new Claude worker per character; ids in `work/leadf_agents_20261227.txt` (not tracked). Each worker first repeats the last build and gates, because files of 26 Dec 17:25 to 17:55 may be half written.

| Project | State (lead F) |
|---|---|
| `mm6_mer1_astra` | **INSTALLED 27 Dec** on the user's word (body, held thing, three rows); cooked_check 3,419 ok, gait gates pass, viewer ok. Committed 28 Dec, not pushed. Way back: `mm6_mer1_astra/work/before_install/`. |
| `mm7_m470_astra` | **INSTALLED 27 Dec** on the user's word (body, held thing, three rows); cooked_check 3,419 ok, gait gates pass, viewer ok. Committed 28 Dec, not pushed. Way back: `mm7_m470_astra/work/before_install/`. |
| `mm7_m430_astra` | **INSTALLED 27 Dec** on the user's word (body, held thing, three rows); cooked_check 3,419 ok, gait gates pass, viewer ok. Committed 28 Dec, not pushed. Way back: `mm7_m430_astra/work/before_install/`. |
| `mm7_m438_astra` | **INSTALLED 27 Dec** on the user's word (body, held thing, three rows); cooked_check 3,419 ok, gait gates pass, viewer ok. Committed 28 Dec, not pushed. Way back: `mm7_m438_astra/work/before_install/`. |
| `mm8_m440_astra` | **INSTALLED 27 Dec** on the user's word (body, held thing, three rows); cooked_check 3,419 ok, gait gates pass, viewer ok. Committed 28 Dec, not pushed. Way back: `mm8_m440_astra/work/before_install/`. |

Lead F, UV and paint check after acceptance (26 Dec, asked by the user; `texture_quality.py`, near level, body / head atlas use): mer1 70.8 / 70.9 %, m470 69.5 / 65.1, m430 63.3 / 65.3, m438 65.4 / 64.9, m440 61.6 / 67.6; newest accepted bodies 73 to 78 %. Gate is 65 % minimum, fragments at most 3 %: **m440 fails** (12.4 % fragments, 349 islands, near and far levels share one atlas), **m430 body fails** narrowly. Paint sources are 1254 px sheets with several views: the ogre is only 575 px tall there against about 920 texels in the atlas. The lead missed this at STOP B. Proposed: new UVs and larger paint sheets for m440, repack and robe repaint for m430, sharper repaint for m438; waits for the user.

Lead F, overall quality against the ten Claude models of 25 Dec (same viewer, camera and light: `review_astra_vs_claude/{body,head,hand,back}.png`): the Astra five are behind, about one tier, the merchant two. Main cause: paint sources. Claude workers used 28 to 54 pictures per character (one view per picture, garments and hands apart, as BRIEF.md "Paint" asks), these five 3 to 8 sheets with several views each. The lead accepted them on numbers and own old-against-new boards without this comparison. Proposal, waits for the user: repaint all five with the full set of views.

**Second batch of lead A: finished and installed 2026-12-24 07:52, accepted by the user and committed the same day, not pushed.** Distance versions and shadow meshes lightened and installed the same day, 09:51 (user: "yes then do the distance version"): [REDUCTION_BATCH2.md](REDUCTION_BATCH2.md). At the commit `git add -f` the `scripts/*.json` of all five projects, git ignores them. (lead A: the five characters named above; rules: [BATCH2_NOTES.md](BATCH2_NOTES.md); tasks and reviews: `lead_messages/<model>.md`).
Another session (lead B) has `mm7_m294`, `mm8_m444`, `mm7_m226`, `mm8_m472`, `mm6_thf` and its own section. Installs, `cooked_check.py` and `build_ledger.py` are run by one
session at a time, with a message to the other before and after.

| Project | State |
|---|---|
| `mm7_m154` | **INSTALLED 24 Dec**, validated (1,382 descriptors, 0 refused), cooked_check 3,404 ok, seen by the lead; accepted by the user and committed 24 Dec. Head turn lowered to yaw 40, pitch 0 to +5. At the commit: `git add -f` for `scripts/grip.json` and `scripts/tune.json`. Open: regression case in the project README |
| `mm7_m422` | **INSTALLED 24 Dec**, validated (1,382 descriptors, 0 refused), cooked_check 3,402 ok, seen by the lead; accepted by the user and committed 24 Dec. Open: regression case in the project README; 12 old textures unused in `assets_dev/worlds/mm7/models/textures` |
| `mm8_m416` | **INSTALLED 24 Dec** (body, crossbow, bolt, quiver, six rows), validated (1,382 descriptors, 0 refused), cooked_check 3,405 ok, seen by the lead; accepted by the user and committed 24 Dec. Open: regression case (values in the project README), seven old cooked textures unused, black triangles in the renders of the far levels (cause unknown, not in the game). Her case in `HeadlessOutdoorDiagnostics.cpp` asked for the clip `Running`, which she no longer has: clip list corrected 24 Dec, compiles, not yet run in a rebuilt game |
| `mm7_m218` | **INSTALLED 24 Dec** with the new file `mm7_m218_spear_opus.glb` (the old spear stays for `rob_druid`), three rows, validated (1,382 descriptors, 0 refused), cooked_check 3,406 ok, seen by the lead; accepted by the user and committed 24 Dec. Back: `python3 scripts/backup.py restore`. Open: no regression case exists yet (proposal in the project README); 12 old textures unused |
| `mm8_m656` | **INSTALLED 24 Dec** (body, sword, scabbard, three rows), validated (1,382 descriptors, 0 refused), cooked_check 3,405 ok, seen by the lead; accepted by the user and committed 24 Dec. His regression case passes unchanged (run 24 Dec) |

Viewer of lead A's five, old against new: `viewer/index.html?set=batch2` (`viewer/build_batch2.py` after an install; `SET=batch2 node viewer/shots.mjs <out> all` checks it; server: `python3 level_generation/creatures/claude_shared/serve_review.py 8912` from the repository root). It reads the old models from `work/before_install`.

**Lead B, finished 2026-12-24: all five installed, accepted by the user and committed, not pushed** (the next five of section B; same rules, tasks and reviews in `lead_messages/<model>.md`).

| Project | State (lead B) |
|---|---|
| `mm7_m294` | **INSTALLED 24 Dec**, validated (1,382 descriptors, 0 refused), cooked_check 3,405 ok; look limits now 35 / 25 / -12; accepted by the user and committed 24 Dec. Back: `python3 scripts/backup.py restore`. No regression case (MM7 has none for its characters) |
| `mm8_m444` | **INSTALLED 24 Dec**, validated (1,382 descriptors, 0 refused), cooked_check 3,402 ok; accepted by the user and committed 24 Dec. Back: `python3 scripts/backup.py restore`. Regression case updated and passed; hand gate rerun, nothing new; project closed |
| `mm7_m226` | **INSTALLED 24 Dec** with the new file `mm7_m226_sword_opus.glb` (the old falchion stays for `rob_recruit`), validated (1,382 descriptors, 0 refused), cooked_check 3,405 ok; accepted by the user and committed 24 Dec. Back: `python3 scripts/backup.py restore`. No regression case (MM7 has none for its characters) |
| `mm8_m472` | **Belly of the plate INSTALLED 24 Dec afternoon (user: six muscles instead of eight), GLB only; back: `mm8_m472_opus/work/before_belly/`, the model before the rebuild stays in `work/before_install/`.** INSTALLED 24 Dec 09:43, 11,964 / 5,065 / 2,148 / 1,227; validation 1,382 / 0 refused, cooked_check 3,406 ok, both game runs looked at; accepted by the user and committed 24 Dec. Regression case updated and passed |
| `mm6_thf` | **INSTALLED 24 Dec 14:40** (GLB and three rows: strides 1.54 / 2.45 / 3.05, look 40 / 20 / -8), 11,872 / 4,799 / 2,149 / 1,300, shadows 1,600 / 1,600 / 850 / 498, cooked_check 3,406 ok, regression case passes; accepted by the user and committed 24 Dec. Back: `mm6_thf_opus/work/before_install/`. Left: jagged cloak fold at the left hip of the corpse |

**Lighter distance versions (lead B, user 24 Dec):** m444 INSTALLED 24 Dec (LOD2 2,099 -> 1,900, shadow of LOD1 1,599 -> 1,249, rest kept; back: `mm8_m444_opus/work/before_reduce/`). m472: LOD1 kept. m226 INSTALLED 24 Dec (LOD1 4,799, LOD2 2,366, shadows 1,219 / 1,219 / 719 / 400, falchion LOD1 220; back: `mm7_m226_opus/work/before_reduce/`). m294 lighter levels INSTALLED 24 Dec with the final outfit (the rest of this sentence is history): body 11,911 / 5,027 / 2,238 / 1,455, shadows 1,782 / 1,373 / 930 / 553; goes in together with the new outfit after the user has said yes to it. Order then: cape fix at the right upper arm on LOD0 (proposed to the user, no answer yet), the same shift on the kept far shapes and shadows, `mm7_m294_opus/work/reduce/scripts/far_paint.sh <full.glb> <out.glb>` for the far maps, checks, install. Keep `mm7_m294_opus/work/reduce/keep/` and `scripts/` until then. m226, m294, m444 by three agents who decide per level; m472 and thf try LOD1 before their install. Task: `lead_messages/reduction_leadB.md`. The lead installs.

The regression cases of the wererat (`mm8_smuggler_human_…`) and the MM8 necromancer have the new clip lengths and bones and pass; the thief's passes unchanged. Left: clean-up of the five `work/` folders, only with the user's yes (the viewer below reads the old models from them).

**Viewer of lead B's five:** `viewer/index.html?set=leadb` (`viewer/build_leadb.py` after an install or a new candidate; `SET=leadb node viewer/shots.mjs <out> all`). It needs `work/before_install` of the five, `mm7_m294_opus/work/before_reduce` and `mm7_m226_opus/work/before_attack_fix`.

**m226 attack: INSTALLED 24 Dec after the user's yes** ("at 0.93s he seems to stop": the source clip holds one pose twice). Same length 1.70 s, impact .60 s; GLB only, `actors.yml` unchanged; `scripts/clips.py` holds the new block and reproduces the installed clip exactly. Back: `mm7_m226_opus/work/before_attack_fix/`. The pirate mm8_m412 uses the same source and shows a weaker dip at 1.13 to 1.17 s; not touched.

**m294 FINAL outfit INSTALLED 24 Dec afternoon** (user: nothing torn, net stockings stay) with the lighter levels: body 11,911 / 5,027 / 2,237 / 1,457, shadows 1,782 / 1,373 / 930 / 553; small cape fix at the right arm. Back: `mm7_m294_opus/work/before_reduce/`. Do not run its `final.sh`: it brings back the old paint and the heavy levels. Left: the right arm swings about 3 cm through the hanging cape in Walking and Jog; one small tooth at the top of the right stocking at .27 s of Walking. Earlier: **m294 new outfit (user 24 Dec):** textures only, closer to the sprite (bare right arm, net stockings, web of tears over black cloth); replaces the "fully covered" decision of 20 Oct within the limits in `lead_messages/mm7_m294.md`, last section. The user sees pictures before the install.

**Lead C, running since 2026-12-24** (the last five of the next batch; rules: [BATCH3_NOTES.md](BATCH3_NOTES.md); tasks and reviews: `lead_messages/<model>.md`). Claimed with leads A and B; do not start these again. After them comes the rest of section B: `mm6_dwa1` and
the following rows of the ledger.

**HOLD, the user, 2026-12-24: `mm7_m222`, `mm7_m410`, `mm8_m432`, `mm8_m460` and `mm8_m456` stay out of `assets_dev` until the user says so.** No `install_model.py`, no rows in `actors.yml`, no GLB in `assets_source/worlds/*/models/`. The lead's word alone is not enough. Candidates stay in the project folders; game pictures only with the candidate mounted from there (`candidate.sh`, `ingame.py --cand`).

| Project | State (lead C) |
|---|---|
| `mm7_m222` | FINISHED 24 Dec, install list in INSTALL.md, waits for the user (hold) |
| `mm8_m432` | FINISHED 24 Dec, install list in INSTALL.md, waits for the user (hold) |
| `mm8_m460` | ACCEPTED 24 Dec, `INSTALL.md` and `proposed_rows.yml` written; waits for the user's word (hold) |
| `mm7_m410` | FINISHED 24 Dec, install list in INSTALL.md, waits for the user (hold) |
| `mm8_m456` | ACCEPTED 24 Dec, `INSTALL.md` and `proposed_rows.yml` written; waits for the user's word (hold) |

**All five of lead C are finished and accepted by the lead (24 December); the user has not judged them yet.** Viewer, installed against new, nothing needs installing: `viewer/index.html?set=leadc` (`viewer/build_leadc.py`; `SET=leadc node viewer/shots.mjs <out> all`).
After the user's word, per character: `<project>/INSTALL.md`, one after the other, one session at a time; then the regression cases of m432, m456 and m460, one build, the validation and one game run with pictures, the job list in `astra_prompts/README.md`, `build_ledger.py`.

**User verdict 25 December (lead C):** `mm8_m456` has a new attack, accepted by the lead, checksum in its `INSTALL.md` valid again; the user on 25 December: "very good" (the attack, no word to install yet). `mm8_m460` has a new face, staff arm, Strike, Cast and calm robe, accepted by the lead 25 December. All five are finished and wait for the user; none is in work. `mm8_m432` has a stronger attack and closed shoulders, accepted by the lead 25 December, checksum in its `INSTALL.md` valid again, waits for the user. `mm7_m222` has a new attack too, accepted by the lead 25 December, checksum in its `INSTALL.md` valid again, waits for the user. Fault lists: `lead_messages/<model>.md`, last section. All INSTALL.md checksums are valid. `mm8_m432` and `mm7_m410` passed the same trace. The hold on `assets_dev` stands.

**Reduction round (lead C, 25 Dec):** user: "OK good enough, reduce triangles on all, mainly lod1-lod3". Looks of all five accepted. Rules and targets: [REDUCTION_BATCH3.md](REDUCTION_BATCH3.md); candidates in `<name>_opus/work/reduce/`, back in `work/before_reduce/`. **Hold lifted by the user, 25 Dec: "you can then install to assets_dev"**, that is after the reduction: the lead installs each of the five once its lighter version is approved (`INSTALL.md` of the project), one session at a time. Older lines here that say "hold" for these five are history. No commit without the user's word. **All five are installed and checked (25 Dec 13:45); the v3.30 release session commits them. The next session starts with the next open characters of `HUMANOID_LEDGER.md`.**

**Lead D, all five INSTALLED 2026-12-25, not committed** (the v3.30 release session commits; file lists: `work/release_leadd/`) (session "Opus wave creature handoff"; rules: [BATCH4_NOTES.md](BATCH4_NOTES.md); tasks and reviews: `lead_messages/<model>.md`). Split agreed with leads A, B and C; do not start these again. Next free after them: `mm6_natf`, then the following rows of the ledger. The user held these five back from `assets_dev` on 24 December and allowed the install on 25 December, after the triangle reduction (see below the table).

| Project | State (lead D) |
|---|---|
| `mm6_dwa1` | **INSTALLED 25 Dec** (body, axe, three rows; `opus_wave/install_leadd.sh`), 10,834 / 3,485 / 1,500 / 904, shadows 1,200 / 1,000 / 599 / 350, axe 940 / 276 / 128 / 64; cooked_check 3,409 ok, both regression cases pass unchanged, seen in the game by the lead. Back: `mm6_dwa1_opus/work/before_install/`. Not committed |
| `mm7_m174` | **INSTALLED 25 Dec** (body, three rows, effect `openyamm:fx/sun_crown`; `opus_wave/install_leadd.sh`), 11,732 / 3,484 / 1,594 / 883, shadows 1,199 / 1,000 / 599 / 349; cooked_check 3,411 ok, gait gate fits, seen in the game by the lead. Back: `mm7_m174_opus/work/before_install/`. Not committed |
| `mm6_mfp` | **INSTALLED 25 Dec** (body, knife, three rows; `opus_wave/install_leadd.sh`), 11,967 / 3,699 / 1,599 / 800, shadows 1,200 / 1,000 / 600 / 350, knife 263 / 137 / 72 / 35; validated (1,382 descriptors, 0 refused), cooked_check 3,407 ok, regression case passes unchanged, seen in the game by the lead. Back: `mm6_mfp_opus/work/before_install/`. Not committed |
| `mm6_bar1` | **INSTALLED 25 Dec** (body, sword, three rows; `opus_wave/install_leadd.sh`), 11,888 / 3,846 / 1,529 / 830, shadows 1,200 / 999 / 599 / 350, sword 650 / 324 / 134 / 86; cooked_check 3,411 ok, regression case passes unchanged, seen in the game by the lead. Back: `mm6_bar1_opus/work/before_install/`. Not committed |
| `mm6_natm` | **INSTALLED 25 Dec** (body, spear, buckler, three rows; `opus_wave/install_leadd.sh`), 11,990 / 3,841 / 1,609 / 898, shadows 1,199 / 999 / 600 / 350, spear 336 / 162 / 80 / 56, buckler 352 / 184 / 112 / 64; cooked_check 3,413 ok, regression case passes unchanged, seen in the game by the lead. Back: `mm6_natm_opus/work/before_install/`. Not committed |

**Reduction round (lead D, 25 Dec):** user: "ok reduce tris, mainly lod1-lod3". Rules and targets: [REDUCTION_BATCH4.md](REDUCTION_BATCH4.md); candidates in `<name>_opus/work/reduce/`, back in `work/before_reduce/`. **Hold lifted for lead D's five (user, 25 Dec: "you can then install btw to assets_dev"):** each is installed by the lead once its reduction is approved. Lead C's five are not covered. No commit yet.

Viewer of lead D's characters, the model before the install (left) against the installed one: `viewer/index.html?set=leadd` (`viewer/build_leadd.py` writes its data; `SET=leadd node viewer/shots.mjs <out> all` checks it).

Run one case: `OPENYAMM_REGRESSION_FILTER=mm8_smuggler_human ./build/game/openyamm --headless-run-regression-suite actors`.

**Open for the lead.** The regression cases that 13 project READMEs propose ("For the lead: regression case") are not in
`game/outdoor/HeadlessOutdoorDiagnostics.cpp` yet; the general binding cases pass.

**Open for the user** (asked, not answered; do nothing without a yes):
- Delete the old dagger `mm8_m424_dagger.glb`? No `actors.yml` names it any more (checked 2026-12-23).
- When may the PC be rebooted? The NVIDIA fault below keeps Blender's Vulkan drawing off until then.
- Delete the stray picture `-background` in the project's main folder?

---

# Log of the first wave ("Opus wave")

**Resumed 2026-12-22 23:55** by the lead session "Opus wave": 13 new agents run, one per character, with the prompt below. The table shows the state at the pause until a row says otherwise. The PC was rebooted
before that, so the stalled queue and `/dev/shm/pl400-eye.6XUCdcLL` (see "Traps") are gone.

The user asked for "a complete handoff so you can pick up everything later from its current state (spin up the agents and finish end to end) and stop".
**To resume, the user only says "resume the Opus wave".** Then follow "How to resume". The old agents may be gone: everything needed is in files.

## What the wave is

Thirteen MM6-MM8 characters rebuilt from scratch, one agent each (Claude Opus 5.6, effort high, both chosen by the user), hand-modelled in Blender,
painted over by Codex pictures, rigged from MM9 or Legends of Might and Magic donors. The lead (you) reviews twice and models nothing:

- **STOP A:** clay, rig and clips, before the UVs are frozen.
- **STOP B:** textured and running in the game as a candidate, before the install.

The pirate `mm8_m412` (`../mm8_m412_opus/`) was the pilot and is installed.

## State of each character

Closest to the end first. "Not reported" means that the lead has not seen it yet.

| Project | Character | State | First next step |
|---|---|---|---|
| `mm7_m246` | MM7 goblin soldier | **User feedback 23 Dec 09:20: walk sways too much, feet too far apart, thigh in the belly in Attack; repaired, seen by the lead, INSTALLED 23 Dec 10:35.** **Installed and validated 23 Dec**, lead has seen the pictures; waits for the user (old or new). Backup `work/before_install/`, `scripts/restore.sh` | Regression case from its README at the end; nothing else |
| `mm7_m274` | MM7 sorcerer | **Head movement in Jog repaired, seen by the lead, installed and checked 23 Dec 09:48.** 23 Dec: **INSTALLED**, second install with rebuilt LOD1-3 (dark dashes gone), validated, seen by the lead | regression case in the project README for the lead; unused old textures in assets_dev |
| `mm8_m620` | MM8 ragged human | **Head movement repaired, seen by the lead, install approved 23 Dec; next: strap gap on LOD2/3 as a candidate.** 23 Dec: **INSTALLED**, validated, seen by the lead | regression case in the project README for the lead; 21 textures of the old model still in assets_dev (unused, tell the user) Strap gap repair on LOD2/3 approved 23 Dec. |
| `mm8_lizardman_peasant` | MM8 lizardman villager | **Head movement repaired and installed 23 Dec.** 23 Dec: **INSTALLED**, validated, seen by the lead | regression case in the project README for the lead; 12 textures of the old model still in assets_dev (unused, tell the user) |
| `mm7_m170` | MM7 Cleric of the Moon | 23 Dec: **INSTALLED**, validated, seen by the lead | regression case in the project README for the lead; melee blow not seen in the game yet; 12 textures of the old model still in assets_dev (unused) |
| `mm6_lch` | MM6 lich | **Walking repaired (steady head, straighter knees), installed and checked 23 Dec.** 23 Dec: **INSTALLED** (three MM6 rows, three Xeen rows; `Xeen Lich E` written out because it shared C by a YAML alias), validated, seen by the lead | new Attack not yet seen in the game (they only cast); regression case in the project README for the lead |
| `mm7_m312` | MM7 dwarf woman | **Eyes LOD2/3 and Walking repaired, seen by the lead; LOD2 mouth cleaned; installed and checked 23 Dec.** 23 Dec: **INSTALLED** (nine MM7 and nine Rise of Baa rows), validated, seen by the lead | LOD1-3 repaired (dark hems, apron edge), second install of the model done and seen by the lead; regression case in the project README for the lead; before a commit force-add `scripts/tune.json` and `scripts/sculpt.json` (git-ignored) |
| `mm7_m442` | MM7 goblin woman | 23 Dec: **INSTALLED** (nine MM7 and nine Rise of Baa rows), validated, seen by the lead; overwritten by a foreign cook at 07:31 and installed again by the lead | regression case in the project README for the lead; for the user: she is broader in the shoulders and sturdier than the old model |
| `mm8_m424` | MM8 dark elf man |  **User feedback 23 Dec: relaxed standing pose instead of the dagger held out (lead's wrong order); done; head movement done; installed 23 Dec 10:28.** 23 Dec: **INSTALLED** (three MM8 rows, new dagger `mm8_m424_dagger_opus.glb`), validated, seen by the lead | the same dagger exists twice (also `mm8_m428_dagger_opus.glb`) and the old `mm8_m424_dagger.glb` has no user any more: ask the user before deleting |
| `mm8_m428` | MM8 dark elf woman | 23 Dec: **INSTALLED** (three MM8 rows, own dagger file `mm8_m428_dagger_opus.glb`), second install with pointed ears on LOD2-3, validated, seen by the lead | regression case in the project README for the lead |
| `mm8_m464` | MM8 vampire townswoman | 23 Dec: **INSTALLED** (three MM8 rows), validated, seen by the lead | regression case in the project README for the lead |
| `mm7_m190` | MM7 dwarven soldier | **Head movement in all three gaits repaired, installed and checked 23 Dec 10:24.** 23 Dec: **INSTALLED** (rows Dwarf A, B, C), validated, seen by the lead | regression case in the project README for the lead |
| `mm6_arc1` | MM6 archer woman | **DONE 23 Dec: head_c5 (softer face, old deep red bob) approved by the lead and INSTALLED**, 11,923 / 6,076 / 3,500 / 2,000 triangles, all checks pass, 35 of 60 credits, backup work/before_install_3. Never run its install.sh or bind_live.py again (they overwrite actors.yml). Before that: **Head movement in walk/run over the limit, `HEAD_BOB.md`: agent makes a candidate, lead looks before the install.** **User feedback 23 Dec: old head was prettier; new face, brows, fringe, deeper red; install together with the arm repair, face shown to the lead first.** 23 Dec: **INSTALLED** (three MM6 rows), validated, seen by the lead | follow-up running: holes under the raised arm on LOD2-3, brows darker, second install of the model; regression case in the project README for the lead |

In every project folder `../<project>_opus/HANDOFF.md` is the agent's own handoff and `README.md` the project description. `lead_messages/<project>.md` has the
original task and every review from the lead, word for word. Its last entry is the pause; ignore that one when resuming.

## How to resume

1. Read this file, `BRIEF.md`, `ASTRA_TIPS.md`. Check that nothing changed meanwhile: `git status --short` for `assets_dev/worlds/*/models/actors.yml` and
   `assets_source`, and the date of `build/game/openyamm`.
2. Check the machine: `free -g`. `tools/heavy.sh` starts nothing while more than half the swap is in use. That stalled the wave on 22 December (see "Traps").
   Check the server: `ssh -o BatchMode=yes server true`, then `opus_wave/on_server.sh true` (it remounts by itself).
3. Start one agent per character that is not installed, all in one message: `subagent_type: general-purpose`, `model: opus`, `effort: high`, in the background.
   Prompt, with the project filled in:

   > You take over the rebuild of <character> (`<project>`) from an agent that was paused. Work alone and end to end.
   > Read first, fully: `/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/BRIEF.md` (the contract), `ASTRA_TIPS.md` beside it (binding),
   > `lead_messages/<project>.md` beside it (your task and every review; the last entry, the pause, is over), then `HANDOFF.md` and `README.md` in
   > `/home/pjasicek/github/OpenYAMM/level_generation/creatures/<project>_opus/`.
   > First look at the newest pictures and check that the files named in the handoff exist and still pass their gates. Do not start over and do not change
   > what the lead has accepted. Then go on with "Next steps" up to the next stop, and end your turn there with a short report.
   > Limits as in the brief: up to 60 Meshy credits, no git add or commit, no other model, install only after the lead's word.

4. If the quota or the PC is tight, begin with the ones closest to the end (order of the table).
5. Review each report as below, tell the user briefly after each one, and keep the table here up to date.

## How the lead reviews

- Open the pictures yourself at full size, beside the native sprite and the HD masters. **The sprite wins.** Never call something ready from numbers alone.
- **STOP A:** face (women: friendly or beautiful where the master is; dwarf and goblin woman keep broad faces), hair in locks instead of flakes, armholes with the arm
  up, fingertips, grip, cloth folds, silhouette, attack from the front and side frame by frame, wrist and weapon path, stand and death. At most 12,000 triangles.
- **STOP B:** in the game beside the installed model near, far and in a dark place; every colour tier; head and hands close up; the attack from the final GLB; LOD2 and
  LOD3; `check_glb.py` (`claude_shared/gltf_venv/bin/python`), `see_through.py` on every LOD, `gait_gate.py`.
- Send back one numbered list of concrete faults. Accepted things are named as accepted, so that nobody reworks them.
- If two or more wait at once, the user allows one review subagent per character. Look at the final pictures yourself before any install.
- After each review the user gets: what is good, what is being fixed, the picture paths as plain text, and the stage table. No agent IDs.

## Install (only after the lead's word)

Backup to `<project>/work/before_install/`, GLB to `assets_source/worlds/<world>/models/`, `tools/install_model.py`, then only the character's own blocks in
`assets_dev/worlds/<world>/models/actors.yml` (fresh read, temp file, rename, diff against the backup), `--headless-validate-actor-models`, one game run on the
installed files and a picture old | new for the user.

## What is left for the lead at the end

1. **Regression cases:** apply every "For the lead: regression case" from the project READMEs to `game/outdoor/HeadlessOutdoorDiagnostics.cpp`, build once
   (`tools/heavy.sh 24 cmake --build /home/pjasicek/github/OpenYAMM/build --target openyamm -j16`), run the cases and the validation for mm6, mm7 and mm8.
2. **Rise of Baa:** `assets_dev/engine/layers/rise_of_baa/actors.yml` uses `mm7_m312` (nine rows, `attack_melee: Jog` today; the new Attack goes in with the install) and
   `mm7_m442` (nine rows according to its agent; check). `rise_of_baa` strides must change together with the models. Xeen rows: see `ASTRA_TIPS.md`.
3. **Pirate, promised to the user:** the feet slide in Attack (about 86 mm at frames 29-32), Hit, Walk and Run; the cutlass floats at least 93 mm above the floor in
   Dead. Smaller: a dark nick on one boot cuff, the very bright sash. Project `../mm8_m412_opus/`, backup of the original in `work/before_install/`.
4. **Records:** `astra_prompts/README.md` (status of each character), `REDUCTION_LEDGER.md`, and the proven lessons of the wave (paint-over projection, closed openings,
   far LODs, the Astra tips that worked) into `CLAUDE_HUMANOID_NPC_PLAYBOOK.md`.
5. **Cloth on LOD1-3 of the first installs:** the shared LOD builder reduces cloth layers apart and only in the rest pose; they tear when the cloth bends (found on `mm7_m170`,
   repaired there and on `mm7_m274`; `mm7_m312`). `mm8_m620` and `mm8_lizardman_peasant` were checked on 23 Dec and are clean. `mm6_lch`: LOD3 arm holes closed, second install done.
   `mm7_m246`: belt, baldric and boots on LOD2-3 repaired, second install done; `mm8_m412`: repaired and installed again 23 Dec, checked; steadier head in all three gaits installed 23 Dec, checked.
   **Overwritten installs:** a full model cook that started before an install can finish after it and put the old model back (23 Dec: `mm7_m246`, `mm7_m442`, both installed
   again). `python3 level_generation/creatures/opus_wave/cooked_check.py` compares every cooked model with its source (read only); run it after the last install and before a commit.
6. **User's choice at the end:** he kept the original goblin over a refit on 3 December, so show old and new side by side for each character.
   Viewer with old and new side by side, tiers, clips, LODs and verdict buttons: `viewer/index.html` (`viewer/build_data.py` after an install; server: `claude_shared/serve_review.py 8912` from the
   repository root). Found with it: `mm7_m312` LOD3 has blank white eyes.

## Limits and permissions from the user

- Up to 60 Meshy credits per character through `tools/creature_meshy.py`; HTTP 402 means stop and tell the user. Used by the thirteen so far: 0 Meshy credits according to their reports.
- Installing over the current model after a backup is allowed once the lead approves. No git add, commit, stash or reset. Nothing of the wave is committed.
- Heavy jobs only through `opus_wave/heavy3.sh` (eight slots) or `tools/heavy.sh`; never change that guard without asking. The server takes Blender and Python through
  `opus_wave/on_server.sh` (five slots, exit 75 = busy); change nothing else there, it runs Frigate and GitLab.
- No Vulkan builds. Game runs isolated, minimized, VSync on, HUD off in pictures.

## Traps

- **Stalled queue:** `heavy.sh` prints "waiting for memory" also when the swap is the reason. On 22 December the user's folder `/dev/shm/pl400-eye.6XUCdcLL` (45 GB,
  last used 03:55 that day) filled the swap; it fell below the limit by itself at about 20:00. The user was asked whether it may move to disk and has not answered:
  do not touch it. A reboot empties `/dev/shm`.
- **Blender on this PC (23 December):** the NVIDIA driver hit a fatal fault (Xid 31 and 154, "Node Reboot Required") 33 seconds after the last boot, so Vulkan drawing in Blender fails until the next reboot, and CUDA probably too. `--gpu-backend opengl` works, the server works, the game (OpenGL) works. After a reboot check `journalctl -k | grep Xid`.
- **The game may refuse to start** when `build/game/openyamm` is older than data in `assets_dev` (key `full_shot_level` in `worlds/mm9/modifiers.yml`, 22 December).
- `check_glb.py` counts all weight sets; loose fragments are only a hint. `see_through.py` samples seven moments of a one-shot clip and two of a loop.
- The engine plays the wind-up of an attack in the native action time, so it can run up to 1.6 times faster than the clip. Judge it at game speed.
- **The `work/` folders are git-ignored and exist only on this disk** (about 19 GB in all projects). Never clean them (`git clean`, disk clean-ups) before the wave is
  finished.
- `clips.py` of the lich names donor clips. Source clip names must not be committed: check all project scripts before the user commits the wave.
- Several agents share `actors.yml` of mm7 and mm8: only one writes at a time.
- Pictures from Cycles show the reversed lining twins as dark facets; the game does not.

## Other loose ends

- Review server for the viewers: `serve_review.py 8912`; start it again when needed.
- `/home/pjasicek/tmp-cleanup-20261222` (499 MB): the unique files from three `/tmp` folders the user had deleted; he may delete it.
  `docs/plans/modding_finish/paused/RX_STATE.md:74` still names the old path.
- A stray untracked picture `-background` in the project's main folder (11 December). The user was asked twice; do not delete it without a yes.
- The Astra reviews are in `astra_reviews/<shape|motion|workflow>/REPORT.md`; what was accepted from them is in `ASTRA_TIPS.md`.

## Casting sparkles (user, 23 Dec)

Switched on in the live MM6-MM8 actors.yml 23 Dec 11:46 (backup work/actors_before_sparkles/). 1,382 entries load, 118 of 120 creature cases pass and two were rewritten for the sparkles. Picture: review/sparkles.png. Rise of Baa and Xeen switched 23 Dec 12:49 after the user's yes (sparkle_more_add.py for hands that showed nothing, then sparkle_rows.py --more --write; backups rise_of_baa.yml and xeen.yml in the same folder; sparkle_more.py lists heights and what is missing). Pictures: review/sparkles_rob_xeen.png.

## Triangle reduction (user, 23 Dec, 12:55)

"check the triangle counts and for every model, check if it can be "losslessly" reduced to some point. imo farther lods are most important, but check all".
Rules: `REDUCTION_BRIEF.md`. Five agents, each stops after its first character (STOP 1), candidates in `<name>_opus/work/reduce/`, the lead looks and allows each install,
then writes the ledger row. Groups: m170 m190 m274 / m464 m620 lizardman / m424 m428 arc1 / m246 m312 m442 / lch m412.

State 14:55: m424 approved (LOD0 kept 11,961; 5,522 / 2,021 / 1,053; dagger 286 / 87 / 50 / 50), its agent installs and goes on with m428, arc1. m246: LOD1-3 and sword accepted (4,773 / 2,988 / 1,509), LOD0 9,562 waits for close-ups. Agents (task ids): m170 group a12c56a5b661a91d8, m464 group acd583e4c4eea7579, m424 group aba130a9bf31b6ad0, m246 group a7efd03f65bb32a81, lich group a039ed89765de9e6c.

State 15:25: m246 approved with LOD0 kept (11,960 / 4,773 / 2,988 / 1,509; sword 506 / 180 / 77 / 53); its agent installs and goes on with m312, m442. LOD0 has no slack (limit test: about 2 %), told to all groups.

State 15:50: m464 approved (LOD0 kept 11,990; LOD1 with the installed hair, count open; 2,116 / 1,170), its agent installs and goes on with m620, lizardman.

State 16:05: m424 and m246 installed. lch approved (11,851 kept, 15,961 -> 14,210 vertices; 6,299 / 2,259 / 1,177) once the dark boot tops of LOD2-3 are fixed; its agent then installs and goes on with m412. LOD switches in motion: lead films them at the end.
Later on 23 Dec: m170 approved (11,937 kept / 5,234 / 1,761 / 859), its agent installs after the vertex savings, then m190 and m274. Shadow doubles of the 15 hand-made Astra models joined and installed (user asked), see the end of REDUCTION_LEDGER.md. m424: LOD1 head to be redone with the texture-aware collapse.
lch: boots repaired, approved at 11,851 / 6,299 / 2,259 / 1,211 (LOD3 34 heavier for closed soles); its agent installs after the full gates, then m412.
lch installed (MM6 and Xeen looked at). Ledger: new section "Opus wave: lossless reduction per LOD".
Disk space (user, 23 Dec evening: delete what can go): 16,749 numbered game frames of review/ (wave) and the Astra projects deleted, 49 GB, list in work/deleted_frames_20261223.txt. Agents delete their own reduction frames after each approval (REDUCTION_BRIEF.md, last section). At the end of the wave: exact copies of GLB/npz (about 22 GB), test mounts and candidates.
18:20: user: too slow. All agents: at most one or two more candidates per level, else keep the installed level; report each character alone as soon as it passes; no repeated gates.
Hard deadline (user): completely done by 20:00. Reports by 19:15 at the latest, installs by 19:35, lead final checks after that; what has not passed keeps its installed level.
18:30: installed so far: lch, m424, m246, m170, m464, m620, lizardman, m442; m190 approved, being installed; m428 sent back (dress through hair in the run at LOD1/LOD2); open: m312, arc1, m412, m274. `switch_film.py <out> <stems>` compares neighbouring LODs at 500/200/80 px in the game: first seven clean, sheet `review/lod_switch_1.png`. `output/` list for the user: `work/output_cleanup_list.md` (A+B about 165 GB offered, waits for the user's yes; nothing deleted).
18:50: 12 of 14 installed (all but arc1 and m428); level switches of all 12 clean (`review/lod_switch_1.png`, `_2.png`). 46 unused cooked textures (5 MB) in mm7/mm8, list with `orphan_textures.py`.
19:12: all 14 installed; switches of the last two in `review/lod_switch_3.png`. User: archer woman has "gray patches on her skin, in lods or idk": not reproduced (textures, mips, mask, metal, shadows on/off, 4 sides, 5 distances, 5 poses in the viewer clean; `mm6_arc1_opus/review/skin_gray_check.png`); asked where they saw it.
19:15: reduction round closed. Validation 1,382 descriptors on 420 models, 0 refused; cooked_check 3,402 ok. Open: user must say where the gray skin was seen; clean-up of exact copies in the character folders; unused cooked textures (list: `orphan_textures.py`); output/ groups A and B wait for the user; walk/run repairs of the 15 earlier characters wait for the user. Before a commit: force-add `mm7_m312_opus/scripts/tune.json` and `sculpt.json`; check scripts for source clip names.
23 Dec evening: user: archer woman "is fine ingame"; gray patches closed, no model change. mm6_mm7_mm8 and mm9 actor_models_build_every_binding pass.
19:22: `output/` groups A and B deleted (user: yes), unique texts in `output/kept_from_cleanup_20261223/`. Gait repair of 15 earlier characters started (user: yes; `GAIT_REPAIR_BRIEF.md`, one agent, pilot mm6_gua, before/after to the user before any install).
19:45: guard pilot (gait repair) approved by the lead with the milder Walk2; the other 14 run. Viewer for the user: `viewer/index.html?set=gaits` (`viewer/build_gaits.py` after every candidate change; `SET=gaits node viewer/shots.mjs` for pictures). Install only after the user has seen it.
19:42: user: more agents if faster. Split: six sway cases (first agent), bounce mm6_sor1/dru1/cle, light mm6_pmn2/figc/m372/m406/m426; `work/gait_candidates*.json` are merged by build_gaits.py.
20:20: six sway cases seen by the lead, good; mm6_mep needs nothing (over-limit clips Walking/Running are not played). On the gaits page: gua, nobl, m332, m352, m362, m342. Still out: bounce group (sor1, dru1, cle) and light group (pmn2, figc, m372, m406, m426).
20:00: light group seen by the lead, good, on the gaits page (11 now). mm6_pmn2 = the MM6 Mage; its head JOINT sits 0.4 m above the visible head, so gait_gate reads it wrongly (only its tilt was real). Extra scripts saved as mm7_m426_astra/scripts/gait_calm_light.py and mm6_pmn2_astra/scripts/gait_head_level.py. Open: bounce group (sor1, dru1, cle).
20:03: bounce group seen by the lead, good: mm6_sor1, mm6_dru1, mm6_cle. All 14 on the gaits page, all pass gait_gate; mm6_mep needs none. gait_calm_local.py (options cloth, cape, follow, tip/--held) saved in mm6_sor1_astra/scripts/. WAITING for the user: take / fix / keep per character; nothing installed. After the yes: backup, install_model.py GLB only, cooked_check.py, val.sh, short game run.
20:19: user: "these are good, take them repaired ... commit the stuff". All 14 installed (backup work/before_gait_install/), only the marked clips differ, 1,382 entries on 420 models 0 refused, cooked_check 3,402 ok, gait_gate exit 0 on all 14 installed sources. Committed the same evening, not pushed.
20:35: wave pushed (assets_source c630efb8, main 1438881ad2). User: "you can delete stuff we dont need": 27 GB of test files and exact copies deleted, lists in work/deleted_scratch_20261223.txt and work/deleted_copies_20261223.tsv (each deleted copy with the path where the same file still is). User wanted a ledger: ../HUMANOID_LEDGER.md, written by ../astra_prompts/build_ledger.py (33 done, 86 missing). mm6_pman_v2 had been missed in the shadow merge, now done.
20:50: user: commit and push the ledger; "start here" section added; "i want the subagent to be claude and not astra, unless I say otherwise": lead guide, job list, open briefs, playbook, route and CLAUDE.md changed.

## Attack repair of the elf and the mercenary (2026-12-24, lead A): INSTALLED and committed

- The user rejected both attacks (spear across the body; slash with the flat of the blade; mercenary's motion stiff). Reports, measurements and the task: `opus_wave/attack_review/` (`FIX_TASK.md`, `report_*.md` (on this disk only: they name donor clips), `trace.py`, `film.py`).
- Candidates: `mm7_m218_opus/work/attack_fix/mm7_m218.glb` (`impact` .867) and `mm8_m656_opus/work/attack_fix/mm8_m656.glb` (`impact` .60), three rows each, `attack_melee` and `attack_ranged`. Only animation data differs from the installed files. Way back: `work/before_attack_fix/`.
- Compare: `opus_wave/viewer/index.html?set=attackfix` (`build_attackfix.py`).
- The user accepted both; one complaint (mercenary's knees, 0.80 to 1.05 s of the attack) was repaired before the install: with own hip and trunk keys the knees kept the donor's knee plane and swung up to 39 degrees sideways over planted feet. `mm8_m656_opus/scripts/plant.py` has an optional `knee=` (knee follows its foot), used in Attack and Hit. **Check it for every attack with own hip keys:** knee direction against foot direction per frame, at most 15 degrees apart, no swing back and forth.
- Installed with `attack_review/install_fix.sh` (proves that only animations differ, backs up, changes `impact` in the model's own rows). Way back from the install: `work/before_attack_install/` of both projects (source, cooked file, textures, `actors.yml` as it was).
- Checked after it: `cooked_check.py` 3,406 ok, 0 stale; bindings 647 rows, 0 failed; the mercenary's regression case passes; seen in the game in a fight and coming closer (`review/ingame/fix_*`). Attack on the move was only calculated from the installed files (upper body from `B_Spine` over eight phases of walk and run): weapon at most 19 degrees sideways, 14 cm or more from the leg axes. It did not happen in the filmed runs: both stop before they strike.
- Fixed on the way: `viewer/shots.mjs`, `claude_shared/check_viewer.mjs` and `anim_library/shoot_rigs.mjs` chose random browser ports, so two runs at once could film each other's page. Chrome now picks the port. A set must be listed in `viewer.js`, else the page silently shows the first wave.
