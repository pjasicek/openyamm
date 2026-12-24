# Gamepad

Gamepad support through SDL3's gamepad API (Xbox, PlayStation, Switch and anything SDL maps), on desktop and on
Android (handhelds with a built-in pad, such as the Odin and Retroid, since issue #192; a touch takes the pointer back
from the pad there, as the mouse does on the desktop; the touch controls stay on screen). Adapted in 3.11
from jimmyownd-hash's pull request #87: its button layout, Back tap/hold layer and thresholds are kept; it was rebuilt
so the pad sets actions directly, as the mobile touch controls do, instead of faking keyboard and mouse events.

## Pieces

| File | What it does |
|---|---|
| `game/app/GamepadBindings.h/.cpp` | Buttons, the default bindings, `[gamepad_input]` names, display names per pad family. |
| `game/app/GamepadMapper.h/.cpp` | Pure: one frame's `GamepadState` to actions, walking speed, look, Escape, clicks, wheel, pointer, D-pad navigation. Unit tested (`tests/GamepadTests.cpp`). |
| `game/app/GamepadNavigation.h/.cpp` | Pure: the targets a screen lists and `gamepadNavigationStep`, the nearest target in a direction. |
| `game/app/GamepadDevices.h/.cpp` | SDL: opens pads, starts the gamepad subsystem only while the setting is on, merges every open pad into one state. |
| `game/app/GameInputSystem.cpp` | Merges the mapper's output into `GameplayInputFrame` beside keyboard and mouse. |
| `game/gameplay/GameplayGamepadTargets.h` | `addHudGamepadTargets`: HUD layout elements as D-pad targets. |

## Behaviour

- **In play** (no screen open, `GameInputSystem::setRightButtonInPlay`): the left stick sets the movement actions in
  eight directions plus `movementSpeedScale` (full speed at 90 % deflection), the right stick turns the camera through
  `gamepadLookX/Y` (applied in both cameras, either control preset), and buttons press their bound actions.
- **Back** is the layer button: a button pressed while Back is held is its second-layer binding; Back tapped alone is
  its own binding (the inventory) for one frame. A press keeps what it resolved to until released.
- **Start** is Escape everywhere. It cannot be bound alone.
- **On screens**: A is a left click, X a right click, B Escape, the D-pad moves the pointer to the nearest listed
  target, the left stick scrolls like a wheel, the right stick moves the pointer. The game draws the pointer (an ImGui
  foreground triangle, `GameApplication::drawGamepadPointer`) and hides the system cursor; moving or clicking the mouse
  takes over again. Nothing warps the system cursor (Wayland-safe).
- Left and right on a target listed as adjustable (a settings slider) are the arrow keys instead.
- A button bound to several actions holds them all, as a key does (each screen reads the actions of its context).
- While the buttons are captured (a binding being assigned, the console, the co-op chat line) and for the frame after,
  presses do nothing and held buttons let go; they count again once released. So the button that ends a capture
  does not also click, close or leave the screen.
- A stick counts only after it has rested inside its dead zone once, and marks the pad as used only as it leaves the
  dead zone: a stick resting off centre at connection, or drifting, neither walks the party nor takes the pointer
  from the mouse. A screen that opens while the left stick is pushed waits for it to centre before scrolling.
- A pad unplugged mid-press acts on nothing (no Back tap, no click on release).
- Back held for any time and released alone is a tap, as in PR #87 (no time limit).
- The four quick spells (MMMerge's F5-F8) are Back with A, B, X and Y. Quick reference, History, Yell and Auto walk
  have no pad button by default (rebind them on the Keyboard tab); Gather loot is Back with the left stick.
- The Summoner's pets (2026-12-10, `docs/plans/summoner_implementation/PHASE5_HUD.md`): Back with the D-pad's
  right (`pet_pad_order`) taps Attack and, held 0.45 s, Recalls; Back with the D-pad's left (`pet_pad_mode`) taps to
  the next order (Defend, Stay, Follow) and, held, opens the pets' orders ring, where the pad works as on a screen (the
  D-pad steps among its plates, A chooses). They took Land and Always Run, which have no pad button by default now
  (Land: fly down; Always Run: the left stick's deflection already runs); the Keyboard tab binds them again. The tap and
  hold are told apart in `GameplayInteractionController` (the pet keys).
- Inspect (a held right mouse button: a monster's level and stats, a ground item's identification) is the right stick
  press. Pass turn moved to Back with it; Centre view has no pad button by default (rebind on the Keyboard tab).
  The pad's Inspect in play looks at the middle of the view under either control preset (in Classic the mouse pointer
  may rest anywhere); a keyboard Inspect keeps the pointer.
- The D-pad held on a screen steps again after 0.4 s, every 0.14 s, and every 0.06 s once held for 1.2 s
  (`GamepadMapper::NavigationRepeat*`).
