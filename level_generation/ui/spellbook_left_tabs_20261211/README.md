# Spellbook left tab column (2026-12-11)

The user marked the left page's edge strip of the spellbook (the wooden page block along the book's left edge, from
the top down to the four buttons) and asked to put the new schools there: Arcane and Summoning. The right column keeps
the original book.

## Layout (engine)

- `game/ui/SpellbookUiLayout.{h,cpp}`: each school definition carries `column` (`SpellbookTabColumn::Right` or
  `Left`). The definitions list the right column top-down (Fire to Dark, Dark Elf, Vampire, Dragon), then the left
  (Arcane, Summoning); a later school (a Witch, say) is appended with `Left`. MAW's Tab key, the page a member
  first sees and the Battle Orders spell list follow this order.
- Right column: 48 x 39 at x 592, Fire to Dark at nine fixed places (`SpellbookFixedTabCount` 9), the racial pages
  stacked below from the 10th place; twelve fit at full pitch (Dragon ends at 470 of 480).
- Left column: 40 x 35 at x 0 (the strip is the book's left 38 px; the tab's flat side lies 2 px over the page's
  edge), from y 2, one every 35, packed from the top, only the schools the member has; eight fit above y 292 (the
  Battle Orders button's top is 294), more would close the column up.
- `spellbook.yml`: `SpellbookSchoolButtonArcane`/`Summoning` give the art (`stard_l`/`staru_l`,
  `stsmd_l`/`stsmu_l`); offsets are the places with every school.
- Class books (MAW Death Knight and Assassin lines, `MawClassSpells.cpp`): their page art has the same frame and left
  strip, so `spellbookSkinTabs` does the same: the class pages stack from the top of the right column, a racial
  page below them, Arcane or Summoning in the left column. No class book has a page of a left-column school.
- Unit tests: `ArcaneSchoolTests.cpp` ("the arcane spellbook page heads the left tab column...", "spellbook tabs:
  ..."), `MawClassTests.cpp` (a Death Knight with Arcane), `SummonerLayerTests.cpp`.

## Art

- `CODEX_BRIEF.md`: Summoning's own emblem (a beast's paw in a summoning circle; idle line drawing and an amber-gold
  paw on an oxblood coin), one Codex image generation (`scripts/run_codex.sh` through `codex_slot.sh`), passed its
  checks on the first try. Raw image and record in `raw/`, 256 px masters in `masters/`.
- `scripts/build_tabs.py`: the Summoning tab (right-facing, the emblem pasted into the clean tab frames as the Arcane
  tab was) and the left-facing tabs: the tab mirrored (rounded end to the left), the emblem coin pasted back
  unmirrored, cut to the coin plus 3 px of the flat side and scaled to 80 x 70 (the coin stays about 34 px at 1x).
  Writes `runtime_x2/` and `previews/` (`tabs_real_size.png`, `book_every_school_1x.png`, `book_left_strip_zoom.png`).
- `scripts/install_runtime.py`: copies `stard_l`, `staru_l`, `stsmd_l`, `stsmu_l`, `stsmd`, `stsmu` into
  `assets_dev/engine/icons_x2/` (0644, temp file and rename; tab icons are PNGs there, no `.oytex` cook).
- Still to come: Summoning's page art (`sbsm000` and the spell pictures) is a copy of Arcane's (SUMMONER_IMPLEMENTATION
  phase 6).

## Captures

`captures/<W>x<H>_<n>_<who>.png` at 1920x1080 and 1440x1080 (4:3): 1-3 a debug character with every page (Fire,
Arcane and Summoning open), 4-5 a Summoner (Fire to Earth and Summoning), 6-7 a Sorcerer with Arcane, 8 a Cleric with
no new school (left column empty). Rebuild: `scripts/capture/make_fixture.py` writes the scenario that saves the party
(Standard with the Summoner layer; Every's skills are granted by the console), `make_tours.py 1920x1080 1440x1080`
writes the tours (`debug.menu_input_tour_path`), `captures.sh 1920x1080 1440x1080` runs them isolated through
`heavy.sh`; they work in `build/tmp_spellbook_tabs/` with a private binary copy `build/game/openyamm_spellbook_tabs`.
