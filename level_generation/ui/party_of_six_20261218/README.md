# Party of six: HUD mockups (2026-12-18)

Built in the game on the same day; this folder holds the approved design. Can the party bar and the fullscreen portrait
frame hold six members at 4:3 and on touch screens? Open `viewer.html` (all states live) or `mockup.html#screen=...&party=...` (one at full size).

- `mockup.js` draws every screen in HUD units from the sizes in `gameplay.yml`, `touch_controls.yml`, `PetHudLayout.h`
  and `GameplayUiSkin.cpp`, with the thumb buttons' lift of `GameplayHudCommon::touchPanelVerticalOffset`.
- `prepare_art.py` collects the installed art and earlier native captures; it also makes the two new fullscreen frames
  (`full_6.png` with five shields, `full_plain.png` with none).
- `shoot.mjs` takes `captures/` and checks every viewer state.

Recommendation: desktop at full size, shrunk only as needed (about 90 % at 4:3 with pets). Touch: Attack in the corner
with Cast above it (the user's idea, 2026-12-18), portraits as large as fits beside the buttons (at least 78 %); the Pet
button and the action prompt move to the left of Cast. Fullscreen screens at full size, 77 units apart, on the five-shield
frame. The alternative on touch is today's side-by-side buttons with six at 85 % (the width of five, 446 units).

**Decided by the user, 2026-12-18:** the buttons stack (Cast above Attack) only with six members; parties of up to five
keep the approved side-by-side layout. The fullscreen frame for six has five shields (`art/full_6.png`).

Found on the way, today with five members too: the buttons' lift rule (`touchPanelVerticalOffset`) allows 22 units for an
end ornament, but the ones with sockets are 39 wide, so on a 2:1 phone the bar's end lies under Attack; and on a 4:3
tablet the pet compartment pushes the bar's left end off the screen. `shoot.mjs` checks the new touch layout for overlaps.
Both are fixed in the game with the party of six (`GameplayHudCommon::fitPartyBar`).

## In the game

- `quickref_six.py` makes the quick reference's surface for six (`obsidian_quickref_surface_six`): the lines between the
  columns are painted into the picture. The frame is `obsidian_hud_fullscreen_basebar_six` (`art/full_6.png`).
- `native/`: `fixtures/*.yml` make the saves, `tours/` and `capture.sh <name> <menu|plain|pets|maw|five> <WxH> <touch>`
  take the captures (`jobs.txt`, `jobs2.txt` list them); scenarios are in `tests/scenarios/party_of_six/`.
