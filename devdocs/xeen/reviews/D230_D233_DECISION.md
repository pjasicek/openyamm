# D-230 to D-233: a second look at the round's play calls (decider G, 2026-12-01)

Brief: [DECIDER_BRIEF_20261201.md](DECIDER_BRIEF_20261201.md), Part G (rules and answer shape from
[DECIDER_BRIEF_20261130.md](DECIDER_BRIEF_20261130.md)). Sources: the engine agent's and the dungeon agent's sections
of [PLAYER_FEEDBACK_20261130.md](PLAYER_FEEDBACK_20261130.md), [D221_DECISION.md](D221_DECISION.md), `q-d1.yml`,
`q-d16.yml`, `q-d7.yml`, `monsters.yml`. Read-only; scratch in `output/xeen_fb/p11_decider_g/` (below: `g/`).

## D-230: DD-24's People throw rocks at 25 % (D-221; DD-24 p1 "they cannot attack me")

**Measured** (release 4, `build-xeen/game/openyamm` 16:18:59, each run through `tools/heavy.sh 6`, one game at a
time). I used a hard-linked scratch root whose only change is `monster_data.txt` with the People's rock at 0, 15 or
25 % (`g/tables/md_{0,15,25}.txt`; installed is 25). The party stands still at war: no attack, no step back. It is a
measure of what the hall throws at a party, not of a fight. HP+SP are sampled every second for 30 s, and the AI
decisions are counted up to the death. Scenarios: `g/s3/*.yml` (generator `g/gen_scen3.py`). Logs: `g/logs/`. Table
of all 52 runs: `g/results.txt` (`g/summ.py`).

