# Ready-made parties for newcomers

**My recommendation is to build two separate features, and ship ready-made parties first.** A newcomer wants someone to make good decisions for them. A returning player wants the game to remember decisions they have already made.

## Where a newcomer stalls today

I walked through both supplied screenshots and checked the creation flow in `NewGameScreen.cpp` and `NewGameScreenPartySheet.cpp`.

| Screen | What I observed | What I think the newcomer wonders |
|---|---|---|
| Main menu | New Game is straightforward. | Nothing yet. |
| Continent | Five destinations, two rulesets, Scenario and Doomfall. | “Which of these is the normal game? Am I supposed to configure everything?” |
| Party | One Knight, Add adventurer, Open party, Solo run and potentially Lone hero. | “Am I supposed to start alone? How many people should I make?” |
| Character | Attributes, race bonuses, skill colours, mastery limits and a party coverage count. | “What will I regret choosing ten hours from now?” |
| Begin Adventure | Readiness checks whether the character creation requirements are satisfied. | “Does ready mean this is a good party?” |

That last distinction matters most. A perfectly valid party can still leave a beginner struggling. Someone returning from MM6 may remember their favourite four classes, but has no reason to know what MAW changed.

## My proposed experience

### 1. Give direction on the continent screen

Keep Standard and Original selected. Use the existing ruleset explanation space to give practical advice.

- **Standard MMMerge** — “The familiar Might and Magic rules. Recommended for your first adventure.”
- **MAW** — “Reworked combat, equipment and character progression. Try Normal difficulty if you're new to MAW.”

Give Enroth a small **Suggested first adventure** caption when available under Original. Its existing MM6 and New Sorpigal labels already help returning players find home.

Add a short reassurance beneath the continent cards. “Choose where to begin. You can use a ready-made party next.”

MAW's `ruleset.yml` explicitly describes Normal as its gentler introduction. Its actual default is MAW difficulty. Keep that default and explain the choice.

### 2. Offer one recommendation, immediately visible

On **Create Your Party**, replace the technical skill coverage sentence in the header with a prominent **Ready-made party…** button. Keep the readiness count. The Party Board already contains the same coverage information, as checked in `NewGameScreenPartySheet.cpp`.

The button opens a single card for the current ruleset and continent.

> **The Adventurers**  
> Recommended for a first adventure · 5 heroes  
>  
> Knight — Close combat and armour  
> Archer — Attack from a distance  
> Thief — Disarm traps and fight with daggers  
> Cleric — Heal and protect the party  
> Sorcerer — Attack with magic  
>  
> One place remains for a companion you meet along the way.  
> All attributes and starting skills are chosen. You can change anything before you begin.  
>  
> **Use This Party**　 **Back**

Show each hero's actual portrait and name alongside their class. Include the current continent, ruleset and difficulty where applicable. Make the entire explanation readable without hovering, with ordinary gamepad focus and large touch targets.

**One visible recommendation per supported combination.** Three competing recommendations would give the uncertain player another decision to research.

| Proposed party | Composition |
|---|---|
| Standard | Knight, Archer, Thief, Cleric, Sorcerer |
| Standard, Jadame | Knight, Archer, Thief, Priest, Necromancer |
| MAW | Knight, Archer, Thief, Cleric, Sorcerer, with independently chosen MAW attributes and skills |

I checked `character_selection.yml`, `class_starting_skills.txt` and their MAW replacements and patches. These support the proposed roles and caster distinction. MAW changes even familiar classes substantially, including the Knight's starting armour and the Thief's magic. These compositions are design candidates requiring balance testing.

### 3. Exact clicks to play

| Click | Standard first adventure | MAW first adventure |
|---|---|---|
| 1 | New Game | New Game |
| 2 | Enroth | MAW |
| 3 | Ready-made party… | Rules… |
| 4 | Use This Party | Normal |
| 5 | Begin Adventure | Use These Rules |
| 6 | Playing | Enroth |
| 7 | | Ready-made party… |
| 8 | | Use This Party |
| 9 | | Begin Adventure |

**Use This Party** fills the existing editable sheet, selects the first hero and closes the card. Names, portraits, voices, classes, attributes, skills and membership remain editable. Confirm replacement only if the player has already edited their party. Never change their chosen rules or launch automatically.

## Saved starts and scope

My decisions for the seven shared questions, informed by `docs/GAME_MODES.md`, `NewGameOptions.h`, `RulesetOptions.h` and `GameApplication.cpp`:

| Question | Decision and reason |
|---|---|
| One feature or two? | Two. Ready-made parties belong on party creation. **My Starts…** belongs on the continent screen because it restores earlier choices too. Neither needs another main-menu entry. |
| What is saved? | Continent, scenario, ruleset and all selected options, Doomfall, party mode, ordered heroes with their complete creation choices, and required content identifiers. The continent determines valid choices. Generate equipment and the world afresh. |
| One click? | Selecting a saved start opens its completed party sheet. Begin Adventure remains the deliberate final action, protecting against accidental launches and new-game autosaves. |
| How created? | **Save Start…** beside Begin Adventure when ready. Suggest an editable name such as “Enroth · MAW · 5 heroes”. Allow rename, explicit overwrite and confirmed deletion under My Starts. |
| Missing or changed content? | Revalidate against installed content and current creation rules. Keep incompatible entries visible with a specific explanation. Never silently substitute classes or continents. |
| What to avoid? | Sharing codes, cloud libraries, automatic party optimisation, individual hero libraries, forced tutorials and recommendations for untested scenarios or challenge modes. Each expands maintenance or promises expertise we have yet to demonstrate. |
| Worth building? | Yes for ready-made parties. Ship Original with both rulesets first. Defer personal saved starts until repeat-start demand justifies their maintenance. |

## My three strongest recommendations

1. **Offer one trustworthy party immediately after continent selection.**
2. **Explain what each hero does in everyday language.**
3. **Keep the existing editable sheet and Begin Adventure as the final confirmation.**

**Biggest doubt:** Whether five heroes is the most welcoming balance between survivability and the burden of managing equipment, spells and advancement. I would compare four and five with actual newcomers before settling it.

Read-only review completed. No files changed or games launched. Party effectiveness remains untested.