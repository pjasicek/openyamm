# Brainstorm brief: saved starts and ready-made parties (27 December 2026)

You are one of five independent designers for OpenYAMM (a C++ engine that plays Might and Magic VI to IX as one merged
game). Read only; change nothing; start no game, build or other heavy job. Your final message is the deliverable.

## What the owner said

> people are requesting saving "templates" of the party start - not sure where it makes sense. there are likely 2 things:
> provide "new" players with viable party compositions, both for MAW and Standard; and provide "templates" on the new game
> screen, including the scenario, the difficulty, the ruleset, the party composition with names, stats, skills etc.: just
> one-button play. Custom-made presets should likely be named? or something, idk. I'm not sure if, when a player makes the
> preset and saves it, it is then only one click into the game (e.g. the continent is also preselected) or not.

Earlier (OY-997, 21 December) the owner declined "remember or share the New Game options as a preset": a niche that saves
20 seconds. Mostly co-op pairs asked, who set the same options by hand. They now want it investigated.

## The flow today

1. Main menu: Continue, New Game, Load, Multiplayer, Mods, Settings.
2. Choose Starting Continent (`level_generation/ui/maw_one_hero_choice_20261224/native/probe_continent_maw.png`): ruleset
   switch Standard / MAW, `Rules...` (MAW: difficulty, progression, challenge mode, randomizer, preferences),
   `Scenario`, `Doomfall...` (difficulty, density, bosses), and five continent cards. A click on a card goes on at once.
3. Create Your Party (`level_generation/ui/maw_one_hero_choice_20261224/ingame/create_open.png`): starts with ONE knight;
   up to six adventurers, each with portrait, name, class, voice, 15 bonus points and (normally) two skill picks. A party
   of one also chooses Open party, Solo run or Lone hero (MAW). `Begin Adventure`.

Facts: the ruleset's tables load when a continent is chosen. Standard swaps some caster classes by continent (Jadame:
Necromancer and Priest lines; elsewhere Sorcerer and Cleric); MAW does not. A scenario may bring its own race and classes and one
continent (Mandate of the Hive: Enroth). Mods can add continents and classes. Nothing is remembered between new games. A
debug action already starts a complete game with no New Game screen. Characters cannot be respecced.

Code: `game/ui/screens/NewGameScreen.{h,cpp}`, `NewGameScreenPartySheet.cpp`, `PartyCreationSheet.*`,
`game/app/NewGameOptions.h`, `game/content/RulesetOptions.h`, `startNewSessionFromCharacterCreation` in
`game/app/GameApplication.cpp`. Read `docs/GAME_MODES.md`. Data: `assets_dev/engine/data_tables/` (class_skills.txt,
class_starting_skills.txt, class_starting_stats.txt, character_selection.yml, race_skills.yml), MAW's changes under
`assets_dev/engine/rulesets/maw/`, permanent class packs in `assets_dev/engine/layers/`. House values: simple and
maintainable, no compatibility hacks, works with mouse, gamepad and touch, ten languages.

## Everyone answers these (short, a decision and one reason each)

1. One feature or two? Where does each live (main menu, continent screen, party screen)?
2. What exactly does a saved start hold? Is the continent part of it?
3. Is it one click into the game, or a filled-in screen to confirm? What is protected against a misclick?
4. How is one made: where is the button, when, and must it be named? Overwrite, rename, delete?
5. What happens when a mod, class or rule it needs is missing or changed?
6. What must NOT be built?
7. Is it worth building at all, and what is the smallest version that gives most of the value?

## Your answer

At most 900 words in Markdown, plus tables your own area needs. Plain words. Mark what you checked in code or data
(with the file) and what is opinion. No code. End with your three strongest recommendations and your biggest doubt.
