# Lantern voice: round 2 vote, writer B (2026-11-28)

I read drafts A, B and C against `WRITER_BRIEF.md` and the inventory. Where a row reads "A=B=C", all three drafts
agree; those rows are not counted as picks.

**Policy I vote for: dungeon first entries keep the map narration.** The narration shows first, and the Lantern's line
follows after the narration's reading time (B and C's rule). A instead replaces the narration with the Lantern's line.
That rule decides the dungeon lines: the picks give an opinion and do not repeat the narration's description.

**Facts I checked:**
- The Swollen is placed in D07's cathedral (`maps/d07/gen.py:748-750`). Nothing in D06 places it, so the inventory's
  "d06" is wrong.
- The Vharakesh arrival is the Gap mouth (`maps/vharakesh/plan.yml:228, 434`). That is what hint.ruins' "east of the
  arrival" means.
- The Ward lines and the Vharakesh arrival carry no ward count. A's ward1 and ward2 count the wards left, which is
  wrong when the wards fall out of order.
- Lord Xith's death is folded into the court line.

## Votes

### Web of Worlds, arrivals, leaving

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| web.first_open | C | Gate network online. One thread still holds, and of course it leads to a Kreegan hive. | Even announcer read, then a faint sigh in "of course". | Dry from the first second, and true to the lore: the Kreegan always break the Web. Fits the 5 s line. |
| arrival.hesper (covers the Kreegfall first arrival) | merge (A + B/C's "Welcome") | Lantern online. Welcome to Hesper, a Kreegan hive. I am the only thing here that is glad to see you. | Polite welcome, a beat before "I am", then the last words stated, not smiled. | A's companion turn is the best first line. "Welcome" makes it the user's welcome sound and sharpens the irony. |
| return.hesper (3 variants, rotating; needs the "left Hesper" flag) | merge (B1 reworded, C, A a) | (1) Hesper again. The hive has not forgiven you. It does not know how. (2) Back on Hesper. The hive did not miss you. I did, somewhat. (3) You are back. The hive has not improved while you were away. | (1) level, a beat before the last sentence. (2) the last four words quieter, as if regretted. (3) dry, slow on "improved". | Three different shapes and three different openings. C's admission is rare enough to land. |
| return.hesper_cleansed | A | Hesper is still quiet. I have been listening. | Soft, slightly pleased. | Remembers the finale with one small, true detail. |
| leave.hesper (only if a hook can play it before the map unloads) | B | Go home and rest. The hive will not. | Plain, a beat after "rest". | Shortest of the three, with the stakes intact. A's "keep count" leans on a return variant that is not picked. |
| leave.hesper_cleansed | A | Go. I will mind the quiet. | Gentle, short. | Needed: after the finale, "the hive will not rest" would be untrue. |
| objective.cleansed_sky (first outdoor landing after End the Brood) | A | Look up. The sky has a colour again. I had no record of which one. | Slow; real wonder under the deadpan. | The one moment the planet visibly changes. It wins over return.hesper_cleansed when both would fire on one load. |
| arrival.vharakesh | merge (C + A) | Vharakesh. The red dome is the Crown; it holds while any ward does. I have lit a beacon, for quick exits. | Briefing voice; "for quick exits" deadpan. | C's ward phrasing is right in any order and names the world. A's "I have lit" makes the beacon the Lantern's own act. |
| web.locked_hint, web.open_hint, web.signal_message | A=B=C | (unchanged) | text | UI text. |

### First entry of each dungeon (once per game, after the narration)

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| enter.d01 Imp Crucible | C | Warm in here. The Kreegan like their nurseries the way they like their worlds: on fire. | Light, observational. | Classic understatement grounded in canon (the Kreegan love fire). The gentlest joke for the first dungeon. |
| enter.d02 The Kennels | B | The hounds are fed here. Judging by the bones, they are fed well. | Slow, observational. | Horror by calm observation. Short, because the narration is long. |
| enter.d03 The Derelict | C | An Ancient ship. My makers' work, half eaten. I would like the rest of it back. | Slower, lower; no joke in the voice. | It wants something. That sets up the Custodian and the armoury without self-pity. |
| enter.d04 Spawning Pits | C | This is where the brood comes from. Every egg here is a Kreegan you will not have to meet later. | Practical, encouraging in a cold way. | The companion stays on the party's side, and the line gives the gross room a purpose. |
| enter.d05 Hall of Sins | B | A temple to four sins. The Kreegan were being modest; they have more. The first Ward Heart is at the altar. | Dry on "being modest"; practical on the Ward. | The strongest joke of the three temple lines, and it places Ward I. |
| enter.d06 The Gullet | C | A living throat, and you are walking down it on purpose. I will stay at the back. | Mild disbelief; "at the back" flat. | The party's habit, plus the Lantern's real lack of a combat role. |
| enter.d07 Ossuary of the Eaten | merge (B, one word changed) | Something vast died here. The Kreegan have been adding to it ever since. The second Ward Heart is at the far end. | Even; "adding to it" dry. | Places Ward II and sets up the Tyrant's "collection" line. "Vast" avoids the narration's "enormous" used in D09. |
| enter.d08 The Hellforge | B | Their war-forge. Most of what has been shooting at you was made here. The rest is being made now. | Brisk; the last sentence flat. | Driest ending of the three. C's "Time to put the fires out" leans towards a rallying cry. |
| enter.d09 Hellwyrm Roost | merge (A, trimmed) | Hellwyrms nest here. I would suggest quiet, but I have met you. | Hushed first sentence, dry second. | A's best joke. Its "something enormous is breathing below" repeated the narration that now plays first. |
| enter.d10 Storm Spire | C | The storm is being pulled into this rock on purpose. Try not to be the tallest thing in the room. | Practical warning, deadpan. | The best practical-dry line; the Ward III hint already places the heart. |
| enter.d11 The Demon Gate | merge (C, "my makers") | A Kreegan gate. My makers built theirs to join worlds; this one exists to empty them. | Cold, contemptuous; no joke. | The strongest lore contrast. "My makers" keeps the Lantern's own word for the Ancients. |
| enter.d12 The Forsaken Palace | B | Their nobles keep court here: three lords, three thrones, no subjects left. They will be glad of visitors. | Courtly flatness; "glad of visitors" ominous. | Ends ominous, not on a quip; it sets up the duels without stealing Xith's "entertain me". |
| enter.d13 The Hive-Ship | C | The ship that brought the brood here. It ate a world, and it is still not full. | Low, steady. | Weight before the endgame, and the Kreegan life cycle from canon. A's "decency to die" is funnier, but the set needs a grave line here. |
| enter.d14 The Brood Throne | merge (A, second half) | The Hive Queen is at the bottom, and after her, nothing. | Slow, almost a whisper on "and after her, nothing". | A's double meaning (no more Kreegan, and nothing left for the Lantern) foreshadows the finale. Its first half repeated the narration. C's "Let us end it" is close to a rallying cry. |

### Directive completions

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| directive.beachhead | C | Gate secured. Four regions of Kreegan, one brood, and you. Start with the crucible in Ashgate. | Briefing; tiny pause before "and you". | "And you" states the odds in two words, and the crater leftover is fixed. |
| directive.crucible | B | The Crucible Mother is dead. Four of her embers survived, which is more than she did. Her hoard is open. | Flat; a beat before "which is more than she did". | The cleanest joke of the three, and it carries the hoard news. |
| directive.kennels | A | Three-Jaws is dead. The packs on the roads have lost their alpha, and are now merely vicious. | Flat; do not lean on "merely". | The best understatement. "Merely" is used once in the set. |
| directive.derelict | A | An Ancient armoury, mostly empty. One blaster is whole, and its cell still holds. Do point it away from me. | Practical, then dry. | Matches the map ("most racks are empty"); C's "never touched the guns" contradicts it. The party is holding a gun near the Lantern. |
| directive.ward1 | C | Ward Heart I is broken. Far off, the Crown's shield flickers. It is not used to that. | Satisfied, understated. | Correct in any ward order (A's counts are not), and it shows the change. Plays after the cinematic. |
| directive.pods | C | Last pod burned. Nothing new will hatch in Kreegfall. What has already hatched is still your problem. | Flat; the second sentence a shade drier. | Same idea as A, drier ending. B's version runs to about 7 s. |
| directive.raze | A | Ashgate burns. Its stores are open, and so is the Well of Fury. It will make you strong and very bad company. | Even; "very bad company" with a dry edge. | The Well's real cost put into words. B's and C's "named honestly" / "mind the name" are the same joke, and weaker. |
| directive.clutch | A | The Brood Mother is dead, and the seal over her hoard has gone slack. Her clutch will stay eggs. | Level, slight distaste. | "Will stay eggs" is dry and short. B's "never be born" would repeat the D04 entry's egg idea. |
| directive.gullet | A | The Gullet Maw is dead, and the Pylorus has gone slack. The throat has stopped breathing. You may start again. | Report, then a small kindness. | A companion beat, not a quip, and it carries the Pylorus news. |
| directive.ward2 | merge (A's turn, no count) | Ward Heart II is broken. The Tyrant has just learned he is mortal. | Firm, the last sentence cool. | A's best sentence without its wrong count. Shorter than B's, and avoids C's second "merely". |
| directive.tyrant | C | The Ossuary Tyrant has joined his collection. The Tail Vault is open. | Deadpan, short. | Pays off the D07 entry ("adding to it") in one sentence. |
| directive.ashjaw | A | Ashjaw is dead. Glassfall is still dark, still glass, and now a little quieter. | Light, unhurried. | A gentle rhythm and no qualifier joke. The Cinder Reach clip must be remade anyway. |
| directive.gapfort | C | The Gap fort is broken, and the jaw gate is open. Beyond it, the Brimstone Shelf. It is worse. | "It is worse." after a full pause. | The cleanest deadpan of the whole set. A's "It is hotter" and B's "It does not get better" are the same shape, weaker. |
| directive.guns | B | The gun ridges are silent. You may walk to the Crown now, instead of running. | Even, slight dryness on "walk". | An observation of how the party has been crossing that road. |
| directive.shelf_pods | merge (C's opening + A's ending) | The Shelf's last pod is ash. The Brimstone Shelf is purged. The hive is running out of places to grow. | Calm; the last sentence quietly grim. | A different opening from the Kreegfall pods line, and a sense of campaign progress. |
| directive.ruins | B | The Warden's core is cold. The hive had grown into it, as it grows into everything of ours. The spire's vault is open. | Quiet, slightly slower in the middle sentence. | Only B notes that the Ruin Warden is an Ancient machine (monsters.yml `machines2`). That is the line's weight. |
| directive.forge | A | The Forgemaster is dead, and his forge-locks are open. The Hellforge is cold, perhaps for the first time. | Even, the last clause slower. | Carries the vault news; C's "He will not be needing it" is a stock quip. |
| directive.matriarch | A | The Cinder Matriarch is dead. I did not expect to say that. Her hoard lies open behind the crown ledge. | Genuine surprise held down, then business. | Respect for the hardest optional fight, and it follows the D09 "I have met you". |
| directive.ward3 | C | Ward Heart III is broken, and the storm goes with it. Vharakesh will have to make do with ordinary fire. | Dry, slightly pleased. | Funniest of the three. A's "You may stop flinching" would be a third "You may". |
| directive.crown | C | That was the last ward. The Crown's shield is falling, and Hornholt has noticed. | Weight on "last"; "has noticed" ominous. | Concise, correct in any order, stands alone, and hands over to the muster line. |
| directive.gate | B | The Demon Gate is shut. Nothing more comes through; whatever waits on the other side can go on waiting. | Firm first sentence, the rest drier. | Keeps the practical fact (the surges stop) that C's version drops. |
| directive.court (carries Xith's death) | A | Lord Xith wanted entertaining. I trust he was. The court is deposed, and its treasury is open. | Polite, almost courtly, then a plain report. | The best callback to his quote (A and C nearly agree). The treasury news is folded in. |
| directive.hornholt | B | Hornholt burns. It was the hive's last city on Hesper. Its treasury and its Hive Nectar are yours. | Slower; the second sentence weighed. | A milestone said plainly; the set needs non-quip endings here. A and C's "nothing left to object" is a stock tag. |
| directive.ship | C | The reactor is dead, and the ship with it. The Descent is open. She is down there. | Slower; "She is down there" almost a whisper. | Leaves "at the bottom" to the D14 entry. Concise and grave. |
| directive.brood (finale; also the Queen's kill) | A | The Queen is dead and the hive is silent. I have nothing left to report. I find I do not mind. | Slowest line in the set; long pause after "silent"; the last sentence soft. | A report machine running out of reports is the dry joke and the feeling at once. Mine ("thank you") is more sentimental; C's "and I mean it" says the feeling outright. |
| directive.vreth | B | Huntmaster Vreth is dead. He wanted a worthy hunt. He seems to have found one. | Neutral; "seems" dry. | A and C's "his own blood in the ring" is the hunter-hunted cliché. |

### Boss kills without a Directive

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| kill.custodian (D03) | A | The Custodian has stopped. It guarded this ship long after there was a ship worth guarding. Its rifle is yours. | Quiet, respectful; no joke. | The most moving of the three kinship lines, and its shape differs from D03's "I would like the rest back". |
| kill.high_pyre (D05) | C | The High Pyre has burned out, with some help. The reliquary seal is open. | Dry on "with some help". | Understated credit to the party. B's "I did not know they could" repeats the matriarch's "I did not expect" shape. |
| kill.sin_harvester (D05) | B | The Sin-Harvester is dead, and his borrowed limbs with him. The Archive stands open. | Even, slightly cold. | An observation, not a quote callback. Ssekh and Xith use that shape, so the limit of two is kept. |
| kill.ssekh (D12) | A | Lady Ssekh is dead. She wanted a little blood first, and never said whose. Two thrones are left. | Cool, courtly. | The most elegant of the three, and it carries "two thrones". |
| kill.mraal (D12) | C | Lord Mraal never said a word. He has kept that up. One throne left. | Deadpan; a beat before "He has kept that up". | The driest of the three, and it carries "one throne". |
| kill.xith (D12) | cut (A=B=C) | (no spoken line; folded into directive.court; the text shows only its implant tag) | | His kill and the court fire in one event. |
| kill.hierarch (D13) | C | The Hierarch is dead. His ship is not, yet. The reactor's cage is open: break the core. | Urgent but calm. | Grave and short. A's "I checked" runs about 7 s and would be a fourth "I" tag. |
| kill.vharg (new, D02) | B | Kennelmaster Vharg is dead. The hounds do not seem to miss him. | Flat. | Shortest; safe whether or not he opened the cages. C says the same thing. |
| kill.the_swollen (new, D07) | A (= C) | The Swollen has burst. Most of it is now on you. | Flat, fast; a tiny pause before "on you". | A and C wrote the same line, and it is the best. The map is D07, not D06. |
| kill.hive_queen | A=B=C | (directive.brood) | | One line for the finale. |

### Counters, objectives, implants

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| counter.pod, counter.shelf_pod | A=B=C (keep, text) | Pod destroyed. {count} of 12. / Pod destroyed. {count} of 8 on the Shelf. | text | Heard too often for a voice. |
| new.pod_first (Kreegfall pod 1 only) | C | One pod burned. The other eleven have noticed. | Low, slightly ominous. | Gives the purge a voice early; mine (the halfway pod) comes later and is weaker. |
| objective.hornholt_muster | C | Hornholt is mustering. Every defender of the city at once, which does at least save time. | Unbothered. | The best line of the three, and it follows the Crown's "has noticed". |
| objective.hornholt_counter | A=B=C (keep, text) | Hornholt: {defenders} defenders, {spires} spires left. | text | Counter. |
| objective.hornholt_radar | A | Hornholt is nearly empty. I have marked the last of them. They are not hiding well. | Calm, a little contemptuous. | First person and dry. C's "burning city" is not yet true at that point. |
| objective.creep_beacon_lit | merge (C, "we") | The beacon is awake: a second gate on the web. We built well, when anyone let us finish. | Quiet pride, then a dry edge. | C's lore line, made personal. "We" avoids a second "my makers built" next to the D11 line. |
| objective.creep_beacon_refused | A=B=C (keep, text) | Living creep chokes the pylon. Burn it away first. | text | Repeated clicks. |
| objective.relay | A | The relay is awake. It found your weakest point and improved it. It did not have to look far. | Dry, a hint of teasing. | It describes the real effect (+5 to the lowest stat) with the best turn. "+5 {stat} (permanent)." follows as its own unvoiced status line. |
| objective.lectern (D05, first use, after the narration) | C | The hive kept these grafts for an age and never learned to fit them. You managed it in a minute. | Grudging compliment. | Not a teacher (H-91). A's "collects everything" would clash with the Tyrant's collection. |
| implant.lectern_new, implant.lectern_none, implant.vault | A=B=C (keep, narration) | | | |
| implant.suffix | A (split) | (the spoken line alone; then "Implant: {item}." as the next status line) | | The brief says subtitles are the exact spoken words. A bracketed tag inside the subtitle breaks that. |
| implant.suffix_alone, implant.drop | A=B=C (keep, text) | | | |
| objective.d11_gatekeeper (B's new line) | cut | (narration only) | | A and C are right: the Gatekeeper's entrance narration is stronger alone. |
| objective.d14_queen (B's new line) | cut | (narration only) | | The finale fight should not have a commentator, and the D14 entry already names her. |
| Ashgate tents, brood hearts, D05 pyres, D06 ganglia, D08 columns, D11 horns, D12 doors and lords, D13 conduits, D14 hearts, sacs and phases | A=B=C (keep, narration) | | | Mechanics; the Lantern speaks at the kill. |
| objective.planet_cleansed (message box) | A=B=C (keep) | | | It pairs with the finale line. |
| map.cinder.62, .130, .158 | C (cut) | | | The map is retired (H-45). |

### Dialogue and hints (text only)

| Trigger id | Pick | Final line (exact words) | Delivery note | Why, in one line |
|---|---|---|---|---|
| dialog.greeting | C | The Lantern hums, as if it had been waiting. "Ask." | text | It reads right after the finale, when no Directives stand. A's line is clever, but it shows on every click. |
| dialog.topic_50001..50005_offworld | A=B=C (keep) | | text | Rarely seen. |
| dialog.directives_done | A | Every Directive on this world is complete. For once, I am out of instructions. | text | B's and C's "nothing left to ask" would echo the finale's "nothing left to report". |
| dialog.directives_list, status_* (5), crown_* (8), signal_open, implants_none, implants_level | A=B=C (keep) | | text | Readouts and rules. `tests/ki2_archive.yml:38` needs "Archive of the Eaten" in implants_none. |
| dialog.signal_cleansed | B/C (keep) | The second signal is clear now: a frozen moon, further out on the web. | text | A's added turn would be a third "you may". |
| hint.beachhead | A=B=C | Beachhead: The Gate Mesa, where you landed. | text | Spoken to the party. |
| hint.ruins | B | Purge the Ruins: The Ruins of the Eaten stand east of the Gap mouth, where you came onto the Shelf; the Warden keeps the Archive spire. | text | Checked: the Vharakesh arrival is the Gap mouth (plan.yml:228). "The arrival" is ambiguous on a world with two maps. |
| hint.* (the other 24) | A=B=C (keep) | | text | |

## Pick counts

Over the rows where the drafts differ: **A 20, B 15, C 23, merge 10, cut 2**.
- A includes the Swollen (A = C) and the implant split.
- B includes signal_cleansed, where B and C agree to keep it.
- C includes the Cinder Reach cut.
- The 2 cuts are B's two new objective lines.

The 13 unanimous rows (A=B=C, including kill.xith's cut) are not counted.

## Set notes

- **Joke shapes, checked over the picks:**
  - The self-referential "I" tag (d09 "but I have met you", the matriarch's "I did not expect to say that", the
    court's "I trust he was") appears three times, two of them mid-line. A's hierarch "I checked" was dropped for
    that reason; keep it that way.
  - Quote callbacks: Ssekh and Xith only. The Sin-Harvester and Mraal lines are observations.
  - "You may ...": the gullet and guns lines only. Do not add a third.
  - "noticed": the first pod and the Crown, twice. Do not reuse it in the muster or radar lines.
  - "collection": the Tyrant only (D07 sets it up with "adding to it").
  - "the other side can wait" (directive.gate) is used once.
  - "quick exits": the Vharakesh arrival only.
- **Endings:**
  - Plain or grave, not a quip: D03, D05, D07, D11, D12, D13, D14, the ruins, the forge, Hornholt, the ship, the
    finale, the Custodian and the matriarch.
  - Quips: about half of the rest. That is about right.
- **Repeated words to watch:**
  - "my makers": D03 and D11, plus "ours/we" in the ruins line and the creep beacon. That is enough; no new "my
    makers" line.
  - "cold" appears in the forge and the ruins lines. Fine, but none in new lines.
  - "the hive" is everywhere and is the right word.
- **Length (about 17 characters a second after the treatment):**
  - Measured over the picks: directive.ruins (118 characters, about 7 s), enter.d07 (113) and kill.custodian (111)
    are at the limit. directive.gullet (110), directive.raze (109), enter.d05, directive.derelict, enter.d12,
    directive.forge and arrival.vharakesh (105-107) are close to it. Every other voiced pick is 100 or fewer.
  - Time directive.ruins on the test take. If it runs over 7 s, use: "The Warden's core is cold. The hive had grown
    into it, as into everything of ours. The vault is open." (100 characters.)
  - The Web greeting (86 characters) must fit the engine's 5 s line.
- **Ward numerals:** the subtitle shows "Ward Heart I / II / III". The TTS job text should read "Ward Heart One / Two
  / Three", so the clip says the same words the screen shows. Check the first take.
- **Voiced lines with a text twin that must match the clip word for word:**
  - The web greeting: the engine string in `game/ui/GameplayWebOfWorlds.cpp:733` and `directives.yml:454`.
  - Every directives.yml `lantern:` text and `kills[]` line.
  - The Hornholt muster (`hesper_crown.lua:249`) and radar (`hesper_crown.lua:285`) lines.
  - The creep beacon (`maps/kreegfall/gen.py:1434`) and the relay (`gen.py:1467`; the "+5 {stat} (permanent)."
    tag becomes its own line).
  - The court line (it carries Xith).
  - Each return variant: its own text with its own clip.
  - The implant-tag lines (clutch, gullet, tyrant, forge, vreth, conductor, mraal, hierarch, and xith's tag
    alone): the tag moves to its own status line after the spoken text.
- **Ordering rules these picks rely on:**
  - Map narration first, the Lantern after it: the dungeon entries, the lectern and the Swollen.
  - The ward lines play after their cinematic's doneEvent.
  - The last ward plays the Crown line only.
  - Xith's kill plays the court line only.
  - The boss-death map status lines whose facts the picks carry are dropped. D02, D03 and D06 keep theirs before the
    Lantern.
