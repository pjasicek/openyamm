# The Lantern's final script (lane VO, 2026-11-28)

The line for every trigger, as agreed by the three writers: round 2's `agreed` lines (`tally.json`), round 3's lines
with two or three votes (`tally3.json`; `counter.pod_half` cut 3/3), and for the one three-way split,
`directive.matriarch`, the orchestrator's choice ("I did not expect to say that"). Where round 2 and round 3 both
had a trigger (`arrival.return_cleansed`), round 3's 3/3 line holds. The writers' set notes are applied: the text on
screen is exactly the spoken words (the TTS job spells the Ward numerals out; implant names and the relay's stat are
their own line after the spoken one), no line counts wards, Lord Xith's death is in the court line, each dungeon's
line plays after the map's own arrival text, and the Swollen is in D07.

65 voiced lines. Voice: ElevenLabs River (`SAz9YHcvj6GT2YYXdXww`), `eleven_multilingual_v2`, stability
0.85, similarity 0.8; three takes each; each take treated with the 78 Hz ring modulation (mix 0.13) and the 170-6600 Hz
band (`level_generation/sounds/hh_vo/`: `gen_jobs.py`, `jobs.yml`, `pick.py`, `picks.yml`, `install.yml`). Delivery
notes are applied through the words' punctuation, `<break>` pauses in the TTS text where a note asks for a beat
(`tools/script.py` `prompt`), and the pick: of the takes Whisper reads right and that fit 7 s, the driest (the least
pitch movement) among the unhurried ones.

Source of the texts in the game: `world/source/directives.yml` (Directives, kills, `lantern.voice`, `lantern.enter`,
the Web of Worlds greeting); `build_world.py` refuses a text that differs from what its clip says.

