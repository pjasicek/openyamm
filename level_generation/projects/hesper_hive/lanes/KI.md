# Lane KI: Implants and the LavaWalk buff (engine)

Owner: a Claude agent of the map-1 program (MAP1_PLAN.md). Scope: `devdocs/hesper/IMPLANTS_SPEC.md` with the decider
rulings H-48..H-51, the LavaWalk party buff (H-59, lanes/K10.md "Lava walk"), one save version bump for both.
Builds in `build-hesper` (shared with KD, which owns routine rebuilds).

## State

2026-11-25: done. Steps 1-3 built in build-hesper; tests, scenarios and captures below. Save version taken: **204** (`SaveVersionImplantSockets`, 203 was another session's
uncommitted `SaveVersionOutdoorSpawnYaw`); LavaWalk rides on the same 204.

## Done

- Art (subagent): nine implant icons `art/ui/install/icons_x2/hh_implant_*.png`, overlay button
  `assets_source/engine/icons_x2/obsidian_action_implants.png`, body schematic `obsidian_implants_body.png` (cooked
  `.oytex` in `assets_dev/engine/icons_x2/`); sheet `art/ui/finished/implants_sheet.png`.
- Skill: Cybernetics (48) renamed Implants, alias `cybernetics`, Misc sheet group, not technology;
  `isTaughtOnlySkill` filters class cards, mercenaries, debug grants; cap Grandmaster for every class
  (`ClassSkillTable::getClassCap`); `skill_des.txt` row; EVT/Lua `ImplantsSkill` 0x0144.
- Sockets: `game/party/ImplantSocket.h`, six-socket `Character::implants`, `implantSocketOpen`, `fitImplant` with
  `ImplantFitResult`, `implantSocketForItem`.
- World table `implants` (`ItemTable::loadImplantRows`, contribution in `GameDataLoader`), `recovery_pct` column,
  `scaledContentEffect`, new `applyImplants`, `SkillRules::implantEffectLevel` (MAW override per H-50 with the
  `implants` block of a world balance file).
- Flags: `HalfBurnDamage` (floor burn), `NoKnockback` (charge knockback, both runtimes), `MonsterRadar<units>`
  (minimap, both runtimes), `Fearsome:<faction>` (AI facts, both runtimes), `RegenerationDoubledWhenCalm` (H-48),
  `recovery_pct`.
- Lua: `evt.MasteryRequiredLevel`, bonuses rebuilt after Implants changes, learned portrait effect from
  `evt.SetPlayerSkill`; Hesper `Hesper.archiveTerminal()`, `Hesper.lanternImplants()`.
- UI: `CharacterDollImplantsOverlayPanel` + `CharacterImplantsButton` in `character.yml` (Augment row removed),
  renderer, input (sockets, drop anywhere on the panel, hovers, doll drop refused), inspect lines.
- Hesper data: nine implants 11400-11408 in `world/source/items.yml`, `build_world.py` writes `implants.txt`;
  MAW numbers in `world/source/maw_balance.yml` `implants` (-> root `rulesets/maw/worlds/hesper/balance.yml`).
- Step 2, LavaWalk: `PartyBuffId::LavaWalk` (after FleetFoot), dispellable; outdoor `burningHere` and indoor
  `burningHere` (floors and lava volumes) skip it; `OutdoorLavaWalkBuffIcon` movement indicator (art
  `level_generation/ui/hesper_lava_walk_20261125/`, frames `engine/icons_x2/lavawalk01-08`, `icon_frame_data`
  rows `lavawalk`); `evt.ApplyPartyBuff`, `evt.HasPartyBuff`; co-op vitals carry it (array by PartyBuffCount);
  `Hesper.FONTS.ember_skin` gives it for 30 minutes. Water Walk unchanged.
- Step 3, save 204: six sockets (versions 134-203 read four and drop them, logged), one party buff more
  (`readPartyBuffs`); `tests/RulesetTests.cpp` re-stamp helpers cut both (`eraseLavaWalkBuff`,
  `eraseImplantSocketsAndLavaWalk`).
- Tests: `tests/ImplantTests.cpp` (10 cases), TechnologySkill/PartyCreation/PartyRegression/HudGeometry updates.
  Scenarios (`output/hesper_hive/KI/run.sh`, logs `output/hesper_hive/KI/runs/`): `tests/ki_implants.yml`,
  `tests/ki_lava_walk.yml`, `tests/k10_fonts.yml`, `k10_black_pool.yml`, `k1_old_saves.yml` pass;
  `k10_casks_meteors.yml` fails at "the next is minutes away" with the pre-change binary too (not this lane).
  Unit tests (build-hesper): 3222/3222 pass (`openyamm_unit_tests`), co-op net 36/36 (`openyamm_runtime_tests`,
  LavaWalk in the vitals). Release scenarios (`output/hesper_hive/KI/release.sh`, logs `output/hesper_hive/KI/release/`):
  16/16 pass.

