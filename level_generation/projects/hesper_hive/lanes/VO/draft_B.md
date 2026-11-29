# Lantern voice: draft B (round 1, 2026-11-28)

Writer B, working from `inventory.md` / `inventory.json`, `world/source/directives.yml`, `devdocs/hesper/README.md`,
the concept page (`concept/site/index.html`), `design/kreegan_world/LORE.md` "Canon", `world/source/monsters.yml` and
the map narration in the JSON.

## How I read the character

- An Ancient machine built for one job: find the Kreegan and end them. On Hesper that has never been hard, so it has
  stopped being impressed. The humour is understatement, calm arithmetic about horror, and small observations of the
  party's habits (going where nothing obliges them, getting efficient at burning pods).
- It speaks in the first person now, but rarely ("I", "my makers"). The cold blue light is the only thing of the
  Ancients left on the planet, and things of the Ancients keep turning up eaten: the Derelict, the Custodian, the
  Ruin Warden, the relays, the gates. Those lines are where its feeling shows, quietly, never as a speech.
- Bosses stay frightening. The Lantern is dry *after* the kill and plain *before* the fight (D11 Gatekeeper, the
  Queen).
- It speaks sparingly. Step-by-step boss mechanics (pyres, ganglia, columns, horns, bolts, conduits, sacs) keep their
  narration with no Lantern line, so the lines it does speak stay welcome.
- Every Ward line avoids a fixed "two wards left / one ward left": the wards can be broken in any order (Ward II
  before Ward I is possible on Kreegfall). The live count stays in the Crown topic.

Delivery for River (calm, neutral, stability 0.85): the dryness lives in the pause before the last clause, never in
pitch. No smile in the voice. A full stop is a beat; a semicolon a half beat. Seconds are estimates at about 17
characters a second after the treatment.

## The lines

Ids are the inventory's; rows for triggers with no line use a proposed id (`map.<key>.lantern`, `kill.<key>`,
`objective.<key>`, `return.*`, `leave.*`). "Text only" rows have no voice and are not spoken.

### Web of Worlds, arrivals, leaving

| Trigger id (from the inventory) | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| web.first_open (Web screen first opened, QBit 120061) | Gate network online. An active thread leads to Hesper. | rewrite | Gate network online, what is left of it. One thread still holds. It leads to Hesper. | Slow, a little distant; a pause after "online," and before "It leads". About 4.5 s. | Its first words ever, heard at home. "What is left of it" carries the Silence and the broken Web in five words; "still holds" makes Hesper sound like a place worth fearing without saying so. Fits the 5 s status. |
| web.locked_hint | The gate web is silent. Finish the campaign of Enroth, Antagarich or Jadame to wake it. | keep | (text only) | | UI hint; clear as it is. |
| web.open_hint | Travel between worlds through the Ancients' gates. | keep | (text only) | | UI hint. |
| web.signal_message | A faint answer from far out on the web, beyond any gate the Ancients built. | keep | (text only) | | Good, quiet hook. |
| arrival.hesper (first landing, QBit 120000, Gate Mesa) | Lantern online. This world is a Kreegan hive. Directives follow; each one pays the moment it is done. | rewrite | Lantern online. Welcome to Hesper, a Kreegan hive. The ones on this mesa have already noticed you. | Even and polite through "hive", then flatter: the welcome is the joke. About 5.5 s. | The user's "welcome" sound. The irony is that the welcome is the Kreegan on the mesa, which is also Beachhead's first job. Drops the mechanics talk ("pays the moment it is done"); the journal says that. |
| return.hesper (new: back on Hesper after a trip home; needs a "left Hesper" flag set in on_leave 64103) | (none) | new | Three variants, one per return, rotating: (1) Back on Hesper. The hive has not forgiven you. It does not know how. (2) You came back. I had wondered. (3) Hesper again. The ash has not changed, and neither have the Kreegan. | (1) level, a beat before "It does not know how". (2) quiet, almost warm. (3) weary. 2-4 s each. | The inventory found nothing plays on returning. Rotation keeps it from wearing out; at most once per return. |
| return.hesper_cleansed (new: back on Hesper after End the Brood) | (none) | new | Hesper is quiet now. I am still getting used to it. | Soft, slower than usual. About 3 s. | After the finale the world is empty of Kreegan; the Lantern admitting it has nothing to do is the companion note. |
| leave.hesper (new: leaving Hesper, on_leave 64103) | (none) | new | Go home and rest. The hive will not. | Plain, a beat after "rest". About 2.5 s. | Short stakes reminder. See technical note 4: on_leave may be too late to play it; the Web screen's travel button is the safer hook. |
| map.kreegfall.lantern (first arrival on Kreegfall) | (the planet arrival plays) | keep (covered) | (arrival.hesper) | | The first landing always is Kreegfall's Gate Mesa; one line is enough. |
| arrival.vharakesh (first landing, QBit 120056) | The Brimstone Shelf. The red dome on the horizon is the Crown: three wards hold it. A gate beacon wakes here. | rewrite | The Brimstone Shelf. The red dome is the Crown; the Queen is under it. This beacon is awake, for quick departures. | Tour-guide flat; "for quick departures" drier and slower. About 6.5 s. | "Three wards hold it" is wrong if Ward I or II is already broken (both are on Kreegfall). Naming the Queen gives the finale a place on the horizon; the beacon remark is practical and dry. The Lantern knows "one brood" since Beachhead, so it knows there is a queen. |

