# Deciders MG: Kreegan items under MAW's grades, and implant drops (2026-11-27)

You are one of three independent deciders. The others get this same brief, and their answers are compared afterwards.

Repo: /home/pjasicek/github/OpenYAMM. Read AGENTS.md. This is read-only: do not edit, build or touch git. A short Python
mirror of a formula is fine. A headless run only if it settles something cheaply (`tools/heavy.sh 6`, `--isolated`).

Verify each finding below in the code and data before you rule on it. The findings come from a single investigator
and may be wrong.

## Context

- Hesper's Kreegan items:
  - Ids 11201-11209, 11300-11308, 11320-11321 and 11010-11012.
  - The source is `level_generation/projects/hesper_hive/world/source/items.yml`, with its `maw` block, built by
    `world/tools/build_world.py`.
  - The intent is in DECISIONS.md H-95, H-96 and H-97, and in `lanes/KL.md`. The user's rule: every item about 20 %
    stronger than the strongest ordinary MM6-MM8 item of its class. The items drop only on Hesper. The MAW item
    strength is 1.25.
- MAW: `devdocs/maw/ITEMS.md`, `ITEMS_DATA.md`, `CRAFTING.md` and `BALANCE_MODEL.md`. The code is in
  `MawItemFormulas.cpp` (about lines 350-389), `MawItemRules.cpp` (strength at about 1686 and 1734) and
  `MawCraftingRules.cpp` (`upgradeBaseType`, about 903-929). The data is in
  `assets_dev/engine/rulesets/maw/data/items.yml`. Hesper's MAW bases are installed only in the Hesper root:
  `output/hesper_hive/root/.../item_bases.yml`.
- Each base item has a fixed MAW ladder rung from 1 to 6. All 20 Kreegan equipment rows are rung 6.

## Rule on each item

1. **Emerald of Power: Shotgun to Cannon.** An Emerald turns the Blaster Shotgun 11201 into the Blaster Cannon 11202.
   The ids are consecutive and both rows have the unidentified name "Ancient Weapon". Decide what should happen:
   - no upgrade;
   - a distinct unidentified name;
   - the Cannon really is the Shotgun's next step.
2. **The Emerald ignores `World:hesper`.** About twelve MM6-MM8 top items, plus some MM9 and Xeen items, upgrade into
   Kreegan items on any map. For example the Archangel Broadsword becomes the Ember Blade, and Xeen's Diamond Plate
   becomes Chitin Plate. Decide:
   - whether Kreegan items may be reached by crafting anywhere, only on Hesper, or never;
   - the engine rule in general: should the upgrade search skip items whose `World:` flag doesn't match the current
     map's world? This is an engine change, so give its exact shape, keep it minimal, and keep MM6-MM8 behaviour
     unchanged.
3. **Kreegan armour gets its bonus twice under MAW.** The MAW base AC is the table value, which already carries +20 %
   (Chitin Plate 77 against MAW's 64). The ×1.25 strength then applies on top, giving +30-50 % over the top rung.
   Decide the fix and give the exact base AC for each armour row: Chitin Plate, Chitin Mail, Hellhound Hide, Carapace
   Shield, Horned Helm, Ashwing Cloak, Talon Gauntlets and Clawed Greaves. Target: about 1.2-1.25× the top same-class
   item at equal power.
4. **The Sinew Girdle is weak.** It copies the Steel Belt's base `[9, 12]` at rung 6, so it sits below MAW's top belt.
   An Emerald also turns it into MM9's rung-1 Peasant Belt, which is a downgrade. Decide its base, and how the
   downgrade is blocked. The Emerald should never downgrade anything.
5. **The Blaster Shotgun under MAW.** Each of its 7 bolts deals a full 1.25× blaster shot (`GameMechanics.cpp`
   3095-3104). A point-blank volley is about 8.75× a MAW Blaster, against about 5.6× under Standard. H-97 kept the
   Standard ratio, but its check was made at strength 1. Decide whether to keep it, cut the bolts' damage under MAW, or
   cut the number of bolts. Give numbers.
6. **The 13 boss artifacts (11101-11113) have no MAW row.** Under MAW they keep fixed table damage. For example
   Xith's Storm Rifle stays 5d5+12 at every level, so they fall far behind at MAW levels of 110-260. Decide whether
   they get MAW bases (rung, strength, base AC or damage), and how MAW treats MM6-MM8's own artifacts, for parity.
7. **New (the user, 2026-11-27): implants drop from Kreegan monsters.** The user: "the implants should have a chance
   to drop from the kreegans aswell (based on their combat ability/level/idk I guess)". This reverses H-67's "only
   from scripted sources" for monster drops. Shops and chests stay excluded unless you argue otherwise. Design the
   drop:
   - Which monsters count as "Kreegan": the families in Hesper's monster tables. Machines? Brood? Bosses?
   - The chance per kill as a function of monster level or tier. Give a formula and a table.
   - Which implant: uniform across the 13, or weighted by tier?
   - Standard against MAW. MAW's levels are 110-260 and its kill counts are similar.
   - Expected implants per full campaign in each setup. The audit has about 1,850 placed kills plus about 790 script
     spawns, plus 23 bosses (`output/hesper_hive/V-LS/loot_stats.json` has the population per map and monster).
   - How it interacts with the 14 scripted implants (H-99), with stage evolution (II at 250 kills, MAW 750), with
     selling, and with co-op.
   - Where it goes in code and data: a Hesper data hook (Lua kill hook, monster table field) is preferred over engine
     changes. Check what exists: `hesper_common.lua`'s kill hooks, the loot code `CorpseLootRuntime`.
   - A party of 5 has 6 sockets each, which is 30 sockets, and there are 13 implant kinds. Aim for a sensible total:
     enough that a party can kit out over the campaign with some duplicates to sell, without flooding.

## Answer (under 700 words)

For each of the 7 items:
- the ruling;
- exact numbers or the rule;
- the files that change;
- one line of reasons;
- your confidence (high, medium or low).

Mark anything you could not verify.
