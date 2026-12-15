# Summoner HUD mockups: brief (2026-12-10)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md`, then
[UI design baseline](../../agents/UI_DESIGN_BASELINE.md), [HUD rendering](../../HUD_RENDERING.md),
[solo HUD](../../solo_action/HUD.md), [Android action gaps](../ANDROID_ACTION_GAPS.md), the Summoner design
([CLASSES.md](../../hotn/CLASSES.md), "The Summoner": pets, stances, the two pet kinds, the Command path with its bond
meter) and the plan's decisions ([SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md)). Never run git commands.

## What the user asked

"the hud mockups for how 1) the party hud with a summoner or multiple summoners with the summons should look like,
2) how the solo hud would look like (e.g. check WoW), we need android to not be sad so it can also use them".

## Where and how

- Folder: `level_generation/ui/summoner_hud_20261210/`. Follow the structure and method of
  `level_generation/ui/solo_action_hud_20261113/` (HTML/CSS in HUD units of 1/480 over real captures, `shoot.sh` with
  headless Chrome at 1600x900) and `level_generation/ui/mm9_hirelings_20261106/` (the hireling rail: the closest
  existing design for small allied frames; reuse its proportions and art where it fits).
- Art: the shipped Obsidian pieces in `assets_dev/engine/icons_x2/` (`obsidian_*`), fonts from the earlier studies.
  Pet faces: crop from the installed pet monsters' review shots or HD masters (wolf `mm8_wolf`, imp `mm6_wdm`, griffin
  `mm7_m258`, devil `mm7_m178`, earth elemental `mm8_m504`: `level_generation/creatures/<stem>*/references_hd/` or
  `review/`). Icons for stances and commands: draw simple glyph-free illustrations in the Obsidian style
  (the baseline forbids text glyphs on buff art).
- Backdrops: real captures. Reuse `level_generation/ui/compact_status_20261207/refs/` and the solo study's captures;
  take new ones only if needed (a party of five outdoors, a solo run with `debug.solo_hud=true`) with
  `tools/run_game.sh --isolated <name> ...` through `tools/heavy.sh 6`, tours as in `compact_status_20261207/native/`.

## Mockups (three proposals per surface, then your recommendation)

1. **Party HUD**, with the approved split-arc basebar unchanged in size and rules. States to show for each proposal:
   one Summoner with one pet; one Grandmaster Summoner with two pets; three Summoners with five pets in all; a dead pet
   with its cooldown; a pet at low HP; the stance of each pet; a pet being attacked (aggro); MM9 hirelings present at
   the same time (the hireling rail); 4:3 and 21:9 widths. Proposal ideas to evaluate (yours may be better):
   - A: pet medallions docked on the Summoner's portrait (small round faces with an HP ring, below or beside it,
     inside the basebar's height);
   - B: a pet strip above each Summoner's portrait (small framed faces at hireling scale);
   - C: one pet rail for all pets (like the hireling rail), each pet tagged with its owner's colour or portrait edge.
   Also the **pet bar** in party play: Attack, the three stances (Assist, Hold, Passive), Recall, and the Summoner's
   summon spells, shown for the selected member when it is a Summoner (where it sits must not collide with the status
   plate, the scroll and potion sockets or the minimap cluster).
2. **Solo HUD** (WoW's pet frame and pet bar as the user's reference: a pet frame under the player frame, a small bar
   of pet commands above or beside the action bar). States: one pet, two pets, a pet dead with cooldown, Hold stance,
   the Command path's bond meter filling and full (Feeding Frenzy ready), a timed Swarm or Champion with its timer.
   Use the unit frame's language (medallion ring, coins, gems).
3. **Android**, for both party and solo: how a touch player summons, sets the stance, sends the pet at a target and
   recalls it without small controls (80-unit thumb buttons, 8-unit gaps, the right-hand Attack/Spell pair with
   Quick Cast, the left column, the menu ring). For example a Pet button beside the action pair that opens a ring of
   pet commands, and a tap on a pet frame to select or cycle its stance. Show it at 2:1 and 20:9 phone widths.
4. **Gamepad** (a note and one picture): where pet commands go (the Back layer, `devdocs/GAMEPAD.md`).

## Deliverables

- `index.html` (or per-proposal pages) rendering every mockup live, `README.md` (what each proposal shows, the
  trade-offs, your recommendation per surface and why), captures in `captures/` from `shoot.sh`.
- `viewer.html` (AGENTS.md): one page that shows every mockup live (scaled to fit, with a link to full size), switches
  between them and their states, lists what each shows and includes the captures. Keep it beside the mockups and make
  it work as a static page from that folder (relative paths only), so it can be published as an Artifact.
- Run `node level_generation/creatures/claude_shared/check_viewer.mjs <file url>`-style headless checks or your own
  headless Chrome load of `viewer.html` and fix every console error.
- No game code changes. Heavy jobs through `tools/heavy.sh`; kill only PIDs you started and checked with `ps`.

Report (under 300 words): the proposals, your recommendation per surface, the absolute paths of `viewer.html` and the
README, and anything you could not show.
