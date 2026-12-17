# Rise of Baa 3D assets: orchestrator handoff (2026-12-11, evening)

**Closed 2026-12-11 (second orchestrator session): items 1-8 of §3 are done. The job state, credits and what waits on
the layer are in [FINAL_REPORT.md](FINAL_REPORT.md); the rest of this file is the record of the hand-over.**

The first orchestrator session stopped here at the user's request ("stop at nearest checkpoint and make complete
handoff for other session orchestrator to finish the stuff"). Every lane was told to stop at a safe point, write a
`## Handoff 2026-12-11` section at the top of its project README(s) and release its leases. This file is the entry
point for the next orchestrator. The lanes' own handoff sections hold the per-file detail; this file holds the job
state, the decisions and what is left.

To start the new session, give it: "You are the Rise of Baa asset orchestrator. Resume from
`level_generation/creatures/rise_of_baa/HANDOFF.md`." Nothing from the first session is still running, and no `rob_*`
lease is held.

## 1. Read first, in this order

1. This file.
2. `ORCHESTRATOR.md` (the brief: routes by kind, acceptance, spending, the work list in §5, "Done" in §10).
3. `LEDGER.md` (dated log; the tail from 2026-12-11 is the most recent state).
4. `lanes/REVIEWER.md` (the three-reviewer rule) and the lane brief for any lane you restart (`lanes/L<n>.md`).
5. The `## Handoff 2026-12-11` section of each open family's README (list in §4).
6. Shared playbooks named in `ORCHESTRATOR.md` §2 (humanoid, quadruped, textures, texture quality pass, HD masters).

## 2. Where the job stands

- **Installed (engine models under `assets_source/engine/models/rob_*.glb`, installed with
  `tools/install_model.py ... --engine`):** 53 of the 58 asset families, plus the Dire Wolf Yearling, which reuses
  `mm8_wolf` (binding only, no file). 75 `rob_*.glb` files including props and per-tier files.
- **Composite viewer:** `viewer/index.html` with `viewer/families.json` (55 rows: 53 installed, `dire_wolf` reuse,
  `executioner` candidate). Serve the repo with
  `python3 level_generation/creatures/claude_shared/serve_review.py 8912` (run it in the background), then open
  `http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/viewer/`. Check it with
  `node rise_of_baa/scripts/check_composite.mjs` after every row change.
- **Bindings:** `bindings_draft.yml`, one block per family (`# >>> L<n> <family>`), with install shas in the headers.
  No monster row binds `rob_*` models yet: the Rise of Baa layer (H3 in `devdocs/hotn/`) owns `assets_dev` data and
  does the binding. So the all-worlds validation (`scripts/validate_after_build.sh <log>`, last result 1378
  descriptors on 416 models, 0 refused) checks that nothing else broke, not the `rob_*` models themselves.
- **Spend:** Meshy primary 8,542 at the start, 7,232 now, so about 1,310 of the job's 5,000 cap (backup account 100,
  untouched; only `tools/creature_meshy.py` uses it). ElevenLabs 1,020 of 20,000. Codex image generation is free but
  capped at 16 parallel sessions.

## 3. Left to do (in suggested order)

