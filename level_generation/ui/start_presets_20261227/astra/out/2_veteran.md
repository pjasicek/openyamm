# Saved Starts — the returning player's case

**Build this for people who recreate characters.** Remembering difficulty alone probably still saves only 20 seconds. Rebuilding four adventurers, including decisions that cannot be undone later, is a much stronger reason.

## What it saves

I counted mouse clicks from the main menu through Begin Adventure, assuming a fresh launch, no scrolling and no mistakes. Typing, loading and subsequent multiplayer connection steps are excluded.

The example uses MAW, Hard, Horizontal, Rise of Baa and two changed Doomfall sliders. The four human adventurers are a Knight, Archer, Cleric and Sorcerer, with custom names and default portraits and voices.

| Action today | Clicks |
|---|---:|
| New Game, MAW | 2 |
| Rules, Hard, Horizontal, Apply | 4 |
| Scenario, Rise of Baa, Apply | 3 |
| Doomfall, two sliders, Apply | 4 |
| Choose continent | 1 |
| Add three adventurers | 3 |
| Change three classes | 9 |
| Four names, 60 attribute increases, eight skills | 72 |
| Begin Adventure | 1 |
| **Total** | **99** |

| Returning player's task | Today | Proposed |
|---|---:|---:|
| Same four adventurers, another compatible continent | 99 | **6** |
| Same everything | 99 | **4** |
| Same rules, newly built single Knight | 33 | **24** |
| Two players, one custom Knight each, identical rules | 66 | **8** |
| Same pair, first setup using shared rules | 66 | **57** |

The eight-click case assumes each player already saved their own start. Saving one costs two clicks with the suggested name.

**Checked:** `NewGameScreen.cpp`, `NewGameScreenPartySheet.cpp`, `character_data.txt`, `class_starting_stats.txt` and MAW's `ruleset.yml` and patches. Human attributes cost one point per increase. A class change takes three clicks. These are calculated examples, not measured play sessions.

## My design

### Two features, one place to find them

Put **Saved Starts** on the continent screen. Keep the main menu unchanged.

Put **Suggested Parties** on party creation, where the game already knows which classes are legal. These are curated starting points for newcomers. A player can customise one and save it just like a handmade party.

### The list

A scrolling list, most recently used first, with a selected entry's full details beside it.

> **Friday with Tom**  
> MAW · Hard · Horizontal · Rise of Baa  
> Enroth · Doomfall enabled  
> Knight · Archer · Cleric · Sorcerer

Show portraits, names, one-hero mode, detailed rules and highlighted permanent choices in the preview.

| Action after selecting a row | Result |
|---|---|
| **Begin Adventure** | Start immediately with the displayed setup |
| **Edit Party** | Open the populated character sheet |
| **Change Continent** | Return to continent cards carrying the rules and party |
| **Use Rules Only** | Return to continent cards with a fresh party |
| **Manage** | Rename or delete |

The normal route is New Game → Saved Starts → select → Begin Adventure. Selecting a row never launches anything. Begin is the confirmation. No second confirmation unless something has changed.

Use ordinary labelled buttons with gamepad focus and touch targets. No double-click or right-click requirement.

### Saving and editing

Place **Save Start** beside Begin Adventure, enabled when the ordinary party is complete. Suggest a name such as “Enroth · MAW Hard · Roland”. Accept it without typing.

Editing works on a copy. Offer **Save As New** and **Replace Friday with Tom**. Confirm replacement and deletion by name. Starting an edited party never silently changes its original.

Save the continent key, ruleset, scenario, every exposed rule and preference, Doomfall settings, party order, Open/Solo/Lone choice, and each hero's name, race, portrait, voice, class, attributes and optional skills. Record required content identifiers.

Generate fresh equipment, randomness and adventure state normally.

**Checked:** `NewGameOptions.h`, `RulesetOptions.h`, `docs/GAME_MODES.md` and `GameApplication.cpp` distinguish these creation choices from the newly generated session.

### Changed content

Keep unavailable entries visible. Explain the exact problem and disable Begin until resolved. Allow editing valid portions.

For example, “Elena's Sorcerer class is unavailable in Jadame. Choose another class or continent.”

Never silently substitute Necromancer, redistribute attributes, enable mods or discard a missing hero.

## Co-op sharing

**Important finding:** `game/coop/CoopCharacter.cpp` and `tests/CoopNetTests.cpp` already allow different MAW difficulties, progression and challenges. The guest plays under the host's settings. Ruleset, scenario, Doomfall and MAW solo-versus-party compatibility matter for admission. Content checks remain separate.

In the example, merely achieving compatibility takes **62 clicks** across both players today, because the guest can skip the four-click Rules panel.

Eventually offer **Copy Rules** on the host's party screen and **Paste Rules** on the guest's continent screen. Transfer a versioned text description of the complete choices, including the one-hero mode. Preview and apply it before creation. Keep names and characters private.

Do not reuse the lobby's abbreviated rules tag for this. It omits progression and preferences. Do not build accounts, cloud storage, a public catalogue or a new multiplayer protocol.

## Last start versus named starts

Remember **Last Start** automatically as the first entry. It beats naming for immediate retries. Named entries earn their place when someone alternates between a personal campaign and Friday's co-op game.

Skip “start again from this save”. Later promotions, recruiting and changed settings make reconstructing the original choices unreliable. Capturing them at creation is simpler.

## Three strongest recommendations

1. Ship Last Start and named local starts together, with the continent included.
2. Make exact replay one deliberate Begin action from the preview.
3. Ship local reuse first. Defer clipboard sharing until co-op players demonstrate that it remains necessary.

**Biggest doubt:** Sharing may save too little to justify maintaining another import format. The existing co-op checks already remove much of that burden.

Read-only review completed without running the game or changing files. Click counts remain estimates until tested against the live interface.