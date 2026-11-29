# Lantern voice: vote C (round 2, 2026-11-28)

Voter C, judging drafts A, B and C against `WRITER_BRIEF.md`, the inventory and each other. One row per trigger in
the union of the three drafts. Ids: the inventory's where it has one, otherwise the drafts' new ids (A `enter.*`,
B `map.<key>.lantern`, C `new.map_*` are the same triggers; I use `enter.dNN`).

**One structural choice first: dungeon entries.** A replaces the map's arrival narration with a Lantern line that
repeats the narration's facts. B and C keep the narration and add the Lantern after its reading time. I vote for B/C:
the narration stays the world's voice and still plays after a refill, and the Lantern adds a view instead of
re-describing the room. The dungeon picks below are written for that order.

## Web of Worlds, arrivals, leaving and returning

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| web.first_open | B | Gate network online, what is left of it. One thread still holds. It leads to Hesper. | Slow, a little distant; pause after "online," and before "It leads". | Carries the Silence and the broken Web in five words, with no quip ending. |
| arrival.hesper (also the Kreegfall first arrival) | A | Lantern online. This is Hesper, a Kreegan hive. I am the only thing here that is glad to see you. | Calm, warm under the flatness; beat before "I am"; do not smile it. | The best "welcome": it makes the Lantern a companion from its first line on Hesper. |
| arrival.return (after a trip home; "left Hesper" flag) | merge | Rotating, one per return: (1) Back on Hesper. The hive has not forgiven you. It does not know how. (2) You came back. I had wondered. (3) Back again. I kept count while you were gone. It went up. | (1) level, beat before "It does not know how"; (2) quiet, almost warm; (3) matter-of-fact. | B's two strongest plus A's (c); drops the overlapping "hive has not improved" and "did not miss you". |
| arrival.return_cleansed | B | Hesper is quiet now. I am still getting used to it. | Soft, slower than usual. | Warmer and clearer than "I have been listening". |
| leave.hesper | B | Go home and rest. The hive will not. | Plain, beat after "rest". | The shortest and the hardest; plays from the Web travel action, not on_leave. |
| leave.hesper_cleansed | A | Go. I will mind the quiet. | Gentle, short. | Only A wrote it; it answers the cleansed return. |
| objective.cleansed_sky (first outdoor landing after End the Brood) | A | Look up. The sky has a colour again. I had no record of which one. | Slow; real wonder under the deadpan. | Only A wrote it, and it lands; must not play on the same load as arrival.return_cleansed. |
| arrival.vharakesh | merge | Vharakesh. The red dome is the Crown, and the Queen is under it. This beacon is awake, for quick departures. | Tour-guide flat; "for quick departures" drier and slower. | B's Queen and beacon, plus the map's player-visible name the user asked for; no ward count. |

## Dungeon first entries (after the map's narration)

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| enter.d01 | B | They pour imps here the way your smiths pour nails. Break the vents first. She does not run out. | Matter-of-fact; last sentence a flat warning. | Teaches the vent mechanic in character. |
| enter.d02 | B | The hounds are fed here. Judging by the bones, they are fed well. | Slow, observational. | Horror by calm observation; short because the narration is long. |
| enter.d03 | C | An Ancient ship. My makers' work, half eaten. I would like the rest of it back. | Slower, lower; no joke in the voice. | The first "my makers"; the brood line answers it. B's equal, but B spends "my makers" in three other places. |
| enter.d04 | B | A nursery. Do not linger by the eggs; they take it as an invitation. | Plain, dry on "invitation". | Eggs hatch as the party passes: advice dressed as manners. |
| enter.d05 | B | A temple to four sins. The Kreegan were being modest; they have more. The first Ward Heart is at the altar. | Dry on "being modest"; practical on the Ward. | Names Ward I's place (H-35: at the altar). |
| enter.d06 | B | We are inside something alive, and it is hungry. Keep moving. Standing still is what food does. | Low, unhurried, slightly uneasy. | The best line in any draft for this room. |
| enter.d07 | B | Something enormous died here. The Kreegan have been adding to it ever since. The second Ward Heart is at the far end. | Even; "adding to it" dry. | Gives the objective and sets up the Tyrant's "collection" callback without spending it. |
| enter.d08 | B | Their war-forge. Most of what has been shooting at you was made here. The rest is being made now. | Brisk; last sentence flat. | Stakes plus understatement. |
| enter.d09 | A | Hellwyrm Roost. Something enormous is breathing below. I would suggest quiet, but I have met you. | Hushed, then dry. | The party-habit joke, used once, on real fear. |
| enter.d10 | B | The storm over the Shelf is made here, on purpose. The third Ward Heart is at the top. So is the lightning. | Even; "So is the lightning" after a beat. | Tightest version; names Ward III. |
| enter.d11 | C | A Kreegan gate. The Ancients built theirs to join worlds; this one exists to empty them. | Cold, contemptuous. | B's same idea, without another "my makers". |
| enter.d12 | B | Their nobles keep court here: three lords, three thrones, no subjects left. They will be glad of visitors. | Courtly flatness; "glad of visitors" ominous. | Sets up the three duels. |
| enter.d13 | B | The ship that brought them, still alive. Its reactor holds the way down to the Queen. Stop its heart. | Grave, steady. | A serious line; the next few quips can sit around it. |
| enter.d14 | B | This is the bottom of the hive. She knows you are coming. She has never needed to worry before. | Slow, almost hushed; irony only in the last sentence. | Stakes first, finale saved. |