| # | Item | State | Next step | Credits |
|---|---|---|---|---|
| 1 | Spider texture polish (`rob_spider`, `rob_spider_widow`) | Candidate s5 built; **approved by the orchestrator** (sheet `rob_spider_claude/n/review/polish_before_after.png`) | Run the polish lane's `install_polish.sh` (see `rob_spider_claude/n/README.md` handoff), validate, republish row, release lease | 0 |
| 2 | Soldier chest emblem (`rob_soldier` A/B) | Candidate e16 (`rob_soldier_claude/export/rob_soldier_v4.glb`) built on the grip lane's v3; **approved** after one touch | Clean the red smear on tier A's white gambeson just above the sash (figure's left flank; visible in `review/emblem_before_after.png` Achest_q), then `install_emblem.sh` and `publish_emblem.sh` (see `rise_of_baa/polish_soldier/README.md`); update the sha in `write_rows.py`, `bindings_draft.yml` line 8 and the soldier README; add the grip lane's `## Open` bullet on the Attack2 thumb | 0 |
| 3 | Archdevil Executioner (`rob_executioner`, 667-669, 671) | e1 built (40 credits): body, scythe and grip accepted. Head falls short of Maestro xm1024: pale eyes (Maestro: burning orange with flames), round ears (pointed), slicked hair (black crest, fuller beard). Pointed ears and the AttackMelee2 arm clear are in a mid-round export (e43eaee5…); beard and orange emission are scripted, not exported | Head masters (`rob_executioner_claude/references_hd/head/`) failed round 1 (placement on the hair); L1's fix pass was mid-way at the stop. Then the round-2 reviewers (last round; after it, targeted fix + orchestrator check), Meshy `retexture_head_v2` (10, request written), export with beard + emission, sheet beside `review/maestro_head.png`, install | ~10 |
| 4 | Corrupted Elf (`rob_corrupted_elf`, 709-711) | User chose new heads + cloak (35 credits so far). B (red hood) and C (green hood + cloak) painted v9, not yet reviewed. A: Meshy hair cap fitted and built, renders in `work/heads/cap_views_v2/` waiting for L1's repaint. Open fixes: Hit shoulders through the capelet (hood skinning; fix saved, not attached), hood/cloak re-unwrap (stretch p90 14.5; new charts saved), cap atlas 52 %, crown wedges, C blond fleck | Steps in order in `rob_corrupted_elf_claude/README.md` handoff; review B/C (`review/vs_maestro_{b,c}.png`, hood and draw close-ups) before install | 0 |
| 5 | Crossbowman (`rob_crossbowman`, 706-708) | Built with faces and grip fixes, **held**. User chose (2026-12-11) **helmets + crossbow** | Per-tier helmets in Blender painted from L1 masters (A kettle hat over the white coif, B skull cap over mail coif, C nasal helmet + shoulder plates), a crossbow prop, the local `humanoid_set/2Hand Crossbow` clips (idle, walk, run, attack1, get-hit, death) retargeted, both-hand grip gate, B's blue griffin kite shield on the back. Sheets to the orchestrator before install | ~20-40 |
| 6 | Wolf Raider (`rob_wolf_raider`, 798, N5) | Wolf on the MM9 WOLF rig with 8 clips, rider rig with five-finger hands, scimitar grip passing (10 credits so far). User: Maestro's size, wall clipping accepted | Torn-face repair (plan written, not applied), rider's left lower leg, saddle horn in Hit, grounded bite clip, then rider clips, paint, LODs, gates; see `rob_wolf_raider_claude/README.md` handoff | paint ~20-30 |
| 7 | Plate woman, new model (`rob_plate_woman_n_claude`, replaces the installed R `rob_plate_woman`) | v7 built (45 credits), **not reviewed**. Open: faces weak (A/B pouty, C lips lumpy under the visor); proposal is head masters painted over renders of this model (0 credits); A's skirt clips 2.9 cm in Walking; LOD1 off-chart faces A5/B6/C2; run_gates FAIL rows like other EBORA models | Review `review/sheet_v7_{a,b,c}.png`, `_close`, `sheet_v7_death.png`, grip sheets `grip_audit/fixes/plate_woman_n_{a,b,c}_sheet.png`; decide the head route; install three GLBs + three sword attachments only on an explicit go | 0-20 |
| 8 | Final report | Not written | `ORCHESTRATOR.md` §10: installed files, credits, accepted departures, what waits on the engine | 0 |

Not this job: the infected peasants and the zombie tint (engine colour overlay, `ORCHESTRATOR.md` §4.5); monster rows
and sound table entries (the layer).

## 4. Open family READMEs with a handoff section

- `rob_executioner_claude/README.md`, `rob_archdevil_claude/README.md` (L2)
- `rob_wolf_raider_claude/README.md` (L3)
- `rob_crossbowman_claude/README.md` (L6)
- `rob_corrupted_elf_claude/README.md` (L7)
- `rob_plate_woman_n_claude/README.md` (L10, finished before the stop; its README has the checks table and open items)
- `rob_spider_claude/n/README.md`, `rise_of_baa/polish_soldier/README.md` (polish lane)
- `lanes/L1_HANDOFF.md` (masters lane: every master set, its review state, scripts, Codex gotchas)

Section 7 below lists what each lane reported at the stop.

## 5. Decisions already made (do not reopen)

User, 2026-12-10/11:
- Masters: Maestro's extracted frames are the baseline; Codex image generation makes the five HD masters; **three
  independent reviewer agents** judge every master set before its first Meshy job (pass = at least 2 of 3 and no hard
  fault; at most 2 review rounds, then L1 makes a targeted fix and the orchestrator checks it alone). Paint-only
  masters for Blender shells need only the orchestrator's check.
- Imp → new model (installed; its plain texture was redone with the detail-keeping compose, installed 2026-12-11).
- Rats: darker tiers, collar removed. T pilot approved; T families install as they pass.
- Plague Zombie (tier C) → variant parts + repaint. Cerberus → retexture, horns kept.
- V pilot (winged priests) approved. R pilot (Soldier) approved.
- Spider and Fire Elemental → new models. Serpentfly and Storm Elemental → tiers on `mm9_dfly` / `mm6_djn`.
  Yearling reuses `mm8_wolf`. Hydra keeps five heads.
- Devil and Horned Demon approved; Imp, Archpriest, Fire Elemental, Cerberus installed on the user's word.
- Blooddrinker keeps back wings. Plate woman rebuilt as a new model. Outlaw: cloak removed on A/B.
- Corrupted Elf: new heads + cloak. Wolf Raider: Maestro's size, wall clipping accepted.
- Crossbowman: helmets + crossbow.
- Texture feedback: the user found the Imp "plain" and the Soldier's chest emblem "off" → polish lane (§6).

Orchestrator calls on record (in `LEDGER.md`): Water Spirit fluke density accepted; Soldier Attack2 thumb (1 frame,
1.1-1.3 cm) accepted; Witch/Succubus thumb-web point accepted; Prophet stare accepted; no repack of 56 % atlases;
Servant staff through the robe flap accepted; Brute Goblin Hit-L sampling rows accepted.

## 6. Rules learned on this job (apply to everything left)

- **Grips are judged by eye first.** The devil's whip rested on the back of his hand and passed the old intersection
  check. Every held prop now goes through `scripts/grip_audit_gate.py` (validated on the broken and fixed whip) and a
  16-panel textured close-up sheet (rest, contact, walk, death; palm, radial, front, distal) that the orchestrator
  reads before install. Re-shoot the sheet from the final export after any rig or finger change.
- **Keep Meshy's detail.** The Imp and Spider composes had low-passed the colour and the normal map and pushed value to
  Maestro's dark sprite, which made them plain. Compose from the paint's log luminance plus its form band and AO, keep
  Meshy's normal at full strength, re-centre value on Maestro. Measure fine and form band against the raw paint
  (`scripts/detail_ratio.py`; the audit is in `audit_detail_20261211/`).
- **Normal strength in the cook.** `tools/cook_models.py` now lets a model sidecar set `normal_relief`; 48
  `assets_source/engine/models/rob_*.cook.yml` sidecars set `normal_scale {desktop: 1, android: 0.5}` and
  `normal_relief {target: 0.25, max: 3}` (parity with world creatures). New `rob_*` models with normal maps need the
  same sidecar (`scripts/rob_normal_sidecars.py`, `scripts/rob_normal_sidecars_install.sh`). The comment edit in
  `tools/cook/model_textures.yml` changes the rules hash, so the next full cook re-cooks every model once.
- **Compare against Maestro, tier by tier, before install.** `vs_maestro_<tier>.png` beside his stand frames, and head
  close-ups at full size. Most late fixes came from this read (water spirit fluke, manticore wings, executioner
  head, crossbowman helmets).
- **Validation script.** `scripts/validate_after_build.sh <log>` waits until no build tool runs on `build/` (matched
  by process name, not command line) and runs the all-worlds validation under `tools/heavy.sh 6`.
- **Helper processes.** Headless Chrome scripts must kill Chrome on every exit path (rule added to `AGENTS.md`;
  `claude_shared/check_viewer.mjs` is the pattern). A crashed check left software-rendered Chrome running for hours.
- **Heavy jobs** go through `scripts/heavyslot.sh <GB> ...` (wraps `tools/heavy.sh`). Leases through
  `tools/creature_workspace.py claim|release --project <absolute path>`.
- **Viewer rebuilds are atomic** (write to a temp folder, rename into place); a half-written model hangs the iframe.

## 7. Lane state at the stop

Filled from each lane's stop report (see §4 for the files).

- **Polish lane (Imp, Spider, Soldier emblem):** stopped, nothing running. Imp polish installed and complete.
  Spider s5 (`rob_spider` 12b797f6…, `rob_spider_widow` 902b89ef…) ready: `bash
  rob_spider_claude/n/polish/scripts/install_polish.sh`. Soldier v4 e16 (66b006cd…, built on v3 92987fb2…): first the
  red-smear touch (rerun `full_round.sh e17`, then set `want=` in `install_emblem.sh`), then
  `rob_soldier_claude/work/polish/install_emblem.sh` and `publish_emblem.sh`; steps in
  `rise_of_baa/polish_soldier/README.md`. Leases `engine:rob_imp`, `engine:rob_spider`, `engine:rob_soldier`
  released. **The live spider and soldier viewers (and their composite tiles) show the candidates, not the installed
  files**, until the installs run.
- **L6 (cult retextures):** stopped, nothing running. Servant 863ea429…, Recruit 411fc7e3…, Devotee 29c601d6… and
  Prophet aee8d448… (+ halo 2d212cbd…) installed and validated. Crossbowman candidate `export/rob_crossbowman.glb`
  (bfeb9340…, 60 credits in six retextures) not installed; the user's helmets + crossbow scope is written as ordered
  next steps in `rob_crossbowman_claude/README.md` (copy in `work/handoff.md`; `l6_readme.py` keeps it on top). All
  L6 leases released.
- **L3 (Horned Demon, Imp, Wolf Raider):** stopped, nothing running, Meshy 10 credits (`wolf_raider_st_v1`
  `01a26592-…`, `scimitar_st_v1` `01a265b5-…`), nothing in flight. Last good file
  `rob_wolf_raider_claude/work/rider_rig_v1.blend`: the wolf on the MM9 WOLF rig with 8 clips, the rider rig with
  grafted five-finger hands, the scimitar (grip gate passes on all 8 clips). Next, in order: apply the torn-face repair
  on the wolf's head and neck (plan in `work/diag_v2/zip_plan.npz`, not applied), add the rider's missing left lower
  leg, stop the saddle horn sinking 4.9 cm into the neck in Hit, use MM9's grounded bite (`Hattack2`) instead of the
  rear-up leap, then rider clips, paint, LODs, gates. `scripts/B.sh` is not executable: run it with `bash`. Leases
  released.
- **L2 (devil family):** stopped, nothing running, all leases released (`engine_rob_archdevil`,
  `engine_rob_executioner`, `engine_rob_devil`, `engine_rob_magog`). Devil r6 installed, nothing open beyond its
  README's known list. Archdevil a2c installed (0f2756c4…, 25 credits), validated, binding block "L2 archdevil".
  Executioner not installed: e1 candidate `export/rob_executioner_e1.glb` (70a80d12…, 40 credits). A mid-round
  export (e43eaee5…) already has the pointed ears (0 cm into the body in all clips) and the AttackMelee2 arm clear
  (5.1 → 3.9 cm, gesture kept). Done in textures and scripts but in no export yet: the body beard (`beard_ex.py`) and
  orange eye emission (1.0, 0.28, 0.01). Head masters round 1: three FAILs (horns, hairline and ear backs 10-45 px
  onto the hair; identity fine). L2 gave L1 part-ID masks and `head_parts_check.py`; L1's fix pass was running at the
  stop. Not started: round-2 reviewers (the last allowed round) and `retexture_head_v2` (10 credits; request file
  written). Detail in `rob_executioner_claude/README.md`.
- **L7 (Corrupted Elf; Swordsman, Crusader, plate woman R, Dwarf, Druid, Brute Goblin all installed, nothing open):**
  stopped, nothing running, `engine:rob_corrupted_elf` released. Elf Meshy 35 credits (three body retextures and the
  hair cap Smart Topology). Last good files: `export` = capped_v2 f6f8693d…, `hooded_v9s` d1bc03c4…, `export_p1`
  ad6978a7…. Saved mid-way, not attached or reviewed: `hood_shell.py --head-band` (the Hit fix; v5 shells built with
  the v4 geometry), `relay_shell_uv.py` charts `hood_b/hood_c/cloak_c_v5u.npz` (chart stretch p90 1.04-1.30). Still
  needed: lining-chart detection in `shell_paint.py`, repaint, shots; cap repack; A paint via `paint_a.sh` after L1's
  repaint; crown wedges; C blond fleck; far LOD check; per-tier gates (`work/tiergates/run.sh`,
  `scripts/tier_glb.py`); install. B/C v9 still unreviewed by the orchestrator.
- **L1 (masters):** stopped, nothing running, no lease. Handoff `lanes/L1_HANDOFF.md` (every master set with its
  review state, scripts, Codex lessons: returns come back at 1254 px, warp before conform, conform restarts from
  `raw/preconform`, transparent backgrounds cut holes); folder hashes in
  `work_l1/handoff_inventory_20261211.txt`. Executioner head round 2 is fixed in
  `rob_executioner_claude/references_hd/head/` (00 273b207d, 01 abf19de7, 02 259db3c2, 03 28c8b4d4, 04 16fac4d6;
  round 1 in `head/raw/round1/`): L2's `head_parts_check.py` widest band 7.2 px against the 8 px limit (round 1 was
  10-39 px). **Its reviewers have not run**; show them the weak spots the handoff lists (hair fill over the ear tops
  in the profiles, a dark fringe under a horn knob in the three-quarter, faint seams on the back, a pink-red nose
  highlight in the front). **Never rerun conform on `head/`**: it restarts from `raw/preconform` and undoes the fix.
  Not started: elf A repaint on L7's cap renders (no Codex needed), Crossbowman helmet and crossbow masters, plate
  woman N head masters.