### Directive completions

| Trigger id | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| directive.beachhead | Gate secured. Kreegan signatures: four regions, one brood. Nearest target: the crucible under the crater. | rewrite | The mesa is clear. Kreegan in four regions, one brood, a great many of them. The nearest is the crucible in Ashgate. | Report voice; "a great many of them" slower, understated. About 6.5 s. | Keeps the useful scan and the pointer, fixes "under the crater" (the hint puts the Imp Crucible in Ashgate), and adds one dry understatement. |
| directive.crucible | The Crucible Mother is dead and her vents are cold. Four embers survived her. Use them. | rewrite | The Crucible Mother is dead. Four of her embers survived, which is more than she did. Her hoard is open. | Flat; a beat before "which is more than she did". About 6 s. | Folds in D01's death narration ("the seal on the hoard softens"), which now overwrites the Lantern within 2 s, so the map line can go. |
| directive.kennels | Three-Jaws is down. The packs on the roads have lost their alpha. | rewrite | Three-Jaws is dead. The packs on the roads have lost their alpha, and will not take it well. | Even; the tail line low. About 5 s. | Keeps the consequence (the packs), adds the dry warning. D02's "Three-Jaws is dead. The kennels are empty." can go. |
| directive.derelict | An Ancient armoury, mostly intact. Take the blaster. Its cell still holds. | rewrite | My makers' armoury. The hive ate most of it, but one blaster is whole. Point it at whatever did the eating. | First sentence quiet, almost private; the last one crisp. About 6 s. | The Derelict is the Lantern's own people's ship: first place its feeling shows. Matches D03's narration ("Most racks are empty, but one blaster is still whole"). |
| directive.ward1 | Ward Heart I is broken. Two wards still hold the Crown's shield. | rewrite | The first Ward Heart is broken. Somewhere under the Crown, something felt that. | Low and slow on the second sentence. About 4.5 s. | Stakes instead of arithmetic, and correct in any ward order. Plays under the Ward I cinematic (technical note 2d). |
| directive.pods (Burn the Pods: Kreegfall) | Last pod burned. Kreegfall is purged and nothing new will hatch here. | rewrite | That was the last pod. Kreegfall is purged. Nothing new will hatch here, though the old ones have not been told. | Matter-of-fact; the "though" clause dry. About 6.5 s. | Replaces the Cinder Reach clip. Reminds the player the region still has monsters without nagging. |
| directive.raze | Ashgate burns. Its stores are open, and the Well of Fury in its square is yours. | rewrite (voice) | Ashgate burns. Its stores are open, and the Well of Fury is yours. It is named honestly. | Even; "It is named honestly" after a full beat. About 5 s. | The Well gives +40 Might for -40 Intellect: the warning is the joke. |
| directive.clutch | The Brood Mother is dead. Her clutch will not hatch again. | rewrite (voice) | The Brood Mother is dead. A few thousand Kreegan will now never be born. Her hoard is open. | Calm arithmetic; no relish. About 5.5 s. | Horror stated as a figure. Folds in D04's death narration (hoard). |
| directive.gullet | The Gullet Maw is dead. The throat has stopped breathing. | rewrite (voice) | The Gullet Maw is dead, and the throat has stopped breathing. I would still not touch the walls. | Plain, then a touch of distaste. About 5.5 s. | Dry advice instead of a second report. D06's "The Pylorus slackens" can stay first (technical note 2a). |
| directive.ward2 | Ward Heart II is broken. One ward still holds the Crown's shield. | rewrite (voice) | The second Ward Heart is broken. The Tyrant can be hurt now. He has never had to learn how. | Practical, then the last sentence quietly. About 5.5 s. | Fires with the Tyrant alive (the ward shields him), so the useful news is that he is now vulnerable. Replaces D07's "Ward II is broken. The Tyrant's bone armour dulls.", which cuts it today. |
| directive.tyrant | The Ossuary Tyrant has fallen. The bone halls are quiet. | rewrite (voice) | The Ossuary Tyrant has fallen. He never staggered once, right up to the end. The Tail Vault is open. | Level; "right up to the end" slower. About 6 s. | Uses his mechanic (never staggers) as the observation. Folds in D07's death narration (Tail Vault). |
| directive.ashjaw | Ashjaw is dead. The nights in Glassfall will be quieter. | rewrite | Ashjaw is dead. The nights in Glassfall will be quieter, by this world's standards. | Even; the qualifier drier. About 4.5 s. | Replaces the Cinder Reach clip; the qualifier keeps it from sounding like a fairy tale ending. |
| directive.gapfort | The Gap fort is broken. The jaw gate opens on the Brimstone Shelf. | rewrite | The Gap fort is broken and the jaw gate is open. The Brimstone Shelf lies beyond. It does not get better. | Report, then the last sentence flat and short. About 6 s. | Practical news plus a warning that the second map is harder. |
| directive.guns | The gun ridges are silent. The road to the Crown is open to walk. | rewrite (voice) | The gun ridges are silent. You may walk to the Crown now, instead of running. | Even, a slight dryness on "walk". About 4.5 s. | Turns "open to walk" into an observation of how the party has been crossing that road. |
| directive.shelf_pods | Last pod on the Shelf burned. The Brimstone Shelf is purged. | rewrite (voice) | The last pod on the Shelf is ash, and the Brimstone Shelf is purged. You are getting efficient at this. | Report; the last sentence neither praise nor complaint. About 6 s. | The second pod purge: the Lantern remembers the first. Different opening from directive.pods. |
| directive.ruins | The Warden's core is cold. The Archive spire's vault is open, and a graft waits inside. | rewrite (voice) | The Warden's core is cold. The hive had grown into it, as it grows into everything of ours. The spire's vault is open. | Quiet, slightly slower than usual in the middle sentence. About 6.5 s. | The Ruin Warden is an Ancient machine (monsters.yml `machines2`, grafted Custodian model) guarding an Ancient tower. The graft itself is named by the vault's narration. |
| directive.forge | The Forgemaster is dead and his columns are dark. The Hellforge is cold. | rewrite | The Forgemaster is dead, and the Hellforge is cold for the first time in an age. His racks are open. | Measured; "for the first time in an age" with weight. About 6 s. | Folds in D08's death narration (forge-locks open). |
| directive.matriarch | The Cinder Matriarch is dead. Her whelps will not fly over the Shelf again. | rewrite | The Cinder Matriarch is dead. Nothing made you come here for her. I am glad you did. | Plain, then genuinely warm on the last sentence, no smile. About 5 s. | The optional hardest dungeon: it notices the party chose it. One of the few open-feeling lines. |
| directive.ward3 | Ward Heart III is broken. The storm is breaking with it. | rewrite | The third Ward Heart is broken, and the storm breaks with it. Listen. That is the Shelf without thunder. | Slow; "Listen." alone, then hushed. About 6 s. | The storm ending is a real change on the map (H-70); the line points at it. See technical note 2b: it shares an event with directive.crown. |
| directive.crown | All three wards are down. The Crown's shield is falling, and Hornholt is mustering. | rewrite | That was the last Ward Heart. The Crown's shield is falling, and everything under it knows who did it. | Grave, unhurried; the menace in the last clause, not the volume. About 6 s. | Correct whichever ward is last. Drops "Hornholt is mustering", which the muster line says on the next Vharakesh load. |
| directive.gate | The Demon Gate is shut. Nothing more comes through. | rewrite | The Demon Gate is shut. Nothing more comes through; whatever waits on the other side can go on waiting. | Firm first sentence, the rest drier. About 6 s. | Keeps the practical fact (surges stop) and keeps the other side frightening. |
| directive.court | The court is deposed. The Forsaken Palace has no masters left. | rewrite | Lord Xith is dead, and the court with him. I hope he was entertained. The treasury is open. | Flat courtesy on "I hope he was entertained". About 5.5 s. | Xith rises last, so his kill and the Directive land in one event (technical note 2e). One line answers his boss quote ("Now entertain me") and folds in D12's "the treasury opens". |
| directive.hornholt | Hornholt burns. Its treasury is open, and the Hive Nectar in its square is yours. | rewrite | Hornholt burns. It was the hive's last city on Hesper. Its treasury and its Hive Nectar are yours. | Slower than usual; the second sentence weighed. About 5.5 s. | A real milestone, said plainly. |
| directive.ship | The reactor is dead. The Descent is open. | rewrite | The reactor is dead, and the ship has finally stopped breathing. The Descent is open. She is at the bottom. | Even, then "She is at the bottom" low. About 6 s. | Pays off D13's "still breathing" and points at the Queen. |
| directive.brood (the finale, before the message box) | Directive complete. The hive is silent. Hesper is yours to walk. | rewrite | The Queen is dead, and the hive is silent. My makers waited fifteen hundred years to hear that. Thank you. | The slowest line in the set. Long pause before "Thank you", said simply. About 6.5 s. | The Kreegan appeared about 1500 years ago and the Ancients concluded they must be wiped out (LORE canon, Melian and Escaton): the Lantern's purpose, done. The dryness is all understatement; the feeling is the last two words. The message box after it stays. |
| directive.vreth | Huntmaster Vreth is dead. The Blooding Ring is empty. | rewrite (voice) | Huntmaster Vreth is dead. He wanted a worthy hunt. He seems to have found one. | Neutral; "seems" dry. About 4.5 s. | An optional duel; the Lantern credits the party sideways. |