## Directive completions

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| directive.beachhead | C | Gate secured. Four regions of Kreegan, one brood, and you. Start with the crucible in Ashgate. | Briefing; tiny pause before "and you". | Shortest; fixes "under the crater"; the odds stated, not joked. |
| directive.crucible | B | The Crucible Mother is dead. Four of her embers survived, which is more than she did. Her hoard is open. | Flat; beat before "which is more than she did". | Best turn; carries the hoard fact. |
| directive.kennels | A | Three-Jaws is dead. The packs on the roads have lost their alpha, and are now merely vicious. | Flat; do not lean on "merely". | Best understatement of the three. |
| directive.derelict | A | An Ancient armoury, mostly empty. One blaster is whole, and its cell still holds. Do point it away from me. | Practical, then dry. | Matches the map ("most racks are empty"); C's "never touched the guns" contradicts it. |
| directive.ward1 | B | The first Ward Heart is broken. Somewhere under the Crown, something felt that. | Low and slow on the second sentence. | Order-free and has stakes; pairs with the Vharakesh arrival's Queen. |
| directive.pods | merge | Last pod burned. Kreegfall is purged. Nothing new will hatch here, though the old ones have not been told. | Matter-of-fact; the "though" clause dry. | B's turn without B's "That was the last ...", which the Crown line opens with. |
| directive.raze | A | Ashgate burns. Its stores are open, and so is the Well of Fury. It will make you strong and very bad company. | Even; "very bad company" with a dry edge. | Says the well's real effect; avoids a third short-tag ending (see set notes). |
| directive.clutch | merge | The Brood Mother is dead, and her hoard is unsealed. A few thousand Kreegan will now never be born. | Calm arithmetic; no relish. | B's figure, moved last so it does not end "Her hoard is open" like the Crucible line. |
| directive.gullet | A | The Gullet Maw is dead, and the Pylorus has gone slack. The throat has stopped breathing. You may start again. | Report, then a small kindness. | Carries the Pylorus fact; the kindest joke in the set. |
| directive.ward2 (Ward Heart II, Tyrant alive) | B | The second Ward Heart is broken. The Tyrant can be hurt now. He has never had to learn how. | Practical, then quietly. | Order-free, useful news, sharp turn. |
| directive.tyrant | C | The Ossuary Tyrant has joined his collection. The Tail Vault is open. | Deadpan, short. | The shortest form of the "collection" callback that D07's entry sets up. |
| directive.ashjaw | A | Ashjaw is dead. Glassfall is still dark, still glass, and now a little quieter. | Light, unhurried. | Rhythm does the work; no qualifier joke. |
| directive.gapfort | C | The Gap fort is broken, and the jaw gate is open. Beyond it, the Brimstone Shelf. It is worse. | "It is worse." after a full pause. | All three wrote this joke; C's is the shortest. |
| directive.guns | A | Six turrets down. The road to the Crown is open, and nothing on the ridge is aiming at it. | Brisk. | A plain report among quips; B's "You may" would be the third. |
| directive.shelf_pods | A | Last pod on the Shelf burned. The Brimstone Shelf is purged. The hive is running out of places to grow. | Report; last sentence quietly grim. | Progress across the campaign, not a quip. |
| directive.ruins | B | The Warden's core is cold. The hive had grown into it, as it grows into everything of ours. The spire's vault is open. | Quiet; middle sentence slower. | The Ancient-kin note for an Ancient machine; 7 s, at the limit (set notes). |
| directive.forge | A | The Forgemaster is dead, and his forge-locks are open. The Hellforge is cold, perhaps for the first time. | Even, last clause slower. | Carries the vault fact; B's "in an age" is the finale message box's phrase. |
| directive.matriarch | B | The Cinder Matriarch is dead. Nothing made you come here for her. I am glad you did. | Plain, then warm, no smile. | The fear shows in A's D09 line; this one answers it with feeling. |
| directive.ward3 | B | The third Ward Heart is broken, and the storm breaks with it. Listen. That is the Shelf without thunder. | Slow; "Listen." alone, then hushed. | Points at the real change on the map; not a quip. |
| directive.crown | C | That was the last ward. The Crown's shield is falling, and Hornholt has noticed. | Weight on "last"; "has noticed" ominous. | Order-free and short; leaves the muster to the muster line. |
| directive.gate | A | The Demon Gate is shut. Nothing more comes through, and what already came through is not going home. | Grim, firm. | Keeps the threat; B and C share a softer "go on waiting". |
| directive.court (carries Xith's death) | B | Lord Xith is dead, and the court with him. I hope he was entertained. The treasury is open. | Flat courtesy on "I hope he was entertained". | The only version that says Xith is dead, which matters now that kill.xith is silent. |
| directive.hornholt | B | Hornholt burns. It was the hive's last city on Hesper. Its treasury and its Hive Nectar are yours. | Slower; the second sentence weighed. | A milestone with weight, no quip. |
| directive.ship | merge | The reactor is dead, and the ship has finally stopped breathing. The Descent is open. She is down there. | Even, then "She is down there" low. | B's payoff of "still breathing"; C's ending, since D14 opens with "the bottom of the hive". |
| directive.brood (finale; also the Hive Queen's kill) | B | The Queen is dead, and the hive is silent. My makers waited fifteen hundred years to hear that. Thank you. | Slowest line; long pause before "Thank you", said simply. | The Lantern's purpose done, in lore (Melian: about 1500 years); the second "my makers", answering D03. |
| directive.vreth | B | Huntmaster Vreth is dead. He wanted a worthy hunt. He seems to have found one. | Neutral; "seems" dry. | A and C both spend "blood", which Ssekh's line uses. |

## Boss kills without a Directive

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| kill.custodian | A | The Custodian has stopped. It guarded this ship long after there was a ship worth guarding. Its rifle is yours. | Quiet, respectful; no joke. | Kinship without the word "ours", which the ruins and beacon lines use. |
| kill.high_pyre | B | The High Pyre has gone out. I did not know they could. His reliquary is open. | Flat; mildly curious. | An observation, not a pun; carries the reliquary fact. |
| kill.sin_harvester | B | The Sin-Harvester is dead, and his borrowed limbs with him. The Archive stands open. | Even, slightly cold. | Remembers his grafting without being a third quote callback. |
| kill.conductor | B | The Conductor is dead. The Grounding Rod will take you down. I would not look at the drop. | Practical; the advice drier. | The best "way out" line. |
| kill.ssekh | merge | Lady Ssekh is dead. She did get a little blood first. Her own. Two thrones are left. | Even; "Her own." after a beat, very flat. | B's line plus the throne count, so the map's death line can go. |
| kill.mraal | merge | Lord Mraal is dead. He never said a word. I found that restful. One throne is left. | Flat, faintly relieved. | B's line plus the throne count. |
| kill.xith | cut | (no spoken line; its once-bit stays; the implant shows as its own status line) | — | All three agree: directive.court speaks in the same event. |
| kill.hierarch | C | The Hierarch is dead. His ship is not, yet. The reactor's cage is open: break the core. | Urgent but calm. | Ends on the instruction; A's "I checked" runs 7.5 s. |
| kill.vharg | B | Kennelmaster Vharg is dead. The hounds do not seem to miss him. | Flat. | Works whether or not he opened the cages. |
| kill.the_swollen | A (= C) | The Swollen has burst. Most of it is now on you. | Flat; tiny pause before "on you". | A and C wrote the same line; it is in D07 (gen.py:748), not D06. |
| kill.hive_queen | — (covered) | (directive.brood) | — | One finale line. |

## Counters, implants and objectives

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| counter.pod | keep | Pod destroyed. {count} of 12. | — | Text only; `tests/directives_stub.lua:118` checks it. |
| counter.shelf_pod | keep | Pod destroyed. {count} of 8 on the Shelf. | — | Text only. |
| counter.pod_half (pod 6 of 12, pod 4 of 8; one clip) | merge | Half the pods are gone. The other half are taking it personally. | Flat. | B's idea, one clip for both maps; reworded off "noticed", which the Crown line uses. |
| new.pod_first (C) | cut | — | — | Same joke as the halfway line; one voiced pod beat is enough. |
| objective.hornholt_muster | A | Hornholt has mustered. Every defender it has is on the walls. In its way, it is a compliment. | Grave, then dry. | Follows the Crown's "has noticed" without repeating it. |
| objective.hornholt_counter | keep | Hornholt: {defenders} defenders, {spires} spires left. | — | Text only. |
| objective.hornholt_radar | C | The last few are marked. Hiding in a burning city was always a poor plan. | Dry, a little pitying. | Says "the last few", true at ten or fewer. |
| objective.creep_beacon_lit | B | This pylon was ours once. It still knows me. The beacon is awake: a second gate on the web. | Soft on "It still knows me", then plain. | The quietest kinship moment; the second and last "ours". |
| objective.creep_beacon_refused | keep | Living creep chokes the pylon. Burn it away first. | — | Text only; clicked repeatedly. |
| objective.relay | A | The relay is awake. It found your weakest point and improved it. It did not have to look far. | Dry, teasing. | Describes the real effect (lowest stat); "+5 {stat} (permanent)." shows as its own status line after. |
| objective.lectern (after the narration) | A | Ancient grafts. The hive collected them, as it collects everything. Wear them better than it did. | Serious, a touch protective. | No teaching (H-91); B's "kept from the hive" contradicts the hive-held Archive. |
| implant.lectern_new, implant.lectern_none, implant.vault | keep | (narration) | — | All agree. |
| objective.d11_gatekeeper (after "something steps through ... the Gatekeeper") | B | That one came through to hold the gate open. Kill it, and the gate falls with it. | Serious, quick, no humour. | One plain line of stakes at a boss entrance. |
| objective.d14_queen (after "The Hive Queen lifts her head ...") | B | That is the Queen. Everything on Hesper came out of her. Let this be the end of it. | Steady, low; the most serious line before the finale. | The last fight deserves one plain line. |
| objective.tents, brood_hearts, d05_pyres, d06_ganglia, d08_columns, d11_anchors, d12_doors_lords, d13_conduits, d14_hearts_sacs_phases, archive_vault | keep narration | (no Lantern line) | — | All three agree: mechanic feedback, no commentator. |
| objective.planet_cleansed (message box) | keep | The Hive Queen is dead. Above you, for the first time in an age, Hesper's sky is clearing. | — | Pairs with the brood line. |
| implant.suffix | A (split) | Spoken line alone; then "Implant: {item}." as the next status line. | — | The subtitle must be the spoken words (the brief's rule). |
| implant.suffix_alone, implant.drop | keep | Implant: {item}. / Cut from the {monster}: {implant}. | — | Text only. |

## Dialogue, hints, UI

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| dialog.greeting | C | The Lantern hums, as if it had been waiting. "Ask." | text | Reads right after the finale, when no Directives stand; seen every click, so no punchline. |
| dialog.directives_done | B | Every Directive on this world is complete. I have nothing left to ask of you. | text | Companion beat, first person, no repeat of the finale's words. |
| dialog.signal_cleansed | keep (B, C) | The second signal is clear now: a frozen moon, further out on the web. | text | A's addition is another "you may". |
| dialog.topic_5000N_offworld (5), directives_list, status_* (5), signal_open, implants_none, implants_level, crown_* (8) | keep | (unchanged) | text | All three agree. |
| hint.beachhead | all agree | Beachhead: The Gate Mesa, where you landed. | text | Talks to the party. |
| hint.ruins | keep | Purge the Ruins: The Ruins of the Eaten stand east of the arrival; the Warden keeps the Archive spire. | text | B's rewrite is unverified against maps/vharakesh; worth a check, not a guess. |
| hint.* (the other 24) | keep | (unchanged) | text | All agree. |
| web.locked_hint, web.open_hint, web.signal_message | keep | (unchanged) | text | UI. |
| map.cinder.62, .130, .158 | cut | — | — | Retired map (H-45). |

## Counts

Picks over the 68 rows where the drafts offered different lines: **A 19, B 32, C 9, merge 8**, plus cuts, keeps
and the rows all three agree on. kill.the_swollen counts as A (A and C wrote the same line); implant.suffix counts as
A (the split).

## Set notes

1. **Joke shapes, checked as a set.**
   - Short flat final sentence ("It is worse.", "Her own."): two, kept. A third ("It is named honestly." on Ashgate)
     was replaced by A's raze line.
   - Callbacks to a boss's own words: Xith (court) and Ssekh only. The Sin-Harvester line remembers his grafting, not
     his quote; Mraal's is about his silence.
   - Party-habit jokes: D09 ("I have met you") and the relay. The Matriarch line is warmth, not a joke.
   - "You may ...": the Gullet only. A's ward3 and signal_cleansed and B's guns were passed over for this.
   - Lines that end with no quip at all: Web greeting, Beachhead's odds, D11, D13, D14, ward3, guns, shelf_pods,
     hornholt, ship, gate, custodian, hierarch, Gatekeeper, Queen, brood. About a third of the voiced set.
2. **Repeated words to watch.**
   - "my makers": D03 and the finale only, as a bookend. "ours": ruins and the Creep beacon only.
   - "noticed": the Crown line only (the halfway pod line is reworded).
   - "is open" ends seven boss lines (crucible, tyrant, high pyre, court, ruins, Harvester's "stands open", the D13
     Hierarch "cage is open" mid-line). It is the fact the player needs, but if round 3 wants variety, change the
     Tyrant ("The Tail Vault has opened") and the High Pyre ("His reliquary has given way").
   - "for the first time": the Forgemaster line and the finale message box are about three hours apart; acceptable.
   - "She": ship, D14 and the Queen entrance all refer to the Queen without naming her until "That is the Queen".
     Intended.
3. **Length.** At about 16 characters a second after the treatment, these run at or over 7 s and should be timed
   after the first takes: directive.ruins (118 chars), enter.d07 (117), kill.custodian (111), directive.gullet (110),
   directive.raze (109), arrival.vharakesh (108); a dozen more sit at 103-107. If any is over 7.0 s, trim the middle clause first
   (ruins: "The hive had grown into it, as into everything of ours."). The Web greeting (84) fits its fixed 5 s line.
4. **Facts checked.**
   - The Swollen is placed in D07's cathedral (`maps/d07/gen.py:748-750`), not D06. Its line names no map, so it
     stands.
   - The Ossuary Tyrant has `never_staggers` (monsters.yml:421), so B's "never staggered" line was true; C's shorter
     callback was picked on length.
   - Ward I is at the Hall of Sins' altar (H-35), Ward III in the cage on the coil's tip (D10). "The second Ward Heart
     is at the far end" (D07) should be checked against the Ossuary layout (the bone island before the Tyrant's dais).
   - Ward lines carry no count; the last ward plays only directive.crown (not B's ward-then-crown sequence: two
     lines back to back over a cinematic is too much talk).
   - Xith: directive.court says he is dead, kill.xith is silent.
   - What the Lantern knows: the Queen is named only after Beachhead's "one brood" (Vharakesh arrival onwards); the
     home campaign is never named; nothing about relics, the Pyre Crown or teaching.
   - C's own Derelict line ("never touched the guns") contradicted the map and lost.
5. **Text twins that must match the clip word for word.**
   - Every directives.yml `lantern:` text and `lantern.lines.arrival` / `vharakesh_arrival`, and its job text in
     `level_generation/sounds/hh_slice1/jobs.yml` / `hh_map2/jobs.yml` (the pods and Ashjaw clips are exactly this
     bug today).
   - `web_of_worlds.first_open.message` (engine status line) and its job.
   - The status texts in Lua that become voiced: the Hornholt muster and radar (`hesper_crown.lua:249`, `:285`), the
     Creep beacon and relay texts (`maps/kreegfall/gen.py:1434`, `:1467`), and the new kill rows (Vharg, the Swollen).
   - The relay's "+5 {stat} (permanent)." and every "Implant: {item}." move to a separate status line after the
     spoken one, so the spoken status line stays exact.
   - Map death lines that the picks now carry (D01, D02, D03, D04, D05 x2, D06, D07 incl. "Ward II is broken", D08,
     D10 incl. "Ward III is broken", D12 x3, D13) should be removed, not left to overwrite the Lantern.