- Rumble: the pad shakes when the party takes a blow (`Party::feltDamageTotal` grows: every
  `Party::applyDamageToMember` but a `DamageFeel::Drain`, which only regeneration below zero passes), harder the bigger
  the share of the members' health lost. Poison, hunger and a worn item's reserved health never pass through it.
  MM9 hirelings' hits do not shake it, and a co-op guest's pad never does (its health arrives from the host). The
  Rumble row under Gamepad on the Controls tab (`[gamepad] rumble` in settings.ini) turns it off.
- The potion and scroll popups and the quick item ring take the pointer although they sit over play
  (`GameplayQuickItems::needsCursor`): there the pad works as on a screen.
- The Use button (LT) on the character page uses or equips the pack item under the pointer, as the keyboard's Use
  key does (`GameplayInputFrame::gamepadActions`, the pad's own actions); over a worn item it takes it off into the
  pack. The bank's amount: the left stick adds or takes 100, X puts in the whole sum, A confirms.
- While a spell waits for its target in play (`GamepadMapperInput::targeting`) the pad works as on a screen: A chooses,
  B cancels, the D-pad steps among the portraits and hirelings when the spell can take one, and the right stick moves
  the pointer instead of the camera. The party stands still meanwhile, as with the movement keys. The prompt names the
  pad's buttons (`GameplaySpellService::gamepadTargetControlsText`).

## D-pad targets

A screen lists what can be clicked each frame while a pad is connected (`GameplayInputFrame::addGamepadTarget`). The
D-pad steps among last frame's list; the smallest target under the pointer is the one it is on. Listed:

- every `MenuDesignScreen` hotspot (main menu, pause menu, settings, save/load, new game), sliders adjustable;
- everything the gameplay screens drew last frame (`GameplayHudOverlaySupport::addRenderedGamepadTargets`): each
  interactive layout element drawn (`GameplayScreenRuntime::resolveInteractiveAssetName`), each `GameplayUiSkin`,
  bench and Obsidian button, and each rendered inspectable item (paperdoll, pack, bags and pouches, shop shelves,
  chests, the ledger, the benches), at the opaque pixel nearest its middle that nothing drawn over it covers. The
  gameplay HUD drawn under a screen is left out (`GameplayUiRuntime::setGamepadTargetRecordingSuppressed`);
- rest buttons, dialogue topics, Goodbye, OK, the house's residents, the map transition reset popup's buttons and
  MM9's talk bar;
- the character page's skill rows and switches, the inn's portraits, the implant sockets, and with an item in hand
  every cell it can go to (bag, bag overview, pouch, a chest and the inventory beside it) and the jewellery sockets;
- the journal's tabs, Close and map zoom; everything that can be pressed on its Quests page; the potion and scroll
  popups' rows.

Adding a screen means drawing its buttons through one of those, or calling `addHudGamepadTargets` or
`input.addGamepadTarget` where its input handler resolves them.

## Settings

`[gamepad]` in `settings.ini` (`enabled`, `look_speed`, `pointer_speed`, `dead_zone`, `invert_look_y`,
`swap_ab`, `prompts`) and
`[gamepad_input]` (one line per changed action: `attack = rt`, `quick_save = back+rb`, `cast_ready = unbound`). Only
values that differ from the defaults are written. The Controls tab has the Gamepad group (catalog rows
`gamepad*`, desktop only); the Keyboard tab's device switch shows the pad list, where a binding is captured by
pressing a button (Back held with it for the second layer, Start cancels). Restore on the Keyboard tab in pad mode
restores the pad bindings only.

`swap_ab` trades the south and east buttons (A and B) as the pad state is read; the button names shown, the pad
drawing's callouts and the capture of a new binding all follow it, so bindings keep their meaning.

Button names (`prompts`: `auto`, `xbox`, `playstation`, `nintendo`) chooses whose names the menus show; Connected pad
follows the connected pad (`SDL_GetGamepadType`; a generic pad or none shows Xbox names). Buttons are read by
position whatever the names: Xbox A, PlayStation Cross and Switch B are the same bottom button.

The Keyboard tab's third view, Gamepad layout (`MainMenuScreen::drawGamepadLayout`), draws the pad from plain shapes
with a callout per button: its actions in the current bindings, the plain buttons or the second layer with Back held
(the switch at the top). The drawn part lights up under the pointer's callout; a callout's keycap opens the list at
its action, where it is reassigned. PlayStation pads are drawn with the D-pad above the left stick.

## Tests

- `./build/tests/openyamm_unit_tests --test-case='*gamepad*'`
- Scenarios `tests/scenarios/gamepad/*.yml` use the `gamepad` step (`ScenarioRuntimeDriver::holdGamepad`), which runs
  the same mapper. The pause menu and quick save/load are handled by `GameApplication`, outside scenarios.

## Later

Kenney CC0 button glyphs in place of text names (and in the layout picture); D-pad targets for shops, chests and
the inventory grid.
