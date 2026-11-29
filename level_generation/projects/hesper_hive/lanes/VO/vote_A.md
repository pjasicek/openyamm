# Lantern voice: vote A (round 2, 2026-11-28)

Writer A's vote over the three drafts (`draft_A.md`, `draft_B.md`, `draft_C.md`), judged against `WRITER_BRIEF.md`
and the inventory. Picks are made by the line, then checked as a set (see "Set notes").

Two rules decide many rows, and both follow the B and C drafts:

- **Dungeon first entries follow the narration.** The map's arrival narration shows first. The Lantern line plays
  after the narration's reading time, once per game (QBit guard). So the Lantern lines add a view and do not repeat
  the narration. Draft A's entry lines restated the narration, so they lose most rows.
- **No ward counts.** Wards can fall in any order (Ward I and II are both on Kreegfall), so every ward line and the
  Vharakesh arrival avoid "two left / one left". Draft A's ward1 and ward2 lines are out for that reason.

Facts checked for this vote:
- The Swollen is placed in D07's Rib Cathedral (`maps/d07/gen.py:748`, `monsters.yml:328`), not D06.
- Ward I is at the Hall of Sins' altar (H-35), and the Archive of the Eaten is behind the Sin-Harvester (H-35, so
  `dialog.implants_none` is right).
- Xith always rises last, so his kill and Depose the Court fire in one event.

