# Summoner phase 5: the pet HUD (brief, 2026-12-10)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md`, then [UI design baseline](../../agents/UI_DESIGN_BASELINE.md),
[HUD rendering](../../HUD_RENDERING.md) (one draw list, `HudReading`, scale groups, passes), [solo HUD](../../solo_action/HUD.md),
[Android action gaps](../ANDROID_ACTION_GAPS.md), [GAMEPAD.md](../../GAMEPAD.md), the pet rules in
[CLASSES.md](../../hotn/CLASSES.md) "How the pet behaves", [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md)
(decisions and the phase 1-2 progress entries: the pet record, the global orders, the five keyboard actions) and the
approved mockup study `level_generation/ui/summoner_hud_20261210/` (README, `viewer.html`, `captures/`, `art/g4/`).
Never run git commands. Other sessions edit this tree: never revert changes you did not make.

## What the user chose (2026-12-10)

- **Party HUD: proposal A**, pet badges on the Summoner's portrait inside the basebar: round faces with an HP ring, up
  to two per Summoner, a dead pet with its cooldown, aggro on a pet.
- **Pet orders: one global set** (Attack, Defend, Stay, Follow, Recall) for all of the party's pets.
- **Their place: G4, built into the basebar**: while the party has a pet, the basebar grows a carved compartment at
  its right end (divider pillar, recessed panel) holding the commands; the potion socket moves out with the right
  ornament; no pets, today's bar. **Both G4 layouts, switchable in Settings → Interface**: the compass (default:
  Attack in the centre, the four others round it) and the 2x3 grid with a mode gem. The lit button is the mode,
  Recall shows its cooldown as a sweep, Attack shows pressed while an Attack order runs.
- **Solo: S1**, WoW's pet frame: a pet frame under the unit frame (face, name, HP; a second pet beside it at
  Grandmaster; a timed Swarm or Champion with its timer) and the five commands as a row under it. Leave a hook for the
  Command path's bond meter (phase 4 fills it): a thin arc on the pet frame's face.
- **Android: T2** plus the touch form of G4: the compartment moves to the basebar's LEFT end on touch screens and is
  one large tap target opening the orders' ring (paused, like the menu ring, with Defend, Stay, Follow, Recall and its
  cooldown); a Pet button (80 units) beside the Attack/Spell pair showing the mode's icon: a tap is Attack, a long
  press opens the same ring. Solo on touch: the same Pet button and ring; the pet frame is tappable (opens the ring).
- **Gamepad**: Back + D-pad right: tap Attack, hold Recall; Back + D-pad left: tap cycles Defend → Stay → Follow,
  hold opens the ring (these replace Always Run and Land on the Back layer, as the mockup note says; check
  GAMEPAD.md and move what they displace to a free place, recording it).

## Fixes to the mockup before it goes native

- The compartment's top rim must line up with the basebar's top edge (the mockup shows a step at the join).
- Defend, Stay and Follow must be clearly different shapes at the real size (the mockup's glyphs are three paws):
  for example a shield (Defend), a planted banner or an anchor (Stay), a pair of footprints or a trailing arrow
  (Follow); Recall a returning arrow round a point; Attack the claws. Regenerate the glyphs with Codex image generation
  in the study's `art/g4/` the same way (brief, `generation_runs.json`), glyph-free and true alpha, and check them at
  the HUD's real size side by side.
- Tooltips (hover on desktop, the status plate text) for every command and badge: name, mode, key.

## Work

1. **Art install.** The accepted PNGs into `assets_dev/engine/icons_x2/` the way the other `obsidian_*` pieces are
   installed (find their source folder and how `.oytex` files are made from it; lowercase names, 0644). Names
   `obsidian_pet_*`.
2. **Layout data** in `assets_dev/engine/ui/gameplay/gameplay.yml` (and `touch_controls.yml` for touch), joining the
   `party_bar` scale group; the basebar's width grows by the compartment only while the party has a pet
   (`OutdoorGameplayBasebar`, `renderPartyBasebar`); the portraits keep their places relative to the bar.
3. **Drawing** through `submitHud*` / `GameplayObsidianPainter` in passes, reading pet state live from the party's pet
   records (phase 2). Badges: `GameplayUiRenderer.cpp` portrait loop (~1083); HP ring colours as the portraits' HP
   bands; dead pet greyed with the cooldown; aggro diamond on a pet under attack.
4. **Input**: clicks on the compartment's buttons, badges (a click selects nothing; a right-click/hold shows the
   pet's inspect info if cheap, else its tooltip), the Pet button and the ring; all commands go through the phase-2
   actions (`GameInputSystem::pulseAction` pattern, as the menu ring does).
5. **Setting** `interface.pet_bar_style: compass | grid` in `settings_catalog.yml` (Interface page), default compass.
6. **Solo S1** in `GameplaySoloHud` / `SoloHudLayout.h`: the pet frame and its row; the action bar can also hold the
   commands as a new `ActionBarSlot` kind `PetCommand` (selector entries in `GameplaySoloBarSelector.cpp`).
7. **Android**: the touch compartment at the left end, the Pet button, the ring (`GameplayMenuRing.cpp` as the
   model), `mobileTouchControls`, the lift above the bar (`touchPanelVerticalOffset`); update
   `ANDROID_ACTION_GAPS.md`.
8. **Gamepad**: bindings and the ring with the pad pointer.
9. **Localization**: every text through `tr()`.

## Checks

- Native captures with tours (`tools/run_game.sh --isolated ... --set debug.menu_input_tour_path=...`, through
  `tools/heavy.sh 6`; `debug.solo_hud=true` for solo; HUD off is not wanted here): a Summoner party with one, two and
  five pets at 4:3, 16:9, 21:9; no pets; both bar styles; a dead pet; solo with one and two pets; touch layout
  (`--set` the touch/mobile preview the earlier Android work used). Read every capture yourself and compare with the
  mockup.
- Unit tests for any pure layout maths (compartment width, button rects at each scale); scenario checks that a click
  on each button issues its order.
- Regression: unit suite, the HUD and Android-related scenarios, `tests/scenarios/summoner/`.
- Builds only via `tools/heavy.sh 24 flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock cmake
  --build build --target openyamm openyamm_unit_tests -j16`.

## Report (under 400 words)

What works, captures (absolute paths), tests, open points. Update `SUMMONER_IMPLEMENTATION.md` "Progress" (phase 5)
and the UI baseline (`devdocs/agents/UI_DESIGN_BASELINE.md`: one bullet for the approved pet HUD).