| Trigger | Final text | Voiced | Clip (sound id), take | Length | Delivery note |
| --- | --- | --- | --- | --- | --- |
| web.first_open | Gate network online, what is left of it. One thread still holds. It leads to Hesper. | yes | `hh_lantern_wake` (60100), take v3.wav | 5.88 s | Slow, distant; a pause after "online," and before "It leads". |
| arrival.hesper | Lantern online. Welcome to Hesper, a Kreegan hive. I am the only thing here that is glad to see you. | yes | `hh_lantern_arrival` (60101), take v2.wav | 6.28 s | Polite and even; a beat before "I am"; state the last words, do not smile them. |
| arrival.return (first) | Back on Hesper. The hive did not miss you. I did, somewhat. | yes | `hh_lantern_return_first` (60400), take v3.wav | 3.54 s | Flat; the last four words quieter, as if regretted. |
| arrival.return (a) | You are back. The hive has not improved while you were away. | yes | `hh_lantern_return_a` (60401), take v3.wav | 2.8 s | Dry, slow on "improved". |
| arrival.return (b) | Hesper again. The hive has not forgiven you. It does not know how. | yes | `hh_lantern_return_b` (60402), take v2.wav | 4.27 s | Level; a beat before "It does not know how". |
| arrival.return_cleansed | Hesper is still quiet. I have been listening. | yes | `hh_lantern_return_cleansed` (60403), take v1.wav | 2.18 s | Soft, slightly pleased. |
| objective.cleansed_sky | Look up. The sky has a colour again. I had no record of which one. | yes | `hh_lantern_sky` (60406), take v1.wav | 3.71 s | Slow; wonder under the deadpan. |
| objective.leave_hesper | Go home and rest. The hive will not. | yes | `hh_lantern_leave` (60404), take v3.wav | 2.15 s | Plain; a beat after "rest". |
| objective.leave_hesper_cleansed | Go. I will mind the quiet. | yes | `hh_lantern_leave_cleansed` (60405), take v3.wav | 1.34 s | Gentle, short. |
| arrival.vharakesh | Vharakesh. The red dome is the Crown; it holds while any ward does. I have lit a beacon, for quick exits. | yes | `hh_lantern_vharakesh` (60120), take v3.wav | 6.2 s | Briefing voice; "for quick exits" deadpan. |
| enter.d01 | They pour imps here the way your smiths pour nails. Break the vents first. She does not run out. | yes | `hh_lantern_enter_d01` (60410), take v2.wav | 4.6 s | Matter-of-fact; the last sentence a flat warning. |
| enter.d02 | The hounds are fed here. Judging by the bones, they are fed well. | yes | `hh_lantern_enter_d02` (60411), take v2.wav | 3.2 s | Slow, observational. |
| enter.d03 | An Ancient ship. My makers' work, half eaten. I would like the rest of it back. | yes | `hh_lantern_enter_d03` (60412), take v3.wav | 4.07 s | Lower, slower; dry but not light. |
| enter.d04 | A nursery. Do not linger by the eggs; they take it as an invitation. | yes | `hh_lantern_enter_d04` (60413), take v1.wav | 3.66 s | Plain; dry on "invitation". |
| enter.d05 | A temple to four sins. The Kreegan were being modest; they have more. The first Ward Heart is at the altar. | yes | `hh_lantern_enter_d05` (60414), take v3.wav | 6.35 s | Dry on "being modest"; practical on the Ward. |
| enter.d06 | We are inside something alive, and it is hungry. Keep moving. Standing still is what food does. | yes | `hh_lantern_enter_d06` (60415), take v1.wav | 5.58 s | Low, unhurried, slightly uneasy. |
| enter.d07 | Something enormous died here. The Kreegan have been adding to it ever since. The second Ward Heart is at the far end. | yes | `hh_lantern_enter_d07` (60416), take v3.wav | 6.51 s | Even; dry on "adding to it". |
| enter.d08 | Their war-forge. Most of what has been shooting at you was made here. The rest is being made now. | yes | `hh_lantern_enter_d08` (60417), take v2.wav | 5.17 s | Brisk; the last sentence flat. |
| enter.d09 | Hellwyrm Roost. Something enormous is breathing below. I would suggest quiet, but I have met you. | yes | `hh_lantern_enter_d09` (60418), take v1.wav | 5.83 s | Hushed, then dry. |
| enter.d10 | The storm over the Shelf is made here, on purpose. The third Ward Heart is at the top. So is the lightning. | yes | `hh_lantern_enter_d10` (60419), take v2.wav | 6.23 s | Even; "So is the lightning" after a beat. |
| enter.d11 | A Kreegan gate. My makers built theirs to join worlds; this one exists to empty them. | yes | `hh_lantern_enter_d11` (60420), take v3.wav | 4.73 s | Cold, contemptuous; no humour; "My makers" a shade quieter. |
| enter.d12 | Their nobles keep court here: three lords, three thrones, no subjects left. They will be glad of visitors. | yes | `hh_lantern_enter_d12` (60421), take v1.wav | 6.02 s | Courtly flatness; "glad of visitors" ominous. |
| enter.d13 | The ship that brought the brood here. It ate a world, and it is still not full. | yes | `hh_lantern_enter_d13` (60422), take v2.wav | 3.98 s | Low, steady. |
| enter.d14 | This is the bottom of the hive. She knows you are coming. She has never needed to worry before. | yes | `hh_lantern_enter_d14` (60423), take v2.wav | 4.8 s | Slow, hushed; the irony only in the words. |
| directive.beachhead | Gate secured. Four regions of Kreegan, one brood, and you. Start with the crucible in Ashgate. | yes | `hh_lantern_beachhead` (60102), take v2.wav | 6.0 s | Briefing; a tiny pause before "and you". |
| directive.crucible | The Crucible Mother is dead. Four of her embers survived, which is more than she did. Her hoard is open. | yes | `hh_lantern_crucible` (60103), take v3.wav | 6.29 s | Flat; a beat before "which is more". |
| directive.kennels | Three-Jaws is dead. The packs on the roads have lost their alpha, and are now merely vicious. | yes | `hh_lantern_kennels` (60104), take v1.wav | 4.86 s | Flat; do not lean on "merely". |
| directive.derelict | An Ancient armoury, mostly empty. One blaster is whole, and its cell still holds. Do point it away from me. | yes | `hh_lantern_derelict` (60105), take v2.wav | 5.86 s | Practical, then dry. |
| directive.ward1 | Ward Heart I is broken. Far off, the Crown's shield flickers. It is not used to that. | yes | `hh_lantern_ward1` (60106), take v1.wav | 5.17 s | Satisfied, understated. |
| directive.pods | Last pod burned. Nothing new will hatch in Kreegfall. What has already hatched is still your problem. | yes | `hh_lantern_pods` (60107), take v3.wav | 5.11 s | Flat; the second sentence drier. |
| directive.raze | Ashgate burns. Its stores are open, and so is the Well of Fury. It will make you strong and very bad company. | yes | `hh_lantern_raze` (60430), take v3.wav | 6.5 s | Even; "very bad company" with a dry edge. |
| directive.clutch | The Brood Mother is dead. A few thousand Kreegan will now never be born. Her hoard is open. | yes | `hh_lantern_clutch` (60431), take v2.wav | 5.06 s | Calm arithmetic, no relish. |
| directive.gullet | The Gullet Maw is dead, and the Pylorus has gone slack. The throat has stopped breathing. You may start again. | yes | `hh_lantern_gullet` (60432), take v3.wav | 5.82 s | Report, then a small kindness. |
| directive.ward2 | Ward Heart II is broken. The Tyrant can be hurt now. He has never had to learn how. | yes | `hh_lantern_ward2` (60433), take v3.wav | 5.14 s | Practical, then the last sentence quietly. |
| directive.tyrant | The Ossuary Tyrant has joined his collection. The Tail Vault is open. | yes | `hh_lantern_tyrant` (60434), take v3.wav | 3.83 s | Deadpan, short. |
| directive.ashjaw | Ashjaw is dead. Glassfall is still dark, still glass, and now a little quieter. | yes | `hh_lantern_ashjaw` (60108), take v3.wav | 4.48 s | Light, unhurried. |
| directive.gapfort | The Gap fort is broken, and the jaw gate is open. Beyond it, the Brimstone Shelf. It is worse. | yes | `hh_lantern_gap` (60121), take v3.wav | 6.3 s | "It is worse." after a full pause. |
| directive.guns | The gun ridges are silent. You may walk to the Crown now, instead of running. | yes | `hh_lantern_guns` (60435), take v3.wav | 3.7 s | Even; slight dryness on "walk". |
| directive.shelf_pods | The Shelf's last pod is ash. The Brimstone Shelf is purged. The hive is running out of places to grow. | yes | `hh_lantern_shelf_pods` (60436), take v1.wav | 5.86 s | Report; the last sentence quietly grim. |
| directive.ruins | The Warden's core is cold. The hive had grown into it, as it grows into everything of ours. The spire's vault is open. | yes | `hh_lantern_ruins` (60437), take v2.wav | 6.96 s | Quiet; the middle sentence slower. |
| directive.forge | The Forgemaster is dead, and his forge-locks are open. The Hellforge is cold, perhaps for the first time. | yes | `hh_lantern_forge` (60122), take v2.wav | 6.25 s | Even; the last clause slower. |
| directive.matriarch | The Cinder Matriarch is dead. I did not expect to say that. Her hoard lies open behind the crown ledge. | yes | `hh_lantern_matriarch` (60123), take v1.wav | 6.19 s | Genuine surprise, held down; then back to business. |
| directive.ward3 | Ward Heart III is broken, and the storm breaks with it. Listen. That is the Shelf without thunder. | yes | `hh_lantern_ward3` (60124), take v1.wav | 6.43 s | Slow; "Listen." alone, then hushed. |
| directive.crown | That was the last ward. The Crown's shield is falling, and Hornholt has noticed. | yes | `hh_lantern_crown` (60125), take v2.wav | 3.99 s | Weight on "last"; "has noticed" ominous. |
| directive.gate | The Demon Gate is shut. Nothing more comes through; whatever waits on the other side can go on waiting. | yes | `hh_lantern_gate` (60126), take v2.wav | 5.76 s | Firm, then drier. |
| directive.court (carries Xith) | Lord Xith is dead, and the court with him. I hope he was entertained. The treasury is open. | yes | `hh_lantern_court` (60127), take v1.wav | 4.78 s | Flat courtesy on "I hope he was entertained". |
| directive.hornholt | Hornholt burns. It was the hive's last city on Hesper. Its treasury and its Hive Nectar are yours. | yes | `hh_lantern_hornholt` (60128), take v3.wav | 5.79 s | Slower; the second sentence weighed. |
| directive.ship | The reactor is dead, and the ship with it. The Descent is open. She is down there. | yes | `hh_lantern_ship` (60129), take v2.wav | 4.29 s | Slower; "She is down there" almost a whisper. |
| directive.brood (finale; the Hive Queen) | The Queen is dead and the hive is silent. I have nothing left to report. I find I do not mind. | yes | `hh_lantern_brood` (60130), take v2.wav | 6.1 s | The slowest line; a long pause after "silent"; the last sentence soft. |
| directive.vreth | Huntmaster Vreth is dead. He wanted a worthy hunt. He seems to have found one. | yes | `hh_lantern_vreth` (60438), take v1.wav | 4.36 s | Neutral; "seems" dry. |
| kill.custodian | The Custodian has stopped. It guarded this ship long after there was a ship worth guarding. Its rifle is yours. | yes | `hh_lantern_custodian` (60109), take v3.wav | 6.15 s | Quiet, respectful; no joke. |
| kill.high_pyre | The High Pyre has gone out. I did not know they could. His reliquary is open. | yes | `hh_lantern_high_pyre` (60110), take v3.wav | 4.1 s | Flat; mildly curious. |
| kill.sin_harvester | The Sin-Harvester is dead, and his borrowed limbs with him. The Archive stands open. | yes | `hh_lantern_sin_harvester` (60440), take v3.wav | 4.46 s | Even, slightly cold. |
| kill.conductor | The Conductor is dead. The Grounding Rod will take you down. I would not look at the drop. | yes | `hh_lantern_conductor` (60441), take v3.wav | 4.67 s | Practical; the advice drier. |
| kill.ssekh | Lady Ssekh is dead. She wanted a little blood first, and never said whose. Two thrones are left. | yes | `hh_lantern_ssekh` (60442), take v2.wav | 5.93 s | Cool, courtly; a beat before "and never said whose". |
| kill.mraal | Lord Mraal never said a word. He has kept that up. One throne left. | yes | `hh_lantern_mraal` (60443), take v2.wav | 4.04 s | Deadpan; a beat before "He has kept that up". |
| kill.hierarch | The Hierarch is dead. His ship is not, yet. The reactor's cage is open: break the core. | yes | `hh_lantern_hierarch` (60444), take v2.wav | 5.02 s | Urgent but calm. |
| kill.vharg | Kennelmaster Vharg is dead. The hounds do not seem to miss him. | yes | `hh_lantern_vharg` (60445), take v1.wav | 3.28 s | Flat. |
| kill.the_swollen (D07) | The Swollen has burst. Most of it is now on you. | yes | `hh_lantern_swollen` (60446), take v1.wav | 3.11 s | Flat; a tiny pause before "on you". |
| new.pod_first (Kreegfall pod 1) | One pod burned. The other eleven have noticed. | yes | `hh_lantern_pod_first` (60450), take v1.wav | 2.3 s | Low, slightly ominous. |
| objective.hornholt_muster | Hornholt is mustering. Every defender of the city at once, which does at least save time. | yes | `hh_lantern_muster` (60451), take v1.wav | 4.39 s | Unbothered. |
| objective.hornholt_radar | Hornholt is nearly empty. I have marked the last of them. They are not hiding well. | yes | `hh_lantern_radar` (60452), take v1.wav | 4.11 s | Calm, slightly contemptuous. |
| objective.creep_beacon_lit | This pylon was ours once. It still knows me. The beacon is awake: a second gate on the web. | yes | `hh_lantern_creep_beacon` (60453), take v1.wav | 5.77 s | Soft on "It still knows me", then plain. |
| objective.relay | The relay is awake. It found your weakest point and improved it. It did not have to look far. | yes | `hh_lantern_relay` (60454), take v2.wav | 4.6 s | Dry, a hint of teasing. |
| objective.lectern (D05, first use) | Ancient grafts. The hive collected them, as it collects everything. Wear them better than it did. | yes | `hh_lantern_lectern` (60455), take v2.wav | 4.98 s | Serious, a touch protective. |
| dialog.greeting | The Lantern hums, as if it had been waiting. "Ask." | no (text) | - |  | (text) |
| dialog.directives_done | Every Directive on this world is complete. I have nothing left to ask of you. | no (text) | - |  | (text) |
| dialog.signal_cleansed | The second signal is clear now: a frozen moon, further out on the web. | no (text) | - |  | (text, unchanged) |
| hint.beachhead | The Gate Mesa, where you landed. | no (text) | - |  | (text) |
| hint.ruins | The Ruins of the Eaten stand east of the arrival; the Warden keeps the Archive spire. | no (text) | - |  | (text, unchanged) |
| hint.* (the other 24) | (unchanged) | no (text) | - |  | (text) |
| counter.pod / counter.shelf_pod | Pod destroyed. {count} of 12. / Pod destroyed. {count} of 8 on the Shelf. | no (text) | - |  | (text, unchanged) |
| objective.hornholt_counter | Hornholt: {defenders} defenders, {spires} spires left. | no (text) | - |  | (text, unchanged) |
| objective.creep_beacon_refused | Living creep chokes the pylon. Burn it away first. | no (text) | - |  | (text, unchanged) |
| objective.relay (tag) | +5 {stat} (permanent). | no (text) | - |  | (text, its own line after the spoken relay line) |
| implant.suffix | Implant: {item}. | no (text) | - |  | (text, its own line after the spoken line; was appended to it in brackets) |
| implant.drop / implant.suffix_alone | Cut from the {monster}: {implant}. / Implant: {item}. | no (text) | - |  | (text, unchanged) |
| dialog topics, readouts, Directive list, web hints | (unchanged) | no (text) | - |  | (text) |
| kill.xith | (cut: directive.court speaks for him in the same event) | cut | - |  |  |
| counter.pod_half / new.pod_half | (cut, 3 of 3) | cut | - |  |  |
| objective.d11_gatekeeper | (cut: narration only) | cut | - |  |  |
| objective.d14_queen | (cut: narration only) | cut | - |  |  |
| map.cinder.62 / .130 / .158 | (retired map; not shipped) | cut | - |  |  |
| boss-death map status texts (13 bosses) and the Ward II / Ward III map texts | (removed from the maps: the Lantern line carries their facts) | cut | - |  |  |

