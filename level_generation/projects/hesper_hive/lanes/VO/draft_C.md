# Lantern voice: draft C (round 1, 2026-11-28)

Writer C, independent draft for [WRITER_BRIEF.md](WRITER_BRIEF.md). Ids are the inventory's (`inventory.json`
`entries[].id`); rows that had no id there get a `new.*` id here. "Line" is the exact spoken text, and so the exact
status-line subtitle. A bracketed tag after it, such as "(Implant: X.)" or "(+5 Might, permanent.)", is the engine's
appended tag: it is shown, not spoken.

How I read the character: an Ancient machine that has waited a very long time for someone to finish this job, and is
quietly pleased it is finally happening, without ever saying so straight out except once, at the end. Humour comes from
understatement about horror ("It is worse."), from small observations about the Kreegan, and from the party's habits
(walking into throats on purpose). It uses "I" sparingly. It never cheers. It goes softer, not jokier, at the Derelict,
the Custodian and the finale, because those are about its own makers.

Shapes I spread out on purpose so no joke repeats: the deadpan two-word tag ("It is worse.", "Mind the name."), the
callback to a boss's own words (Sin-Harvester, Ssekh, Xith, Mraal), the dry practical warning (Storm Spire, Gullet,
Conductor), the lore contrast (Demon Gate, Creep beacon, Derelict), and one admission of fear (the Matriarch). Every
boss and Directive line still states what just changed (a vault, a gate, a shield), because most of them replace map
text that carried that fact.

Pace for all voiced lines: unhurried, no rising ends, a small pause before the dry part (written as a full stop or a
comma). Character counts: every voiced line is 46-104 characters, about 3-6.5 s at the treatment's 15-17 characters a second.

## 1. Web of Worlds and the two outdoor maps

| Trigger id (from the inventory) | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| web.first_open (Web of Worlds first opened, QBit 120061; engine, 5 s line) | Gate network online. An active thread leads to Hesper. | rewrite | Gate network online. One thread still holds, and of course it leads to a Kreegan hive. | Even announcer read for the first sentence, then a faint sigh in "of course". | First contact with the voice: the dryness should be there from the first second. Lore: the Kreegan always break the Web, so the one live thread leading to them is the joke. 86 chars, fits the 5 s line. |
| arrival.hesper (first landing, Gate Mesa, Kreegfall, QBit 120000) | Lantern online. This world is a Kreegan hive. Directives follow; each one pays the moment it is done. | rewrite | Lantern online. Welcome to Hesper: formerly a world, currently a Kreegan hive. Directives follow. | Formal welcome, like a station announcement; tiny weight on "currently". | The user's "welcome" sound. "Currently" promises the party will change that, without saying "let's go". The payment rule was a mechanic explained aloud; the journal already shows rewards. 97 chars. |
| new.hesper_return (any Hesper load after the party has left Hesper; needs a "left Hesper" flag set in on_leave 64103) | (none) | new | Back on Hesper. The hive did not miss you. I did, somewhat. | Flat, then the last four words slightly quieter, as if it regrets saying them. | The inventory's missing return line. The one place early on where the companion admits it cares, so it lands because it is rare. |
| new.hesper_leave (leaving Hesper: Town Portal / Web travel; see technical note 4) | (none) | new | The Kreegan will still be here when you get back. That is rather the problem. | Mild, almost fond. | Leaving needs no instruction; a dry reminder of the stakes is enough. Optional: only if a hook plays it before the map unloads. |
| arrival.vharakesh (first landing on Vharakesh, QBit 120056) | The Brimstone Shelf. The red dome on the horizon is the Crown: three wards hold it. A gate beacon wakes here. | rewrite | Vharakesh. The red dome is the Crown; it holds while any ward does. Beacon lit, for hasty exits. | Briefing voice; "for hasty exits" deadpan. | The old line said "three wards hold it" although Ward I (and often Ward II) is already broken by now; this says the same without counting. Names the map, as the user asked for map entries. 97 chars. |

## 2. Dungeon first entries (D01-D14, all new)

