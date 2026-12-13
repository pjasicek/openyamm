# Rise of Baa under MAW

Select [Rise of Baa](RISE_OF_BAA.md) and MAW together. The
[scenario's MAW files](../../assets_dev/engine/layers/rise_of_baa/rulesets/maw/)
load after the regular MAW world data. Standard keeps its own encounter choices and flat bounties.

## Playing the campaign

- In New Sorpigal, Emerald Island and Dagger Wound Island the infected start with 60% of their usual
  MAW health. Their chance to rise stays the same. The Shepherd can still raise two corpses and call rats.
- Kill both priests in Free Haven to stop the Inquisitor healing 1/12 of his maximum every six seconds.
  Stepping inside the ward bypasses its projectile protection but leaves the heal running.
- The Oracle has a two-wave assault. Expect opposition comparable to Gharik's Forge. The Supreme Temple
  is a later fight. The Herald calls fiends at 65% health and a Horned Overlord at 30%.
- Each local objective pays once, based on the map's bolster level when completed. At bolster 0, 100
  and 200 a Free Haven bounty pays 500, 1,000 and 1,500 gold respectively. The bonus stops there.
  Rounding to the nearest 25 gold happens after scaling. Gold from monster drops is separate.
- Existing saves keep their cleared objectives. MAW recomputes levels when it refreshes a map. The boss
  health factors and the starter reduction attach on first spawn, so previously saved actors keep the
  factors they received then. Loading the save repeatedly cannot stack the bonuses.

## Data choices

`monster_data.txt` narrows the level spread within the Shepherd, zombie and crossbow families.
`encounters.txt` places trolls before magogs in Ironsand Desert and witches before monks in the Superior
Temple of Baa to match MAW's slot weights. Eel Infested Waters gets flying manticores in the second slot.
In the Frozen Highlands only MAW uses the third slot for elves, since its watchtower guards use the second.

`balance.yml` supplies the Shepherd, Inquisitor and Herald with health factors of 2.25, 1.25 and 1.5.
These use the existing placed-boss calculation. The Oracle replaces the peaceful [1, 1, 1] band with
[39, 39, 50] and has fixed level 307 in Beyond Madness. A band override needs an existing map.

In Beyond Madness an extra family with no ordinary spawn slot can lose twice the entire map mean in the
level calculation. The 34 B rows in `madness_map_level_families` cover fighting posts and reinforcements.
They start at the local mean before tier adjustments. A real spawn slot still takes precedence.
Infected civilians and their delayed zombies retain ordinary MAW scaling. Dimension runs keep their own levels.

## Measurements

Fresh games with empty banks and default Doomfall settings, December 2026. Each cell gives maximum HP
before and after the MAW tuning.

| Actor | MAW Free | Nightmare Horizontal | Beyond Madness |
|---|---:|---:|---:|
| Plague Shepherd | 35 → 74 | 55 → 115 | 54 → 116 |
| Crimson Inquisitor | 135 → 169 | 596 → 745 | 1,290 → 3,140 |
| Herald of Baa | 1,250 → 1,880 | 10,990 → 16,480 | 468,860 → 1,165,880 |
| Tularean Forest leader | 197 → 197 | 928 → 928 | 74 → 485 |
| Oracle first wave leader | 197 → 595 | 833 → 3,670 | 490 → 186,740 |

The first patients in New Sorpigal, Emerald Island and Dagger Wound went from 36, 50 and 32 HP to
22, 30 and 19 HP on MAW Free. A level 1 Knight with Sword 1 and item 1 hit the Shepherd 126 times in
250 swings, averaging 5.02 damage per hit. That suggests about 15 landed hits on the Shepherd and
five on the first patient. The trial used high-health copies to measure damage without killing the target.
It excludes incoming damage, party support and time spent dealing with reinforcements.

For the comparison across all 36 locations, export `ruleset mapmonsters <path>` and take the median HP
of tier 2 rows per map. Load each location and read the maximum with `evt.GetMapActorHp` using the
first garrison index saved in `BaaPost<liberation bit>_1`. Divide by the local tier 2 median, then
take the median of those ratios across maps. Beyond Madness moved from 0.62 to 1.06, MAW Free stayed
near 1.12 and Nightmare Horizontal moved from 1.08 to 1.11. This measures relative durability only.

[The balance regression](../../tests/scenarios/rise_of_baa/maw_balance.yml) checks fresh targets,
payments, healing and save/load at high bolster, the Oracle, both Herald phases and a family without a
native slot. See [scenario verification](RISE_OF_BAA.md#verification) for the other checks.