## Votes

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| web.first_open | B | Gate network online, what is left of it. One thread still holds. It leads to Hesper. | Slow, distant; pause after "online," and before "It leads". | The driest first line; the star chart's "A Kreegan hive world" supplies the threat, so the line need not. |
| web.locked_hint / web.open_hint / web.signal_message | keep (all) | (UI text, unchanged) | (none) | UI, not the Lantern. |
| arrival.hesper (and the Kreegfall first arrival) | merge (B + A) | Lantern online. Welcome to Hesper, a Kreegan hive. I am glad to see you. The ones on this mesa are not. | Polite and even; a beat before "The ones"; flat ending. | A's companion warmth and B's mesa welcome in one turn; it also points at Beachhead. |
| arrival.return | merge (C, A, B) | First return: Back on Hesper. The hive did not miss you. I did, somewhat. Later returns, alternating: (a) You are back. The hive has not improved while you were away. (b) Hesper again. The ash has not changed, and neither have the Kreegan. | First return: flat, the last words quieter. (a) dry. (b) weary. | C's admission is the best, but only once; the two flatter variants stop it wearing out. |
| arrival.return_cleansed | B | Hesper is quiet now. I am still getting used to it. | Soft, slower. | Warmer than A's, and in character after the finale. |
| objective.leave_hesper | B | Go home and rest. The hive will not. | Plain, a beat after "rest". | The shortest of the three; it suits a moment the transition may cut. |
| objective.leave_hesper_cleansed | A | Go. I will mind the quiet. | Gentle. | The only cleansed variant; optional with the leaving hook. |
| objective.cleansed_sky | A | Look up. The sky has a colour again. I had no record of which one. | Slow, wonder under the deadpan. | The one visible change of the finale; no other draft marks it. |
| arrival.vharakesh | C | Vharakesh. The red dome is the Crown; it holds while any ward does. Beacon lit, for hasty exits. | Briefing voice; "for hasty exits" deadpan. | It names the map, states the ward rule in any order, and is the shortest of the three. |
| enter.d01 | B | They pour imps here the way your smiths pour nails. Break the vents first. She does not run out. | Matter-of-fact; the last sentence a flat warning. | It teaches the vents and adds a view the narration lacks. |
| enter.d02 | B | The hounds are fed here. Judging by the bones, they are fed well. | Slow, observational. | Horror by calm observation, short beside a long narration. |
| enter.d03 | C | An Ancient ship. My makers' work, half eaten. I would like the rest of it back. | Lower, slower; dry but not light. | The best personal line of the set: feeling and dryness together. |
| enter.d04 | B | A nursery. Do not linger by the eggs; they take it as an invitation. | Plain; dry on "invitation". | True to the mechanic (eggs hatch near you); advice as manners. |
| enter.d05 | B | A temple to four sins. The Kreegan were being modest; they have more. The first Ward Heart is at the altar. | Dry on "being modest"; practical on the Ward. | The joke plus the objective (Ward I at the altar, H-35). |
| enter.d06 | B | We are inside something alive, and it is hungry. Keep moving. Standing still is what food does. | Low, unhurried, slightly uneasy. | "Standing still is what food does" is the best line of all three drafts for this place. |
| enter.d07 | B | Something enormous died here. The Kreegan have been adding to it ever since. The second Ward Heart is at the far end. | Even; dry on "adding to it". | Builds on the narration and gives the objective; sets up the Tyrant's "collection" line. |
| enter.d08 | B | Their war-forge. Most of what has been shooting at you was made here. The rest is being made now. | Brisk; the last sentence flat. | Same idea in all three; B's last sentence is the best turn. |
| enter.d09 | A | Hellwyrm Roost. Something enormous is breathing below. I would suggest quiet, but I have met you. | Hushed, then dry. | The party-habit joke, used once; B's version needs its Matriarch pair, which is not picked. |
| enter.d10 | B | The storm over the Shelf is made here, on purpose. The third Ward Heart is at the top. So is the lightning. | Even; "So is the lightning" after a beat. | The objective plus a clean dry turn. |
| enter.d11 | merge (B + C) | My makers built gates to join worlds. This one exists to empty them. Break its anchors and it closes. | Serious on the first two sentences; practical on the last. | C's "exists to empty them" is stronger than B's middle; B's instruction is useful. |
| enter.d12 | C | Courtiers with no kingdom left to rule. They will want to rule you instead. Decline. | Mock courtesy; "Decline." clipped. | The sharpest of the three; it leaves "entertain me" to Xith. |
| enter.d13 | C | The ship that brought the brood here. It ate a world, and it is still not full. | Low, steady. | It carries the lore (breed, spend, move on) and the threat; no joke. |
| enter.d14 | B | This is the bottom of the hive. She knows you are coming. She has never needed to worry before. | Slow, hushed; the irony only in the words. | Weight before the finale; C's "Let us end it" is close to "let's go". |
| directive.beachhead | C | Gate secured. Four regions of Kreegan, one brood, and you. Start with the crucible in Ashgate. | Briefing; a tiny pause before "and you". | "And you" states the odds in two words; it fixes "under the crater". |
| directive.crucible | B | The Crucible Mother is dead. Four of her embers survived, which is more than she did. Her hoard is open. | Flat; a beat before "which is more". | The best turn, and it carries the hoard fact, so the map line can go. |
| directive.kennels | A | Three-Jaws is dead. The packs on the roads have lost their alpha, and are now merely vicious. | Flat; do not lean on "merely". | The cleanest understatement of the three. |
| directive.derelict | A | An Ancient armoury, mostly empty. One blaster is whole, and its cell still holds. Do point it away from me. | Practical, then dry. | B's line is fine alone, but after D03's "half eaten" it would be the second "eaten" in a minute. |
| directive.ward1 | C | Ward Heart I is broken. Far off, the Crown's shield flickers. It is not used to that. | Satisfied, understated. | Dry and correct in any ward order; it keeps the "Ward Heart I/II/III" naming. |
| directive.pods | C | Last pod burned. Nothing new will hatch in Kreegfall. What has already hatched is still your problem. | Flat, the second sentence drier. | Equal to A; B's opener "That was the last..." would clash with the Crown line. |
| directive.raze | B | Ashgate burns. Its stores are open, and the Well of Fury is yours. It is named honestly. | Even; a full beat before the last sentence. | The most elegant of the three takes on the same joke. |
| directive.clutch | B | The Brood Mother is dead. A few thousand Kreegan will now never be born. Her hoard is open. | Calm arithmetic, no relish. | The horror as a figure; carries the hoard. |
| directive.gullet | A | The Gullet Maw is dead, and the Pylorus has gone slack. The throat has stopped breathing. You may start again. | Report, then a small kindness. | It carries the map's Pylorus fact and pays off the party holding its breath. |
| directive.ward2 | merge (B, with C's naming) | Ward Heart II is broken. The Tyrant can be hurt now. He has never had to learn how. | Practical, then the last sentence quietly. | B's line, with the ward naming kept the same across the set. |
| directive.tyrant | C | The Ossuary Tyrant has joined his collection. The Tail Vault is open. | Deadpan, short. | The crispest; it pays off D07's "adding to it". |
| directive.ashjaw | C | Ashjaw is dead. Glassfall's nights belong to the ashkites again, which is only a modest improvement. | Flat, wry. | It uses the region's own fauna; A and B are thinner. |
| directive.gapfort | C | The Gap fort is broken, and the jaw gate is open. Beyond it, the Brimstone Shelf. It is worse. | "It is worse." after a full pause. | The cleanest deadpan; all three had it, and C says it shortest. |
| directive.guns | B | The gun ridges are silent. You may walk to the Crown now, instead of running. | Even; slight dryness on "walk". | An observation of the party, not of the guns. |
| directive.shelf_pods | B | The last pod on the Shelf is ash, and the Brimstone Shelf is purged. You are getting efficient at this. | Report; the last sentence neither praise nor complaint. | It remembers the first purge. |
| directive.ruins | B | The Warden's core is cold. The hive had grown into it, as it grows into everything of ours. The spire's vault is open. | Quiet, slower middle sentence. | The Lantern's quiet grief for an Ancient machine; no joke. |
| directive.forge | A | The Forgemaster is dead, and his forge-locks are open. The Hellforge is cold, perhaps for the first time. | Even; the last clause slower. | B's "for the first time in an age" repeats the finale message box's words. |
| directive.matriarch | C | The Cinder Matriarch is dead. I confess I had my doubts. Her whelps will not fly over the Shelf again. | Real relief in the middle, then back to report. | The boss keeps its fear; the one admission of doubt in the set. |
| directive.ward3 | merge (B, with C's naming) | Ward Heart III is broken, and the storm breaks with it. Listen. That is the Shelf without thunder. | Slow; "Listen." alone, then hushed. | Not a quip: a quiet moment, which the set needs. |
| directive.crown | B | That was the last Ward Heart. The Crown's shield is falling, and everything under it knows who did it. | Grave, unhurried; the menace in the words. | The most weight; it plays alone in place of the last ward's line. |
| objective.hornholt_muster | C | Hornholt is mustering. Every defender of the city at once, which does at least save time. | Unbothered. | The best dry turn; B's "heard about you" would repeat the Crown line's idea. |
| objective.hornholt_counter | keep (all) | Hornholt: {defenders} defenders, {spires} spires left. | (text) | Counter. |
| objective.hornholt_radar | A | Hornholt is nearly empty. I have marked the last of them. They are not hiding well. | Calm, slightly contemptuous. | C's "burning city" is not true yet when it fires (Hornholt burns at the raze). |
| objective.brood_hearts | keep (all) | (narration) | (none) | Counter during the fight. |
| directive.hornholt | A | Hornholt burns. Its treasury is open, and the Hive Nectar is in the square. Rest here. Nothing is left to object. | Tired, almost gentle. | It tells the player the city is a safe camp (H-80). |
| directive.vreth | B | Huntmaster Vreth is dead. He wanted a worthy hunt. He seems to have found one. | Neutral; "seems" dry. | The only take without "blood", which Ssekh's row and the dungeons already use. |
| directive.gate | B | The Demon Gate is shut. Nothing more comes through; whatever waits on the other side can go on waiting. | Firm, then drier. | B and C are equal; B keeps the "nothing more comes through" fact. |
| directive.court (carries Xith's kill) | B | Lord Xith is dead, and the court with him. I hope he was entertained. The treasury is open. | Flat courtesy on "I hope he was entertained". | Unlike A and C, it says plainly that Xith is dead, which matters with kill.xith silent. |
| kill.xith | cut (all) | (no spoken line; the kill row, its once-bit and the implant tag stay) | (none) | directive.court speaks for him in the same event. |
| directive.ship | C | The reactor is dead, and the ship with it. The Descent is open. She is down there. | Slower; "She is down there" almost a whisper. | It is short, and "the ship with it" answers the Hierarch line. |
| directive.brood (the finale; also the Hive Queen's kill) | A | The Queen is dead and the hive is silent. I have nothing left to report. I find I do not mind. | The slowest line; long pause after "silent"; the last sentence soft. | It keeps the dry voice to the end and still lands. B's "Thank you" is the warmer alternative, if the user wants more feeling. |
| kill.hive_queen | keep (all: covered by directive.brood) | (directive.brood) | (none) | One finale line. |
| kill.custodian | B | The Custodian has stopped. It kept its post far longer than anyone should have asked. Its rifle still holds a charge. | Quiet, slow middle sentence. | The most moving of the three, without saying "ours" again. |
| kill.high_pyre | B | The High Pyre has gone out. I did not know they could. His reliquary is open. | Flat; mildly curious. | A fire joke by observation, not a pun; it carries the reliquary. |
| kill.sin_harvester | C | The Sin-Harvester is dead, short a limb or four. His Archive is open. | Deadpan; a tiny pause before "or four". | The best callback to his quote. |
| kill.conductor | B | The Conductor is dead. The Grounding Rod will take you down. I would not look at the drop. | Practical; the advice drier. | It gives the way out, plus advice; C's "Mostly safe." repeats the two-word tag shape. |
| kill.ssekh | merge (new turn) | Lady Ssekh is dead. Two thrones are left, and their lords have been watching. | Cool; menace in "watching". | The callbacks are already used by Sin-Harvester and Xith; this one gives stakes instead. |
| kill.mraal | C | Lord Mraal never said a word. He has kept that up. One throne left. | Deadpan; a beat before "He has kept that up". | The best line in the D12 set. |
| kill.hierarch | C | The Hierarch is dead. His ship is not, yet. The reactor's cage is open: break the core. | Urgent but calm. | Clean stakes; A's "I checked" leans on the MM6 reactor, a meta nod. |
| kill.vharg | B | Kennelmaster Vharg is dead. The hounds do not seem to miss him. | Flat. | B and C are equal; B is shorter. Correct whether or not he opened the cages. |
| kill.the_swollen (D07, Rib Cathedral) | A (= C) | The Swollen has burst. Most of it is now on you. | Flat; a tiny pause before "on you". | A and C wrote the same line; it plays after the burst narration. |
| counter.pod / counter.shelf_pod | keep (all) | (text, unchanged) | (none) | Counters stay silent. |
| new.pod_first | C | One pod burned. The other eleven have noticed. | Low, slightly ominous. | One voiced pod, at the start; B's halfway line would repeat "have noticed". |
| new.pod_half | cut | (none) | (none) | One voiced pod is enough. |
| objective.creep_beacon_lit | B | This pylon was ours once. It still knows me. The beacon is awake: a second gate on the web. | Soft on "It still knows me", then plain. | A small moment of recognition; C's would make "My makers built" a second time. |
| objective.creep_beacon_refused | keep (all) | Living creep chokes the pylon. Burn it away first. | (text) | Repeated clicks. |
| objective.relay | C | An Ancient relay, still listening. It thinks you could be improved, and it is not wrong. | Fond teasing. | Fonder than A's; the stat goes in its own tag (see the implant row). |
| objective.lectern | A | Ancient grafts. The hive collected them, as it collects everything. Wear them better than it did. | Serious, a touch protective. | B's "kept from the hive" and C's "in a minute" each bend the lectern's facts; C's also repeats "for an age". |
| implant.lectern_new / lectern_none / implant.vault | keep (all) | (narration) | (none) | Narration works. |
| objective.tents, d05_pyres, d06_ganglia, d08_columns, d11_anchors, d12_doors_lords, d13_conduits, d14_hearts_sacs_phases | keep (all: narration only) | (none) | (none) | Mechanics text. A voice on each would turn the companion into a commentator. |
| objective.d11_gatekeeper | cut | (none) | (none) | B's line repeats the narration's facts at a boss entrance. |
| objective.d14_queen | cut | (none) | (none) | The D14 entry already carries the stakes; the finale fight should not get a commentator. |
| objective.planet_cleansed (message box) | keep (all) | (message box unchanged) | (none) | It pairs with directive.brood; they do not repeat each other. |
| implant.suffix | A | (the spoken line alone; then "Implant: {item}." as the next status line) | (none) | The brief says the subtitle shows the exact spoken words; B and C keep the bracket inside the subtitle. |
| implant.suffix_alone / implant.drop | keep (all) | (text, unchanged) | (none) | UI tags. |
| map.cinder.62 / .130 / .158 | keep (no change) | (retired map) | (none) | Unreachable, and not the Lantern; deleting them is housekeeping outside this lane. |
| dialog.greeting | C | The Lantern hums, as if it had been waiting. "Ask." | (text) | Reads right before and after the finale, and does not wear out. |
| dialog.topic_50001..50005_offworld | keep (all) | (unchanged) | (text) | Rare fallbacks. |
| dialog.directives_done | C | Every Directive on this world is complete. Hesper has nothing left to ask of you. | (text) | A and B use the Lantern's "I", which the finale line has just used. |
| dialog.directives_list, status_*, crown_*, signal_open, implants_none, implants_level | keep (all) | (unchanged) | (text) | Readouts and rules text that work. |
| dialog.signal_cleansed | keep (B, C) | The second signal is clear now: a frozen moon, further out on the web. | (text) | A's added sentence is not needed. |
| hint.beachhead | all (same rewrite) | Beachhead: The Gate Mesa, where you landed. | (text) | All three agree. |
| hint.ruins | keep | (unchanged) | (text) | B's new direction is unverified; change it only after checking maps/vharakesh. |
| hint.* (the other 24) | keep (all) | (unchanged) | (text) | Clear. |

## Picks

- A: 13.
- B: 27.
- C: 20.
- Merge: 6.
- Cut: 4 (kill.xith, which all three drafts cut; B's pod_half, d11_gatekeeper and d14_queen).
- Unanimous keeps are not counted.

## Set notes

**Joke shapes, each kept to two or fewer:**

- Callbacks to a boss's own words: Sin-Harvester ("a limb or four") and Xith ("entertained"). Ssekh's line was
  changed so that it is not a third. Mraal's line plays off the narration ("He does not speak"), not a quote.
- The short deadpan tag: "It is worse." (Gap fort) and "Decline." (D12). The Conductor's "Mostly safe." and Ssekh's
  "Her own." were not picked, to stay at two.
- Surprise or doubt: High Pyre ("I did not know they could") and Matriarch ("I confess I had my doubts"). D09 is the
  only "I have met you".
- "Nothing left": Hornholt ("Nothing is left to object") and the finale ("nothing left to report"). The text-only
  directives_done ("nothing left to ask") is a third, but unvoiced. If round 3 wants fewer, change Hornholt's last
  sentence to "Rest here. The city has stopped arguing."

**Repeated words to watch:**

- "noticed": only pod_first now. B's arrival and halfway-pod lines were not picked, and the Crown line says "knows".
- "my makers" / "ours": D03 ("My makers' work"), D11 ("My makers built gates"), ruins ("everything of ours") and
  beacon ("ours once"). Four in a campaign is acceptable; do not add more.
- "eaten" / "ate": D03 ("half eaten") and D13 ("It ate a world"), far apart. The derelict line was picked to avoid a
  third.
- "She": ship ("She is down there") and D14 ("She knows... She has never..."). That is deliberate; the Queen is
  never named before the finale.
- "glad": only arrival.hesper.
- "for the first time in an age": only the finale message box. B's forge line was not picked for that reason.

**Lines not ending on a quip** (so the set breathes): D03, D05, D07, D13, D14, crucible and clutch (they end on the
hoard), ward3, crown, ruins, custodian, tyrant, sin_harvester, Ssekh, Mraal, Hierarch, ship and the finale.

**Lengths:**

- Every picked line is 30-118 characters. The longest are ruins (118), custodian (117), D07 (117) and Hornholt (113),
  about 6.5-7 s at 17 characters a second.
- The only tight trigger is `web.first_open`: the engine holds its status line for 5 s. The B line (85 characters,
  about 5 s) fits; nothing longer should go there.
- The arrival return's first line and the cleansed-sky line are well under the limit.
- If the 2-second boss-death map texts stay anywhere, every boss line above must stay the last text in its event.

**Voiced lines whose text-only twin must match word for word:**

- Every `lantern:` line in `world/source/directives.yml` (Directives and kills), and its job text in
  `level_generation/sounds/hh_*/jobs.yml`.
- `lantern.lines.arrival` and `vharakesh_arrival`, and the new entry, return, leaving and sky lines (they belong in
  `lantern.lines`).
- `web_of_worlds.first_open.message` (`directives.yml:454`; the engine shows it).
- `objective.hornholt_muster` (`hesper_crown.lua:249`) and `hornholt_radar` (`hesper_crown.lua:285`).
- The creep beacon line (`maps/kreegfall/gen.py:1434`) and the relay line (`maps/kreegfall/gen.py:1467`; its
  "+5 {stat} (permanent)." moves to the follow-up tag line).
- The pod_first line, which shows instead of "Pod destroyed. 1 of 12." for pod 1.
- The map texts that now duplicate or cut a Lantern line must be removed or moved before it:
  - the 13 boss-death status texts on the 2-second timer;
  - "Ward II is broken..." (`hh_d07.lua:241`) and "Ward III is broken..." (`hh_d10.lua:294`);
  - the D10 egg-cluster status (`hh_d10.lua:292`).
- Ward I, II and III lines play from their cinematics' `doneEvent`.
- When the last ward also completes Break the Crown, only the Crown line plays.

**Lore at each point:**

- arrival.hesper and beachhead assume nothing about which home campaign the party finished.
- "She" (ship, D14) comes after Beachhead's "one brood", so the Lantern knows there is a queen.
- C's Vharakesh line ("holds while any ward does") is true in any ward order.
- No line names Cinder Reach, relics, the Pyre Crown, masteries or the dropped Landfall cast.
- The inventory's D06 for the Swollen is wrong: it is in D07.
