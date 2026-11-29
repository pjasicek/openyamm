# Lantern voice: draft A (round 1, 2026-11-28)

Writer A. Written from `inventory.md`, `inventory.json`, `world/source/directives.yml`, `devdocs/hesper/README.md`,
the concept page's Lantern card, `DECISIONS.md` (H-15, H-79, H-80, H-91, H-102, H-106) and the canon section of
`design/kreegan_world/LORE.md` (lines 14-76).

## How I read the character

- An Ancient machine built to finish what its makers decided: the Kreegan must be wiped out. The party is its means,
  and it knows that. It also likes them, which it would never say outright.
- It speaks in plain, complete sentences. The humour is understatement and calm observation of the horror and of the
  party's habits: they drink from strange wells, burn things, and are never quiet. It never jokes at the expense of
  the stakes. Bosses get respect. The finale gets one honest sentence.
- It may now say "I" (the companion needs it), but sparingly, and never "we" about the party except where it means
  "you and I".
- What it knows: the Web of Worlds and its breaking, the Kreegan of Hesper, the Ancient machines here ("one of ours",
  "my makers"). It does not know which home campaign the party finished, so no line names Enroth, Antagarich or
  Jadame. It says nothing about the dropped Landfall story, relics, the Pyre Crown or teaching masteries.
- Joke shapes used once each, on purpose: "I have met you" (D09), "I did not expect to say that" (Matriarch),
  "I checked" (Hierarch), "One of ours" (D03). Most lines are plain reports with one dry turn at the end, and about a
  third have no joke at all.
- Pacing: the dry turn is always its own sentence after a full stop, so the TTS pauses before it. Delivery notes say
  where to slow down.

