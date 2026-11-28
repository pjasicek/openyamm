# ES

Lane ES of the Hesper program (2026-11-27, session openyamm-b4): the Web of Worlds button on Town Portal's corner,
flat energy shields, shield meters over monsters and in the inspect panel, and no hit reaction while a shield holds.
Brief: `lanes/ES_brief.md`. Backups of the two root files before the change: `lanes/ES/orig/` (town_portal.yml,
shields.yml). Lane files outside the project: `output/hesper_hive/ES/` (bin/, logs/, runs/, proot/, captures/,
review/, tours, scripts). Review page: `output/hesper_hive/ES/review/index.html`.

## Shield mechanics found (before)

- Hesper's `shields.yml` had no `rules:` block, so `exposed_energy_multiplier` was the code default 1.5.
- Grades: Light {physical 0.5, classic_blaster 1.0, kreegan_energy 1.0, spell 0.0}, Standard {0.5, 0.5, 1.0, 0.0},
  Ward {0, 0, 0, 0} (mechanic shields: dropped by their link or an event, never by damage).
- A raised shield took `damage x rate x modifiers`; the excess past the remaining pool was lost and the body took 0,
  so a breaking hit never reached the body (Energy Blades Master's `cleave` passed half of it).
- Hit reaction, knockback, MAW hitstun (`MawMonsterRules::allowsHitReaction`) and monster-modifier stagger were already
  gated on body damage in every path, so a fully absorbed hit did not flinch. But `applyPartyAttackMeleeEffects`
  (stun with the GotHit animation and a knockback, paralysis, fear, berserk, halved AC) ran on any hit that
  "landed", including one the shield took whole. A Master Mace stunned a shielded Lancer through its shield.

## What changed

- **Rule (code):** `resolveMonsterShieldHit` carries the damage a breaking hit did not need (`damage - remaining /
  rate`) on to the body as a hit on an exposed body; `absorbed` now means "the shield took it whole and holds",
  `broke` "the hit broke it". Cleave removed (`ShieldHitModifiers::cleave`, the co-op wire field,
  `CoopProtocol::ProtocolVersion` 22 -> 23). Files: `game/tables/MonsterShields.{h,cpp}`,
  `game/gameplay/GameplayActorShields.{h,cpp}`, `game/gameplay/GameMechanics.cpp`, `game/coop/ReplicaWorldCalls.cpp`,
  `game/coop/CoopProtocol.h`, `game/indoor/IndoorWorldRuntime.cpp` (a breaking hit counts as an attack).
- **Data:** `world/source/monsters.yml` `shield_rules: {exposed_energy_multiplier: 1.0, party:
  {hardened_exposed_multiplier: 1.0}}` (Shield Tech GM's 1.25 would otherwise be a penalty) and Light/Standard rates
  all 1.0; `world/tools/build_world.py` writes `rules:` from `shield_rules`. Ward unchanged.
- **No flinch:** `applyPartyAttackMeleeEffects` (both world runtimes) returns for an actor whose shield is still up
  after the blow. Ripple, sound and blue number unchanged.
- **Meters:** `EnemyHealthBarRenderer.cpp` (meter above the bar; name and focus diamond lifted; badges untouched),
  `CombatActorHealthBarRuntime::observeShield` (drain trail, filling flag), `GameplayUiSkin::shieldMeterTexture`
  (rim cyan ramp; `healthMeterTexture` shares the gradient helper), `GameplayActorShieldView::points/pool`, inspect
  panel in `GameplayPartyOverlayRenderer.cpp` (meter above the health bar, "Shield" row, rows below move one line).
  Worlds without shields read only `GameplayActorShields::active()`.
- **Web button:** `assets_dev/engine/ui/gameplay/town_portal.yml` (compact row removed; `TownPortalWebButton` top_right
  -6/+5, 106 x 28, tab art, pad_x 4), `GameplayWebOfWorlds.{h,cpp}` (`renderTab` hidden until unlocked, hint below),
  `GameplayOverlayTypes.h` (`townPortalContinentButtonId` without the compact ids), `GameplayPartyOverlayRenderer.cpp`
  and `GameplayPartyOverlayInputController.cpp` (no hit target while locked). No new art.
- Tests: `tests/EnergyShieldTests.cpp` (overflow carry, a flat-shields case, cleave test replaced),
  `tests/TechnologySkillTests.cpp`; scenarios `tests/es_shield_no_flinch.yml` (new; fails on the old binary at its
  first no-flinch assert), `tests/web_of_worlds.yml` and `tests/slice_route.yml` click (581, 19);
  `tools/gen_campaign.py` rerun (one line of `campaign_route.yml` changed).
- Docs: `devdocs/ENERGY_SHIELDS_AND_RELATIONS.md` (rules, Hesper's flat data, meters, checks), `devdocs/hesper/README.md`.

## Kept as they are (for the orchestrator to ask the user)

- Regeneration: 4-5 s delay without damage (per row), then empty to full in 2 s (grade `regen_seconds`).
- Overseer / Custodian links: x2 regeneration in radius, `drop_on_death`, `requires_link` pools (Gullet Maw, Hierarch,
  Queen, Custodian), `source_group`.
- Overload: Energy Blades Grandmaster with an EnergyBlade weapon, 10 % per melee hit to cut a raised shield to 50 %.
- Machine stun: the EMP grenade stuns `machine` rows 2 s and cuts hostile raised shields to 50 % within 600.
- Glassback energy immunity (`energy_immune`): still in the engine; no current Hesper row sets it.
- Party personal shields (items' `personal_shield`, Shield Tech, cells, burst cells; the overflow already went on to HP).
- Also kept: the tech-weapon bonuses (Energy Guns/Blades Expert +25 % to shields, Energy Guns Master +20 % on exposed
  bodies, `ShieldDamage` flags, workshop mods, world enchants); Coupler/Resonator energy share now changes nothing.
- Not covered by "no flinch": spells' own effects (Paralyze, Slow and so on) still land through a raised shield.

## Log

- 15:08:03 `town_portal.yml` was first written in place; it shares its inode with the shared root's engine package
  (58 links). Restored at 15:11 (original content written back into the shared inode, the new file put into
  assets_dev by copy and rename). For those three minutes an old binary on the shared root would have drawn Town
  Portal without continent tabs while Hesper was mounted.
- 15:1x-15:24 build-hesper openyamm + unit + runtime tests (`output/hesper_hive/ES/build_game.sh`, under
  `locks/build.lock`, three builds); each time the new binary went to `ES/bin/openyamm.new` and the old one back into
  build-hesper (copy and rename), so the shared root ran the old binary until the install.
- Private root `output/hesper_hive/ES/proot` (hard-linked `engine` from `W/engine_package` and `worlds/hesper`; the
  two files written by copy and rename, `ES/install.sh`). Captures there (tours `ES/tour_*.yml`, 1600 x 900 and
  1024x768, 1280x720, 1920x1080, 2000x900).
- Unit tests 3284/3284, runtime tests 129/129 (`ES/logs/unit.log`, `runtime.log`). Release scenarios 16/16 on
  assets_dev (`ES/release.sh`). Parity (`ES/parity.sh`, KI's MM7/Xeen tours): 24 of 27 identical to BEFORE, the 3
  differing are the known Xeen inn drift.
- Hesper suite on the private root (`lanes/ES/hesper_suite.sh`, `ES/suite_proot/summary.txt`): 64 of 70 pass.
  `ki_kinetic_coil` (the known flake) passes rerun alone. The other five (`ki3_implant_sources`, `slice_route`,
  `vw_bosses`, `d02_playtest`, `d05_playtest`) fail on H-102 relic asserts: lane HF edited those tests at 15:37 and its
  Lua is not installed yet. The same four I reran fail identically with the old binary (`openyamm.before`). Every
  shield step before those asserts passed (D03 and D05 bosses, the Hierarch, the Gullet Maw). Rerun alone after the
  last data change: es_shield_no_flinch, web_of_worlds, ki_kinetic_coil, outdoor_shield_links, custodian_drone_links,
  k10_gullet_maw pass.
- `es_shield_no_flinch.yml` with the old binary fails at its first no-flinch assert (the Lancer stunned through its
  shield), as expected.
- **16:14:50 shared install** (`ES/install_shared.sh`, both locks; root files checked equal to `lanes/ES/orig/` and the
  binary to `openyamm.before` first): binary, `engine/ui/gameplay/town_portal.yml` and `worlds/hesper/shields.yml`
  within 0.05 s. After: es_shield_no_flinch and web_of_worlds pass on the shared root.
- Review page: `output/hesper_hive/ES/review/index.html` (JPEG copies; PNGs in `ES/captures/`).

## Left open

- Lane HF's H-102 test edits need its Lua installed before the five suite scenarios pass again.
- Other roots and mirrors that hard-link `town_portal.yml` keep the old layout until they are rebuilt from assets_dev
  (harmless where no planet is mounted).
- `tools/l10n.py extract` not run: new strings "Shield" (inspect row) already exist; none other added.