### Boss kills without a Directive

| Trigger id | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| kill.custodian (D03) | The Custodian has stopped. Its rifle still holds a charge. | rewrite | The Custodian has stopped. It kept its post far longer than anyone should have asked. Its rifle still holds a charge. | Quiet, slow middle sentence; the last one back to practical. About 6.5 s. | The Grafted Custodian is an Ancient guardian with flesh grown through it: the Lantern's kin. Keeps the loot pointer. |
| kill.high_pyre (D05) | The High Pyre is ash. | rewrite | The High Pyre has gone out. I did not know they could. His reliquary is open. | Flat; "I did not know they could" mildly curious. About 4.5 s. | Fire creature, fire joke kept to observation, not a pun. Folds in D05's "The reliquary seal parts." |
| kill.sin_harvester (D05) | The Sin-Harvester is dead. His Archive stands open. | rewrite (voice) | The Sin-Harvester is dead, and his borrowed limbs with him. The Archive stands open. | Even, slightly cold. About 5 s. | He grafts limbs from captives (his quote, the cradles); the line remembers it. |
| kill.conductor (D10) | The Conductor is dead. His halls have gone quiet. | rewrite (voice) | The Conductor is dead. The Grounding Rod will take you down. I would not look at the drop. | Practical; the advice drier. About 5 s. | The rod is the way out ("one long fall of light"); the map narration that names it now overwrites the Lantern. |
| kill.ssekh (D12) | Lady Ssekh is dead. | rewrite (voice) | Lady Ssekh is dead. She did get a little blood first. Her own. | Even; "Her own." after a beat, very flat. About 4 s. | Answers her boss quote ("A little blood first, I think"). |
| kill.mraal (D12) | Lord Mraal is dead. | rewrite (voice) | Lord Mraal is dead. He never said a word. I found that restful. | Flat, faintly relieved. About 4 s. | Mraal "does not speak" (D12 narration); the joke is the contrast with his peers. Its "(Implant: ...)" suffix stays. |
| kill.xith (D12) | Lord Xith is dead. | cut (folded into directive.court) | (none) | | Xith is always the last lord, so his kill fires Depose the Court in the same event; two lines would start together. If the order can change, keep "Lord Xith is dead. I hope he found it entertaining." for this row and give the court line without its first sentence. |
| kill.hierarch (D13) | The Hierarch is dead. His reactor's cage is open: break the core. | rewrite (voice) | The Hierarch is dead and the reactor's cage is open. Break the core, then do not stand near it. | Urgent but calm; the last clause dry. About 5.5 s. | Keeps the instruction, adds the warning. His "(Implant: ...)" suffix stays. |
| kill.vharg (new: Kennelmaster Vharg, D02) | (none) | new | Kennelmaster Vharg is dead. The hounds do not seem to miss him. | Flat. About 3.5 s. | A named boss with no line. Safe whether he dies before or after he opens the cages. |
| kill.the_swollen (new: The Swollen) | (none) | new | The Swollen has burst, generously. It will wash off. Most of it. | Even, a beat before each of the last two sentences. About 4 s. | Giant Bile Bloat that bursts in poison over the party; the joke is what lands on them. Note: maps/d07/gen.py:748 places it in D07's cathedral, not D06 as the inventory says. |

