# Portrait frames: which picture the game shows when

A player portrait is a set of 56 pictures, `<prefix>01.png` to `<prefix>56.png`. This list says when the game shows
each one and which face fits, so nobody has to guess it from old portraits (their acting differs a lot, and some of it
does not fit the event). How to paint, install and check a set: [PCs and paperdolls](PCS_AND_PAPERDOLLS.md).

**Mind the numbers.** The tables and scripts use *portrait ids*, which are not picture numbers from 25 on:
`Portrait53` is picture 56, `evt.FaceExpression(39)` shows picture 42. This list goes by picture number; the id stands
in the last column.

## The list

"Shown when" is what the game does, read from its tables and code. "Face that fits" is only advice for painting: no
table prescribes a face. "One of" means that the game picks one of the named pictures at random each time.

### Conditions (shown as long as the condition lasts)

| Picture | Shown when | Face that fits | Id |
| --- | --- | --- | --- |
| 01 | Nothing special; between all other faces; first picture of the dodge | calm, looks at the player | 1 `Normal` |
| 02 | Cursed | disgust or pain, haunted | 2 `Cursed` |
| 03 | Weak | tired, heavy lids | 3 `Weak` |
| 04 | Asleep | eyes closed, head tilted | 4 `Sleep` |
| 05 | Afraid; also falling, and the first picture of waking up | frightened, eyes wide, mouth open | 5 `Fear` |
| 06 | Drunk | tipsy | 6 `Drunk` |
| 07 | Insane | mad grin, eyes torn open | 7 `Insane` |
| 08 | Poisoned | sick, greenish skin | 8 `Poisoned` |
| 09 | Diseased | feverish, sores | 9 `Diseased` |
| 10 | Paralyzed | frozen, fixed stare | 10 `Paralyzed` |
| 11 | Unconscious | eyes closed, battered, head slumped | 11 `Unconscious` |
| 12 | Turned to stone | grey stone | 12 `Petrified` |

Dead and eradicated members have no picture of their own: the game shows the shared `DEAD` and `ERADCATE`.

### Idle (at random, while nothing happens)

| Picture | Shown when | Face that fits | Share | Id |
| --- | --- | --- | --- | --- |
| 13 | Blink (an eighth of a second) | frame 01 with closed eyes, nothing else moves | 25 % | 13 `Blink` |
| 14 | "Wink"; nearly all original sets keep both eyes open | a hint of a smile, one brow | 6 % | 14 `Wink` |
| 15 | Small mouth movement | lips relaxed or slightly parted | 6 % | 15 `MouthOpenRandom` |
| 16 | Small mouth movement | lips pushed forward or pressed | 6 % | 16 `PurseLipsRandom` |
| 17 | Looks up | only the eyes move | 3 % | 17 `LookUp` |
| 18 | Looks to the right side of the picture; also waking up | only the eyes move | 6 % | 18 `LookRight` |
| 19 | Looks to the left side of the picture; also waking up | only the eyes move | 6 % | 19 `LookLeft` |
| 20 | Looks down | only the eyes move | 6 % | 20 `LookDown` |
| 21 | Small mouth movement; entering or leaving a dungeon; giving to a temple | hardly open mouth, calm | 18 % | 21 `Talk`, 29–31, 54 |
| 22 | Mouth movement | mouth open, "ah" | 6 % | 22, 55 |
| 23 | Mouth movement | mouth half open, "a" | 6 % | 23, 56 |
| 24 | Mouth movement | small round mouth, "oh" | 6 % | 24, 57 |

21 to 24 are also shown (one of 21, 22, 23, 24, 48) when a member identifies a cheap item. They are not in step with
the voice.

### Short films

| Pictures | Shown when | Order | Id |
| --- | --- | --- | --- |
| 25–29 | **No, shakes the head**: door locked, shop closed, not enough gold, bag full, cannot equip, cannot learn the spell, cannot rest here, food packs already full | 27 26 25 26 27 28 29 28 27, an eighth of a second each | 25 `No` |
| 30–33 | **Yes, nods**: learns a spell, travels by coach or on horseback | 32 33 32 31 30 31, an eighth of a second each | 27 `Yes` |
| 34–36 | **Dodges**: only from map scripts, as in MM6's mine ("You were fast enough to dodge the bigger rocks.") | 01 34 35 36 35 34, a quarter of a second each | 33 `AvoidDamage` |
| 05, 19, 18 | **Wakes up**: the spell Awaken | 05 19 18, half a second each | 58 `WakeUp` |

- Shaking the head, MM7 and MM8 sets: 27 looks ahead, 26 is turned halfway and 25 fully to one side, 28 halfway and 29
  fully to the other. The MM6 sets alternate instead: 25, 27 and 29 to the left of the picture, 26 and 28 to the right.
- Nodding, MM6 sets: 30 and 32 head up, 31 and 33 head down.
- Dodging: 34 is startled, 35 moves out of the way, 36 is almost out of the picture.

### Fighting

