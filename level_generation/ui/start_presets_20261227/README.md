# Ready-made parties and saved starts (27 December 2026)

Mockups for New Game. The owner answered on 27 December 2026: mostly OK, with these seven parties, class icons, points
and skills already chosen, no made-up party names or stories. **Built in the game on 27 December 2026** (below).
`viewer.html` shows
every state (serve the folder: fonts do not load from `file://`); online: https://claude.ai/artifact/BaFD4aFk3tB1R4N6Cvep46

In the game:

- `assets_dev/engine/data_tables/start_parties.yml`: the seven parties, and where Standard promotes a class that is not
  promoted everywhere. A party is offered where every hero can be made whole. `game/content/StartParty.*` reads it and
  the saved starts (`saves/starts/*.yml`; `last.yml` is the last start).
- `game/ui/screens/NewGameScreenStarts.cpp`: the popup, the list, the dialogs, Begin and Change.
  `gameplay/saved_starts.yml` is the list's layout. Tests: `tests/NewGameScreenTests.cpp`. Screens: `game/`.
- A Standard start whose class or portrait is gone says so in the list. MAW's tables are not loaded there, so a MAW
  start opens the party screen instead, where that hero waits for the player's choice.
- Differences from the mockups: Xeen, when installed, is named in the warnings (its quests promote these classes too).
- `review/`: three Astra reviews of the built code (`out/*.md`), their findings fixed except two left on purpose:
  a mod that only repaints one of the game's own portraits is not listed as needed, and a ready-made party does not ask
  before it replaces only a chosen Solo run or Lone hero.

Proposal:

- **Ready-made party…** on the party screen: one row of class icons per party, tagged with where its classes are promoted
  (Standard only); the chosen row shows each hero's race, points and skills. It fills the party screen; the player can
  change anything. Names come from the game's own random list. On Jadame Cleric and Sorcerer become Priest and
  Necromancer, as the game already does. Every party can be chosen on
  every continent. In Standard, a party with a class that is not promoted on the chosen continent stands last with an
  amber warning that names the class and where it is promoted (the owner, 27 December 2026; this replaced greying the
  rows out). From the promotion scripts: Paladin has none on Jadame; Thief only on Antagarich and Chedian; Troll,
  Minotaur and Dragon only on Jadame and Chedian; the other classes used have one everywhere. MAW shows no warnings.
  - Standard: 1 Knight, Troll, Minotaur, Cleric, Sorcerer (MM8). 2 three Dragons, Cleric, Sorcerer (MM8). 3 Knight,
    Paladin, Thief, Cleric, Sorcerer (MM7). 4 two Knights, Paladin, Cleric, Sorcerer (MM6, MM7).
  - MAW: 1 two Dragons, Dark Elf, Cleric, Sorcerer. 2 Barbarian (the owner's "berserker"), Death Knight, Jarl, Cleric,
    Sorcerer. 3 three Marksmen, Cleric, Sorcerer.
- How the points were set (the owner, 27 December 2026: lower what a class does not use, put the most into the "+2"
  attributes): unused attributes go down by 2, the most creation allows. That returns 2 points, 1 for a weak attribute
  and 4 for a "+2" one. The points go to the race's useful "+2" attributes first, up to 30 where that pays, then to
  the next bonus steps (`ParameterBonusThresholds`: 15, 17, 19, 21, 25, 30). Casters lower Might, and MAW's also Accuracy.
  Kept: Personality for the Minotaur, Paladin and Marksman and Intellect for Standard's Dragon, their spell points.
  MAW's Sorcerer takes Personality, which counts twice for spell points there (`MawClassRules::baseMaxSpellPoints`).
  Skills: starting gear and books first, then Repair, Identify, Disarm and Merchant spread over the party where a class
  can pick them.
- **Saved starts…** on the continent screen, once there is one: continent, ruleset and options, scenario, Doomfall, way of
  playing and every hero. Begin Adventure starts from the list; Change… goes through New Game with everything filled in.
  Last start is kept by itself, unnamed; Save start… beside Begin Adventure keeps one under a suggested name.
- The list and the chosen start show classes first (the owner): class icons in each row; portrait, large icon, class, then name.
- A start whose mod, class or continent is missing stays listed with the reason and cannot begin. Nothing is substituted.

It revisits OY-997 (declined 2026-12-21, about the options alone).

Files:

- `astra/`: the first round (its four parties are superseded): the brief, five areas, `run.sh` and the five answers (`out/*.md`; Codex `gpt-6.3-astra`, read only).
- `data.js`: the seven parties. `extract_rules.py <rules>` writes the rules from the game's tables; `check_parties.py
  <rules>` checks every hero's race, class, portrait, 15 points and picks, the Jadame variants too. All pass; none has been
  fought with.
- `prepare_assets.py [<rules>]`: copies the art; with the rules it also makes the paperdolls and `heroes.js`.
- `mock.js` (screens and states), `mock.html#<state>`, `mock.css`, `captures/`.
- `check_mockups.mjs`: every state, the click paths and the viewer in headless Chrome, side by side in about 15 seconds.