- Captures (`output/hesper_hive/KI/captures/`, `parity.txt` has commands): MM7 and Xeen character screen
  (inventory with jewelry shut/open, stats, skills), party creation and class cards (Knight, Cleric, Sorcerer, Thief),
  Xeen inn roster: BEFORE (pre-change binary + HEAD yml) and AFTER pixel-identical (party creation masks only the
  random adventurer name). Overlay: `sheet.png`, `after/implants/k1-k8`, label fix in `after/implants2/`; Lava Walk
  HUD `after/lavawalk/l1`.

- Follow-ups (orchestrator, 2026-11-25):
  - Co-op `ProtocolVersion` 18 -> **19** (`game/coop/CoopProtocol.h`; 18 was another session's uncommitted CO-189);
    `MULTIPLAYER_OPEN_ITEMS.md` CO-191. Rendezvous unchanged, no lobby rebuild.
  - `tools/l10n.py extract`: templates carry the new texts (socket names, statuses, hovers, inspect lines, "Lava
    Walk", the `skill_des` row); `implants.txt` columns registered in `WORLD_TABLE_TEXT_COLUMNS`. `qps` run of the
    overlay, inspect popup and status line (`captures/after/implants_qps3/`, `qps_check.png`): the locked sockets'
    mastery labels were clipped ("Grandmast"); they now get a rect a little wider than the socket, kept inside the
    panel, and shrink to fit. Hesper's item notes stay English (Hesper is not in `assets_dev`, so not extracted).
  - Unit test "an item's bonus to Implants raises the implants' effect level, not the sockets"; full run
    3224/3224, co-op net 36/36.
  - MM7 Adventurer's Inn roster (Tatalia, 7out13.odm, house 1607) BEFORE/AFTER: four captures pixel-identical
    (`captures/{before,after}/inn_mm7/`, `parity.txt`).
  - Scenario `tests/ki_meteor_lattice.yml` (K10's meteor burn through `evt.PartyMemberHasEffectFlag`): one strike,
    288 damage: the plain member lost 288, the Ember Lattice wearer at Master 144. Passes.

- Hesper gate (orchestrator, user requirement for v3.4, 2026-11-25):
  - One check, `implantsAvailable()` (`game/party/SkillData.h`): a mounted world provides the `implants` table
    (`ItemTable::implantsAvailable`), set once by `GameDataLoader` after the item effects load; never per frame.
  - Without it: `Character::showsImplantSockets()` and `implantSocketOpen()` are false (button, overlay, sockets,
    hovers, input all read them); `applyImplants` gives nothing; `ClassSkillTable::getClassCap` gives None for
    Implants (no class card, mercenary, teacher or `CanPlayerLearnSkill`); `skillSheetGroupSkillNames(Misc)` drops
    it; the four skill-sheet builders and the quick-reference skill count skip a skill `skillAvailable()` refuses;
    console `skill get/set` says "Unknown skill"; `evt.SetPlayerSkill`, `evt.GetPlayerSkill`,
    `evt.MasteryRequiredLevel` refuse or answer 0; the EVT variable `ImplantsSkill` names no skill. A save's
    sockets and skill load and are kept, unseen.
  - Drop pools: `ItemGenerator::generateRandomInventoryItem`'s filter (every random path: weighted base items, world
    loot.yml, rare items, shop mode) and the house stock loop (`HouseServiceRuntime`) refuse equip stat `Implant`
    whatever its flags. No engine or other-world table holds an Implant item (grep of `assets_dev`).
  - LavaWalk: set only through `evt.ApplyPartyBuff("LavaWalk", ...)`; no spell, potion table (`PotionEffectTable`
    names no LavaWalk), item or other world's script names it; the indicator shows only while the buff is on
    (`gameplayMovementIndicators`). The debug console's `lua` command can run any evt call (developer tool).
  - Tests: unit "implants gate: without a world that provides implants ..." and "never rolled as random loot";
    scenario `tests/scenarios/implants_hidden_without_hesper.yml` (assets_dev, MM7; new assert `implants_shown`)
    passes; Hesper scenarios still pass; release 16/16; pixel parity re-run with the gated binary:
    `captures/gate_parity.txt`, all identical (Xeen inn on a fresh save, the old one no longer reaches the inn
    with either binary).

- Evolving implants (DECISIONS H-83, concept/implants_ui/EVOLUTION_DRAFT.md), 2026-11-25:
  - `InventoryItem::implantKills` (saved), `Character::implants` holds whole items; **save version 205**
    (`SaveVersionImplantEvolution`; 204 saves load their ids as items with no kills); co-op `ProtocolVersion` 20
    (items travel in the save encoding); `MULTIPLAYER_OPEN_ITEMS.md` CO-191.
  - Kill hook: both runtimes credit 1 per party-credited kill (`Party::creditImplantKills`, open sockets of members
    not dead, stoned or eradicated); Hesper's monster-killed hook adds 9 for its bosses/uniques through
    `evt.CreditImplantKills` (once per actor; the hook runs in two scopes). `evt.ImplantKills(member, socket)` reads.
  - Stages: thresholds per implant in the `implants` table (II 120 / III 400 default, Hive Whisper 80 / 250), times
    `SkillRules::implantEvolveFactor` (MAW `implants.evolve_factor` 1.6 in `world/source/maw_balance.yml`); effect
    level x 1 / 1.5 / 2 rounded down; per-level lines scale, flag lines keep their mastery gate; stage III's fixed
    line; caps after the factor. Name suffix I/II/III (inspect, socket hover), inspect "Kills: n / m to II" /
    "Fully evolved" / "Stage III: ...", status line and a sound on evolving (the `evolve_sound` column of
    the `implants` table, Hesper 60302 `hh_implant_evolve` from V-AU; Chimes when a world sets none), fitted rim tinted by stage inside
    `renderImplantsOverlay` (KU's rims; I as painted, II pale violet, III gold).
  - The 12 (items.yml 11400-11412, 11402 Ichor Filter retired): new Soul Wick, Blood Siphon, Mirror Carapace,
    Kinetic Coil (icons by Codex, `art/tools/hh_implants_art.py icons2`, sheet `art/ui/finished/implants_sheet2.png`);
    Archive hands out Neural Loom, Soul Wick, Kreegan Heart, Rage Gland.
  - New effects (opt-in item_effects columns, other worlds unchanged): `health_regen_pct`, `spell_regen_pct` (and
    the flag `SpellRegenerationDoubledWhenCalm`), `leech_pct` (weapon hits in `GameplayActionController` and
    `GameplayCombatController`, spells with `LeechSpells`), `heal_on_kill_pct`, `projectile_speed_pct` (every party
    missile and spell spawn in both runtimes, `ProjectileSpawnRequest::speedMultiplier`, range kept), `reflect_pct`
    with `ReflectDoubleDamage` / `ReflectSpells` (monster missiles on the wearer, through
    `applyReflectedDamageToActor`, which co-op relays).
  - Tests: unit 3236/3236; scenarios `tests/ki_evolution.yml`, `tests/ki_boss_credit_d11.yml` (event 64102 on an
    indoor map: V-D1's 20:45 D11 nil-`CreditImplantKills` error was a pre-binding binary), `tests/ki_kinetic_coil.yml` (+100 % arrows hit
    outdoors and indoors); review captures and table in `output/hesper_hive/review/implants/`.
  - `implants.txt` layout: `ItemTable` finds the effect blocks by the header (`evolve_sound` after `stage3_text`
    shifts them by one), so binaries from 22:39 on read both layouts. Binaries before that misread the 100-column
    table; on 2026-11-25 the column reached the shared root before the parser and broke every Hesper run until it was
    reverted. The column went back in at 23:10 after a private-root check (`output/hesper_hive/KI/proot`, Kreegfall
    load + `ki_evolution` with the 22:50 binary); `KI/run.sh` takes `KI_ROOT=<root>` for such checks.
  - Review page: https://claude.ai/artifact/8eJXTRj8EjmZCZhheL6GRN (`output/hesper_hive/review/implants/index.html`,
    `make_web.py` builds `web/`). Captures with KU's art: `new_main/`, `new_qps/`; status lines and the skill popup at
    the top level. On KU's gold rims the stage tint is faint (open question on the page).

## Next

- Nothing open in this lane.

## Requests

- **K10**: (meteor halving done by K10, covered by `tests/ki_meteor_lattice.yml`.) The Archive lectern event in D05 should call
  `Hesper.archiveTerminal()`, the Lantern's Implants topic `Hesper.lanternImplants()`; map 2 sets the named global
  variable `hh_implants_grandmaster` to open Grandmaster.
- **K9**: lava shortcuts that a 30-minute Lava Walk opens on Kreegfall (H-59).
- **Orchestrator**: save version 204 taken (`SaveVersionImplantSockets`, the current `SaveVersion` in
  `game/maps/SaveGame.cpp`); co-op `ProtocolVersion` 19.

## Commit note (2026-11-25, from session openyamm-b7, v3.4 at 58569bfef3)

v3.4 shipped none of Hesper. Its language templates were extracted from the committed tree, so the working-tree
`assets_dev/languages/templates/engine.pot`, `zh-cn/text/engine.po`, `zh-cn/text/xeen.po` and the lxgwwenkai charset now
diff against HEAD as the Hesper superset (Implants, Lava Walk). The 16 Web of Worlds/beacon texts that leaked into
3.2's engine.pot are obsolete entries in 3.4. The Android cook left untracked
`assets_cooked/android/engine/icons_x2/obsidian_action_implants.oytex` and `obsidian_implants_body.oytex`: commit them
with Hesper.
