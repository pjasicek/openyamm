# Lane KI2 staged scenarios (implants redesign, DECISIONS H-91)

Headless scenarios for `concept/implants_ui/REDESIGN_20261126.md`, written against the phase-2 data
(`output/hesper_hive/KI2/world/`: `implants.txt`, `items.txt`, `hesper_data.lua`, and `staged/new/hesper_common.lua`).
Expected values are computed in Lua from each member's own stats with the engine's formula: per cent = float
(base + per level x min(Implants, 50)), share = that per cent of the total, its size rounded down (`implantShareOf`).

New:

| File | Checks |
| --- | --- |
| `ki2_evolution.yml` | Neural Loom at Implants 1: 249 kills stage I (+5.5 % Intellect/Personality), the 250th a real kill: stage II (+11 %) and the status line "Grafted's Neural Loom evolves to II"; kept across a save; MAW: 749 I, 750 II. |
| `ki2_effects.yml` | One fresh game per implant: Kreegan Heart / Mana Gland max HP / SP (+4.4 % at 1, +24 % at 50, 60 counts as 50); Adrenaline Gland (stats but Speed -4.565 % and max HP -2.288 % at 1; -24.9 % and at least -12.48 % at 50; recovery of a real attack-key swing about x 0.82); Berserker's Seed (+25 % damage and 5 %/s HP and SP drain with a hostile in reach, neither once it is moved 5000 units off); Siphoner (9 % of dealt damage back as HP and SP: none at the hit, half at 1 s, all after 2 s); Mirror Carapace (no reflection without it; II at 50 sends a Kreegan Trooper's bolts back, with its status line); Kinetic Coil II at 50 (+110 %) arrows still hit outdoors and indoors. |
| `ki2_archive.yml` | `Hesper.archiveTerminal` teaches Implants 1 Normal once and gives Neural Loom, Berserker's Seed, Kreegan Heart, Mana Gland (one each); sockets closed before the skill, all six open at 1; `Hesper.lanternImplants` returns its line and changes no skill; `evt.MasteryRequiredLevel` and `evt.PartyMemberHasEffectFlag` are gone; kept across a save. |

Updated copies of lane KI's `tests/` scenarios (same names; the first line says what changed):

| File | Change |
| --- | --- |
| `ki_implants.yml` | Archive at Normal, `socket_closed` only without the skill, Mana Gland's SP share instead of Rage Gland's Might, the Lantern teaches nothing. |
| `ki_evolution.yml` | Mana Gland on a Cleric, II at 250 (boss: 260), share 5.6 % -> 11.2 % at Implants 4. |
| `ki_kinetic_coil.yml` | Implants 50 Normal, Kinetic Coil I at +55 %. |
| `ki_boss_credit_d11.yml` | Fixture mastery 1 only. |
| `ki_meteor_lattice.yml` | MAW game: the Lattice wearer (65 fire resistance) loses less than the plain member (50). In Standard `evt.DamagePlayer` applies no resistance, so this cannot be asserted there. |

`ki_lava_walk.yml` does not touch implants and needs no change.

## Running (phase 2)

On a private hard-linked root with the KI2 data installed, and a binary built from the KI2 engine:

```
KI_ROOT=<private root> output/hesper_hive/KI/run.sh level_generation/projects/hesper_hive/lanes/KI2/staged/tests/*.yml
```

Logs go to `output/hesper_hive/KI/runs/<name>.log`. `run.sh` runs `output/hesper_hive/KI/bin/openyamm`, KI's binary
snapshot: put the KI2 binary there first or use a copy of the script with the binary path changed. A scenario stops at
its first failing step, so `ki2_effects.yml` reports one implant at a time; its sections are separated by
`new_game_flow`.