### First entry of each dungeon (once per game; see technical note 3)

The narration lines stay as they are: they describe the place and the Lantern line adds its view. None of these
repeats the narration's facts.

| Trigger id | Current text (the narration there now) | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| map.d01.lantern (Imp Crucible) | Imp Crucible. The Crucible Mother pours Cinderlings from three vents below. | new | They pour imps here the way your smiths pour nails. Break the vents first. She does not run out. | Matter-of-fact; "She does not run out" flat warning. About 5.5 s. | First dungeon: teaches the vent mechanic in character. |
| map.d02.lantern (The Kennels) | The Kennels. Kennelmaster Vharg keeps the hounds caged; the alpha, Three-Jaws, is penned at the far end. | new | The hounds are fed here. Judging by the bones, they are fed well. | Slow, observational. About 4 s. | Horror by calm observation; short because the narration is long. |
| map.d03.lantern (The Derelict) | The Derelict: an Ancient ship the hive is eating. Its armoury is forward, past the junction. | new | One of my makers' ships, half digested. I would rather not look either. The armoury is forward. | Quieter than any line so far; the last sentence back to business. About 5.5 s. | The first time the Lantern shows it minds. "Either" assumes the party flinched too. |
| map.d04.lantern (Spawning Pits) | The Spawning Pits. Something below breathes in time with the eggs. | new | A nursery. Do not linger by the eggs; they take it as an invitation. | Plain, slightly dry on "invitation". About 4 s. | The eggs hatch when the party comes close: advice disguised as manners. |
| map.d05.lantern (Hall of Sins) | Four pyres stand cold in the chapels of the Hall. Light them and the altar stair will open. | new | A temple to four sins. The Kreegan were being modest; they have more. The first Ward Heart is at the altar. | Dry on "being modest"; practical on the Ward. About 6 s. | Greed, Hunger, Pride, Wrath keepers; names the first Ward Heart's place (H-35: Ward I at its altar). |
| map.d06.lantern (The Gullet) | The Gullet. It breathes. Every breath smells of acid. | new | We are inside something alive, and it is hungry. Keep moving. Standing still is what food does. | Low, unhurried, slightly uneasy. About 5.5 s. | Acid pools and swallowing floors: practical and grim. |
| map.d07.lantern (Ossuary of the Eaten) | The Ossuary of the Eaten. The Leviathan's bones are full of other bones. | new | Something enormous died here. The Kreegan have been adding to it ever since. The second Ward Heart is at the far end. | Even; "adding to it" dry. About 6.5 s. | Names the second Ward's place, as D05 does for the first. |
| map.d08.lantern (The Hellforge) | The Hellforge. The rock itself is hot, and somewhere below, hammers fall. | new | Their war-forge. Most of what has been shooting at you was made here. The rest is being made now. | Brisk; the last sentence flat. About 5.5 s. | Ties the dungeon to everything the party fought on the Shelf. |
| map.d09.lantern (Hellwyrm Roost) | Hellwyrm Roost. The air tastes of sulphur and old blood. Something enormous breathes below. | new | Hellwyrms nest here, and their mother is large. Nothing obliges you to go further. I expect you will anyway. | Calm; the last sentence resigned, not teasing. About 6 s. | Optional and the hardest medium dungeon; the Lantern knows the party's habits. Sets up the Matriarch kill line. |
| map.d10.lantern (Storm Spire) | The Storm Spire. The whole rock hums, and far above, the storm is being drawn down into it. | new | The storm over the Shelf is made here, on purpose. The third Ward Heart is at the top. So is the lightning. | Even; "So is the lightning" after a beat. About 6 s. | Names the third Ward; warns about the Conductor's turrets. |
| map.d11.lantern (The Demon Gate) | The Demon Gate. Its fire breathes like a furnace, and the yard shakes with every breath. | new | My makers built gates to join worlds. This one only brings Kreegan. Break its anchors and it closes. | Serious, no dryness on the first two sentences; practical on the last. About 5.5 s. | Lore: the Web was the Ancients' and the Kreegan always break it. The contrast is the line. |
| map.d12.lantern (The Forsaken Palace) | The Forsaken Palace. The court still sits, though the kingdom it ruled was eaten long ago. | new | Their nobles keep court here: three lords, three thrones, no subjects left. They will be glad of visitors. | Courtly flatness; "glad of visitors" ominous. About 6 s. | Sets up the three duels; does not steal Xith's "entertain me". |
| map.d13.lantern (The Hive-Ship) | The Hive-Ship. It crashed alive, and it is still breathing. | new | The ship that brought them, still alive. Its reactor holds the way down to the Queen. Stop its heart. | Grave, steady. About 5.5 s. | Points at Kill the Ship and the Descent. No MM6 callback: the party may come from MM7 or MM8. |
| map.d14.lantern (The Brood Throne) | The Descent. The rock is warm, and it breathes. | new | This is the bottom of the hive. She knows you are coming. She has never needed to worry before. | Slow, almost hushed; no irony in the voice, only in the last sentence. About 5.5 s. | The finale's approach: the stakes first. |

