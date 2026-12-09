# Compact status display — design study brief (7 December 2026)

Source: GitHub issue [#94 "Proposal: Less screen space for status info"](https://github.com/pjasicek/openyamm/issues/94).
A player on a 34" 16:9 screen at 2560 x 1440 finds that the **party buff panels in the top left** and the **top bar
(gold, food and the five menu buttons)** take too much of the 3D view. They suggest, after MM6: Wizard Eye as a tiny
mark over the minimap, per-character buffs next to the portraits, and party buffs inside the painted party frame
(buffs left, resistances right).

The user (the project owner) replied: party-wide buffs near the minimap are fine; moving the menu bar to the bottom
left is possible as an option (watch the turn-based dock and the combat log); per-character buffs near the portraits
are possible, but there is already a blue-white star at the portrait when a member has a personal buff (MM8 style).
They now want design proposals: **what looks best and saves space**. For example party-wide icons near the minimap,
per-character ones at the portrait or its oval. Better ideas are welcome.

This is a **mockup study only**. Do not change game code, layouts or assets.

## References (in `refs/`)

| File | What it shows |
| --- | --- |
| `issue94_user_2560x1440.png` | The reporter's screenshot with their red notes (1 = buff panels, 2 = menu bar and an empty bottom-left area they would move it to) |
| `issue94_mm6_original_640x480.png` | MM6's original HUD: per-character buff pips under each portrait, the six resistance gems in the stained-glass frames under the map, the spell icon row |
| `current_5members_allbuffs_2560x1440.png` | **Main backdrop.** Today's HUD, five members, every party buff on: armour doll panel (resistances, shield, sword, wings, flames), skull panel (halo, garland, eye, stone, clouds, torch), Fly and Water Walk indicators |
| `current_5members_nobuffs_2560x1440.png` | The same scene and party with no buffs: use it as a clean backdrop to draw on |
| `current_1member_1600x900.png`, `current_solo_1600x900.png` | One-member party bar; the solo-run HUD (unit frame top left, top bar moved top right) |

## What the game shows today

**Party buffs** (`game/ui/GameplayBuffHud.h`, `GameplayBuffHudDefinitions`; 24 kinds):
- *Hero panel* (armour doll, 128-unit square): the six resistance gems around the figure (Fire, Water, Air, Earth,
  Mind, Body), Shield (shield), Heroism (sword), Haste (wings), Immolation (flames under the figure), Glamour (badge).
- *Skull panel*: Torch Light (glow behind), Wizard Eye (eye in the socket), Feather Fall (clouds), Detect Life (far
  eye), Stoneskin (stone skull), Day of the Gods (halo), Protection from Magic (garland). Invisibility shows on the
  portraits instead.
- *Movement indicators*, animated, beside the skull: Fly, Water Walk, Levitate, Fleet Foot (MM9 only), Lava Walk
  (Hesper only).
- Fly and Wizard Eye blink during their last ten game minutes.
- Hovering a panel opens a popup listing its buffs with the time left ("1h 5m").
- The panels show only when something on them is active.

**Per-character buffs** (`CharacterBuffId` in `game/party/Party.h`; 28 kinds): Bless, Fate, Preservation,
Regeneration, Hammerhands, Pain Reflection, Fire Aura, Vampiric Weapon, Mistform, Glamour, potion copies of Haste,
Heroism, Shield, Stoneskin, Water Breathing, seven temporary stat boosts (Might ... Luck) and six resistances. Today a
member with any of them gets one blue-white star at the lower right of the portrait oval; hovering it lists them.

**The party frame** (approved design, see `devdocs/agents/UI_DESIGN_BASELINE.md`): one centred Carved Obsidian frame
sized to the party (1 to 5 members), flush with the bottom. Each portrait is an oval with the HP arc on the left
(green / yellow / red) and the mana arc on the right, a selection diamond on top, the recovery/aggro gem at the lower
left and the personal-buff star at the lower right. The end ornaments carry the scroll (left) and potion (right)
buttons. Do not bring back names or condition labels under the portraits.

**Other things that share the screen** (designs must not collide with them):
- top right: the clock plate over the minimap; under the minimap a row of square tabs (combat log sword, MM9
  formation grid, MM6-MM8 followers head) and, when open, the follower panel; MM9's hireling rail;
- above the party frame: the status/hover text plate (centre) and MAW's map progress tab at its right corner
  ("0% · 0/355" in the reporter's shot);
- bottom left: the turn-based dock (turn-based mode) and the combat log panel;
- the solo HUD (`current_solo_1600x900.png`) puts a unit frame top left and the top bar top right;
- Android (secondary): touch button groups at the lower left and right sides, which lift above the party frame.

A **HUD size** setting now exists (Interface; 50-150 %, with separate party bar, top bar and minimap sizes). Your
design should save space at 100 % on its own; do not count on the player shrinking things.

## What a proposal is

Work only in your folder `proposal_<letter>/`:

1. `index.html`: a self-contained mockup drawn over the 2560 x 1440 backdrop. It scales to fit the browser window and
   has buttons (and `?state=` URL parameters) for at least these states:
   - `none`: no buffs;
   - `typical`: Torch Light, Wizard Eye, Fly, Bless on two members, Fire Resistance, Shield, Heroism;
   - `all`: every party buff, and several personal buffs on three members;
   - `expiring`: `typical` with Fly and Wizard Eye in their last ten minutes;
   - `hover`: a hover popup open (a party buff group or a member's buffs).
   Add a `?w=1600&h=900` (or similar) switch, or a second page, showing that the layout also works at 1600 x 900 and
   for a 1- or 2-member party.
2. `README.md`: the idea in a few lines; what moves where (a before/after table); **the screen area freed** at
   2560 x 1440, measured in pixels against today's panels; how hover, expiry and the "too many buffs" case work;
   what native work it needs (which layout elements in `assets_dev/engine/ui/gameplay/gameplay.yml` and which code
   in `game/ui/GameplayBuffHud.*`, `GameplayUiRenderer.cpp`); risks and open questions.
3. `previews/`: PNG captures of every state at 2560 x 1440 and one at 1600 x 900, taken with headless Chrome (see
   below). Look at your captures yourself and fix what is wrong before you finish.

**Art and fonts.**
- `shared/art/` has every buff icon and layer atlas as PNG: `obsidian_buff_sb*.png` are the 64-px spell icons
  (`sbf01a` Torch Light, `sba01a` Wizard Eye, `sba02a` Feather Fall, `sbs01a` Detect Life, `sbw05a` Water Walk,
  `sba10a` Fly, `sba08a` Invisibility, `sbe05a` Stoneskin, `sbl06a` Day of the Gods, `sbb09a` Protection from
  Magic, `sbf03a`/`sbw03a`/`sba03a`/`sbe03a`/`sbm03a`/`sbb03a` the six resistances, `sba06a` Shield, `sbs07a`
  Heroism, `sbf05a` Haste, `sbf08a` Immolation, `sbde01a` Glamour, `sbv02a` Levitate). Look at them before you use
  them: check which ones are icons and which are layer atlases.
- `obsidian_buff_hero.png`, `obsidian_buff_skull.png` and the `*_resistances`, `*_combat`, `*_skull_effects` atlases
  are today's panel art. `obsidian_aggro_*.png` are the portrait recovery gems.
- More HUD art (frame pieces, top bar, minimap rim, buttons) is in `assets_source/engine/icons_x2/` (PNG). Copy what
  you need into your folder; do not edit the originals.
- `shared/fonts/` has Fondamento (buttons and headings), Arrus and Lucida (reading text) and SmallNum (small digits),
  for `@font-face`.
- New art: draw it in CSS/SVG in the Obsidian style (dark stone, brass rims, soft ivory text), or crop and recombine
  existing art. **No paid image generation** (no Meshy, no Codex images).

**Serving and captures.**
- Fonts do not load from `file://`. Serve the project folder with
  `python3 -m http.server <your port> --bind 127.0.0.1 --directory /home/pjasicek/github/OpenYAMM/level_generation/ui/compact_status_20261207`
  in the background, and stop that server (its exact PID) when you are done.
- Capture with `google-chrome --headless=new --disable-gpu --hide-scrollbars --window-size=2560,1440
  --virtual-time-budget=3000 --screenshot=/abs/out.png "http://127.0.0.1:<port>/proposal_<x>/index.html?state=all"`.
- Follow the repository's shell rules (`AGENTS.md`, `~/.claude/CLAUDE.md`): simple commands, absolute paths, multi-step
  work in a script file. Never kill a process you did not start.

## How proposals will be judged

1. **Space**: how much of the 3D view it frees at 100 % HUD size, especially in the top left.
2. **Readability**: can a player tell at a glance what the party has and what is about to run out? Is it as
   readable with 0, 3 and 20 buffs?
3. **Fit**: it looks native to the Carved Obsidian HUD (not a web page), keeps the approved party frame and does not
   collide with the elements listed above, with 1-5 members, solo, turn-based and MAW.
4. **Cost**: how much native work it needs and how risky it is.

Be honest in the README about weaknesses. The best ideas of the five proposals will be combined afterwards.
