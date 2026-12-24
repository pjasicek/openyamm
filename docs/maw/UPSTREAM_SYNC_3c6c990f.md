# MAW upstream sync from 37601b87 to 3c6c990f

On 2026-12-12 the local `Maw-Mod-MMMerge` checkout fast-forwarded 89 commits from
`37601b8779202a6b5fa8205b63a9ee544f9a5f3c` ([previous sync](UPSTREAM_SYNC_37601b87.md)) to
`3c6c990f5f2f2d62f664f57cf86e47778791e9a6` on `origin/main`. The last gameplay change is
`810ae2f8` (Equality). The tip updates the manifest.

## Lone hero, Solo run and an open party of one

MAW calls its optional one-character challenge Solo. OpenYAMM already has a separate Solo mode with talents.
OpenYAMM calls the challenge **Lone hero** and, as upstream, starts it only when the player chooses it. A party
of one picks one of three ways at party creation ("Starting alone", with a Compare table): **Open party**, the default,
an ordinary party that can recruit at once; **Solo run**; or **Lone hero**. Until 2026-12-24 every regular MAW party
started with one hero got the challenge by itself, which players took for a bug (issue 218).

A Lone hero plays in first person with the solo HUD, the action bar and the solo bow controls
(`GameplayScreenRuntime::firstPersonHero`), without talents and the other Solo run extras.

| Rule | Lone hero | Dedicated Solo |
|---|---|---|
| Class base HP and base SP for mana users | Doubled, with normal per-level growth | Existing Solo rules |
| Skill points from training | Doubled | Existing Solo rules |
| Attack and spell recovery time | 70% | 85% permanently, divided by 1.30 at full Onslaught |
| Event, kill and map-clear XP | One of five shares | Existing Solo share |
| Austerity chance-based crowd control | Triple duration except Stun | Normal duration |

Weapon-paced spells inherit the attack delay, so both modes apply the recovery bonus once.

`makeLoneHeroParty` marks the starting hero. `Party::recruitmentLocked` keeps companions
out of the party. Accepted companions wait at the Adventurer's Inn. Double-click a portrait, then click
a pack item or piece of equipment to move it to the hero. Dismissing companions later cannot
start the challenge. The choice is made once, at the start; the inn shows no
Hire and says why. Saves from versions 224 to 241 keep the challenge they started with. Older saves stay recruitable. Converting to dedicated Solo clears the flag and
refreshes resources. No challenge effects apply in dedicated Solo or Standard.

The Austerity crowd-control duration follows upstream's separate party-size check. A regular party
reduced to one hero gets the duration bonus alone, with recruitment still open.

The shared changes to MAW classes, spells and equipment below apply across MAW modes.

## Gameplay changes

- Rebuilt class, skill and spell tables. The balance model uses the new mana, skill and damage estimates.
  The spell roll and its preview use the same mastery coefficients, including fractional Austerity values.
  Updated Ascension, Shaman schools and costs, Seraph mitigation, Dragon attacks, Dodge, Armsmaster,
  Assassin and Death Knight scaling. Shaman remains available outside Austerity (deviation 199).
- `493eb20d` doubles Unarmed's damage to 4 per point. The sync took it for staves only; bare hands and an
  Assassin's staff follow since 2026-12-23.
- Updated spell friendly fire to use the rolled hit and character defenses, including critical hits.
  Austerity Immolation checks sight. Focused Immolation uses the Fire skill roll without the old flat bonus.
  Divine Intervention resets at the game day's 03:00 boundary. Party-wide event damage is halved.
  Trap scaling keeps the native map floor for underlevelled parties (deviation 193).
- Normal loot reaches power 200 at level 1000, or 240 on a Primordial item. Celestial equipment uses
  the new enchantment curve while keeping the local wearer limits of 600 and 1000 in Beyond Madness.
  This replaces the old extension past tier 37 in deviation 221. Updated artifact bonuses and special
  effects, skill enchantment limits, second enchantments and crafting. Gem tiers 21–40 use ids
  13020–13039 to preserve the original gem and crafting item ids.
- The Recluse (NPC 895, `out02` event 494) offers Equality once every member reaches level 50.
  He previews the rounded-down average and changes XP only after a typed confirmation.
- Save version 224 saves the challenge flag and records the highest Dimension level cleared with four
  affixes and at least 250 kills. Earlier saves start with both fields clear.

The previous deferral of Austerity Weapon Mastery still applies. MMMerge-specific interface, memory hooks,
inventory, paperdoll and multiplayer patches stay upstream. OpenYAMM uses its own systems for these.

## Reproducing the sync

With the upstream checkout at the revision above, run `python3 tools/maw/generate_ruleset_patches.py`
from the repository root. Inspect `patches/REPORT.md` and the generated `game/rules/maw/MawSpellCoefficients.inc`.
From `docs/maw/harness/mawmon/lua` run `bash run_all.sh ../../../data/balance_golden.csv` with Lua
available to refresh the 4,920 reference rows. Both tools use the local MAW checkout.

`MawClassTests.cpp` covers the lock, dismissal and conversion to dedicated Solo. The crowd-control
tests cover the Austerity distinction. `MawDimensionMapTests.cpp` covers the record. The ruleset scenario
`maw_equality.yml` exercises both answers through the NPC dialogue. `maw_one_hero.yml` tests an open
party of one that recruits and a Lone hero's blocked recruitment, also after reloading.
`xeen/own_blast_every_map_maw.yml` checks Fireball damage on three maps at two distances.
