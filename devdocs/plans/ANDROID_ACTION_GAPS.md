# Android: actions a touch player cannot reach

Audit of 2026-12-10 (the user's request after testing the 3.13 build on a phone). Found by reading the code, not on a
device: the "Not sure" list at the end needs a phone. Touch players have the movement stick, camera drag, double-tap
jump, the Fly Up/Down buttons, the Inspect button and long press, the touch HUD buttons (`touch_controls.yml`), every
on-screen button the desktop has, and in a solo run the action bar (tap uses a key, a long press changes it).

Abbreviations: **KB** `game/app/KeyboardBindings.cpp` (default bindings), **TC**
`GameplayScreenRuntime::mobileTouchControls`, **HUD** `game/gameplay/GameplayHudInputController.cpp`.

## Missing: should be reachable

| Action | Desktop | Why it matters on a phone | Where it could go |
|---|---|---|---|
| Fast mode / Cycle speed | F2 / unbound (KB:96, 222); read only from the keys (`GameApplication.cpp` "fast mode") | the user's example; travel and fights are slow without it | **done 2026-12-10**: the menu ring's Game Speed steps through the speeds (the user may want a slider later) |
| Quick save / Quick load | F9 / F10 (KB:175-178) | full save and load need four taps through the menu | **done 2026-12-10**: menu ring |
| Steal | Ctrl+click on an NPC or a shop item (`GameplayInteractionController.cpp` steal, `GameplayOverlayInputController.cpp` shop) | a Thief's whole class feature | user's idea: a steal toggle in shops, and a Steal choice over the context popup where stealing makes sense; not built |
| Quick spells 1-4 (MMMerge) | F5-F8 (KB:126-133) | only the main quick spell has a button | long press on Quick Cast opens a four-slot ring |
| Upkeep (party game) | F11 (KB:185) | a solo run can put it on a bar key; a party cannot | user's idea: a menu ring toggle that keeps casting the upkeep until all is done, off from the ring again; not built |
| Land | Home (KB:94) | holding Fly Down is the only way down | not needed (user, 2026-12-10): Fly Down is enough |
| Show unidentified items | hold Shift (KB:123) | no way to see what is unidentified | user's idea: a long press, as in the inventory, also in the world, if it does not collide with the camera's touch; not built |
| MAW: Unstuck | unbound (KB:98) | a stuck phone player has no way out but loading | **done 2026-12-10**: menu ring (MAW games only, `ClassRules::hasUnstuck`) |
| MAW: Gather loot | G (KB:103) | the corpses' loot one by one instead | **done 2026-12-10** (user's choice): a tap or click on the map progress tab gathers as the key does (kills and crafting items, everything on a cleared map); on touch its hint reads "tap: loot all" |
| MAW: Hold back masteries | H on the skills page (KB:112) | a MAW rule a touch player cannot use | a button on the skills page |
| Co-op ping | `\` (KB:220) | co-op players cannot point | a button shown in co-op; chat needs the soft keyboard (see below) |
| Summoner's pet orders | comma, period, semicolon, apostrophe, `[` (`pet_attack` ... `pet_recall`) | a Summoner could not order the pets | **done 2026-12-10** (phase 5 HUD, see "The pets' orders" below) |

## Awkward today

| Action | Desktop | Android today | Idea |
|---|---|---|---|
| Weapon swap (solo) | mouse wheel (KB:189, 196) | only through a bar key holding the swap; prefilled for a hero who starts with a bow | **done 2026-12-10**: a tap on the unit frame's weapon socket swaps (the socket shows the weapon in hand) |
| Center view | End (KB:80) | no way; the camera drag can level it by hand | double tap on the camera side is the jump; maybe a menu ring entry |
| Auto-walk | NumLock (KB:191) | none | maybe: lock the stick by holding it at its edge |
| Sort a whole tab / the whole party | Shift / Ctrl + Sort | only the open bag | long press on Sort for a choice |
| Attack repeat | holding the key repeats | **done 2026-12-10**: holding the Attack button repeats as the key does | |
| Search in the solo bar's slot picker | type | a tap on the search box raises the keyboard, which in landscape covers the whole picker, results included (seen on a Xiaomi 17, 2026-12-10) | move the picker above the keyboard while it types, or a search line drawn over the keyboard's top edge |

## Reachable, no change needed

Movement, strafe, run (stick, Always Run setting), look up/down (vertical drag), jump (double tap), Fly Up/Down,
Attack, Cast, Quick Cast, turn-based mode and Pass, inventory, quick reference, statistics, rest, journal, map, minimap
zoom, party member selection (portraits), followers panel, MM9 formation (its button), the workbench, bags and pouches,
quick items (basebar buttons, solo sockets), Battle Orders (spellbook button), MAW rarity glow and craft preview
(settings), remove all buffs (auras panel), the action bar (tap and long press). The debug console has a swipe-down
gesture; trace snapshots and screenshots are developer or system features.

## Not sure (check on a phone)

- The Back button: no code handles `AC_BACK`; whether every screen has its own close button.
- Tapping the world to use or talk: smart click is off on touch, and the context popup needs its setting unless an
  item is held. Whether a plain tap on a door or NPC acts.
- Typing: `EngineApplication.cpp` starts the soft keyboard, but the event prompt (riddle answers) and the new game's
  name field skip it on Android; save names and co-op chat untested.
- The quick item rings mode (opened by the potion key): whether a tap opens it.
- Knight Charge (MAW) and dragging a held item onto a pouch button.

## The menu ring (built 2026-12-10)

The five commands round the minimap (Books, Quick Reference, Statistics, Rest, Options) are 16-unit studs, too small for
a thumb. On Android and iOS they are gone (`MinimapCluster::CommandStudsShown`); a Menu button on top of the left
column (`OutdoorMobileButtonMenu` in `touch_controls.yml`, above Inspect) opens `GameplayMenuRing`: large round buttons
in the middle of the dimmed, paused screen with the five commands, Quick Save, Quick Load, Game Speed (it steps and
stays open, showing the speed in use) and, under MAW, Unstuck; Close in the middle, a tap off the ring or Escape closes
it. The key commands go through `GameInputSystem::pulseAction`, so they behave as their keys. Desktop: the console
command `menuring` opens it for checks (the button itself shows on touch screens only).

## The pets' orders (built 2026-12-10)

While the party has a Summoner's pet (`GameplayPetHud`, `devdocs/plans/summoner_implementation/PHASE5_HUD.md`, T2 and
the study's `touch_tb`):

- The basebar's pet compartment sits at the bar's LEFT end on touch screens (at the right end it would meet Attack and
  Spell on a 2:1 phone); the portraits keep their places, the bar grows left. The whole compartment is one tap target
  (about 107 x 91 units): it shows the mode lit and Recall's cooldown, and a tap pauses and opens the menu ring's pet
  page (`GameplayMenuRing::openPetOrders`: Defend, Stay, Follow and Recall on the diagonals, Recall with its cooldown,
  the party's pets in the middle, Close below).
- The Pet button (`OutdoorMobileButtonPet`, 80 units over Spell in the right thumb group) shows the mode's picture with
  a claws pip: a tap is Attack (the crosshair's target, else the nearest hostile), a long press opens the same ring.
  The context action's popup rises above it while it shows. It is a long-press zone (`GameplayTouchRole::HudLongPress`).
- A solo run has the same Pet button and ring; its pet frames (right of the left column) open the ring on a tap.
- The left column's lift (`touchPanelVerticalOffset`) measures the grown bar, so a group the wider bar would reach
  rises over it as before.
- Desktop preview for captures: `OPENYAMM_TOUCH_LAYOUT=1` loads `touch_controls.yml` and the touch forms
  (`touchHudLayout()`); console `pethud ring` opens the pet page.