Each plays once per game (QBit), after the map's own arrival narration has had its reading time (technical note 2).
The narration stays as it is: it carries the dungeon's mechanics. The Lantern adds an opinion, not a second
description.

| Trigger id | Current text (the narration, kept) | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| new.map_d01 (D01 Imp Crucible, first entry) | Imp Crucible. The Crucible Mother pours Cinderlings from three vents below. | new | Warm in here. The Kreegan like their nurseries the way they like their worlds: on fire. | Light, observational. | Canon: the Kreegan love fire. First dungeon, so the gentlest joke. |
| new.map_d02 (D02 The Kennels) | The Kennels. Kennelmaster Vharg keeps the hounds caged; ... | new | Even the Kreegan keep pets. Do not try to stroke any of them. | Completely straight, as safety advice. | Understatement; no stakes needed, the hounds supply them. |
| new.map_d03 (D03 The Derelict) | The Derelict: an Ancient ship the hive is eating. ... | new | An Ancient ship. My makers' work, half eaten. I would like the rest of it back. | Slower, lower; no joke in the delivery even though the last sentence is dry. | The Lantern's first personal stake: its own makers' ship. Sets up the Custodian line. |
| new.map_d04 (D04 Spawning Pits) | The Spawning Pits. Something below breathes in time with the eggs. | new | This is where the brood comes from. Every egg here is a Kreegan you will not have to meet later. | Practical, encouraging in a cold way. | Turns a gross room into a reason; keeps the companion on the party's side. |
| new.map_d05 (D05 Hall of Sins) | Four pyres stand cold in the chapels of the Hall. ... | new | A temple to greed, hunger, pride and wrath. The Kreegan are at least honest about it. | Dry appreciation. | The four Keepers' sins, named as the map names them. |
| new.map_d06 (D06 The Gullet) | The Gullet. It breathes. Every breath smells of acid. | new | A living throat, and you are walking down it on purpose. I will stay at the back. | Mild disbelief; "at the back" flat. | The party's habits as the joke; the Lantern really has no combat role. |
| new.map_d07 (D07 Ossuary of the Eaten) | The Ossuary of the Eaten. The Leviathan's bones are full of other bones. | new | Something enormous died here, and the hive moved in. Try not to add to the collection. | Quiet; a hint of warning under it. | Builds on the narration's "bones full of other bones" without repeating it. |
| new.map_d08 (D08 The Hellforge) | The Hellforge. The rock itself is hot, and somewhere below, hammers fall. | new | Every blade that has cut you on this world was hammered out down here. Time to put the fires out. | Firm, a touch of grim satisfaction. | Stakes first: this dungeon matters. Ties to "Bank the Forge". |
| new.map_d09 (D09 Hellwyrm Roost) | Hellwyrm Roost. The air tastes of sulphur and old blood. ... | new | Something very large nests below. It would be better to meet it rested. | Careful, lower; the one dungeon where it sounds worried. | The Matriarch is optional and frightening; the advice is real. |
| new.map_d10 (D10 Storm Spire) | The Storm Spire. The whole rock hums, ... | new | The storm is being pulled into this rock on purpose. Try not to be the tallest thing in the room. | Practical warning, deadpan. | Dry practical shape, used once. |
| new.map_d11 (D11 The Demon Gate) | The Demon Gate. Its fire breathes like a furnace, ... | new | A Kreegan gate. The Ancients built theirs to join worlds; this one exists to empty them. | Cold, contemptuous. | The lore contrast with the Web of Worlds; no joke, the threat is the point. |
| new.map_d12 (D12 The Forsaken Palace) | The Forsaken Palace. The court still sits, though the kingdom it ruled was eaten long ago. | new | Courtiers with no kingdom left to rule. They will want to rule you instead. Decline. | Mock courtesy; "Decline." clipped. | Sets up the three lords' callbacks. |
| new.map_d13 (D13 The Hive-Ship) | The Hive-Ship. It crashed alive, and it is still breathing. | new | The ship that brought the brood here. It ate a world, and it is still not full. | Low, steady. | Canon: Kreegan breed until a world is spent, then send ships on. The ship is the cause of Hesper. |
| new.map_d14 (D14 The Brood Throne / the Descent) | The Descent. The rock is warm, and it breathes. | new | Everything on this world that tried to kill you started down here, with her. Let us end it. | Quiet resolve; no dryness in the delivery. | The approach to the finale; the humour steps back here on purpose. |