- **The MAW solo character.** MAW's solo simulation character at level 102 (`testparty apply solo_maw_100
  solo_archmage`): 800 HP plus a Mana Shield over 1,226 SP, a pool of 2,026. The player at the pin had 905 HP and
  258 SP. MAW sizes the giants by the levels banked outside Xeen. At 100 outside (`ruleset mapmonsters`: Giant level
  141, 1,920 HP; Gremlin Guards 1,580 HP, which fits the player's DD-04 log, where a guard died after two Fireballs
  of about 420) this character died at the crack's corner in 15 s with **no** giant rock, from the Cyclopes alone.
  The player stood at that corner with the hall roused and kept full HP, so the test character is weaker than he is.
  I measured at **60 outside** (`b60`), where the 0 % corner is survivable for about 30 s as the player found it. I
  also measured at 0 outside (a Xeen-only game, Giant level 49).
- **The Standard party.** D-221's four naked level-46 members: 679 HP in all.
- **Poses.** The pin's corner of the crack (2440, 4452, 830), with the war started at the threshold so the hall is
  roused, as when the player fireballed it from there. The threshold (0, 384). The stair head (192, 4480, 1024). For
  the last two, the war is started with the party deep in the crack, so the People are at their posts when the party
  appears.

| Pose | Party | 0 % | 15 % | 25 % |
| --- | --- | --- | --- | --- |
| crack corner | MAW solo b60 (2 runs each) | lost 261 / 204 in 10 s; alive at 30 s with 1,018 left, and dead at 30 s; Cyclopes only (14 throws) | lost 217 / 203 in 10 s; dead at 17 / 19 s; giants 13 / 15 throws | lost 898 / 687 in 10 s; dead at 16 / 17 s; giants 12 / 15 throws |
| crack corner | MAW solo Xeen-only | lost 39 in 30 s | lost 750 in 30 s (giants 35 throws) | lost 880 in 30 s (giants 37 throws) |
| crack corner | Standard 4 × 46 | lost 141 of 679 in 30 s, nobody dead | all dead at 27 s (giants 25 throws) | all dead at 24 s (giants 28 throws) |
| threshold | MAW solo b60 | dead at 3 s (10 clubs) | dead at 3 s | dead at 2 s |
| stair head | MAW solo b60 | dead at 3 s (12 clubs) | dead at 2 s | dead at 3 s (12 clubs, 0 giant throws) |
| threshold | Standard (4 runs at 0 and 25) | all dead at 7, 9, 7, 8 s (mean 7.8; 21-26 clubs, 0 giant throws) | 6 s | all dead at 5, 7, 8, 7 s (mean 6.8; 14-22 clubs, 6-11 giant throws) |
| stair head | Standard (4 runs at 0 and 25) | all dead at 4, 3, 3, 4 s (mean 3.5) | 4 s | all dead at 3, 4, 4, 4 s (mean 3.8; one giant throw) |

What the numbers say:
- **In the hall, the clubs decide everything, whatever the rate.** A party that stands at the threshold or the stair
  head is clubbed down in 2-9 s, and the rock changes the time by about a second either way, inside the spread of
  repeated runs: threshold 7.8 s mean at 0 % against 6.8 s at 25 %, with overlapping ranges 7-9 and 5-8; stair head
  3.5 s against 3.8 s. Giants within reach almost never throw (0-1 throws at the stair head). The war is hard because
  of 30 giants who club, not because of the rock.
- **The rock matters at the crack, which is where D-221 put it.** With no giant rock the corner is nearly a refuge
  (Standard 141 HP lost in 30 s, Xeen-only MAW 39). With it the corner kills a passive party: the bolstered solo in
  16-19 s at either rate, the Standard party in 24-27 s. The difference between 15 and 25 % is how fast it starts:
  the solo loses about 210 in the first 10 s at 15 % and 690-900 at 25 %. A solo player at 25 % has several
  seconds to step back, fight from the corner, or heal. Deep in the long leg nothing reaches him (D-221 `s5_deep`).
- **My rule from the first answer, applied.** I said I would lower the rate to 15 % only if the rock added more than
  the clubs it replaces in the hall, or killed the MAW solo at the corner before he could take one step (under 2 s).
  Neither holds: in the hall the difference is within noise, and the corner takes 16-17 s at 25 %.

**Looked at.** The player's picture (`.../original/20261127-140947-xeen_dd24.png`: Gryz, Sekhem level 126, MAW solo,
905 HP, Fireball 668-1,608 per two or three giants, an Elder Giant killed at 300) and the agent's after picture
`output/xeen_fb/p10_dungeon/me/after/dd24/02-p1-war-15s.png` (a boulder in flight up the crack at the pin's pose).
The rows (`monster_data.txt` 11080-11085), `monsters.yml`, the AI's ability choice (`GameplayActorAiSystem.cpp`
`chooseCombatAbility`) and the special-attack rule (`GameplayCombatController.cpp` `monsterHitCondition`). The
merged MM6-MM8 monster table, for every melee monster with a missile attack 2. The giants' placements: DD-24 30, D5
the People, X5 14 wild Cyclopes and **one** wild Giant (11081). The wild Elder Giant 11082 is not placed anywhere.

**What the 25 % does** (checked in code):
- A melee giant with a missile attack 2 rolls its Att% at each attack decision. Out of reach it throws only when the
  roll picks the rock, and otherwise it walks in. At a refuge mouth it cannot walk in, so the throw rate grows
  straight with Att%. D-221's probe had six Giants throw 97 rocks in 60 s at 25 %; at 15 % that is about 58. The
  safe place is the same at either value: deep in the long leg, out of sight of both mouths (D-221 `s5_deep`: no
  attack decided in 60 s).
- In reach, a throw **replaces** a club. The rock is 4D7+12 / 4D8+13 (28 / 31 on average) and carries no condition.
  The club is 6D7+16 / 6D8+17 (40 / 44) with Uncon at level × 1 % (50 % / 58 %): only a melee blow or an attack-1
  missile rolls the special attack. So in the open hall, where the People close in within seconds, every fourth
  swing is softer and never knocks the player out. Rocks add pressure only on the approach and at the crack's
  mouths.
- In MM6-MM8, melee monsters with a missile attack 2 use 10-60 % (median 20-25). Top tiers sit at 25 (Lizardman
  Captain, Goblin Lord), and so does MM8's rock thrower: the Boulder's Rock is 25 %, Rock Beast and Earth Elemental
  40. Xeen's own Cyclopes (11080, 11083) are 25. At 15 % the People would throw less than their own Cyclopes and
  less than MM8's Boulder.
- MAW solo. The player's monsters are bolstered to him: at DD-04, level 121, Gremlin Guards (Standard band 14-22)
  hit him for 197-260 and took about 420 to die. So the rock's share of the threat is what the table says, whatever
  his level. In the open hall the rock lowers the knock-out risk (rocks never carry Uncon), which is the real danger
  to a solo character. In the crack the rocks are the point of D-221, and he can step back out of sight at any
  moment. MAW itself gives melee monsters a missile from Hell up outdoors, so ranged pressure on melee monsters is
  part of MAW's design, not against it.

**Kept: 25 %, and X5's wild Giant stays melee.**

WHY:
- 25 is the family's and MM's own number, and lower would make the hall's top two floors the softest throwers in
  their family. In reach it makes the giants less deadly, not more (no Uncon). The only place it raises the threat is
  the place D-221 meant it to: the crack's sight lines, which the player can leave.
- The 15 % fallback in D-221 was tied to one thing, Standard war segments losing members. No Standard segment enters
  DD-24 at war (the engine agent), and q-d16's side quest passes. Nothing has triggered it.
- X5's wild giants. Only one body is affected, Giant 11081 among 14 Cyclopes that already throw (11082 is placed
  nowhere). His danger is the Uncon club (segment 85's unconscious member), and a rock would not change that. He
  meets the party in the open, where no refuge exists. D-221's reason stands: the People throw because their hall has
  a boulder store. From Hell up under MAW he gains a missile outdoors anyway (`gainsHellRangedAttack`; a rock of his
  own would replace it). One field would buy consistency with his boulder-holding model and nothing else, and it
  would cost segment 85's retest.

Do not take the rock away. If the user wants the crack corner gentler for solo players, 15 % is the lever: it
keeps the corner deadly over 20 s but cuts the first 10 s from about 800 to about 210. That is a taste call, not a
fault, and the player's pin asked for the opposite: that the giants can attack him.

| D-230 | 2026-12-01 | DD-24: the People's rock at 25 % for a MAW solo player; should X5's wild giants throw (decider, second look) | kept: Giant 11084 and Elder Giant 11085 throw at 25 % (the Cyclops's and MM8's Boulder's rate); X5's one wild Giant 11081 stays melee (11082 unplaced; 14 Cyclopes there already throw; MAW Hell gives it a missile outdoors). Measured on release 4, passive party at war, 0/15/25 %: in the hall the clubs decide (threshold: Standard 4 × 46 all dead at a mean 7.8 s at 0 % against 6.8 s at 25 %, ranges overlapping; stair head 3.5 against 3.8 s; MAW solo dead at 2-3 s at every rate); at the crack's corner the rock is what D-221 wanted (0 %: Standard loses 141 of 679 in 30 s; 25 %: all dead at 24 s; MAW solo, bolstered 60, dies at 16-17 s at 25 %, 17-19 s at 15 %, first 10 s 690-900 against about 210 lost). The 15 % rule is not met. 75 % | none |

**Captures.** My own captures at the pins' poses (tours in `g/tours/`) were not run; the agents' after pictures
named under each call stand in for them.

---

## D-231: DD-04's treasury after a peace and a killing (DD-04 p2)

**Looked at.** The player's picture (`output/xeen_fb/p10_20261130/original/20261127-134017-xeen_dd04.png`: Gryz,
level 121, MAW solo, "Cleared 43 / 43", the throne's "The throne of chairs is empty. The royal treasury stands beside
it.", the Gremlin Guards dead in the log); the agent's after picture
`output/xeen_fb/p10_dungeon/a/after/dd04/p2_throne_line.png` (the same line, the chest beside the plank throne) and
`p2_chest_open.png`. `q-d1.yml` (the throne hook: `requires: {all: [gettlewaithe_slain, not
gift_paid]}`; the gift topic hidden once `throne_searched`), `dd04/gen.py` (`THRONE`, `CHEST_SHUT`,
`TREASURY_GONE`), `playtest_peace_kill.yml`, D-37 (Gettlewaithe's own faction: he turns only when struck himself),
D-12.3 (Graalg's forts can still burn after the peace), `tools/xeen/key_npcs.py` (talking figures take no damage
while friendly; Gettlewaithe talks through his throne, so he is not on that list).

**Kept.** WHY: the player killed a king who had submitted and expected his treasury. The built rule gives exactly
that, and it still pays the three Energy Disks only once (gift or treasury, whichever comes first). The one shut
state (dead after the Mayor's gift) now says why at both the throne and the chest. Making him unkillable after the
peace would refuse the player's own act, and his death breaks nothing: his post-peace topics are only "I am always at
your service, sir.". It would also add a second protection rule beside `key_npcs.py`, for a figure the studio cannot
give an NPC id. A slain friendly figure counts as slain and counted alike in MAW's "Cleared n / m", so the counter
gives no reason to kill him. It is the cheaper call too: already built, with a playtest and the
`check_chest_refusals.py` gate.

| D-231 | 2026-12-01 | DD-04 p2: the treasury after a peace and Gettlewaithe's death (decider, second look) | kept: the treasury opens after his death, peace or no peace, unless Snarfblad already paid the gift (never both); dead after the gift, throne and chest say the treasury went to the Mayor; not unkillable after the peace (D-37, D-12.3: the player may still turn on a king; his death breaks nothing). 80 % | none |

---

## D-232: the Shrine of Ultimate Evil (FD-04 p2)

**Looked at.** The player's picture (`.../original/20261128-003628-xeen_fd04.png`: a bare room in turn-based mode, the
log full of Skeletal Lich fighting, so a blow or an area spell broke the shrine and threw the party out mid-fight);
the agent's `output/xeen_fb/p10_dungeon/a/after/fd04/p2_question.png` (Yes / No buttons, "Shrine of Ultimate Evil.
The walls seem to lean on it, and dust runs from the ceiling. Whoever breaks it will be thrown out of the dungeon.
Destroy?") and `p2_after_a_blow.png`. `fd04/gen.py` (`trigger_only` on the Ultimate shrine only;
`SHRINE_ASK`), `q-f2.yml` (`shrine_ultimate`: no experience, 70 Fire damage, out to X7, the dungeon stays), D-57 Q26,
D-121 (it keeps its question because it is a real choice), the `ask.blow` rule in `check_wiring_rules.py`.

**Kept.** WHY: D-121 kept the question because breaking the shrine costs something (70 Fire damage and the dungeon
left behind) and pays nothing. A choice with a cost is only a choice when the player knows the cost. The source's
bare "Destroy?" did not say it, and the player read the throw-out as a fault ("i got telport out"). The tell, the
walls leaning and dust running, carries the mood, and the last sentence says the cost plainly before Yes. That
matters most for a MAW player who clears a map before leaving it. `trigger_only` is right on its own merits: a stray
Fireball at the liches beside the shrine must not make the choice for the player. The three lesser shrines still
break by a click, a blow or a spell (D-121). Rejected: keeping only the tell, which bets again on the surprise the
player has just reported as a bug.

| D-232 | 2026-12-01 | FD-04 p2: the Ultimate shrine breaks only by its question's Yes, and the question says the party will be thrown out (decider, second look) | kept: `trigger_only` (no blow or spell makes D-121's choice) and the plain cost in the question; the lesser shrines unchanged. 85 % | none |

---

## D-233: D1 p9, "ruby is missing"

**Looked at.** The player's picture (`.../original/20261127-202832-xeen_d1.png`: Gryz level 138, MAW solo, "Cleared
192 / 192", at the double door of Linus's Ruby Works, hover "Linus's Ruby Works"; pinned three minutes after the last
D7 pin, so the party came back to D1 to trade); the sub-agent's `output/xeen_fb/p10_engine/ruby/shots_trade/
02_after_quest.png` ("Five ruby rocks and two gems. Give me an hour. There. Ruby. Mind the edge." and on the status
line "You found something (Broadsword)!", a blue blade on the cursor) and `ruby/shots_d1/05-row_wide.png`.
`q-d7.yml`; `items.txt` (Ruby Rock 12357, icon present; the Ruby Broadsword 12540: ID difficulty 20, unidentified
name "Broadsword", skin `item236`, MM8's Terminus); the icons of the four rocks (12357-12360) all present; no other
ruby object, gem or quest item on D1's routes (`xeen_d1.lua` names ruby only for Linus's door, events 91-92; no other
quest source mentions ruby).

**Kept: the agent's reading is the likeliest one, and nothing else needs a fix.** WHY: Linus's line says "There.
Ruby.", and what reached the player was a blue sword called "Broadsword". The ruby was missing from the name and
from the look. Nothing else on that spot could go missing: the rocks are taken as they should be, the icons exist,
and the door, the house, Linus and his three neighbours all work. The shared fix (a fixed item an event gives arrives
identified, now "Ruby Broadsword") answers the half the player could not have known. The other half, Terminus's
blue-violet blade under a ruby name, stays. Under U-1 the gemsmith gear wears the skin of an MM6-MM8 artifact, relic
or special of the same slot and skill, and Terminus is the only artifact broadsword. Its guard carries a round red-violet
stone, which matches the description's "a ruby set where the guard meets the blade". The red-hilted swords in
MM6-MM8's art (`lsword4`, MM7's flame cutlasses `7item286`/`7item298`, `g/red_swords.png`) are plain items or
another weapon kind. I would not break U-1's pattern for one row on a 60 % reading. If the player says it again
after 3.7 ("the ruby sword is blue"), A2 can move `ruby_gear.like` to a red-hilted special of the Sword skill in one
line, with no new art.

| D-233 | 2026-12-01 | D1 p9: the reading of "ruby is missing" (decider, second look) | kept: the unidentified blue "Broadsword" Linus handed over is the likeliest reading (his line says "There. Ruby."); rocks, icons, door and smiths are all fine; the shared fix (fixed event gifts arrive identified: "Ruby Broadsword") stands; Terminus's skin kept under U-1 (its guard stone is the ruby the description names). 70 % | none |

---

## Summary rows

| D-230 | 2026-12-01 | DD-24: the People's rock at 25 % for a MAW solo player; should X5's wild giants throw (decider, second look) | kept: Giant 11084 and Elder Giant 11085 throw at 25 % (the Cyclops's and MM8's Boulder's rate); X5's one wild Giant 11081 stays melee (11082 unplaced; 14 Cyclopes there already throw; MAW Hell gives it a missile outdoors). Measured on release 4, passive party at war, 0/15/25 %: in the hall the clubs decide (threshold: Standard 4 × 46 all dead at a mean 7.8 s at 0 % against 6.8 s at 25 %, ranges overlapping; stair head 3.5 against 3.8 s; MAW solo dead at 2-3 s at every rate); at the crack's corner the rock is what D-221 wanted (0 %: Standard loses 141 of 679 in 30 s; 25 %: all dead at 24 s; MAW solo, bolstered 60, dies at 16-17 s at 25 %, 17-19 s at 15 %, first 10 s 690-900 against about 210 lost). The 15 % rule is not met. 75 % | none |
| D-231 | 2026-12-01 | DD-04 p2: the treasury after a peace and Gettlewaithe's death (decider, second look) | kept: the treasury opens after his death, peace or no peace, unless Snarfblad already paid the gift (never both); dead after the gift, throne and chest say the treasury went to the Mayor; not unkillable after the peace (D-37, D-12.3: the player may still turn on a king; his death breaks nothing). 80 % | none |
| D-232 | 2026-12-01 | FD-04 p2: the Ultimate shrine breaks only by its question's Yes, and the question says the party will be thrown out (decider, second look) | kept: `trigger_only` (no blow or spell makes D-121's choice) and the plain cost in the question; the lesser shrines unchanged. 85 % | none |
| D-233 | 2026-12-01 | D1 p9: the reading of "ruby is missing" (decider, second look) | kept: the unidentified blue "Broadsword" Linus handed over is the likeliest reading (his line says "There. Ruby."); rocks, icons, door and smiths are all fine; the shared fix (fixed event gifts arrive identified: "Ruby Broadsword") stands; Terminus's skin kept under U-1 (its guard stone is the ruby the description names). 70 % | none |
