# Advanced classes playtest: solo, turn-based and co-op (2026-12-12)

This was the "solo" half of the advanced classes playtest. The party half (creation, mercenaries, promotions,
languages) is in `../party/`. The results are in [CHECKLIST.md](CHECKLIST.md): 58 items OK and 9 FIXED. The turn
plate was fixed during the playtest. The seven OPEN items and Thunderclap with an empty cone were fixed after it, on
the coordinator's acceptance.

## What was played

- **MAW solo**, one character each:
  - Chieftain at Fury 20 with two two-handed axes: the solo page (Terrify, Second Wind, Whirlwind) and the Arms talents.
  - Warlord at Runes 20 GM with two maces: the whole Runes page, paid from its bar as Arms rage, with Heroic Strike.
  - Deadeye at Bow 20 GM with a bow, and again with the Blaster Rifle V.
- **Standard solo** for the same three classes.
- **Turn-based**: MAW solo (Whirlwind, Terrify, Thunder Bolt), and a three-member party (Barbarian, Jarl, Marksman)
  under both Standard and MAW.
- **Co-op**: two real games on this PC, MAW solo, host Barbarian and guest Jarl (Whirlwind, Thunderclap, Thunder Bolt,
  bars on the ally portraits, battle orders on both sides). The 117-scenario co-op suite was also run.
- One honest fight per mode with immortality and unlimited mana off: MAW solo Barbarian against Minotaur Warriors
  (won), Standard solo Jarl against Mercenary Captains (won). Two lost fights showed death and revival work.
- Save and load in the middle of fights: quick save in combat, and a save in the middle of a Whirlwind.
- HUD at 1920x1080 and 1440x1080 in English, Czech and German. Checked: tooltips, Quick Reference, Stats, and the
  class info opened by right-click.

## How

- A private copy of `build/game/openyamm`, copied under the cmake build lock.
- Parties were made by `runs/prep.py`. It writes a scenario with `new_game_flow` and `save_game`, then runs it
  headless with `OPENYAMM_SCENARIO_SAVE_DIR` set. The party specs are `runs/<run>/spec.json`.
- Games were played by `runs/play.sh`: `tools/run_game.sh --isolated`, minimized, silent, through `tools/heavy.sh 6`,
  driven by a menu-input tour (`runs/<run>/tour.yml`). The tours use console lines (`classbar`, `actor spawn`,
  `talent`, `hp show`), actions (`action_bar_N`, `attack`, `combat`, `quick_save`) and captures.
- Co-op used `runs/coop_local/run.py`, a copy of `tools/coop_local/run.py` with two changes: it runs the private
  binary, and `--steps <player>:<file>` adds tour steps with shared wall-clock marks (`{T0+n}`).
- The paths inside the copied scripts and tours point at the session scratchpad. Change `BIN` and `output_dir` before
  you rerun them.
- Captures: `shots/` at half size. Run folders with full logs were under `/tmp/openyamm-desktop-solo_r*`.

## Fixed

- The seven OPEN items and Thunderclap with no monster in its cone: Second Wind at full health, the Standard hit
  lines, the refused cast's gesture, the bow-only Marksman's slot 1, the Arms refusal's bar name, class bars on death
  and the two flaky scenarios. See "Fixed after the playtest" in [CHECKLIST.md](CHECKLIST.md).
- In a desktop solo game in turn-based combat, the turn plate and its Pass button covered slot 0 of the solo action
  bar. `GameplayScreenRuntime::resolveHudLayoutElement` now places the `ObsidianTurnDock` and its children to the
  right of the `SoloActionBar` when they would overlap. This happens only in solo; party games and the touch layout
  are unchanged. It was checked at 1920x1080 and 1440x1080, and the party turn-based plate was checked in place
  (`shots/tb_solo_dock_*`, `shots/tb_party_std`).