## 3. Directive completions

| Trigger id | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| directive.beachhead | Gate secured. Kreegan signatures: four regions, one brood. Nearest target: the crucible under the crater. | rewrite | Gate secured. Four regions of Kreegan, one brood, and you. Start with the crucible in Ashgate. | Briefing; tiny pause before "and you". | "Under the crater" is a Cinder Reach leftover: the Imp Crucible is the chimney in Ashgate (its hint). "And you" states the odds without a joke. |
| directive.crucible | The Crucible Mother is dead and her vents are cold. Four embers survived her. Use them. | rewrite | The Crucible Mother has gone cold. She left four embers and an unsealed hoard. It would be rude not to. | Matter of fact, then polite. | Folds in the map's "the seal on the hoard softens", which replaces this line now (note 1). |
| directive.kennels | Three-Jaws is down. The packs on the roads have lost their alpha. | rewrite | Three-Jaws is dead. The packs outside have lost their alpha. They will have to think for themselves. | Even; faint doubt in the last sentence. | Keeps the fact (alpha gone); covers the map's "the kennels are empty". |
| directive.derelict | An Ancient armoury, mostly intact. Take the blaster. Its cell still holds. | rewrite | An Ancient armoury. The hive ate the ship around it and never touched the guns. Take the blaster. | Quietly approving. | Observation about the Kreegan instead of an inventory report. |
| directive.ward1 | Ward Heart I is broken. Two wards still hold the Crown's shield. | rewrite | Ward Heart I is broken. Far off, the Crown's shield flickers. It is not used to that. | Satisfied, understated. | Order-free: the old count was wrong if Ward II broke first. Plays after the ward cinematic (note 3). |
| directive.pods | Last pod burned. Kreegfall is purged and nothing new will hatch here. | rewrite | Last pod burned. Nothing new will hatch in Kreegfall. What has already hatched is still your problem. | Flat; the second sentence a shade drier. | Re-record anyway: the clip says Cinder Reach. |
| directive.raze | Ashgate burns. Its stores are open, and the Well of Fury in its square is yours. | rewrite | Ashgate burns. The stores are open, and the Well of Fury is yours. Mind the name. | Even; "Mind the name" dry. | The well takes 40 Intellect and Personality; the warning is real. Different shape from Hornholt's. |
| directive.clutch (Brood Mother, D04) | The Brood Mother is dead. Her clutch will not hatch again. (Implant: Chitin Graft.) | rewrite | The Brood Mother is dead, and her clutch with her. Her hoard is open; she was not saving it for anyone. | Calm, slightly cold. | Covers the map's "the seal over her hoard sags open". Implant tag stays appended. |
| directive.gullet (Gullet Maw) | The Gullet Maw is dead. The throat has stopped breathing. (Implant: Reflex Mesh.) | rewrite | The Gullet Maw is dead, and the Pylorus has let go. Nothing in here is trying to swallow you. For now. | Relief, then "For now." flat. | Covers the map's "the Pylorus slackens" (the way on). |
| directive.ward2 (also: Ward Heart II broken with the Tyrant alive) | Ward Heart II is broken. One ward still holds the Crown's shield. | rewrite | Ward Heart II is broken. The Tyrant is merely armoured now, which is a considerable step down. | Dry, measured. | The Tyrant is always alive here (the heart protects him), so the line can be about him; replaces the map's "Ward II is broken. The Tyrant's bone armour dulls." Order-free. |
| directive.tyrant (Ossuary Tyrant) | The Ossuary Tyrant has fallen. The bone halls are quiet. (Implant: Hunter's Eye.) | rewrite | The Ossuary Tyrant has joined his collection. The Tail Vault is open. | Deadpan, short. | Dark callback to "bones full of other bones"; covers the map's Tail Vault line. |
| directive.ashjaw (optional) | Ashjaw is dead. The nights in Glassfall will be quieter. | rewrite | Ashjaw is dead. Glassfall's nights belong to the ashkites again, which is only a modest improvement. | Flat, wry. | Re-record anyway: the clip says Cinder Reach. Ashkite flocks are Glassfall's other residents. |
| directive.gapfort | The Gap fort is broken. The jaw gate opens on the Brimstone Shelf. | rewrite | The Gap fort is broken, and the jaw gate is open. Beyond it, the Brimstone Shelf. It is worse. | "It is worse." after a full pause. | The cleanest deadpan of the set; also true. |
| directive.guns | The gun ridges are silent. The road to the Crown is open to walk. | rewrite | The gun ridges are silent. The road to the Crown is open, and considerably less explosive. | Understated. | Same fact, one dry word. |
| directive.shelf_pods | Last pod on the Shelf burned. The Brimstone Shelf is purged. | rewrite | The Shelf's last pod is ash. The Brimstone Shelf is purged. It may even cool down, eventually. | Calm; "eventually" stretched. | Different opening from the Kreegfall pods line. |
| directive.ruins (Ruin Warden) | The Warden's core is cold. The Archive spire's vault is open, and a graft waits inside. | rewrite | The Warden's core is cold, and the Archive spire's vault is open. Something Ancient is waiting inside. | Interested; the Lantern cares about Ancient things. | The Mirror Carapace is an Ancient graft; keeps the vault fact. |
| directive.forge (Forgemaster) | The Forgemaster is dead and his columns are dark. The Hellforge is cold. (Implant: Ember Lattice.) | rewrite | The Forgemaster is dead and the Hellforge is going cold. His vault is open. He will not be needing it. | Satisfied, level. | Covers the map's "the forge-lock on the vault falls open". |
| directive.matriarch (optional) | The Cinder Matriarch is dead. Her whelps will not fly over the Shelf again. | rewrite | The Cinder Matriarch is dead. I confess I had my doubts. Her whelps will not fly over the Shelf again. | Real relief in the middle sentence, then back to report. | The one admission of fear in the whole set: the hardest optional boss earns it. |
| directive.ward3 | Ward Heart III is broken. The storm is breaking with it. | rewrite | Ward Heart III is broken, and the storm goes with it. Vharakesh will have to make do with ordinary fire. | Dry, slightly pleased. | Order-free; the storm ending is the visible change (H-84). |
| directive.crown | All three wards are down. The Crown's shield is falling, and Hornholt is mustering. | rewrite | That was the last ward. The Crown's shield is falling, and Hornholt has noticed. | Weight on "last"; "has noticed" ominous. | Order-free, so it can stand alone when it completes in the same event as a ward (note 1); then only this one plays. |
| directive.gate (Gatekeeper) | The Demon Gate is shut. Nothing more comes through. | rewrite | The Demon Gate is shut. Whatever was waiting on the other side can go on waiting. | Cold satisfaction. | Same fact; the dryness points at what was coming. |
| directive.court (Xith's death completes it) | The court is deposed. The Forsaken Palace has no masters left. | rewrite | Xith asked to be entertained. I trust he was. The court is deposed, and the treasury is open. | Mock courtesy in the first two sentences, report in the last. | Xith always dies last and his kill completes the court in the same event, so one line covers both (kill.xith below). Covers the map's "Behind the thrones, the treasury opens." |
| directive.hornholt | Hornholt burns. Its treasury is open, and the Hive Nectar in its square is yours. | rewrite | That was Hornholt. The treasury is open and the Hive Nectar is in the square. No one is left to object. | Quiet; the city is gone and it knows it. | Different shape from Ashgate's, though the facts match. |
| directive.ship | The reactor is dead. The Descent is open. | rewrite | The reactor is dead, and the ship with it. The Descent is open. She is down there. | Slower; "She is down there" almost a whisper. | Stakes for the finale; "she" is the Hive Queen, unnamed for menace. |
| directive.brood (the finale, after the queen_dies cinematic; the message box follows) | Directive complete. The hive is silent. Hesper is yours to walk. | rewrite | The hive is silent. I have no Directives left to give. That was well done, and I mean it. | Slowest line in the set; warm under the flatness; "and I mean it" plain, not ironic. | The one time it drops the irony. It leaves the sky-clearing to the message box that follows, so the two do not say the same thing. |
| directive.vreth (optional) | Huntmaster Vreth is dead. The Blooding Ring is empty. (Implant: Hunter's Eye.) | rewrite | Huntmaster Vreth is dead. The Blooding Ring is empty, and the sand has finally had some of his blood. | Grim, level. | A hunter's arena; poetic justice without the "hunter hunted" cliché. |

## 4. Boss kills that are not a Directive

| Trigger id | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| kill.custodian (D03) | The Custodian has stopped. Its rifle still holds a charge. | rewrite | The Custodian has stopped. It was one of ours, before the grafts. Its rifle still holds a charge. | Soft on the middle sentence; back to report for the rifle. | The Grafted Custodian is an Ancient machine; the Lantern killing its own kind should land. Covers the map's "The Custodian's light goes out." |
| kill.high_pyre (D05) | The High Pyre is ash. | rewrite | The High Pyre has burned out, with some help. The reliquary seal is open. | Dry on "with some help". | Re-record: the installed clip is the H-102 cut. Covers the map's "The reliquary seal parts." |
| kill.sin_harvester (D05) | The Sin-Harvester is dead. His Archive stands open. | rewrite | The Sin-Harvester is dead, short a limb or four. His Archive is open. | Deadpan; tiny pause before "or four". | Callback to his "four new limbs for me". Covers the map's iris line. |
| kill.conductor (D10) | The Conductor is dead. His halls have gone quiet. (Implant: Converter.) | rewrite | The Conductor is dead. The Grounding Rod at the coil's foot is the quick way down. Mostly safe. | Practical; "Mostly safe." flat. | Covers the map's "The Grounding Rod hums at the coil's foot." |
| kill.ssekh (D12, the first lord) | Lady Ssekh is dead. | rewrite | Lady Ssekh asked for a little blood. She has provided most of it herself. Two thrones left. | Mock courtesy. | Callback to her quote; covers the map's "two thrones are left". |
| kill.mraal (D12, the second lord) | Lord Mraal is dead. (Implant: Adrenaline Gland.) | rewrite | Lord Mraal never said a word. He has kept that up. One throne left. | Deadpan; a beat before "He has kept that up". | Mraal "does not speak"; covers "one throne is left". |
| kill.xith (D12, the third lord) | Lord Xith is dead. (Implant: Kinetic Coil.) | cut (voice) | (no spoken line; the text becomes the tag alone: "Implant: Kinetic Coil.") | — | directive.court speaks for him in the same event; two clips would start together. |
| kill.hierarch (D13) | The Hierarch is dead. His reactor's cage is open: break the core. (Implant: Siphoner.) | rewrite | The Hierarch is dead. His ship is not, yet. The reactor's cage is open: break the core. | Urgent but calm. | Keeps the instruction; covers the map's "the reactor's cage unclenches". |
| new.kill_vharg (D02 Kennelmaster Vharg; needs a kills[] row and a once-bit) | (none) | new | Kennelmaster Vharg is dead. His hounds are unlikely to mourn him. | Flat. | One of the two named bosses with no line. Works whether or not he opened the cages first. |
| new.kill_swollen (D06 The Swollen, Bile Bloat C; needs a kills[] row and a once-bit) | (none; its burst narration "The Bile Bloat bursts. Choking bile splashes over you!") | new | The Swollen has burst. Most of it is now on you. | Sympathetic in the most distant way. | The other boss with no line; plays after the burst narration (note 2). |

## 5. Counters, implants and objectives

| Trigger id | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| counter.pod (Kreegfall pod 1-11 of 12) | Pod destroyed. {count} of 12. | keep (text, unvoiced) | Pod destroyed. {count} of 12. | — | A counter heard eleven times must stay silent. |
| new.pod_first (Kreegfall pod 1 only, before the counter text) | (none) | new | One pod burned. The other eleven have noticed. | Low, slightly ominous. | One voiced pod, so the pod hunt gets a voice once. Optional; the counter text follows on the next pod. |
| counter.shelf_pod (Shelf pod 1-7 of 8) | Pod destroyed. {count} of 8 on the Shelf. | keep (text) | Pod destroyed. {count} of 8 on the Shelf. | — | As above; no second first-pod line, it would repeat the joke. |
| objective.hornholt_muster (next Vharakesh load after the shield falls) | Hornholt is mustering. Every defender of the hive city stands to arms. | rewrite, voice it | Hornholt is mustering. Every defender of the city at once, which does at least save time. | Unbothered. | A big moment that had no voice; follows the Crown line's "Hornholt has noticed". |
| objective.hornholt_counter | Hornholt: {defenders} defenders, {spires} spires left. | keep (text) | Hornholt: {defenders} defenders, {spires} spires left. | — | Counter. |
| objective.hornholt_radar (ten or fewer left; Wizard Eye + Detect Life) | The Lantern marks the last of Hornholt's defenders for you. | rewrite, voice it | The last few are marked. Hiding in a burning city was always a poor plan. | Dry, a little pitying. | First person instead of a third-person note about the Lantern; says "the last few", not "ten", since fewer may be left. |
| objective.creep_beacon_lit (Creep beacon woken, Web beacon 2) | The Lantern reaches into the pylon. The beacon wakes: a second gate on the web. | rewrite, voice it | The beacon is awake: a second gate on the web. The Ancients built well, when anyone let them finish. | Quiet pride, then a dry edge. | Lore: the Kreegan always destroy the Web. First person replaces the third-person narration. |
| objective.creep_beacon_refused | Living creep chokes the pylon. Burn it away first. | keep (text) | Living creep chokes the pylon. Burn it away first. | — | Clear instruction; repeated clicks should not repeat a voice. |
| objective.relay (Ancient relay, once, +5 to the lowest stat) | The Lantern wakes the relay. +5 {stat} (permanent). | rewrite, voice it | An Ancient relay, still listening. It thinks you could be improved, and it is not wrong. (+5 {stat}, permanent.) | Fond teasing. | The stat cannot be spoken in a fixed clip, so it moves into the shown tag (as the implant tag). |
| new.lectern (D05 Archive lectern, first use; after its narration) | (narration kept: "The lectern wakes. Ancient grafts slide out of the cradles, ...") | new | The hive kept these grafts for an age and never learned to fit them. You managed it in a minute. | Grudging compliment. | A special objective with narration only. Not a teacher (H-91): it remarks, the lectern teaches. Only if it can play after the narration. |
| implant.lectern_new, implant.lectern_none | (narration) | keep | — | — | Text works. |
| implant.vault (Archive spire vault opened) | An Ancient graft rests in the vault's cradle. (Implant: {item}.) | keep (narration) | — | — | directive.ruins already speaks about the vault. |
| implant.suffix | {line} (Implant: {item}.) | keep | — | — | Shown tag, not spoken. |
| implant.suffix_alone | Implant: {item}. | keep | — | — | Now also used by kill.xith. |
| implant.drop | Cut from the {monster}: {implant}. | keep (text) | — | — | Frequent; must stay silent. |

## 6. Special objectives that stay narration

No Lantern line on purpose: the narration carries the mechanic, the events repeat, and a voice on each would turn the
companion into a commentator.

| Trigger (inventory section 6) | Verdict | Why |
|---|---|---|
| Ashgate tent burned (1-3 of 4) | keep narration | Repeats; Raze Ashgate speaks at the end. |
| Brood heart / spire falls (1-5 of 6) | keep narration | Repeats; the counter and the radar line cover it. |
| D05 pyres lit (1-4), High Pyre ward | keep narration | The narration explains the gate and the ward. |
| D06 ganglion cut (1-4) | keep narration | Mechanic text; the Gullet line speaks at the kill. |
| D08 capacitor column (1-4) | keep narration | Mechanic text. |
| D11 anchor horn (1-4), Gatekeeper appears | keep narration | The Gatekeeper's arrival reads better as narration; the Lantern speaks when the gate shuts. |
| D12 Great Doors bolts, each lord rises | keep narration and the two boss quotes | The quotes are the setup the Lantern's kill lines answer. |
| D13 throne conduits (1-4), Hierarch falters | keep narration | Mechanic text. |
| D14 root hearts, egg sacs, Queen phases | keep narration | The finale fight; the Lantern waits for the end. |
| Planet cleansed message box (map.d14.490) | keep | The finale line leaves the sky to this box. |
| Hesper.say narrations (wells, casks, boss mechanics) and map status texts | keep | Narration, not the Lantern. |
| map.cinder.62, map.cinder.130, map.cinder.158 (retired Cinder Reach) | cut | Retired map (H-45). |

## 7. Dialogue (followers panel)

| Trigger id | Current text | Verdict | Your line (text) | Note | Why |
|---|---|---|---|---|---|
| dialog.greeting | The Lantern hums. "Directives stand. Ask." | rewrite | The Lantern hums, as if it had been waiting. "Ask." | — | Static text: it must also read right after the finale, when no Directives stand. |
| dialog.topic_50001_offworld .. 50005_offworld (5 rows) | The Lantern dims. "... is read on Hesper." / the Signal text | keep | (unchanged) | — | Off-Hesper fallbacks, rarely seen; they work. |
| dialog.directives_done | Every Directive on this world is complete. | rewrite | Every Directive on this world is complete. Hesper has nothing left to ask of you. | — | One small line of feeling in text; does not repeat the finale's words. |
| dialog.directives_list | Open Directives. / {list} | keep | — | — | UI. |
| dialog.status_purged, status_pods, status_none, status_cleansed, status_infested | (templates) | keep | — | — | Status readouts. |
| dialog.signal_open | A second signal answers on the web. It is too faint to follow while this hive lives. | keep | — | — | Already in voice. |
| dialog.signal_cleansed | The second signal is clear now: a frozen moon, further out on the web. | keep | — | — | Already in voice; the hook to the next planet. |
| dialog.implants_none | You carry no grafts I can read. The Archive of the Eaten keeps that knowledge. | keep | — | — | Works. |
| dialog.implants_level | No one teaches grafts. They grow with your skill, ... (Implants {level}.) | keep | — | — | Rules text the player needs. |
| dialog.crown_* (8 rows) | The Crown's shield is down. / holds: {count} of 3 ... / Hornholt is ash. / ... | keep | — | — | Status readouts. |
| hint.beachhead | Beachhead: The Gate Mesa, where the party landed. | rewrite | Beachhead: The Gate Mesa, where you landed. | — | The Lantern talks to the party, not about it. |
| hint.* (the other 25) | (as in directives.yml) | keep | — | — | Clear directions; they work as text. |
| web.locked_hint, web.open_hint, web.signal_message | (UI) | keep | — | — | UI text, not the Lantern. |

## Counts

- Voiced lines in this draft: 60 (22 re-records, 14 first voices for lines that had text, 4 objective lines voiced for
  the first time, 20 new). At about 31 credits a line, about 1,860 credits for one take each.
- Kept: 55 Lantern rows (4 counters and the refused-beacon text, 3 implant tags, 23 dialogue texts, 25 hints), plus
  the narration rows of section 6.
- Rewritten: 43 (the 22 voiced lines including the Web greeting, 14 kill/Directive lines that had text and no clip,
  the Hornholt muster, the 3 third-person lines about the Lantern, the greeting, directives_done, hint.beachhead).
- New: 20 (14 dungeons, Vharg, the Swollen, return, leave, first pod, lectern).
- Cut: 4 (kill.xith's voice, the three Cinder Reach narrations).

## Alternatives for the lines I am least sure of

1. **arrival.hesper**: "Lantern online. Welcome to Hesper. The Kreegan have eaten it; we are here to return the favour." (more
   joke, less information) or "Lantern online. This is Hesper, a Kreegan hive. It will not be one for long. Directives
   follow." (less joke, more promise).
2. **web.first_open**: "Gate network online. After the Silence, one thread still answers. It leads somewhere on fire."
3. **new.hesper_return**: "Back on Hesper. The hive has been busy in your absence. So, I suppose, have you." (drops the
   "I did, somewhat" admission if the round finds it too soft).
4. **new.map_d06**: "Down the throat, on purpose. I have stopped asking why." (if "I will stay at the back" reads as a
   mechanics nod).
5. **directive.brood**: "The hive is silent. The Ancients waited a long time for someone to do that. Thank you." (warmer, more
   lore; loses the callback to Directives).

## Technical notes

1. **Overlaps found by the inventory.**
   - The 13 boss-death map lines on a 2-second timer (D01-D08, D10, D12 x3, D13) replace the Lantern's text. Each
     Lantern line above carries the fact its map line gave (hoard seal, kennels, Custodian, Brood Mother's hoard,
     reliquary or Archive, Pylorus, Tail Vault, forge vault, Grounding Rod, thrones and treasury, reactor cage), so the
     map status text can be dropped in gen.py / wiring.yml and the Lantern line left alone.
   - Last ward plus Break the Crown in one event: play only directive.crown (its text and clip); the ward's journal
     and rewards still close. The crown line is written to stand alone and is order-free.
   - Lord Xith plus Depose the Court in one event: directive.court speaks; kill.xith shows only its implant tag.
   - Ward I, II and III each start a cinematic in the same event (hh_d05.lua:84, hh_d07.lua:242, hh_d10.lua:295) and
     the map's own ward status text replaces the Lantern's. Play the Lantern's ward line from the cinematic's
     doneEvent (`evt.PlayCinematic(id, doneEvent)`), and drop the map's "Ward II/III is broken ..." status lines.
     The D10 egg-cluster status that replaces both ward texts should move after the cinematic as well.
2. **Lines that follow narration** (dungeon first entries, the lectern, the Swollen): show the narration first and
   start the Lantern line after the narration's own reading time, on a map timer as the boss-death texts already use.
   Guard the dungeon lines with a QBit or a saved global, not a map variable, or they replay after a refill.
3. **Nothing queues Lantern clips.** A one-slot rule in `Hesper.say` would help: a new Lantern line stops the previous
   Lantern clip. That also covers rapid kills (the Hornholt muster and the radar line in the same minute).
4. **Leaving Hesper.** on_leave 64103 runs as the map unloads, so its clip and status line may be cut by the transition.
   If no hook before travel exists, drop new.hesper_leave; new.hesper_return matters more.
5. **"Cinder Reach" leftovers.** hh_lantern_pods and hh_lantern_ashjaw say "Cinder Reach" and must be re-recorded.
   directive.beachhead's "the crucible under the crater" is also from Cinder Reach (the Imp Crucible is in Ashgate).
   The three map.cinder.* lines are in a retired map. hh_lantern_high_pyre is the H-102 cut. Internal keys
   (`cinder_purged`, region key `cinder`) are not player-visible and can stay. `devdocs/hesper/README.md` still
   describes slice 1 as "Cinder Reach"; outside this lane.
6. **Volume channel.** All `Hesper.say` clips play in the Ui group on the sound-effects volume; only the Web greeting
   uses the voice volume. Every Lantern clip should play as Speech (a voice flag on `Hesper.say`, or a separate
   `Hesper.speak` that calls `playSoundByName(..., Speech)`), so the voice slider controls the companion and narration
   sounds stay on effects.
7. **Delivery settings.** Dry humour needs a little inflection: River at stability 0.85 reads every line as an
   announcement. Try about 0.65-0.7 on a few test lines (Gap fort, Gullet, the finale) before the full batch, and keep
   the ring-modulation treatment light enough that "It is worse." still lands. Full stops in the text are the pauses;
   keep them in the job text.
8. **Spoken versus shown.** The implant tag and the relay's new "(+5 {stat}, permanent.)" tag are shown after the
   spoken words, never spoken. Everything else in a voiced row's status text must match the clip word for word.