## Production (lane VO, 2026-11-28)

**Clips.** 65 voiced lines, three takes each (195 TTS requests, 7,764 ElevenLabs credits; `SPENDING.md` rows `VO`;
ledger 32,443 of 50,000). The 22 earlier clips are remade under their names and ids (60100-60110, 60120-60130,
including the two that said "Cinder Reach"); 43 new clips are 60400-60455. Delivery `level_generation/sounds/hh_vo/`
(`gen_jobs.py` from `tools/script.py`, `pick.py`, `publish.py`); the Lantern jobs of `hh_slice1` and `hh_map2` are
retired (their takes stay for the comparison). Chosen takes run 2.3-6.96 s. Finding: the earlier clips never had the
78 Hz ring modulation (the tool applies `ring` on derived jobs only); every clip now has it.

**Engine (small, both binaries rebuilt under `cmake_build.lock`).** `evt.PlayVoiceLine(text, sound[, seconds[,
delay[, follows]]])` and `evt.VoiceLinesStarted()`; `game/gameplay/VoiceLineQueue`: one line at a time, the clip on
the voice volume (PlaybackGroup::Speech), its subtitle on the status bar; no line starts over a cinematic or an open
dialog; a delayed line is dropped if the party leaves its map; a following line (an implant's name) goes right after
its line; lines queued on leaving a map play on the next. On-leave events get the destination
(`evt.GetHookContext().destinationMapName`). Tests: `tests/VoiceLineQueueTests.cpp`. Co-op guests hear none of it
(CO-222 in the open items; the earlier clips were not sent either).

**Hooks.** First landing (arrival); each dungeon's first entry, once a game, after the map's arrival text
(`lantern.enter`, `after` seconds); Vharakesh's first landing; leaving Hesper (played as the party arrives home) and
the return (first, then a and b in turn; cleansed variants; the sky line on the first outdoor landing after End the
Brood); kills of Kennelmaster Vharg and the Swollen (QBits 120082, 120083); every Directive and boss with a clip; the
first Kreegfall pod; Hornholt's muster and radar (once a game); the creep beacon, the relay and the Archive lectern.

**Fixes.** The 13 boss-death map texts and the Ward II / Ward III texts are gone from the maps (gen.py; only the Lua
changed, the BLV/ODM and scenes are byte for byte the installed ones, so no re-bake); the last Ward speaks only the
Crown line; Ward I-III lines wait for their cinematics; implant names and the relay's stat are their own line after
the spoken one; Xith's kill is silent (the court line speaks for him). D03's rebuilt Lua also carries the Kreegfall
exit height of the current sources (z 1093, was 1056).

**Tests (build-hesper of 19:18, assets_dev).** `tests/vo_lantern_lines.yml` (first landing, a Directive and a boss
kill in one event, D02's first entry after its arrival text and not again, leaving for New Sorpigal, the return:
each line once, its text, a speech sound, no overlap) passes. Unit tests 3301 of 3302 (the one failure is the
mm6 mmmerge overlay case, from other lanes' uncommitted mm6 map Lua). Hesper suite 90 of 91, `ki3_implant_sources`
passing on its rerun after its waits were lengthened for the queued lines; both campaign routes pass; release
scenarios 16 of 16; parity 24 of 27 identical (the 3 are the known Xeen inn drift). `stale_bakes` 0,
`build.py --check` clean. Installed 18:51 (maps' Lua) and 19:09 (world), under `world_install.lock`.