- **Leases:** every `rob_*` lease is released (the finished lanes' leftovers from L4, L5, L8 and L10 were released by
  the orchestrator at the stop). New lanes claim fresh.
- **Finished before the stop:** L4 (Archpriest, Witch, Succubus), L5 (winged priests, Fallen Angel, Blooddrinker,
  Manticore, Water Spirit, Eye, Fire Elemental), L8 (colour tiers), L9 (Outlaw, Troll, Troglodyte, Crimson Lord,
  Vampire, Wraith, Gorgon), L10 (plate woman N v7, see §3 item 7), the grip-audit lane.

## 8. Sounds

56 WAVs for six families whose original sounds belonged to other creatures, generated with ElevenLabs (1,020 credits),
are staged in `audio/install/` (ids 48000-48139) with `audio/sound_bindings.yml` and `audio/SOUNDS.md`. Nobody has
listened to them. Not installed: the sound table is the layer's (`assets_dev` is H3's). Listen first: the devil's
death takes clip, and the Horned Demon's attack sounds thin. Review page: `audio/review/index.html`.

## 9. Things for the final report or the layer

- Archdevil binding height: 234 from the sprite, while the monster list says 136; left for the layer to settle.
- In-game look: the first in-game tour of `rob_*` models should glance at the Vampire (normal x3.0) and the
  Troglodyte's jaw launch point (XhalfJaw) for ranged attacks and spells.