| Picture | Shown when | Face that fits | Id |
| --- | --- | --- | --- |
| 37, 38, 39 | Takes damage, catches a disease from a map event: one of the three. **The strength of the hit does not matter** | in pain; 38 bleeds, 39 badly hurt | 34, 35, 36 `DamageReceived…` |
| 40, 41 | Hits or kills an enemy with a blow, a shot or a spell, also a strong one: one of the two | satisfied smile | 37 `Smile`, 38 `WideSmile` |
| 42 | **Every shot with bow or wand**, at the moment of firing | serious, aiming; at most a little sad | 39 `Sad` |
| 43 | Casts a spell | concentrated; many original sets close the eyes | 40 `CastSpell` |
| 44, 45 | The whole party is hit at once; a monster breaks or steals an item; a trap or a potion explodes: one of the two | shocked, "ouch", clenched teeth | 41, 42 |
| 49 | **Almost dead**: a hit leaves her with a quarter of her health or less; a monster makes her older | cries for help, terror | 46 `Scared` |
| 51, 52, 53 | A blow, shot or spell misses: one of the three | annoyed, sceptical, angry with herself | 48, 49, 50 |
| 51 | The last member standing | grim | 48 |

### Everything else

| Picture | Shown when | Face that fits | Id |
| --- | --- | --- | --- |
| 40 | Drinks a potion, drinks in the tavern | small smile | 37 `Smile` |
| 41 | Repairs an item; uses a horseshoe, a genie lamp or another item that gives skill points | broad smile | 38 `WideSmile` |
| 40, 41 | Greets by day; finds an item; gains an award, a quest, an autonote or a statistic; hires somebody; joins a guild; reaches a new skill rank; sets a quick spell; travels by ship; agrees to go to another map; cheats death; is chosen when creating a party | friendly to happy | 37, 38 |
| 40, 41, 48 | Buys or sells; raises a skill; threatens somebody with success | content; 48 smug | 37, 38, 45 |
| 41, 50 | Mixes a potion | proud | 38, 47 |
| 42 | Fails to repair an item | disappointed | 39 `Sad` |
| 42, 51 | A spell fails; loses a statistic or spell points; tired; a bribe fails; somebody refuses to talk; is thrown out of a shop | disappointed, annoyed | 39, 48 |
| 44, 45 | A threat fails | embarrassed, startled | 41, 42 |
| 46, 51 | Cannot identify an item or a monster | puzzled, no idea | 43, 48 |
| 47 | Begs; is thrown into prison | pleading, close to tears | 44 |
| 48 | Gives a tip in the tavern; identifies a weak monster | smug, amused | 45 |
| 49 | **Yells** (the key Yell, and talking to a hostile person) | shouts, mouth wide open | 46 `Scared` |
| 50 | Gains a level; learns a skill; disarms a trap; identifies a valuable item or a strong monster; bribes with success; gains a permanent statistic | delighted, proud | 47 |
| 51 | No food; begs in vain; wrong shop; an item that is already identified or not broken; has an item repaired in a shop | annoyed, sceptical | 48 |
| 51, 52 | Puts money in the bank | thoughtful | 48, 49 |
| 52 | Reads a scroll or a letter; has an item identified in a shop | reads critically, one brow up | 49 |
| 54 | Something will not budge (MM6's sword in the stone and others; map scripts only) | pulls with all her might, red face | 51 |
| 55 | Got drunk in the tavern. **Hardly ever seen**: she is drunk by then, so 06 is shown; MM6 uses it in one map | laughs loudly | 52 |
| 56 | **Greets somebody outdoors at night** (from 22:00 to 4:59) | friendly, mouth open as in a call; the old portraits call out or shout here, because the table also has the picture for the kill of a strong enemy (see below) | 53 |

## Good to know

- **What a condition hides.** Cursed, weak, asleep, afraid, drunk, insane, diseased, paralyzed or unconscious members
  keep the face of their condition and only show the hits 37–39. Stone changes only when she wakes up, and dead
  members never change. A poisoned member shows every face.
- **How long.** 40 to 55 a full second, but 37 to 39, 49 and 56 only half a second; a face from `evt.FaceExpression`
  three quarters of a second.
- **In the tables but never shown at present:** `TempleHeal`, `HelloHouse`, `DeathBlow`, `LookUp`, `LookDown`. Kills
  have entries of their own as well (`KillSmallEnemy`: 40, 41, 48; `KillBigEnemy`: 50, 56), but the fighting code
  shows the faces of a hit (40, 41) and plays only the voice of the kill.
- **Map scripts** can show any face: `evt.FaceExpression(<id>)`, or `evt.FaceAnimation(<event>)` with voice.
- **Checked against** the tables and the code on 2026-12-28. The painting tips of the web tool (`tools/pc_art/frames.txt`)
  describe how the example portraits look; where they differ from this list, this list says what the game does.

## Where it comes from

| What | Where |
| --- | --- |
| Portrait id → picture, order and length | `assets_dev/engine/data_tables/portrait_frame_data.txt` |
| Event → portrait ids | `assets_dev/engine/data_tables/face_animations.txt` |
| Spoken line → event | `assets_dev/engine/data_tables/character_speech_events.txt` |
| Awards, quests, statistics → event | `assets_dev/engine/data_tables/portrait_fx_events.txt` |
| Names of the ids; condition → portrait id | `game/tables/PortraitEnums.h`, `game/tables/PortraitEnums.cpp` |
| Idle faces, what a condition hides | `game/gameplay/GameplayScreenRuntime.cpp` (`pickIdlePortrait`, `portraitExpressionAllowedForCondition`) |
| Faces while fighting | `game/gameplay/GameplayCombatController.cpp` |

Whoever changes one of these tables or adds an event changes this list as well.