### Special objectives and events

| Trigger id | Current text | Verdict | Your line (exact words) | Delivery note | Why |
|---|---|---|---|---|---|
| counter.pod (Kreegfall pod 1-11 of 12) | Pod destroyed. {count} of 12. | keep | (text only) | | A counter heard eleven times must stay silent. |
| counter.shelf_pod (Shelf pod 1-7 of 8) | Pod destroyed. {count} of 8 on the Shelf. | keep | (text only) | | Same. |
| counter.pod_half (new: pod 6 of 12 and pod 4 of 8, voiced once each) | (the counter) | new | Half the pods are gone. The other half will have noticed. | Flat. About 3.5 s. | One voiced beat in a long purge; the same clip serves both maps. The counter text stays and shows after it (technical note 2a's order). |
| objective.hornholt_muster (next Vharakesh load after the Crown falls) | Hornholt is mustering. Every defender of the hive city stands to arms. | rewrite (voice) | Hornholt is mustering. The whole city has stood to arms. They seem to have heard about you. | Even; "They seem to have heard about you" dry. About 5.5 s. | The moment the last fight starts; it now has the news the Crown line used to carry. |
| objective.hornholt_counter (each kill while mustered) | Hornholt: {defenders} defenders, {spires} spires left. | keep | (text only) | | Counter. |
| objective.hornholt_radar (ten or fewer left; Wizard Eye + Detect Life) | The Lantern marks the last of Hornholt's defenders for you. | rewrite (voice) | Hornholt is nearly empty. I have marked the last of its defenders. They cannot hide from me now. | Calm, quietly certain; no menace in the pitch. About 5.5 s. | Was third person; now it is the Lantern doing what it was built for. |
| objective.creep_beacon_lit (Creep beacon, QBit 120052) | The Lantern reaches into the pylon. The beacon wakes: a second gate on the web. | rewrite (voice) | This pylon was ours once. It still knows me. The beacon is awake: a second gate on the web. | Soft on "It still knows me", then plain. About 5.5 s. | Third person to first; a small moment of recognition. |
| objective.creep_beacon_refused | Living creep chokes the pylon. Burn it away first. | keep | (text only) | | Clicked repeatedly; a clear instruction. |
| objective.relay (Ancient relay, once) | The Lantern wakes the relay. +5 {stat} (permanent). | rewrite (voice + text) | Spoken: An Ancient relay that still works. On this world, that makes it a rarity. Text: An Ancient relay that still works. On this world, that makes it a rarity. (+5 {stat}, permanent.) | Mild, appreciative. About 4.5 s. | Third person to first; the stat stays in the text as a parenthesis, like the implant suffix. |
| objective.lectern (new: Implants learned at the D05 Archive lectern, first use) | narration: The lectern wakes. Ancient grafts slide out of the cradles, and the knowledge of fitting them burns into your minds. (Implants learned.) | new (after the narration) | The Archive kept those grafts from the hive. Wear them well; they waited a long time. | Quiet, slightly formal. About 4.5 s. | A new skill is a milestone; the Lantern notes it without teaching (H-91). Plays after the narration's reading time. |
| objective.archive_vault (Vharakesh vault opened) | narration: An Ancient graft rests in the vault's cradle. (Implant: {item}.) | keep (narration only) | (none) | | directive.ruins already speaks a moment earlier. |
| objective.ashgate_tents (1-3 of 4) | narration: You put the brood tent to the torch. It burns down to its ribs. | keep (narration only) | (none) | | Step counter; directive.raze speaks at the end. |
| objective.brood_hearts (Hornholt spires 1-5 of 6) | narration: A brood heart bursts and its spire cracks and falls. {count} left. | keep (narration only) | (none) | | Counter during the last big fight. |
| objective.d05_pyres (1-4) and High Pyre ward | narration (pyres, Pyre Gate) | keep (narration only) | (none) | | Instructions; the narration does it well. |
| objective.d06_ganglia (1-4) | narration (ganglion bursts; "It is only meat now.") | keep (narration only) | (none) | | "It is only meat now" is already the line I would have written. |
| objective.d08_columns (1-4) | narration (capacitor columns) | keep (narration only) | (none) | | Mechanic feedback. |
| objective.d11_anchors (1-4) | narration (anchor horns) | keep (narration only) | (none) | | Mechanic feedback. |
| objective.d11_gatekeeper (new: anchors broken, the Gatekeeper steps through) | narration: With its anchors gone the gate tears wider, and something steps through it to hold it open: the Gatekeeper. | new (after the narration) | That one came through to hold the gate open. Kill it, and the gate falls with it. | Serious, quick, no humour. About 4.5 s. | A boss entrance: plain stakes, the instruction in one breath. |
| objective.d12_doors_lords (bolts, each lord rises) | narration + Ssekh and Xith quotes | keep | (none) | | The lords speak for themselves; the Lantern answers after each kill. |
| objective.d13_conduits (1-4), Hierarch falters | narration | keep (narration only) | (none) | | Mechanic feedback. |
| objective.d14_queen (new: evt:throne_enter, the Queen lifts her head) | narration: The Hive Queen lifts her head from the roots of the world. | new (after the narration) | That is the Queen. Everything on Hesper came out of her. Let this be the end of it. | The most serious line before the finale; steady, low. About 5 s. | The last fight deserves one plain line of stakes. |
| objective.d14_hearts_sacs_phases | narration (root hearts, egg sacs, phases) | keep (narration only) | (none) | | Mechanic feedback mid-fight. |
| objective.planet_cleansed (message box after End the Brood) | The Hive Queen is dead. Above you, for the first time in an age, Hesper's sky is clearing. | keep | (message box) | | The narration and the Lantern's finale line work as a pair. |

### Implant lines

| Trigger id | Current text | Verdict | Your line | Delivery note | Why |
|---|---|---|---|---|---|
| implant.suffix_alone | Implant: {item}. | keep | (text only) | | UI annotation. |
| implant.suffix | {line} (Implant: {item}.) | keep | (text only suffix) | | The parenthesis is not spoken; see technical note 5. |
| implant.drop | Cut from the {monster}: {implant}. | keep | (text only) | | Frequent; must stay silent. |

### Dialogue (followers panel; text only)

| Trigger id | Current text | Verdict | Your line | Why |
|---|---|---|---|---|
| dialog.greeting | The Lantern hums. "Directives stand. Ask." | keep | | Seen every click: terse is right; a joke here would wear out by the third visit. |
| dialog.topic_50001_offworld | The Lantern dims. "Directives are issued on Hesper." | keep | | Rarely seen (the Lantern leaves with the party). |
| dialog.topic_50002_offworld | The Lantern dims. "Planet status is read on Hesper." | keep | | Same. |
| dialog.topic_50003_offworld | A second signal answers on the web. It is too faint to follow. | keep | | Same. |
| dialog.topic_50004_offworld | The Lantern dims. "Grafts are read on Hesper." | keep | | Same. |
| dialog.topic_50005_offworld | The Lantern dims. "The Crown is read on Hesper." | keep | | Same. |
| dialog.directives_done | Every Directive on this world is complete. | rewrite | Every Directive on this world is complete. I have nothing left to ask of you. | A small companion beat at the end of the list. |
| dialog.directives_list | Open Directives. / {list} | keep | | Header. |
| dialog.status_purged | {region}: purged (100%). | keep | | Data. |
| dialog.status_pods | {region}: infested ({percent}% purged, {count} of {total} pods destroyed). | keep | | Data. |
| dialog.status_none | {region}: infested (0% purged). | keep | | Data. |
| dialog.status_cleansed | Hesper: cleansed. | keep | | Data; its bluntness works. |
| dialog.status_infested | Hesper: infested. | keep | | Data. |
| dialog.signal_open | A second signal answers on the web. It is too faint to follow while this hive lives. | keep | | Clear hook. |
| dialog.signal_cleansed | The second signal is clear now: a frozen moon, further out on the web. | keep | | Clear hook; no new lore needed. |
| dialog.implants_none | You carry no grafts I can read. The Archive of the Eaten keeps that knowledge. | keep | | Fits the voice; `tests/ki2_archive.yml:38` asserts "Archive of the Eaten" in it. |
| dialog.implants_level | No one teaches grafts. They grow with your skill, up to level 50, and with the blood they see: after enough kills each one evolves. (Implants {level}.) | keep | | Informative; "the blood they see" is already in voice. |
| dialog.crown_down | The Crown's shield is down. | keep | | Data. |
| dialog.crown_holds | The Crown's shield holds: {count} of 3 wards broken. | keep | | The live ward count lives here. |
| dialog.crown_hornholt_ash | Hornholt is ash. | keep | | Data. |
| dialog.crown_gate_shut | The Demon Gate is shut. | keep | | Data. |
| dialog.crown_gate_open | The Demon Gate is open and surging. | keep | | Data. |
| dialog.crown_brood | The Brood is ended. | keep | | Data. |
| dialog.crown_descent | The reactor is dead; the Descent into the Brood Throne is open. | keep | | Data. |
| dialog.crown_vault | The Archive spire's vault is open. | keep | | Data. |

### Directive hints (Directives topic, text only)

| Trigger id | Current text | Verdict | Your line | Why |
|---|---|---|---|---|
| hint.beachhead | Beachhead: The Gate Mesa, where the party landed. | rewrite | Beachhead: The Gate Mesa, where you landed. | The Lantern talks to the party, not about it. |
| hint.crucible | Douse the Crucible: The Imp Crucible is the chimney in Ashgate, the war camp in the middle of Kreegfall. | keep | | Clear. |
| hint.kennels | Empty the Kennels: The Kennels stand inside Ashgate's tusk palisade. | keep | | Clear. |
| hint.derelict | Strip the Derelict: The Derelict hangs over the lip of the Rift, east of Ashgate. | keep | | Clear. |
| hint.ward1 | First Ward: The Hall of Sins is the temple with the red beam, north of Ashgate. | keep | | Clear. |
| hint.pods | Burn the Pods: Kreegfall: The pods grow on the ash plain and in the Creepmire, six in each. | keep | | Clear. |
| hint.raze | Raze Ashgate: Ashgate is the walled war camp in the middle of the lowlands. Burn the tents by hand. | keep | | "By hand" is already dry. |
| hint.clutch | Crack the Clutch: The Spawning Pits lie below the Clutch Fields in the north-east. | keep | | Clear. |
| hint.gullet | Cut out the Gullet: Cut its four ganglia first; while one lives, the Maw's ward holds. | keep | | Clear. |
| hint.ward2 | Second Ward: The Ossuary lies in the Leviathan fossil's skull, on the Creep Ridge. | keep | | Clear. |
| hint.tyrant | The Ossuary Tyrant: His ward falls with the Ward Heart. | keep | | Clear. |
| hint.ashjaw | Marked: Ashjaw: Ashjaw hunts the black glass forest after dark. | keep | | Clear. |
| hint.gapfort | Break the Gap Fort: The Gap fort holds the canyon in Kreegfall's north-east corner. | keep | | Clear. |
| hint.guns | Silence the Guns: The gun ridges are the caldera's south rim, over the road from the Shelf. | keep | | Clear. |
| hint.shelf_pods | Burn the Pods: the Shelf: The pods grow across the Shelf, from the Gap mouth to the coast. | keep | | Clear. |
| hint.ruins | Purge the Ruins: The Ruins of the Eaten stand east of the arrival; the Warden keeps the Archive spire. | rewrite | Purge the Ruins: The Ruins of the Eaten stand east of the Gap mouth, where you came onto the Shelf; the Warden keeps the Archive spire. | "The arrival" is ambiguous on a two-map world. Check the direction against maps/vharakesh before using. |
| hint.forge | Bank the Forge: The Hellforge is on the west cliff. Every living capacitor column heals him. | keep | | Clear. |
| hint.matriarch | Slay the Matriarch: The Roost's mouth is in the Wyrm cliffs under the Ashen Heights. | keep | | Clear. |
| hint.ward3 | Ground the Storm: The Storm Spire stands in the Burning Sea at the end of the rib causeway. | keep | | Clear. |
| hint.crown | Break the Crown: Ward I in the Hall of Sins, Ward II in the Ossuary, Ward III on the Storm Spire. | keep | | Clear. |
| hint.gate | Shut the Gate: The Demon Gate's yard is inside the caldera, on its west side. | keep | | Clear. |
| hint.court | Depose the Court: The Forsaken Palace is on the caldera's north rim. | keep | | Clear. |
| hint.hornholt | Annihilate Hornholt: Hornholt rings the crater inside the Crown. | keep | | Clear. |
| hint.ship | Kill the Ship: The Hierarch guards the reactor at the ship's heart; his conduits are spread over its decks. | keep | | Clear. |
| hint.brood | End the Brood: The Brood Throne lies below the crater, down the Descent. | keep | | Clear. |
| hint.vreth | Marked: Huntmaster Vreth: The Blooding Ring is in Hornholt's west quarter. | keep | | Clear. |

### Not the Lantern (left as they are)

The boss quotes (Sin-Harvester, Xith, Ssekh, Hierarch), the Queen's message box, the Demon Gate cinematic subtitle,
and the 175 well, cask, door and mechanic narrations stay unchanged: they are the world's voice, not the Lantern's,
and several of my lines answer them.

## Counts

- Voiced lines today: 22, all rewritten here. Gaining a voice: 9 Directive texts (raze, clutch, gullet, ward2,
  tyrant, guns, shelf_pods, ruins, vreth), 5 kill texts (sin_harvester, conductor, ssekh, mraal, hierarch) and 4
  objective texts (hornholt_muster, hornholt_radar, creep beacon, relay). New clips: 26 (3 return variants, the
  cleansed return, leaving, 14 dungeons, Vharg, the Swollen, pod halfway, lectern, Gatekeeper, Queen). Total 66
  clips at about 31 credits: about 2 050 credits, well inside the budget.
- Verdicts over the table rows: **keep 70, rewrite 43, new 23, cut 1** (keep includes the covered Kreegfall arrival
  and the narration-only objective rows; the three return variants are one row).

## Alternatives for the lines I am least sure of

1. arrival.hesper: "Lantern online. This is Hesper, a Kreegan hive. The ones on this mesa have noticed you. Directives follow." (keeps
   the word "Directives" for players who miss the journal) or "Lantern online. Welcome to Hesper. The Kreegan on this
   mesa are the welcome."
2. directive.brood: "The Queen is dead. The hive is silent, and for once the silence is ours. Thank you." (a nod to the Silence
   that broke the Web; quieter about the 1500 years).
3. web.first_open: "Gate network online. Most of the threads are cut. One still holds, to a world called Hesper."
4. kill.ssekh: "Lady Ssekh is dead. She asked for a little blood first, and she got it." (less pointed than "Her own.")
5. map.d02.lantern: "Their hounds are kept here. Judging by the bones, they eat better than you do."

## Technical notes

1. **Cinder Reach leftovers.** `hh_lantern_pods` says "Cinder Reach is purged; its beacon is lit" and
   `hh_lantern_ashjaw` says "Cinder Reach": both are rewritten above, so the two new takes replace them. Also left over:
   the job texts in `level_generation/sounds/hh_slice1/jobs.yml` (both lines), the comment `cinder_purged: 120051 #
   Burn the Pods: Cinder Reach` in `world/source/directives.yml`, the three `map.cinder.*` status lines of the retired
   map (harmless only if `hh_cinder` no longer ships), and the concept page's OPTIONAL row ("hunts Cinder Reach") and
   `devdocs/hesper/README.md`'s slice-1 line. None of my lines names Cinder Reach, the Pyre Crown, relics or masteries.
2. **Overlaps.**
   - a. Boss-death narration on the 2 s map timer overwrites the Lantern for 13 bosses. My lines fold the map line's
     news in (hoard, Tail Vault, reliquary, racks, Archive, reactor cage, Grounding Rod, treasury) for D01, D04, D05
     (x2), D07, D08, D10, D12 court and D13, so those map status lines can be dropped. For the rest (D02 "the kennels
     are empty", D03 "the light goes out", D06 "the Pylorus slackens", D12 Ssekh and Mraal "thrones left") the rule
     I propose is: map narration first, the Lantern second, by calling the Lantern line from the same map timer event
     after the narration instead of from the kill hook at the same moment.
   - b. Last Ward Heart + Break the Crown in one event: play the ward line, then the Crown line on a one-shot timer
     about 6 s later (the ward clip's length), and move D10's "The egg clusters split..." status (hh_d10.lua:292) so it
     does not cut both.
   - c. D07: delete "Ward II is broken. The Tyrant's bone armour dulls." (hh_d07.lua:241); directive.ward2 now says it.
   - d. Ward I and Ward II start a cinematic in the same event: start the Lantern line from the cinematic's `doneEvent`
     so its text is not hidden.
   - e. Lord Xith is always the last lord: his kill and Depose the Court fire together. directive.court carries his
     line and kill.xith is cut.
   - f. Dungeon first entry: the Lantern line needs a once-per-game QBit (the map-variable guard re-fires after a
     refill) and a slot after the narration: narration as status text at once, the Lantern line after the
     narration's reading time (same timer approach as 2a). On refills only the narration plays.
   - g. Return lines: a flag set in on_leave 64103 and read in `arrive()` 64101, cleared after the line plays.
3. **Ward counts.** The current ward1 / ward2 texts and the Vharakesh arrival state a fixed number of wards left,
   wrong when the wards fall out of order. My lines carry no count; if a count is wanted, build it from the three
   ward QBits at the moment of speaking (text and audio variants would then be needed per count, so I would not).
4. **Leaving Hesper.** `Hesper.say` in on_leave may never be heard (the map unloads; the status bar resets). The
   Web of Worlds screen's travel action away from Hesper is the safer hook, played as Speech the way the greeting is.
5. **Subtitles and suffixes.** The status line is the subtitle, so it must equal the spoken words. The "(Implant:
   X.)" suffix and the relay's "(+5 {stat}, permanent.)" are not spoken; they read as UI annotations in brackets,
   which I think is acceptable. If exact equality is required, show them as a second status line after the clip.
6. **Volume channel.** Every `Hesper.say` clip plays in the Ui group on the sound-effects volume; only the Web
   greeting is Speech on the voice volume. All Lantern clips should be Speech: give `Hesper.say` (or a
   `Hesper.lantern(text, sound)` used only for the Lantern) a way to play by name in the Speech group, as
   `GameplayWebOfWorlds.cpp:733` does. Narration stays silent text, so nothing else changes. Nothing ducks or queues
   clips, which is one more reason for the ordering in note 2.
7. **Inventory correction.** The Swollen is placed in D07's cathedral (`maps/d07/gen.py:748`), not D06.
8. **First person.** These lines use "I" and "my makers" about a dozen times in 60-odd lines. The built lines avoided
   "I"; the concept card used it ("I will mark it"). Round 2 should agree on whether that is the Lantern's voice.
