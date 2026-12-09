# Proposal E: the Compass Hub

**Idea.** All status gathers at the two anchors the HUD already has: the minimap in the top right and the party frame
at the bottom. The top bar and both buff panels go, so the **top-left of the 3D view is empty in every state**.

- Gold and food move onto today's clock plate, which widens into a *ledger plate*: `gold · time · food`. The time
  stays centred over the map.
- The five commands (books, quick reference, statistics, rest, options) become round stone *studs* with brass rims on
  the minimap's left rim, like MM6's buttons beside its map and an MMO minimap cluster. They are drawn like the zoom
  buttons.
- Party buffs form a *tray* of small slots that hangs left of the ledger plate. Each slot shows its time under the
  icon, as the game's existing party-buff strip does. The slots are grouped by distance from the map: **Travel**
  (Fly, Levitate, Water Walk, Feather Fall; animated, nearest the map) | **Wards** (all six resistances share one
  six-gem slot) | **Battle** | **Senses**. Thin brass dividers separate the groups.
- **Wizard Eye** is an eye jewel hanging from the ledger plate over the top of the minimap, which is the thing it
  enchants (the reporter's MM6 idea).
- Personal buffs: today's star becomes the first of up to **three coins** that climb along the outside of the mana
  arc, in the MM6 manner. A fourth buff turns the top coin into "+N". If every member of a party of two or more has
  the same personal buff (Bless at Master, for example), it folds into one tray slot with a party pip ("5") and the
  coins disappear.

Open `index.html` (served, see below). It has buttons and `?state=` for `none`, `typical`, `all`, `expiring`, `hover`
(the tray), `hovermember` and `shared` (the fold rule). `?w=1600` switches to 1600 x 900 with a one-member party.
`?ghost=1` draws today's footprint in red and this proposal's pieces in green, with the measured areas.
`&capture=1` gives the bare 1:1 frame used for the previews.

## What moves where

| Today | Proposal E |
| --- | --- |
| Top bar, top left: gold, food, five command buttons (894 x 78 at 2560 x 1440) | Gold and food on the clock plate (widened from 58 to 150 units, same height); commands as five studs on the minimap's left rim |
| Armour-doll panel (resistances, Shield, Heroism, Haste, Immolation, Glamour) | Tray slots: one six-gem Wards slot, then Battle slots |
| Skull panel (Torch, Wizard Eye, Feather Fall, Detect Life, Stoneskin, Day of the Gods, Protection from Magic) | Senses and Battle slots; Wizard Eye as the eye jewel on the map; Feather Fall in Travel |
| Fly / Levitate / Water Walk / Fleet Foot / Lava Walk indicators, 127 px, beside the skull | The first Travel slots, nearest the map, still animated |
| Panel hover popup (one panel's buffs) | One popup listing every party buff by group with its time; the hovered entry is lit |
| Personal-buff star at the lower right of the oval | The same spot becomes coin 1; up to three coins along the mana arc, "+N" beyond; hover lists them all |
| Clock plate, tabs under the minimap, follower panel, hireling rail, status plate, MAW tab, turn-based dock, combat log | Unchanged |

## Screen area freed (2560 x 1440, HUD size 100 %)

Measured from the page's own layout (`#audit` block; today's rectangles come from `gameplay.yml` and the resolver in
`GameplayScreenRuntime.cpp`, and they match the reference shots to the pixel). The ledger counts only its widening,
because today's clock plate is already there. Studs count as their square boxes. Personal coins sit inside the party
frame and cost the 3D view nothing.

| State | Today over the 3D view | Proposal E | Freed |
| --- | --- | --- | --- |
| none | 69.7k px² (top bar) | 24.6k (ledger widening 10.6k + studs 13.0k + nothing else) | **45.1k (65 %)** |
| typical | 136.6k (bar + two panels + Fly) | 42.2k (+ 5 slots, eye jewel) | **94.5k (69 %)** |
| all | 152.8k (bar + panels + Fly + Water Walk) | 70.1k (+ 14 slots in two rows) | **82.7k (54 %)** |
| shared (Bless on all) | 136.6k | 45.3k (6 slots, no coins) | 91.4k |

- **The top-left 894 x 255 box (228k px²) is empty in every state**, the region the issue complains about. What remains
  sits beside the minimap, over sky in most scenes. The tray's bounding box is 315 x 61 for `typical` and 474 x 129
  for `all`.
- At 1600 x 900 the numbers scale with the HUD: typical 53.4k → 16.5k, all 59.7k → 27.4k.
- Note: `refs/current_5members_nobuffs` shows both panels empty. If the game really draws them with nothing active,
  today's `none` is 120.3k and E frees 95.7k (80 %) there.

## Hover, expiry and many buffs

- **Expiry** (last ten game minutes, `GameplayBuffExpiryWarningSeconds`): the slot gets an amber rim and glow, its
  time turns amber, and a dark sweep drains the icon over those ten minutes. Fly blinks as it does today. The Wizard
  Eye jewel gets a draining amber ring and blinks. Personal coins get the same amber draining ring. The captures freeze
  the blink on its lit frame.
- **Hover** any tray slot: one popup with every party buff, grouped Travel / Wards / Battle / Senses, exact times
  ("1h 40m"), expiring rows in amber, and Wizard Eye listed "(on the map)". Hover a member's coins: their name,
  class and every personal buff, soonest first. This includes the ones folded into "+N".
- **0 buffs**: the tray and coins are absent and only the ledger and the studs remain. **3 buffs**: three slots,
  about 180 x 61 px. **20 buffs**: the six resistances take one slot and Wizard Eye goes to the map, so every party
  buff in MM6-MM8 fits in 13-14 slots, wrapping after 8 into a second row (474 x 129 px). If a mod adds more, a third
  row starts. Past three rows, the last slot becomes the existing `obsidian_hud_buff_overflow` "+N", whose popup holds
  the rest. The overflow is a rule only; the mockup never needs it. Personal buffs never take more than three coins per member.
- Order inside a group is fixed (muscle memory). The expiry styling, not reordering, draws the eye.

## Native work

`assets_dev/engine/ui/gameplay/gameplay.yml`
- Remove `OutdoorTopBar` from the desktop HUD (keep its children's actions). Add `ObsidianLedgerPlate` with
  gold/food/time children in `OutdoorMinimapFrame` (scale group `minimap`). It replaces `ObsidianMinimapClockPlate`
  and `ObsidianMinimapClock` (width 58 → 150, offset −46).
- Five `ObsidianCommandStud*` elements in `OutdoorMinimapFrame` (17 units, on a 72-unit radius at 140°-200°). They
  reuse `obsidian_books` … `obsidian_options` and `obsidian_hud_command_hover`; the rim is the zoom plate's look,
  `obsidian_hud_zoom_normal`, scaled.
- Retire `ObsidianHeroBuffPanel`, `ObsidianSkullBuffPanel` and the five `Outdoor*BuffIcon` placements. Move and
  enlarge `ObsidianPartyBuffStrip` (it already has slot, art, timer and overflow children) to anchor top right left of
  the ledger, with 8 slots per row and 17 x 20.3-unit slots.
- `ObsidianPcNPersonalBuffs`: keep as coin 1. Add `...Coin2`/`...Coin3` children at the offsets in `index.html`
  (`COIN_POS`).

`game/ui/GameplayBuffHud.*`
- Add a `group` (Travel, Wards, Battle, Senses) to `GameplayBuffHudDefinition`. Build tray entries from all buffs,
  not only `Special`, with the six resistances merged into one entry. Draw dividers, the six-gem slot (it reuses the
  existing resistance UVs), the expiry rim, the sweep and amber text.
- `gameplayMovementIndicators` already gives the travel order; the indicators become tray slots with their animated
  frames.
- The Wizard Eye jewel reuses `GameplayBuffHudNearEye`; `gameplayBuffIndicatorLit` drives its blink.
- New: a `CharacterBuffId` to icon table for the coins (spell icons; lettered coins for the seven stat boosts;
  resistance gems), the fold rule, and a coin popup that reuses the current personal-buff popup lines (including
  `gameplayPotionEffectLines`).
- Retire `renderBuffPanel` and the layered panel art, or keep it behind an option ("Classic buff panels") for players
  who like the armour doll.

`game/ui/GameplayUiRenderer.cpp`: draw the ledger (gold/food labels next to the clock label), the studs and their hit targets (the same actions as `OutdoorButton*`), and the coins. In `game/gameplay/GameplayScreenRuntime.cpp`, drop the
"anchor below OutdoorTopBar" and "beside the skull" resolver cases. The solo HUD no longer needs to move the top bar or
drop the minimap (`SoloTopRightDrop`), because there is no bar.

Estimate: medium. Mostly layout and drawing; the strip, timers, popups and expiry logic exist. The riskiest parts are
the new hit-testing on round studs and the order of pointer targets around the minimap.

## Risks and open questions

- **The top right gets busy**: clock, gold, food, eye, five studs, map, tabs, and in `all` a 474-px tray. It is
  contained, but it is now the one dense corner. The 2560 previews read well; at 1600 x 900 the tray's time digits are
  about 10 px tall. That matches today's strip, but it is small.
- **Commands move away from the screen edge.** Players used to the top-left bar must relearn. The hotkeys are
  unchanged. Option: a setting that keeps the classic bar.
- Coin icons at 31 px (2560) / 20 px (1600) read mostly by colour. The popup carries the detail, and MM6's pips were
  smaller.
- The game's gem colours do not follow the elements (Fire is the purple gem in `obsidian_buff_resistances`). A lone
  Fire ward shows a purple gem. Consider recolouring the atlas mapping, or use `sbf03a` … icons when only one or two
  wards are up.
- The eye jewel covers about 8 units of the map's north edge.
- Android: the studs are small touch targets (17 units ≈ 32 dp at 1080p). The compact Android layout may need them
  larger or keep its own command group. The touch button groups at the sides do not collide.
- Solo HUD: the unit frame keeps its own buff rows. Should solo use the tray too, for one look?
- MM9 hireling rail and follower panel open below the tabs and are untouched. The combat log and the turn-based dock
  at the bottom left are untouched, and so is the MAW progress tab above the frame.
- Timers: the page floors ("2h" for 2h 40m); the game's strip rounds up ("3h"). Pick one; rounding up hides nothing
  in the last hour.

## Files

- `index.html` (the viewer and all states), `art/` (copies and crops of the real art: the spell icons, gems and the
  eye cut from the existing atlases with the game's UVs, cleaned backdrops), `fonts/`.
- `previews/`: `e_{none,typical,all,expiring,hover,hovermember,shared}_2560.png`, `e_typical_ghost_2560.png`,
  `e_all_ghost_2560.png`, `e_{typical,all,expiring,hovermember}_1600.png`.
- `work/`: the scripts that cleaned the backdrops (the top bar and the empty panels are painted out by a Laplace fill
  with borrowed cloud grain), cropped the art, measured and captured.

Serve: `python3 -m http.server 8935 --bind 127.0.0.1 --directory level_generation/ui/compact_status_20261207`,
then open `http://127.0.0.1:8935/proposal_e/index.html`.