Every line in the "Your line" column is the exact spoken text and the exact subtitle. Lengths are 30-115 characters
(about 2-7 s at the clips' measured 15-20 characters a second).

## 1. The two worlds: arrivals, the Web, leaving and returning

| Trigger id (from the inventory) | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| web.first_open | Gate network online. An active thread leads to Hesper. | rewrite | Gate network online. One thread still holds: Hesper. The Kreegan have kept it entirely to themselves. | Measured, a little formal, as a system waking. Small pause after "Hesper". Last sentence flat. | The user named this one. The old line is a plain status report. The new one introduces Hesper and its threat in one understatement, before the party has met the Lantern. |
| arrival.hesper (also covers "Kreegfall: first arrival") | Lantern online. This world is a Kreegan hive. Directives follow; each one pays the moment it is done. | rewrite | Lantern online. This is Hesper, a Kreegan hive. I am the only thing here that is glad to see you. | Calm and warm under the flatness. Beat before "I am". Do not smile the last words, just state them. | The user named the "welcome". The old line explains a game mechanic ("pays the moment it is done"), which is fourth-wall. The new one is the welcome, sets the stakes and makes the Lantern a companion in its first sentence. The Directives topic and journal already explain how Directives work. |
| arrival.return (new: back on Hesper after a trip home; needs a "left Hesper" flag, see notes) | none | new | Three variants, one picked at random: (a) You are back. The hive has not improved while you were away. (b) Welcome back. Everything here still wants you dead. Nothing personal. (c) Back again. I kept count while you were gone. It went up. | (a) dry, slow on "improved". (b) level, "Nothing personal" almost kind. (c) matter-of-fact. | The inventory lists no line for coming back. Three variants stop the same joke playing on every return. |
| arrival.return_cleansed (new: as above, with QBit 120060 set) | none | new | Hesper is still quiet. I have been listening. | Soft, slightly pleased. | After the finale, a calmer welcome that remembers what the party did. |
| arrival.vharakesh | The Brimstone Shelf. The red dome on the horizon is the Crown: three wards hold it. A gate beacon wakes here. | rewrite | The Brimstone Shelf. The red dome on the horizon is the Crown's shield. I have lit a beacon here, for quick exits. | Level for the place names. Slight lift on "for quick exits". | Keeps the facts (the Crown, the beacon). Drops "three wards hold it", which is wrong when Ward I or II is already broken. The dry turn is care, not a joke. |
| objective.leave_hesper (new: on_leave 64103, the Lantern is removed) | none | new | I stay with the gate. The hive breeds while you are away. I will keep count. | Quiet, practical, a little lonely. | It says why the Lantern leaves the panel, and keeps the stakes. Only if the status line can still show at that moment (see notes). Otherwise cut, and arrival.return (c) carries the same idea. |
| objective.leave_hesper_cleansed (new: on_leave with 120060 set) | none | new | Go. I will mind the quiet. | Gentle, short. | The cleansed version of the leaving line. |
| objective.cleansed_sky (new: first outdoor landing after End the Brood, after H-79's 8 s sky shot) | none | new | Look up. The sky has a colour again. I had no record of which one. | Slow. Real wonder under the deadpan. | The user asked for the finale to land. This is the one moment the planet changes, and the Lantern should notice it. |

## 2. First entry of each dungeon (D01-D14)

Plays once per game (QBit guard) and replaces the map's arrival narration on that first entry. Each line keeps the
narration's practical information (see notes).

| Trigger id | Current text (narration now) | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| enter.d01 | Imp Crucible. The Crucible Mother pours Cinderlings from three vents below. | new | The Imp Crucible. Below, the Crucible Mother pours Cinderlings from three vents. She does not run out. | Level. Last sentence slower, a warning. | The first dungeon: it names the boss and the vents, and the last sentence says the danger plainly. |
| enter.d02 | The Kennels. Kennelmaster Vharg keeps the hounds caged; the alpha, Three-Jaws, is penned at the far end. | new | The Kennels. Vharg keeps the hounds; Three-Jaws is penned at the far end. Do not open cages you cannot close. | Brisk. Dry advice at the end, no stress. | Keeps both names. The advice pays off when Vharg opens every cage. |
| enter.d03 | The Derelict: an Ancient ship the hive is eating. Its armoury is forward, past the junction. | new | The Derelict. It was one of ours. The hive is eating it slowly. The armoury is forward, past the junction. | Quieter than usual. Pause after "one of ours". The last sentence returns to business. | The one dungeon the Lantern has a personal stake in. No joke: the restraint is the character. |
| enter.d04 | The Spawning Pits. Something below breathes in time with the eggs. | new | The Spawning Pits. Every egg here is a Kreegan that has not started yet. Something below is keeping them warm. | Even, faintly disgusted. | Horror stated calmly, with a hint of the Brood Mother. |
| enter.d05 | Four pyres stand cold in the chapels of the Hall. Light them and the altar stair will open. | new | The Hall of Sins. Light the four cold pyres in its chapels, and the altar stair will open. Try not to enjoy it. | Instructional, then a beat. "Try not to enjoy it" deadpan. | Keeps the instruction. The turn is about the party's habit of burning things (Ashgate's tents). |
| enter.d06 | The Gullet. It breathes. Every breath smells of acid. | new | The Gullet. It breathes, and every breath is acid. We are, technically, being swallowed. | Flat. Tiny pause around "technically". | Observation humour that stays inside the horror. |
| enter.d07 | The Ossuary of the Eaten. The Leviathan's bones are full of other bones. | new | The Ossuary of the Eaten. The Leviathan's bones are full of other bones. The second Ward Heart beats inside. | Slow and low. No joke. The second sentence is already dry. | Keeps the good narration line and adds the objective. |
| enter.d08 | The Hellforge. The rock itself is hot, and somewhere below, hammers fall. | new | The Hellforge. Hear the hammers? Half the weapons swung at you on this world were made down there. | Level, the question almost conversational. | Gives the place a reason to matter to the party. |
| enter.d09 | Hellwyrm Roost. The air tastes of sulphur and old blood. Something enormous breathes below. | new | Hellwyrm Roost. Something enormous is breathing below. I would suggest quiet, but I have met you. | Hushed on the first sentence, dry on the second. | The party's habit, used once in the campaign. The fear is real; the joke sits on it. |
| enter.d10 | The Storm Spire. The whole rock hums, and far above, the storm is being drawn down into it. | new | The Storm Spire. It pulls the storm down into the rock. The third Ward Heart is at the top, where the lightning is. | Steady. Last clause a shrug. | Keeps the objective. The understatement is in "where the lightning is". |
| enter.d11 | The Demon Gate. Its fire breathes like a furnace, and the yard shakes with every breath. | new | The Demon Gate. Every breath of that fire brings more of them through. I would very much like it shut. | Tense, quieter than usual. "Very much" is the only emphasis it allows itself. | The Lantern wants something. That shows its purpose and raises the stakes. |
| enter.d12 | The Forsaken Palace. The court still sits, though the kingdom it ruled was eaten long ago. | new | The Forsaken Palace. The court still sits, though its kingdom was eaten long ago. Nobody has told them. | Gentle, almost amused. | The narration's idea with one dry turn. |
| enter.d13 | The Hive-Ship. It crashed alive, and it is still breathing. | new | The Hive-Ship. It crashed alive, and has not had the decency to die. The reactor will change its mind. | Cold. The last sentence is a promise. | Ties into the Directive (the reactor). |
| enter.d14 | The Descent. The rock is warm, and it breathes. | new | The Descent. The rock is warm, and breathing. The Hive Queen is at the bottom, and after her, nothing. | Slow, serious, no irony. "And after her, nothing" almost a whisper. | The last door. It holds back, so the finale can land. |

## 3. Directive completions

| Trigger id | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| directive.beachhead | Gate secured. Kreegan signatures: four regions, one brood. Nearest target: the crucible under the crater. | rewrite | Mesa clear. Four regions, one brood. Start with the Imp Crucible in Ashgate. It is the chimney smoking worst. | Report pace, then the last sentence dry. | Fixes the location (the hint puts the Crucible in Ashgate, not under a crater). Keeps the signature report. |
| directive.crucible | The Crucible Mother is dead and her vents are cold. Four embers survived her. Use them. | rewrite | The Crucible Mother is dead, and her hoard is unsealed. Four embers survived her. She will not miss them. | Level. Small beat before the last sentence. | Includes the map's "the seal on the hoard softens" (hh_d01.lua:48), so that narration can go (notes). |
| directive.kennels | Three-Jaws is down. The packs on the roads have lost their alpha. | rewrite | Three-Jaws is dead. The packs on the roads have lost their alpha, and are now merely vicious. | Flat. "Merely" is the joke; do not lean on it. | Understatement. Includes D02's "the kennels are empty" overwrite. |
| directive.derelict | An Ancient armoury, mostly intact. Take the blaster. Its cell still holds. | rewrite | An Ancient armoury, mostly empty. One blaster is whole, and its cell still holds. Do point it away from me. | Practical, then dry. | Matches the map text (most racks are empty). The party is about to hold a gun near it. |
| directive.ward1 | Ward Heart I is broken. Two wards still hold the Crown's shield. | rewrite | Ward Heart I is broken. Two still hold the Crown's shield. The Kreegan will have felt that. | Firm. The last sentence quietly satisfied. | The first big win needs a little weight. Play it after the Ward I cinematic (notes). |
| directive.pods | Last pod burned. Kreegfall is purged and nothing new will hatch here. | rewrite | Last pod burned. Kreegfall will hatch nothing new. What it has already hatched is still out there. | Report, then dry warning. | Replaces the Cinder Reach clip (notes) and adds a turn. |
| directive.raze | Ashgate burns. Its stores are open, and the Well of Fury in its square is yours. | rewrite | Ashgate burns. Its stores are open, and so is the Well of Fury. It will make you strong and very bad company. | Even. "Very bad company" with a dry edge. | The Well's real effect (+Might, -Intellect, -Personality) in words, with no numbers. |
| directive.clutch | The Brood Mother is dead. Her clutch will not hatch again. | rewrite | The Brood Mother is dead, and the seal over her hoard has gone slack. Her clutch will stay eggs. | Level, slight distaste. | Includes D04's death narration (hh_d04.lua:312). |
| directive.gullet | The Gullet Maw is dead. The throat has stopped breathing. | rewrite | The Gullet Maw is dead, and the Pylorus has gone slack. The throat has stopped breathing. You may start again. | Report, then a small kindness. | The party has held its breath since the D06 arrival. Includes the map's Pylorus narration. |
| directive.ward2 (also covers "Ward Heart II broken with the Tyrant alive") | Ward Heart II is broken. One ward still holds the Crown's shield. | rewrite | Ward Heart II is broken. One ward still holds the Crown's shield. The Tyrant has just learned he is mortal. | Firm, the last sentence cool. | Includes the map's "Ward II is broken. The Tyrant's bone armour dulls." (hh_d07.lua:241), which now replaces the line at once. |
| directive.tyrant | The Ossuary Tyrant has fallen. The bone halls are quiet. | rewrite | The Ossuary Tyrant is dead, and the Tail Vault is open. His bones can join the collection. | Low, dry. | A callback to the arrival line ("bones full of other bones"). Includes the Tail Vault narration. |
| directive.ashjaw | Ashjaw is dead. The nights in Glassfall will be quieter. | rewrite | Ashjaw is dead. Glassfall is still dark, still glass, and now a little quieter. | Light, unhurried. | The clip says Cinder Reach and must be remade anyway. Adds a gentle turn. |
| directive.gapfort | The Gap fort is broken. The jaw gate opens on the Brimstone Shelf. | rewrite | The Gap fort is broken, and the jaw gate is open. Beyond it is the Brimstone Shelf. It is hotter. | Report, then "It is hotter" flat as a weather note. | Deadpan understatement on a world of lava. |
| directive.guns | The gun ridges are silent. The road to the Crown is open to walk. | rewrite | Six turrets down. The road to the Crown is open, and nothing on the ridge is aiming at it. | Brisk. | A plain report with a dry turn. |
| directive.shelf_pods | Last pod on the Shelf burned. The Brimstone Shelf is purged. | rewrite | Last pod on the Shelf burned. The Brimstone Shelf is purged. The hive is running out of places to grow. | Report, the last sentence quietly grim. | A sense of progress across the campaign. |
| directive.ruins | The Warden's core is cold. The Archive spire's vault is open, and a graft waits inside. | rewrite | The Ruin Warden is down, and the Archive spire's vault is open. There is Ancient work inside. Handle it kindly. | Softer on the last sentence. | The vault holds an Ancient graft (implant.vault). The Lantern cares about its makers' work. |
| directive.forge | The Forgemaster is dead and his columns are dark. The Hellforge is cold. | rewrite | The Forgemaster is dead, and his forge-locks are open. The Hellforge is cold, perhaps for the first time. | Even, the last clause slower. | Includes D08's vault narration (hh_d08.lua:309). |
| directive.matriarch | The Cinder Matriarch is dead. Her whelps will not fly over the Shelf again. | rewrite | The Cinder Matriarch is dead. I did not expect to say that. Her hoard lies open behind the crown ledge. | Genuine surprise, held down. Then back to business. | The hardest optional fight earns respect. Includes the hoard narration. |
| directive.ward3 | Ward Heart III is broken. The storm is breaking with it. | rewrite | Ward Heart III is broken, and the storm is breaking with it. You may stop flinching at the sky. | Satisfied. The last sentence warm-dry. | About the party, after a whole map of lightning strikes. See the notes on the double line with the Crown. |
| directive.crown | All three wards are down. The Crown's shield is falling, and Hornholt is mustering. | rewrite | That was the last ward. The Crown's shield is falling. Hornholt knows, and it is mustering. | Weightier, slower. The gravest of the mid-game lines. | It opens with "That was the last ward" so that it can play alone, in place of the last ward's own line (notes). |
| directive.hornholt | Hornholt burns. Its treasury is open, and the Hive Nectar in its square is yours. | rewrite | Hornholt burns. Its treasury is open, and the Hive Nectar is in the square. Rest here. Nothing is left to object. | Tired, almost gentle. | H-80: the razed city is a safe camp before D13. The Lantern says so. |
| directive.vreth | Huntmaster Vreth is dead. The Blooding Ring is empty. | rewrite | Huntmaster Vreth is dead. The Blooding Ring is empty, and for once the blood in it is his. | Cold. | Dark irony for a man who hunted for sport. |
| directive.gate | The Demon Gate is shut. Nothing more comes through. | rewrite | The Demon Gate is shut. Nothing more comes through, and what already came through is not going home. | Grim, firm. | It answers the D11 arrival ("I would very much like it shut") and keeps the threat. |
| directive.court (also carries Lord Xith's kill) | The court is deposed. The Forsaken Palace has no masters left. | rewrite | Lord Xith wanted entertaining. I trust he was. The court is deposed, and its treasury is open. | Polite, almost courtly, then a plain report. | Xith's kill and the court fire in the same event, so one line covers both. A callback to his quote. Includes D12's treasury narration. |
| directive.ship | The reactor is dead. The Descent is open. | rewrite | The reactor is dead and the Descent is open. The Hive Queen is at the bottom. There is nothing left between you. | Slow, serious. | The step before the finale. No joke. |
| directive.brood (the finale; also the Hive Queen's kill) | Directive complete. The hive is silent. Hesper is yours to walk. | rewrite | The Queen is dead and the hive is silent. I have nothing left to report. I find I do not mind. | The slowest line in the set. Long pause after "silent". The last sentence soft, almost surprised at itself. | The user wants feeling under the dryness. A report-machine running out of reports is the dry joke and the emotion at once. |

## 4. Boss kills that are not a Directive

| Trigger id | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| kill.custodian | The Custodian has stopped. Its rifle still holds a charge. | rewrite | The Custodian has stopped. It guarded this ship long after there was a ship worth guarding. Its rifle is yours. | Quiet, respectful. No joke. | An Ancient machine like the Lantern: a small moment of kinship. |
| kill.high_pyre | The High Pyre is ash. | rewrite | The High Pyre is ash, which is what it made of everyone else. The reliquary seal has parted. | Even, cool. | The current clip is a one-sentence H-102 cut. Includes the map's "The reliquary seal parts." |
| kill.sin_harvester | The Sin-Harvester is dead. His Archive stands open. | rewrite | The Sin-Harvester is dead, with no new limbs to show for it. The Archive's iris is open. | Dry. | A callback to his quote ("four new limbs for me"). Includes hh_d05's harvester narration. |
| kill.vharg (new; needs a once-bit) | none | new | Kennelmaster Vharg is dead. His hounds are still here, and they have no one left to bite but you. | Level, the warning dry. | A named boss with no line. It keeps the danger: the pack is still loose. |
| kill.the_swollen (new; needs a once-bit) | none | new | The Swollen has burst. Most of it is now on you. | Flat, fast. A tiny pause before "on you". | Plays after the bile-burst narration. A short boss gets a short line. |
| kill.conductor | The Conductor is dead. His halls have gone quiet. (Implant: converter) | rewrite | The Conductor is dead. The Grounding Rod will take you down from here. Quickly, by the sound of it. | Level, the last sentence dry. | Tells the player the way out (hh_d10 narration) and folds in the map's death text. |
| kill.ssekh | Lady Ssekh is dead. | rewrite | Lady Ssekh is dead. She wanted a little blood first, and never said whose. Two thrones are left. | Cool, courtly. | A callback to her quote. Includes the map's "two thrones are left". |
| kill.mraal | Lord Mraal is dead. (Implant: adrenaline_gland) | rewrite | Lord Mraal is dead. He never said a word. I respected that. One throne is left. | Slow, sincere on "respected". | A callback to "He does not speak". Includes the map's narration. |
| kill.xith | Lord Xith is dead. (Implant: kinetic_coil) | cut (spoken line moves to directive.court) | (no line; keep the entry and its once-bit) | (none) | Xith dies last and completes the court in the same event, so two clips would start together. |
| kill.hierarch | The Hierarch is dead. His reactor's cage is open: break the core. | rewrite | The Hierarch is dead and the reactor's cage is open. Break the core. It will not take the planet with it. I checked. | Brisk instruction, then dry reassurance. | A quiet nod to the old Hive reactor, without naming a home campaign. One-time joke shape. |
| kill.hive_queen | (directive.brood) | keep (covered by directive.brood) | (directive.brood) | (none) | One line for the finale, so it lands once. |

## 5. Special objectives, counters and progress

| Trigger id | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| counter.pod | Pod destroyed. {count} of 12. | keep (text, no voice) | Pod destroyed. {count} of 12. | (none) | Eleven repeats: voice would be spam. |
| counter.shelf_pod | Pod destroyed. {count} of 8 on the Shelf. | keep (text, no voice) | Pod destroyed. {count} of 8 on the Shelf. | (none) | As above. |
| objective.tents (Ashgate tent 1-3 of 4) | narration only ("You put the brood tent to the torch...") | keep (narration only) | (none) | (none) | The narration works; the Raze line follows. |
| objective.creep_beacon_lit | The Lantern reaches into the pylon. The beacon wakes: a second gate on the web. | rewrite (voiced, first person) | There. The beacon is awake: a second gate on the web. Fewer long walks through the Creepmire. | Small satisfaction on "There". | The Lantern does this itself, so it should say it. |
| objective.creep_beacon_refused | Living creep chokes the pylon. Burn it away first. | keep (text, no voice) | Living creep chokes the pylon. Burn it away first. | (none) | Already terse and in voice. It can repeat on every click. |
| objective.relay | The Lantern wakes the relay. +5 {stat} (permanent). | rewrite (voiced line, then the stat as its own text) | The relay is awake. It found your weakest point and improved it. It did not have to look far. | Dry, a hint of teasing. | It gives +5 to the lowest stat. The numbers go to a second, unvoiced status line: "+5 {stat} (permanent)." |
| objective.lectern (D05, implants learned) | narration only | new (after the narration) | Ancient grafts. The hive collected them, as it collects everything. Wear them better than it did. | Serious, a touch protective. | H-91: the Lantern teaches nothing. It comments on its makers' work. |
| implant.lectern_new, implant.lectern_none | narration | keep (narration) | (none) | (none) | Repeats. |
| objective.vault (Vharakesh, Archive spire vault opened) | narration only (implant.vault) | keep (narration only) | (none) | (none) | directive.ruins already speaks for it. |
| objective.d05_pyres (1-4, Pyre Gate, High Pyre's ward) | narration only | keep (narration only) | (none) | (none) | Mechanics text the player needs. A voice on each pyre would be spam. |
| objective.d06_ganglia (1-4) | narration only | keep (narration only) | (none) | (none) | As above. The Gullet line comes at the Maw's death. |
| objective.d08_columns (1-4) | narration only | keep (narration only) | (none) | (none) | As above. |
| objective.d11_horns (1-4), Gatekeeper appears | narration only | keep (narration only) | (none) | (none) | The Gatekeeper's arrival narration is strong. Adding the Lantern there would step on it. |
| objective.d12_doors_lords (bolts, each lord rises) | narration + two boss quotes | keep (narration and quotes) | (none) | (none) | The lords' own voices belong there. The Lantern answers at each death. |
| objective.d13_conduits (1-4), Hierarch falters | narration only | keep (narration only) | (none) | (none) | Mechanics. |
| objective.d14_hearts_sacs (root hearts 1-2, egg sacs 1-4, Queen phases) | narration only | keep (narration only) | (none) | (none) | The finale fight should not have a commentator. |
| objective.brood_hearts (Hornholt heart/spire 1-5 of 6) | narration only | keep (narration only) | (none) | (none) | Counter text. |
| objective.hornholt_muster | Hornholt is mustering. Every defender of the hive city stands to arms. | rewrite (voiced) | Hornholt has mustered. Every defender it has is on the walls. In its way, it is a compliment. | Grave, then dry. | A big shift in the world deserves a voice. Plays on the next Vharakesh load, alone, so it does not overlap. |
| objective.hornholt_counter | Hornholt: {defenders} defenders, {spires} spires left. | keep (text, no voice) | Hornholt: {defenders} defenders, {spires} spires left. | (none) | It changes with every kill. |
| objective.hornholt_radar | The Lantern marks the last of Hornholt's defenders for you. | rewrite (voiced, first person) | Hornholt is nearly empty. I have marked the last of them. They are not hiding well. | Calm, a little contemptuous. | It speaks in the third person about itself; the Lantern does this, so it says it. |
| implant.suffix_alone | Implant: {item}. | keep (text) | Implant: {item}. | (none) | A UI tag. Shown as its own status line after the voice (notes). |
| implant.suffix | {line} (Implant: {item}.) | rewrite (split) | (spoken line alone; then "Implant: {item}." as the next status line) | (none) | The subtitle must be the exact spoken words, so the tag cannot stay in it. |
| implant.drop | Cut from the {monster}: {implant}. | keep (text, no voice) | Cut from the {monster}: {implant}. | (none) | Random and frequent. |

## 6. Dialogue (followers panel, no voice)

| Trigger id | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| dialog.greeting | The Lantern hums. "Directives stand. Ask." | rewrite | The Lantern hums. "You have questions. I have Directives. Some of them overlap." | (text) | Seen on every click. Dry, not a punchline. |
| dialog.topic_50001_offworld | The Lantern dims. "Directives are issued on Hesper." | keep | The Lantern dims. "Directives are issued on Hesper." | (text) | Rarely seen now that it leaves on departure. It already works. |
| dialog.topic_50002_offworld | The Lantern dims. "Planet status is read on Hesper." | keep | (as is) | (text) | As above. |
| dialog.topic_50003_offworld | A second signal answers on the web. It is too faint to follow. | keep | (as is) | (text) | Fine. |
| dialog.topic_50004_offworld | The Lantern dims. "Grafts are read on Hesper." | keep | (as is) | (text) | Fine. |
| dialog.topic_50005_offworld | The Lantern dims. "The Crown is read on Hesper." | keep | (as is) | (text) | Fine. |
| dialog.directives_done | Every Directive on this world is complete. | rewrite | Every Directive on this world is complete. For once, I am out of instructions. | (text) | A small character beat after the finale. |
| dialog.directives_list | Open Directives. / {list} | keep | (as is) | (text) | A functional header. |
| dialog.status_purged / status_pods / status_none | {region}: purged / infested (...) | keep | (as is) | (text) | Data readout; the Lantern reads its sensors. |
| dialog.status_cleansed | Hesper: cleansed. | keep | (as is) | (text) | The flat readout is the dry joke after all that. |
| dialog.status_infested | Hesper: infested. | keep | (as is) | (text) | Fine. |
| dialog.signal_open | A second signal answers on the web. It is too faint to follow while this hive lives. | keep | (as is) | (text) | Already in voice, and gives a reason. |
| dialog.signal_cleansed | The second signal is clear now: a frozen moon, further out on the web. | rewrite | The second signal is clear now: a frozen moon, further out on the web. After Hesper, you may welcome the cold. | (text) | A gentle turn. It promises no travel (H-79 e). |
| dialog.implants_none | You carry no grafts I can read. The Archive of the Eaten keeps that knowledge. | keep | (as is) | (text) | Fine. Check "Archive of the Eaten" against the D05 room name (notes). |
| dialog.implants_level | No one teaches grafts. They grow with your skill, up to level 50, and with the blood they see: after enough kills each one evolves. (Implants {level}.) | keep | (as is) | (text) | Rules text in a menu. "The blood they see" already has the tone. |
| dialog.crown_down / crown_holds / crown_hornholt_ash / crown_gate_shut / crown_gate_open / crown_brood / crown_descent / crown_vault | (status lines) | keep | (as is) | (text) | Terse readouts that work. "Hornholt is ash." is good as it is. |

## 7. Directive hints (Directives topic, text)

All 26 kept as they are, except one:

| Trigger id | Current text | Verdict | Your line | Why |
|---|---|---|---|---|
| hint.beachhead | The Gate Mesa, where the party landed. | rewrite | The Gate Mesa, where you landed. | The Lantern talks to the party, not about them. |
| hint.crucible, kennels, derelict, ward1, pods, raze, clutch, gullet, ward2, tyrant, ashjaw, gapfort, guns, shelf_pods, ruins, forge, matriarch, ward3, crown, gate, court, hornholt, ship, brood, vreth | (as in the inventory) | keep | (as is) | Plain and useful; a menu should not joke. |

Non-Lantern UI lines `web.locked_hint`, `web.open_hint` and `web.signal_message` stay as they are.

## Counts

- **Kept: 54.** 6 status/counter texts (the two pod counters, creep refused, the Hornholt counter, the implant tag,
  the implant drop), 22 dialogue texts, 25 hints, and the Hive Queen kill, which directive.brood covers.
- **Rewritten: 45.** All 22 voiced lines; 14 of the 15 text-only completion and kill lines; 5 status lines (the
  creep beacon, the relay, the Hornholt muster and radar now voiced, and the implant tag split off); 3 dialogue
  texts; 1 hint.
- **New: 22 triggers (24 clips).** 14 dungeon entries, Vharg, the Swollen, the lectern, the return (3 variants), the
  cleansed return, leaving and cleansed leaving, and the cleansed sky.
- **Cut: 1.** kill.xith's spoken line, which moves into directive.court.
- **Not given a Lantern line on purpose:** the 12 mechanics and counter events in section 5 keep their narration.
- **To record:** 22 remakes, 14 newly voiced text lines, 4 voiced status lines and 24 new clips, so 64 clips. That is
  about 2 000 credits at 31 a line.

## My top 5

1. directive.brood: "The Queen is dead and the hive is silent. I have nothing left to report. I find I do not mind."
2. arrival.hesper: "Lantern online. This is Hesper, a Kreegan hive. I am the only thing here that is glad to see you."
3. enter.d09: "Hellwyrm Roost. Something enormous is breathing below. I would suggest quiet, but I have met you."
4. enter.d03: "The Derelict. It was one of ours. The hive is eating it slowly. The armoury is forward, past the junction."
5. objective.cleansed_sky: "Look up. The sky has a colour again. I had no record of which one."

## Alternatives for the lines I am least sure of

- web.first_open: (a) "Gate network online. Most of the web is broken. The thread that held leads to a Kreegan hive." (b) "Gate network online. One thread is live. It leads to Hesper, which I would not call a destination."
- arrival.hesper: (a) "Lantern online. Welcome to Hesper. Everything else on this world is Kreegan, and it will be less polite." (b) "Lantern online. This world is a Kreegan hive. You are the first visitors it has not eaten. Yet."
- enter.d05: (a) "The Hall of Sins. Four cold pyres in the chapels open the altar stair. Lighting fires for the Kreegan. Yes, really." (b) "The Hall of Sins. Light its four pyres to open the altar stair. You are good at setting fires; it was bound to help."
- directive.crown: (a) "That was the last ward. The Crown's shield is coming down, and every Kreegan in Hornholt felt it fall." (b) "That was the last ward. The shield is falling. Hornholt is waking up to meet you, which is what we wanted."
- kill.the_swollen: (a) "The Swollen is gone. Not far. Mostly onto you." (b) "The Swollen has burst. I will not describe where."

## Technical notes

### Cinder Reach leftovers

- `hh_lantern_pods.wav` (60107) and `hh_lantern_ashjaw.wav` (60108) speak "Cinder Reach". Both are rewritten above, so
  the new takes fix them.
- Player-facing: the exit events in `hh_d01.lua:24`, `hh_d02.lua:51` and `hh_d05.lua:52` are named "Cinder Reach"
  (the hover text on the way out) and lead to `hh_kreegfall.odm`. Fix in each map's `gen.py` (exit label
  "Kreegfall").
- Internal only, harmless: `hesper_data.lua` `map_names.cinder`, the frozen map's meteor table in `hesper_common.lua`,
  the `hh_cinder` rows in `map_stats.txt` and `bolster_maps.txt`, the region key `cinder` and the QBit name
  `cinder_purged`, and the 3 `map.cinder.*` narrations (the retired map is unreachable). The `hesper_common.lua:22`
  comment ("Cinder Reach pods ... 0-10") is stale, and `devdocs/hesper/README.md` still says slice 1 has Cinder Reach.

### Overlaps

- **Boss-death narration on the 2 s map timer (13 bosses).** The rewritten Lantern lines now carry that narration's
  facts (hoard open, vault open, thrones left, Pylorus, Tail Vault, reliquary, Grounding Rod, reactor cage). Remove
  the death `StatusText` from those 13 maps' `gen.py` events. If a map must keep one, it should fire before the
  Lantern line, never after it.
- **Last Ward Heart (two Directives in one event).** When a ward's completion also completes Break the Crown, set the
  ward's done bit and pay it, but play only the Crown line ("That was the last ward..."). Remove the map statuses that
  replace it ("Ward III is broken...", `hh_d10.lua:294`; "Ward II is broken...", `hh_d07.lua:241`; the D10 "egg
  clusters" status at hh_d10.lua:292 per the inventory), or show them before the Lantern line.
- **Ward I, II and III cinematics hide the HUD.** Play the ward's Lantern line from the cinematic's done event (the
  `evt.PlayCinematic(id, doneEvent)` slot), not in the event that starts it.
- **Xith and Depose the Court.** One line (directive.court). kill.xith keeps its row and once-bit, with no spoken line.
- **Implant tags and the relay's stat.** The subtitle must be the spoken words. Add a small "after" text to
  `Hesper.say` (shown when the line's hold time ends, on the existing one-second clock, event 64110) for
  "Implant: {item}." and "+5 {stat} (permanent)."
- **Dungeon first entries.** Guard each with a QBit (once per game, not a map variable). On that first entry, play the
  Lantern line instead of the map's arrival narration; the lines above carry what the narration said. After a refill,
  either nothing or the narration (the map-variable guard) can play; the Lantern stays silent.
- **The Swollen and the lectern.** Both follow a narration line in the same event. Delay the Lantern line by the
  narration's reading time (the same "after" mechanism), or drop the narration.
- **Return to Hesper.** Needs a "left Hesper" flag set in on_leave 64103 and cleared by arrive(). The leaving lines
  need a check that a status line and a clip still show during the map transition; if not, cut them.
- **New once-bits.** Vharg, the Swollen, the return flag and the 14 entry guards need QBits in 120000-120999 (none are
  reserved yet).

### Volume channel

- `Hesper.say` plays clips in the Ui group on the sound-effects volume. Only the Web greeting uses the voice
  (Speech) volume. Every Lantern clip should play on Speech, so a player who turns down effects still hears the
  companion, and one slider controls all of it. Narration has no clip, so this affects Lantern lines only.
- Nothing ducks or queues. With one Lantern line per event (the rules above), two clips no longer overlap.

### Recording

- The dry turns depend on the pause before the last sentence. River at stability 0.85 reads evenly. Try 0.65-0.75
  on a test batch of 4-5 lines (directive.brood, enter.d09, arrival.hesper, kill.hierarch) before the full run, and
  keep the ring-mod treatment light enough that "I find I do not mind" stays warm.
- About 64 clips at about 31 credits each is about 2 000 credits; the world budget has about 25 000 left.
