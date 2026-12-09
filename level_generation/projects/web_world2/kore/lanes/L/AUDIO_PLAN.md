# Kore: the audio plan (lane L, task L0.5, 2026-12-05; stint 2 the same day)

Every piece of music, ambience and sound Kore needs, with its name, what plays it, its wave and its cost. Nothing
here is recorded yet and nothing here was spent. Every name below is promised in `sound_names.yml` with its id (lane
W's agreed blocks, section 6). Paths are relative to `level_generation/projects/web_world2/kore/` unless they start
at the repository root.

The exact prompts of the music and ambience are in `lanes/L/tools/gen_audio_jobs.py` (the briefs below are their
substance), which writes the job files `lanes/L/music/jobs.yml` and `lanes/L/amb/jobs.yml` wave by wave. Wave 1's
pilots are ready to record (section 8).

Mood words come from the concept's `SENSES` in `kore_data.py` (sky, light, ground, air, architecture, sound) and the
tile sets' descriptions (`TILESETS`) until lane T's look lock (`art/look/LOOK.md`) is accepted; that is a named
stand-in. The lock as proposed agrees with the briefs ("a beautiful place with nobody in it, kept by machines that do
not know they can stop"; "quiet and slightly eerie"; never night inside the ship before the ending); once it is
accepted, the briefs are read against its section 4 (light by place) and changed where they differ. Kore is "not kreegan
'dark' world" (the user): music and beds are a garden tended by calm machines, with wonder and a little menace,
never horror.

## 1. Splits, rates and the ledger

| Split | Cap (K-31) | Planned | Rate charged on Hesper | Booked at (book.py) |
| --- | --- | --- | --- | --- |
| Music | 24,000 | 23,400 | 900 a minute (no cost header; the pricing page) | the same |
| Ambience | 4,000 | 3,850 | about 11 a second (the `character-cost` header) | 14 a second |
| Sound effects | 5,000 | 3,900 | about 11 a second, 18 a take | 14 a second |
| Voice (the Lantern, the ship) | 45,000 | 33,300 | 0.46 a character a take | 0.6 a character |

Every call is booked in `SPENDING.md` before it runs (`tools/book.py`) and corrected to what was charged after it
(`tools/publish.py`, an appended correction row). The ElevenLabs tool's own guard (`budget:` in a job file) counts
list (docs) prices, about 2.2 times what TTS is charged and 3.6 times what sounds and beds are charged; on the
orchestrator's word (2026-12-05) the guards are voice 99,000, music 24,000, sounds 18,000 and ambience 14,400
(`common.py` `TOOL_BUDGETS`, with a comment beside each `budget:`). The real limits are the splits above, in charged
credits, held by `book.py` against `SPENDING.md`.

## 2. Targets and rules for every piece

- Loudness: outdoor music -21.4 LUFS, dungeon music -16.8, a fight -16.0 (Hesper's V-AU levels,
  `level_generation/sounds/hh_h101/make.py`); beds -23 dB RMS; placed loops -20 dB RMS; one-shots peak at -1 dBFS,
  an attack levelled against its family; voice clips at the Lantern's level (loudest 100 ms about -14 dBFS).
- Prompts name no game, film or artist. Music jobs need `music: true` in the job file (the user's decision,
  `tools/audio/README.md`, Licensing). Music leaves the speech range open for the Lantern.
- Music is one track a map or tile set (Hesper's H-101), no area switching inside a map except the two states below,
  and pilots first: Hesper had three tracks go unplayed after the user's listening page.
- Music loops: two minutes (`duration: 120`), `loop: true`, the tool folds the tail into the head; checked for an
  even level and no step at the wrap.
- Sounds: one take first, more only after a failed listen. Tiers are `pitch` variants of one take (`derived`). An
  attack is cut to its clip's contact time (lane C's event times; Hesper's `hh_sd`) and levelled against its family.
- Rain and thunder belong to the weather (lane O's `weather.yml`; the engine plays its own). Kore's weather is
  sunshowers, river mist and falling petals or leaves: lane L adds no rain bed. To check in wave 1 against what the
  engine plays for each weather kind.
- Nobody in this lane can hear. Every take is on the listening page (`output/kore/review/L/index.html`) for the
  orchestrator and the user; scores are checks (level, seam, length, Whisper for speech), not taste.

## 3. Music: eleven loops

Track numbers 94001 up (lane W's block 94001 to 94099; no `94*.mp3` exists). The map's `map_stats` track, written by
lane W from `lanes/L/music/install.yml`.
Two state changes use `world.yml` `musicAreas` (`game/content/ContentManifest.h`: a rectangle with `qbit` and
`until_qbit`): the turned year on both decks from QBit 121060 (a whole-deck rectangle), and the Husbandman's fight in
D14's arena. Lane W confirmed both (2026-12-05): `GameApplication::musicTrackAt` takes the active world's areas by map
file whatever its kind (Hesper's `hh_d14.blv` Queen's arena is the precedent), and a whole-map area with `qbit:
121060` works as Hesper's cleansed theme does. Cost: eleven loops of two minutes at 1,800 a take, and two retakes: 23,400.

| Name | Track | Plays on | Level | Wave | Brief (the prompt's substance) |
| --- | --- | --- | --- | --- | --- |
| `kr_music_rind` | 94001 | The Rind, D01, D02, D03 | -16.8 | 1 (pilot) | A ship of ice under a black sky with hard stars: sparse, cold, wondering. Glassy bowed tones, a slow two-note signal like a distant beacon, soft metallic resonance as of a hull ticking in the cold, a low sustained drone. Calm, spacious, faintly ominous. No beat |
| `kr_music_firstleaf` | 94002 | Firstleaf | -21.4 | 1 (pilot) | An endless spring morning in a garden under glass: warm and bright, pastoral, a slow lilting woodwind and plucked strings over a soft pad, sunlight and pollen. Under it, very quiet, a measured mechanical tick, like a clockwork tending the beds. Gentle, open, a little uncanny in its perfection |
| `kr_music_glasshouse` | 94004 | D04, D07, D09 | -16.8 | 1 (after G1's look at the Glasshouse) | Inside a tall hothouse of white iron and glass: humid, green, dripping. Marimba and glass harmonics in a slow pattern, warm low strings, the hiss of mist. Lush, watchful, something moving in the leaves |
| `kr_music_apiary` | 94005 | D05 | -16.8 | 2 | Inside a giant wax hive: a dense low hum of many voices on one chord, buzzing bowed textures, warm amber resonance, a slow processional pulse. Busy, sweet, territorial |
| `kr_music_heartwood` | 94006 | D06 | -16.8 | 2 | Climbing inside a living tree a thousand years old: woody resonance, slow deep strings, creaking low brass, soft wooden percussion like knocking on a trunk, amber light. Ancient, patient, alive |
| `kr_music_lastleaf` | 94003 | Lastleaf | -21.4 | 3 | An autumn afternoon that never ends over golden grain fields: warm melancholic strings and a slow harp, a low reed melody, a faint distant rhythm of heavy machines at work. Golden, wistful, quietly threatening under a watching light |
| `kr_music_granary` | 94007 | D08, D11, D12 | -16.8 | 3 | Inside vast ceramic silos and threshing halls: rhythmic, mechanical, brass and wood. A slow heavy ostinato like grinding stones, brass bands, dry seed rattles, a low choir-less drone. Industrial but agricultural |
| `kr_music_rot` | 94008 | D10 | -16.8 | 3 | Under the compost heaps: damp and dark but alive. Slow bubbling low textures, soft muffled percussion, glowing high bell tones like phosphorescent fungus, breathing pads. Uneasy, fertile, strange |
| `kr_music_sunworks` | 94009 | D13, D14 (but its arena) | -16.8 | 4 | The machinery behind the sky: gold and mirror, light leaking through the honeycomb of a sky panel. Shimmering high sustained tones, slow orrery-like interlocking patterns, distant brass, a growing radiance. Awe and danger, a mechanism vast and precise |
| `kr_music_husbandman` | 94010 | D14's arena (the Husbandman's fight) | -16.0 | 4 | The fight with the mind that tends a world-garden: driving but never brutal, a relentless measured pulse like shears and gears, strings in urgent ostinato, brass calls, bright metallic percussion. Grand, inexorable, tragic under it |
| `kr_music_turned_year` | 94011 | Both decks after the ending (QBit 121060) | -21.4 | 4 | The first night and the first real day in a thousand years: hushed, warm, released. A slow piano or celesta theme, soft strings, the woodwind of Firstleaf's track heard again at rest, night air. Peaceful, tender, wondering. No climax |

Each prompt ends with a speech-range note ("Leave the speech range open for a guide's voice"), a refusal list (no
orchestra hits, human choir, heroic tune, swell to a climax or jump scare) and Hesper's score tail ("Original
instrumental game score, already in progress at both ends, suitable for a continuous loop. Even dynamics with no
intro, finale, speech or vocals. Loop back at full level."). The retakes go where a pilot is refused on the
listening page.

**Kore's signature.** Hesper's tracks shared two metallic moans a semitone apart; Kore's share two figures, so the
eleven read as one world: a soft, even clockwork tick like far-off shears keeping time (the Gardeners), and two
clear glass-bell notes rising a fourth (the beacon, the ship's own call). The Rind hears the bell as a beacon across
the ice; Firstleaf the tick under its morning; the Husbandman's fight the tick turned quick and close; the turned
year the bell resolved and the tick at last still.

**Levels.** The tool levels a loop by RMS; the first `loop_rms_db` follows Hesper's measured RMS for each target
(outdoor -22, dungeon -18, fight -17.2). After `process`, `tools/level_music.py` measures the picked take's
integrated loudness, applies the gain to its `target_lufs` with the true peak held at -1 dBTP, encodes
`out/<id>/<id>_levelled.mp3`, checks the seam and writes `music/install.yml`.

## 4. Ambience: twelve beds and ten placed loops

Beds are 15 s seamless loops (`loop: true`, `channels: 1`, crossfade 1.2 s, `loop_rms_db: -23`), placed by the map
lanes as wide `ambient_sounds` (`devdocs/AMBIENT_SOUNDS.md`); the after-ending beds are switched by QBit 121060 (a
scene's `start_on: false` and the deck clock, lane W). Placed loops are 8 s (crossfade 0.6 s, `loop_rms_db: -20`),
placed where the thing stands. Ids from lane W's bed block: beds 64400 to 64411, placed loops 64420 to 64429. Takes:
one each, two for the Rind's and Firstleaf's beds (the user hears a choice at G1), a second elsewhere only after a
failed listen. Cost: about 3,190 charged for all twenty-two at those takes (`gen_audio_jobs.py amb --list`), so
about 800 is left for retakes.

| Name | What | Where (who places it) | Wave |
| --- | --- | --- | --- |
| `kr_amb_rind` | Thin cold wind over ice under an open black sky; a distant low hum of a vast hull; ice ticking; now and then a far groan of metal in the cold | The Rind (D) | 1 |
| `kr_amb_firstleaf` | A spring meadow at morning: wind in grass, bees, distant running water, leaves; under it, faint and steady, the snip of shears far away. No birdsong | Firstleaf (O) | 1 |
| `kr_amb_firstleaf_fallow` | The same meadow at night or rest: soft wind, crickets-like insects, water, no shears | Firstleaf after 121060 (O) | 4 |
| `kr_amb_lastleaf` | Dry autumn afternoon over grain: wind through stalks, leaves rustling and skittering, a distant heavy machine grumbling far off | Lastleaf (O) | 3 |
| `kr_amb_lastleaf_fallow` | The same fields still: wind, leaves, no machines | Lastleaf after 121060 (O) | 4 |
| `kr_amb_rime_alloy` | Inside an alloy hull: a steady deep hum, coolant trickling behind glass, ice creaking, faint electronic ticks | D01, D02, D03 (D) | 1 |
| `kr_amb_glasshouse` | A hothouse: dripping water, mist hiss, glass ticking with heat, leaves moving, a faint insect whirr | D04, D07, D09 (D) | 1 |
| `kr_amb_comb` | Inside a wax hive: a dense warm drone of bees in many layers, wax creaking, slow honey drips | D05 (D) | 2 |
| `kr_amb_heartwood` | Inside a living tree: wood creaking and settling, sap gurgling slowly, a deep woody resonance, wind far above | D06 (D) | 2 |
| `kr_amb_granary` | Silos and threshing halls: grain hissing as it pours, wood and brass creaking, a distant mill turning, dust | D08, D11, D12 (D) | 3 |
| `kr_amb_rot` | Compost and fungus caverns: wet drips, bubbling, soft squelches, a slow breathing of spores | D10 (D) | 3 |
| `kr_amb_sunworks` | Behind the sky: a high radiant hum, metal expanding and ticking in heat, slow mechanical rotation, a deep tone | D13, D14 (D) | 4 |

| Placed loop | What | Where (who places it) | Wave |
| --- | --- | --- | --- |
| `kr_loop_leak` | A crack venting warm air: a steady breathy hiss with a soft rise and fall. A loop cannot follow the hazard's 6 s blast (a 1 s Lua poll), so the blast is the one-shot `kr_leak_blast` (things, 65149), which the map Lua plays at each blast | The eight leaks on the Rind (D) | 1 |
| `kr_loop_fall_snow` | A soft column of falling snow: a hush with a faint crystalline shimmer | The Fall, Firstleaf (O) | 1 |
| `kr_loop_halt` | A monorail halt idling: a low electric hum and an occasional relay click | The fourteen halts (O) | 1 |
| `kr_loop_bank` | A decanting bank: a wet mechanical pulse, fluid gurgling through tubes, a slow pump | The twenty-two banks (O, lane C's rows) | 1 |
| `kr_loop_sluice` | Water falling a long way from an aqueduct into a river | The Sluice, Firstleaf (O) | 2 |
| `kr_loop_hive_spire` | A hive spire from outside: a muffled dense buzzing | The Apiary's comb spires, Firstleaf (O) | 2 |
| `kr_loop_coolant` | Cold liquid streaming in a channel with a faint electrical fizz | D03's coolant channels (D) | 2 |
| `kr_loop_combine` | A giant harvesting machine idling: deep diesel-like grumble without combustion, belts ticking | The Combine, Lastleaf (O) | 3 |
| `kr_loop_midden` | Steaming compost mounds: hissing steam and a deep slow bubbling | The Midden, Lastleaf (O) | 3 |
| `kr_loop_drum` | A threshing drum and belts running: a heavy rhythmic rotation, beating flails | D12 once the engine starts (D, `start_on: false`) | 3 |

## 5. Sounds: by family and by thing

About 140 sounds, one take first (about 3,900 charged). Monster ids from lane W's monster block (64500 to 65099, ten
a family: 64500 + (the family's `monsters.yml` block - 12000) + n; n 0 attack, 1 death, 2 wince (get hit), 3 fidget,
4 to 9 its own; named `kr_<family key>_attack` and so on, which the build binds by name). A boss with its own set
takes its family's spare slots where they fit; the seven that do not have lane W's `boss_sets` ids from the reserve
(`world/source/sound_ids.yml`: Hatch Warden 65400, Miller 65404, Lamplighter 65408, Winter Warden 65412, Spring Warden
65416, Harvest Warden 65420, Comb Queen 65424; four each, named `kr_<boss key>_<part>`). Until a Kore
sound exists the family's `borrow` (an MM6 to MM8 monster's sounds) plays: that is the named stand-in. In the order
`lanes/L.md` 6.5 sets:

### 5.1 The Gardeners: thirteen families, nothing in MM6 to MM8 sounds like them

Machines that tend: servo whine, shears, valves, enamel and brass, never a voice (the ship speaks for them).
`pruners2`, `arborists2` and `sowers2` (Lastleaf's sets) are pitch variants of the first three, not new takes.

| Family | Borrow today | Kore's own (attack, death, wince, fidget) | Wave |
| --- | --- | --- | --- |
| `pruners` (+ `pruners2`) | Wasp Warrior | Small flying shears: whirring rotor, a quick double snip; death a sputter and a clatter of blades | 1 |
| `arborists` (+ `arborists2`) | Golem | A tall walker with loppers: hydraulic stride, a heavy chop; death a slow hydraulic sigh and a fall | 1 |
| `sowers` (+ `sowers2`) | Robot | A seed-casting machine: a pneumatic thump launching pods, a hopper rattle; death a hopper spilling | 1 |
| `misters` | BRobot | A sprayer: a pump wheeze and a hiss of mist; death a gurgling stall | 1 |
| `tillers` | Juggernaut | A ploughing crawler: tines grinding soil, a heavy rumbling charge; death a grinding halt | 3 |
| `heliostats` | Robot | A mirror on legs: a bright rising tone and a glassy flare; death mirror plates cracking | 3 |
| `turrets` | Robot | A hull turret: a servo traverse and a hard snap shot | 1 |
| `wardens` (the three Almanac wardens) | Titan | Great keepers: a deep servo groan, a heavy sweep of shears; death a long winding-down whine | 2 |
| `great_machines` (the Hatch Warden, the Miller, the Lamplighter) | Robot | Each its own: a lift-hatch clank and hiss; a millstone grind; a lamp's searing hum | 1 (Hatch Warden), 3, 4 |
| `husbandman` | Titan | The mind that tends: many shears at once, a vast mechanical breath; death every motor stopping in turn | 4 |

### 5.2 Stock whose borrow is another animal

Families whose `borrow` already fits keep it (`weavers` Spider, `pollinators` Wasp Warrior, `griffins` Griffin,
`hydras` Hydra, `greenwolves` Dire Wolf, `unicorns` Unicorn, `koi` and `koi2` Sea Monster, `couatls`,
`seedlights` and `seedlights2` Will o' Wisp, `islandback` Dragon Turtle, `sire` Dragon). New sets for the rest:

| Family | Borrow today | Why it needs its own | Wave |
| --- | --- | --- | --- |
| `yetis` | Ogre Warrior | A white ape of the hull ice, not a man | 1 |
| `mantises` | Spider | A mantis: dry rasp, a scything strike | 1 |
| `rime_walkers` | Crystal Walker | Ice that stands up: crackle and grind | 1 (if the borrow fails its listen) |
| `bloomstags` | Unicorn | A stag: bellow and antler clash | 2 |
| `snapdragons`, `treants`, `treants2` | Treant | A biting plant: a wet snap and a leafy hiss (treants keep the borrow) | 2 |
| `damselflies` | Dragonfly | Keeps the borrow unless it fails its listen | 2 |
| `shrikes`, `gleaners` | Harpy | Birds, not harpies: a shrike's harsh call; a flock of gleaners | 2, 3 |
| `basilisks`, `furrowbacks` | Thunder Lizard | A basilisk's hiss; a grazing beast's low lowing | 3 |
| `bulls` | Gorgon | A brass bull: bellow and a metallic snort | 5 (D11) |
| `mycoids` | Gargoyle | Fungus folk: a soft puff, a wet tear | 3 |
| `culls` | BHydra | The ship's rejects: a gurgling snarl | 3 |
| `banks1` to `banks3` | Gargoyle | Machines, not stone: a valve thump when hit, a hiss and a collapse when shut | 1 |
| `sensor_posts`, `hung`, `breakables` | Gargoyle | Fixtures: their break by material (5.4), no voice | 1 to 3 |

Bosses of stock families with a sound of their own: the Comb Queen (wave 2), the Pale Lady, the Seven-Crowned, Old
Mould, the Sunbird (wave 5), the First Bull (wave 5), the White Hart: pitch and treatment variants of their family's
set where that is enough (`derived`), a new take only after a failed listen.

### 5.3 The five missiles (wave 2), launch and impact each

`KRSawDisc` (a spinning saw blade whirr; a metallic bite), `KRSeedPod` (a pneumatic pop; a pod bursting with seeds),
`KRSpit` (a wet spit; a sizzling splash), `KRSunbeam` (a focused light charging; a searing flash), `KRHoney` (a thick
sticky lob; a heavy splat). Ten sounds, names `kr_missile_<name>_launch` and `_impact`.

### 5.4 Hazards, breaks by material, the tells, things

| Group | Sounds | Wave |
| --- | --- | --- |
| Hazards | the Regard's rising tone and its burn; the flour loft's ignition; a spore sac's burst; the lamp's flare (rise and searing); the mill sweep's arm; coolant sizzle on a member; the leak's blast (the placed loop) | 1 to 4 |
| Breaks by material | ice shelf; alloy panel; glass pane; hedge panel; wax cap; ceramic silo wall; crust plate; wooden log or pier; fungus veil; specimen tube | 1 (ice, alloy, glass, tube), 2 (hedge, wax), 3 (ceramic, crust, wood, veil) |
| The tells that are sounds | a panel scratched from inside; a grate's rattle; the siphon's gurgle; shears under the wind growing near; the scan bars' sweep; ticking on fogged panes | 1 (scratch, grate, scan, ticking), 2 (shears), 3 (siphon) |
| Things | the fault tag's blink chirp (very quiet); a Cradle planted; a tree ripening (a soft chime); a fruit eaten; the handcar's ride; a halt lit; a beacon lamp lit; the gate ring opening (the way home); a canister opening; a valve or lever; a smoker lit; a tall drawer's "sealed" knock; a hull leak's blast (`kr_leak_blast`) | 1 (most), 2 (smoker) |

## 6. Ids

Agreed with lane W (PLAN.md 10.19; `world/source/sound_ids.yml`, `lanes/W_STATE.md` 0.8): voice 64000 to 64399
(the Lantern and the ship; a retake keeps its id), beds and placed loops 64400 to 64499, monsters 64500 to 65099,
things 65100 to 65399 (missiles, hazards, breakables, Cradle, handcar, gate, beacon lamp, the grafts), a reserve
65400 to 65535 handed out by lane W on request. Music is no sound id: tracks 94001 to 94099. `sound_names.yml` holds
every name with its id.

## 7. The order of work

| Wave | Music | Ambience | Sounds |
| --- | --- | --- | --- |
| 1 | Pilots: the Rind, Firstleaf; the glasshouses once accepted | The Rind, Firstleaf, Rime Alloy, Glasshouse; leak, Fall snow, halt, bank | The Gardeners of these maps, yeti, mantis; the fault tag, breaks (ice, alloy, glass, tube), leak, Cradle, handcar, beacon lamp, gate ring, canister, the tells |
| 2 | Apiary (Comb), Heartwood | Comb, Heartwood; Sluice, hive spire, coolant | The Wardens, the Comb Queen, bloomstag, snapdragon, hives, hedges, the five missiles |
| 3 | Lastleaf, Granary, Rot | Lastleaf, Granary, Rot; Combine, Midden, drum | Tiller, Heliostat, the Miller, basilisk, mycoid, gleaner, the Regard, the dungeons' hazards |
| 4 | Sun-works, the Husbandman's fight, the turned year | Sunworks, both decks after the ending | the Lamplighter, the Husbandman, the flare |
| 5 | (retakes) | | D07's and D11's (the Sunbird, the First Bull, bulls) |

## 8. Wave 1's pilots: ready to record

Recorded after gate G0 (the user hears the voice test page first), in this order, from the repository root:

```
L=level_generation/projects/web_world2/kore/lanes/L
python3 $L/tools/gen_audio_jobs.py music              # the Rind and Firstleaf (the Glasshouse is held for G1)
python3 $L/tools/gen_audio_jobs.py amb                # four beds (two takes for the Rind and Firstleaf), four loops
tools/run_elevenlabs.sh plan $L/music/jobs.yml        # list price; nothing is paid
tools/run_elevenlabs.sh plan $L/amb/jobs.yml
python3 $L/tools/book.py music                        # the SPENDING.md rows, under the lock, before the run
python3 $L/tools/book.py amb
tools/run_elevenlabs.sh run $L/music/jobs.yml
tools/run_elevenlabs.sh run $L/amb/jobs.yml
tools/run_elevenlabs.sh process $L/music/jobs.yml
tools/run_elevenlabs.sh process $L/amb/jobs.yml
python3 $L/tools/level_music.py                       # to -16.8 / -21.4 LUFS; music/install.yml
python3 $L/tools/publish.py music                     # correction rows to what was charged; install rows
python3 $L/tools/publish.py amb
```

| Delivery | Takes | List price (the tool's guard) | Booked | Charged, about |
| --- | --- | --- | --- | --- |
| Music: `kr_music_rind` (94001, -16.8 LUFS), `kr_music_firstleaf` (94002, -21.4 LUFS), two minutes each | 2 | 3,600 of 24,000 | 3,600 | 3,600 |
| Ambience: `kr_amb_rind`, `kr_amb_firstleaf` (two takes each), `kr_amb_rime_alloy`, `kr_amb_glasshouse`; `kr_loop_leak`, `kr_loop_fall_snow`, `kr_loop_halt`, `kr_loop_bank` | 10 | 4,880 of 14,400 | 1,708 | 1,342 |

Checked on 2026-12-05 with no spend: both job files load in the tool, `plan` prices them as above, `book.py
--dry-run` books them inside their splits, and `level_music.py` levels a two-minute loop to its target (tried on one
of Hesper's tracks in the scratchpad). The takes go on the listening page for the user beside the voice batch at G1.