- From the Summoner session (2026-12-11), for H3:
  - **Ids and names already taken.** Monster ids 952 (Imp), 955 (Pit Fiend) and 957 (Archdevil) are used in
    `assets_dev/engine/layers/summoner/` (`monster_data.append.txt`, `monster_descriptors.append.txt`, `actors.yml`,
    bound to rob_imp, rob_devil and rob_archdevil). The descriptor names "Summoner Imp", "Summoner Pit Fiend" and
    "Summoner Archdevil" are taken too; descriptor names must be unique across all manifests.
  - **Layer bindings.** GameDataLoader reads each layer's own `actors.yml`, so the layer can bind its rows the same
    way.
  - **Spell-casting rows.** `--headless-validate-actor-models --all-worlds` refuses any row with a spell (Spl column)
    whose binding lacks `animation.cast`. The draft blocks here have none. The Summoner uses `cast: AttackRanged`
    with the same cast event as attack_ranged.
  - **Possible id overlap.** Engine rows 901-906 (custom crusaders and mages) sit inside the planned 656-913 range;
    check them before appending.
- Uncommitted work outside this folder: `AGENTS.md` (helper process rule), `tools/cook_models.py`,
  `tools/cook/model_textures.yml`, the `rob_*.cook.yml` sidecars and installed `rob_*.glb` files. The user commits.
