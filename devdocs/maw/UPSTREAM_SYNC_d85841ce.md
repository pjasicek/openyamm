# MAW sync from 3c6c990f to d85841ce

On 2026-12-13 the local checkout advanced six commits from the [previous sync](UPSTREAM_SYNC_3c6c990f.md)
to `d85841ce220b41c3e9e35b6bbc57724d0c5fcb19` on `origin/main`.

## Ascension

This sync retires the spell portion of deviation 216. Shaman Ascension retains deviation 199.
Fangs and Dragon Ability retain their separate physical attack rules.

- `017477d1` and `5b67aa2d` change the ordinary damage growth and recovery multiplier to `1 + 0.015 × rank`.
  Normal damage uses the full increase in estimated mana. Healing and unfocused Austerity damage use the new
  recovery multiplier in their base and scaling terms. Focused casts keep their own curves. The old OpenYAMM
  reduction to output and mana per cast is gone.
- Regular crowd control still uses `1.015^(rank − school)` for recovery and `1.015^rank` for duration.
  Austerity uses regular spell recovery for control and substitutes `level / 7 + 4` for Mass Distortion.
- The one-hero challenge scales recovery by 0.7 before the first rounding. Armour, Elementalist modifiers
  and map penalties are applied before the final rounding. At Ascension 7 a 90-tick cast takes 70 ticks
  in the challenge, since the first rounding includes both the 1.105 and 0.7 multipliers.
- Outside Austerity, OpenYAMM follows MAW's Shaman school descriptions for all spells (deviation 199).
  The seven trained schools give their average at Grandmaster, including fractional ranks. Upstream rolls
  damage and computes recovery with Learning instead. Both games also apply the separate school bonus.
  In Austerity, Shamans keep Novice Learning for damage, its cost and recovery, and the school average for
  healing. An Elementalist averages the four trained elements for damage and rounds down for recovery.
- OpenYAMM's Arcane and restored spells lack upstream mastery rows. Their own table dice use the relative
  growth of MAW's reference spell. Standard rules and existing save data are unchanged.

## Other changes

- `f7c3db31` caps Mana Shield training at 40 and absorption at 5 damage per SP, starting at 1 plus 0.1 per rank.
  A previously trained rank above 40 remains on the character.
- `565a3374` changes Meditation to 1.5%, 2%, 2.5% and 3% by mastery. The mana estimate uses half the level
  corresponding to the caster's rank. The model splits points over six skills until Mana Shield caps,
  then reserves its 819 points and splits the rest over five. Normal Ascension still uses the five-skill
  inverse for the mana multiplier and spell level.
- `88313f8b` fixes healing casts. Quick Resurrection selects the first dead or eradicated member, restores
  at least 1 HP before healing and otherwise heals the lowest HP fraction. OpenYAMM skips a fully healthy
  party so automatic casts cannot waste mana. The existing cast path already uses the actual caster,
  spell and school, checks and spends the same cost and exempts scrolls.
- `d85841ce` fixes an MM8 timestamp overflow after 17 years. OpenYAMM's movement timers accumulate elapsed
  seconds and turn-based ticks independently of the campaign date. No binary patch is needed.

## Verification

The Lua harness reads the upstream skill cap and evaluates all 4,920 rows of `data/balance_golden.csv`.
Only mana and spell power changed. The Fire Bolt regression uses upstream Lua values at six ranks.
The Silver Cove save uses Master Lightning Bolt with Empower 44. The two Marabou rows isolate deviation 199.

| Caster | Damage rank | Flat | Die per Air rank | Recovery factor | Ticks | SP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Marabou, upstream roll | 0 | 33 | 1–4 | 1 | 77 | 116 |
| Marabou, OpenYAMM | 46 | 1464 | 1–50 | 1.69 | 130 | 116 |
| Master of Elements | 44.25 | 1286 | 1–46 | 1.66 | 168 | 433 |

In the Silver Cove replay, Darelle had 46 in each school and no Learning. Her mean critical hit before
resistance rose from 1,452 with the upstream rank to 20,794 with the internal rank. A rolled critical hit
dealt 19,562 after 10 Air resistance. Luriel's mean critical hit stayed at 8,939 before resistance.
