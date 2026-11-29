"""Write jobs.yml for lane V-AU (Hesper map 2). Edit here, then run: python3 gen_jobs.py."""
from pathlib import Path

import yaml

TAIL = ' One isolated close game sound, dry, no music or background.'
LOOP = ' Continuous seamless environment loop. No music, no voices.'
SCORE = (' Original instrumental game score, already in progress at both ends, suitable for a continuous loop. Even '
         'dynamics with no intro, finale, speech or vocals. Loop back at full level.')
LANTERN = {'voice_id': 'SAz9YHcvj6GT2YYXdXww', 'model': 'eleven_multilingual_v2',
           'voice_settings': {'stability': 0.85, 'similarity_boost': 0.8}, 'ring': {'hz': 78, 'mix': 0.13},
           'highpass_hz': 170, 'lowpass_hz': 6600}

jobs = []


def amb(name, sid, prompt, duration=15):
    jobs.append({'id': name, 'kind': 'sfx', 'group': 'Map ambience', 'prompt': prompt + LOOP, 'duration': duration,
                 'loop': True, 'channels': 1, 'crossfade': 1.2, 'loop_rms_db': -23, 'sound_id': sid})


def sfx(name, sid, group, prompt, duration, variants=1, tail=True, **extra):
    job = {'id': name, 'kind': 'sfx', 'group': group, 'prompt': prompt + (TAIL if tail else ''),
           'duration': duration, 'sound_id': sid}
    if variants != 1:
        job['variants'] = variants
    job.update(extra)
    jobs.append(job)


def music(name, track, prompt, duration, rms, crossfade=4):
    jobs.append({'id': name, 'kind': 'music', 'group': 'Music', 'prompt': prompt, 'duration': duration, 'loop': True,
                 'channels': 2, 'crossfade': crossfade, 'loop_rms_db': rms, 'formats': ['pcm_48000'],
                 'track': track})


def lantern(name, sid, text):
    # Lane VO (2026-11-28): the Lantern's lines are remade in level_generation/sounds/hh_vo (same names and ids); the
    # calls below stay as the record of the map-2 first takes, whose files remain in out/ and raw/.
    return


# --- Ambience beds (60200-60219) -------------------------------------------------------------------------------------
amb('hh_amb_storm', 60200,
    'Strong storm wind gusting across bare sulphur terraces on a hostile volcanic coast, sand and grit hissing over '
    'rock, a very distant low rolling rumble under it. Wide open air. No sharp thunder cracks, no rain.')
amb('hh_amb_thunder', 60201,
    'Inside a tall stone and metal tower during a violent electrical storm. Wind howls through narrow slits; heavy '
    'thunder rolls outside, muffled by thick walls, the floor trembling; a faint electric crackle high above.')
amb('hh_amb_geyser', 60202,
    'A field of volcanic vents: steady steam hissing from cracks, thick mud bubbling and popping, a low gurgle '
    'building deep underground. Close, hot, sulphurous.')
amb('hh_amb_lavafall', 60203,
    'A wide fall of molten lava pouring over a cliff into a burning pool: a thick heavy roar, slow molten splashes, '
    'crackling crust, a deep rumble. Close and powerful.')
amb('hh_amb_forge', 60204,
    'A vast alien forge hall: huge bellows breathing slowly, a crucible of molten metal roaring, distant heavy '
    'hammer blows on an anvil at an uneven slow pace, chains creaking, hot metal hissing in a quench trough.')
amb('hh_amb_hiveship', 60205,
    'Deep inside a huge living alien ship: a vast low reactor hum in two close pitches that slowly beat against each '
    'other, wet organic membranes flexing in the hull, a far metallic groan, fluid gurgling through tubes.')
amb('hh_amb_heartbeat', 60206,
    'A colossal heart beating slowly inside a cavern of living flesh: a deep, wet double heartbeat about once every '
    'two seconds, a low fleshy rumble between beats, faint dripping.')
amb('hh_amb_cleansed', 60207,
    'Calm after a storm on a quiet volcanic plain: a soft gentle breeze, cooling rocks ticking now and then, a far '
    'faint wind tone, open still air. Peaceful, empty, clean.')
amb('hh_amb_capacitor', 60208,
    'A tall electrical capacitor column humming: a steady deep electrical hum with a high whine, small sparks '
    'crackling now and then, a faint wet organic creak in its housing.')

# --- Creatures and bosses (60220-60299) ------------------------------------------------------------------------------
C = 'Creature sounds'
# The Hive Queen (V-C1, 10239).
sfx('hh_queen_attack', 60220, C, 'A colossal insect queen shrieks and sweeps a huge chitin scythe limb through the '
    'air with a heavy whoosh and a wet slam.', 1.3, variants=2)
sfx('hh_queen_death', 60221, C, 'A colossal alien insect queen\'s death scream: a huge layered shriek that cracks and '
    'collapses into a long gurgling groan, chitin plates grinding as she slumps.', 3.5, variants=2)
sfx('hh_queen_wince', 60222, C, 'A giant insect queen hisses in pain, a short wet chittering screech.', 0.8)
sfx('hh_queen_fidget', 60223, C, 'A giant insect queen breathes through wet spiracles, slow clicking mandibles and a '
    'creak of heavy chitin.', 1.6)
sfx('hh_queen_shriek', 60224, C, 'A colossal insect queen lets out a long summoning shriek that echoes in a huge '
    'cavern, rising and trembling, many smaller insects answering with chittering.', 2.8, variants=2)
# Queen's Egg Sacs (eggs tier B, 10101).
sfx('hh_eggsac_attack', 60225, C, 'A swollen alien egg sac spasms and spurts thick fluid with a wet squelch.', 0.8)
sfx('hh_eggsac_death', 60226, C, 'A huge swollen egg sac bursts with a wet tearing pop, fluid gushing and spattering, '
    'the membrane collapsing.', 1.8)
sfx('hh_eggsac_wince', 60227, C, 'A taut fleshy membrane is struck: a short dull wet thud and a squelch.', 0.6)
sfx('hh_eggsac_fidget', 60228, C, 'A large fleshy egg sac pulses: one slow deep wet throb, swelling and relaxing, a '
    'faint stirring inside.', 1.5)
# Hellwyrms (V-C1, 10220-10222).
sfx('hh_wyrm_attack', 60229, C, 'A young demon dragon snarls and spits a short gout of fire with a roaring whoosh.',
    1.2, variants=2)
sfx('hh_wyrm_death', 60230, C, 'A wounded young dragon gives a long falling screech, wings flapping weakly, then a '
    'heavy body hitting stone.', 2.0)
sfx('hh_wyrm_wince', 60231, C, 'A young dragon\'s short sharp hissing yelp of pain.', 0.65)
sfx('hh_wyrm_fidget', 60232, C, 'Two heavy leathery wingbeats and a low smoky reptile growl with an ember hiss.', 1.4)
# The Cinder Matriarch (V-C1, 10229).
sfx('hh_matriarch_attack', 60233, C, 'A huge ancient dragon gives a deep roar and a heavy jaw snap, a blast of hot '
    'air.', 1.5, variants=2)
sfx('hh_matriarch_death', 60234, C, 'A gigantic dragon\'s death roar breaking into a long rattling groan, a vast '
    'body crashing down onto rock and rubble sliding.', 3.5, variants=2)
sfx('hh_matriarch_wince', 60235, C, 'A gigantic dragon grunts in pain, a short deep rumbling snarl.', 0.8)
sfx('hh_matriarch_fidget', 60236, C, 'A gigantic dragon breathes out slowly through its nostrils, smoke and embers '
    'hissing, a deep rumble in its chest.', 1.6)
sfx('hh_matriarch_scream', 60237, C, 'A gigantic dragon mother screams to the sky, a long piercing roar that echoes '
    'around a volcanic cavern, small dragons shrieking back in the distance.', 3.0, variants=2)
sfx('hh_matriarch_land', 60238, C, 'A gigantic dragon lands hard on a rock ledge: two huge wingbeats, a crushing '
    'impact, rock cracking and rubble falling away.', 2.0, variants=2)
sfx('hh_matriarch_breath', 60239, C, 'A gigantic dragon draws a deep rumbling breath with a rising glow hum, then '
    'unleashes a long roaring torrent of fire.', 3.0, variants=2)
# Lancers (V-C2, 10160-10162, the Forgemaster 10169).
sfx('hh_lancer_attack', 60240, C, 'A demon soldier grunts and thrusts a crackling energy lance: an electric hum '
    'rising into a sharp stab and a hot zap.', 1.0)
sfx('hh_lancer_death', 60241, C, 'A heavy armoured demon roars hoarsely, its energy lance sputtering out, armour '
    'plates clattering to the ground.', 1.8)
sfx('hh_lancer_wince', 60242, C, 'A short harsh demon grunt and the clank of a brass armour plate.', 0.65)
sfx('hh_lancer_fidget', 60243, C, 'A low steady energy lance hum and a slow raspy demon breath, brass plates '
    'shifting.', 1.4)
# Harrowers (V-C2, 10170-10172, Vreth 10179).
sfx('hh_harrower_attack', 60244, C, 'A winged demon hunter shrieks and slashes twice with hooked blades, two fast '
    'metallic swishes.', 1.0)
sfx('hh_harrower_death', 60245, C, 'A winged demon screeches, wings thrash and crumple, hooked blades clatter on '
    'stone.', 1.8)
sfx('hh_harrower_wince', 60246, C, 'A short shrill demon hiss of pain.', 0.65)
sfx('hh_harrower_fidget', 60247, C, 'Leathery wings flex and fold, a quick clicking from the throat, a blade scraping '
    'softly.', 1.4)
# Nobles (V-C2, 10180-10182 and the named Nobles).
sfx('hh_noble_attack', 60248, C, 'A cold hiss and a sharp energy pistol shot, a high bright zap with a short '
    'whine.', 1.0)
sfx('hh_noble_death', 60249, C, 'A tall demon aristocrat gives a long contemptuous hiss that breaks into a choked '
    'gasp, a blade ringing as it falls.', 1.8)
sfx('hh_noble_wince', 60250, C, 'A short disdainful demon hiss.', 0.65)
sfx('hh_noble_fidget', 60251, C, 'A slow cold breath and the soft rustle of folded wings, a faint energy shield '
    'hum.', 1.4)
sfx('hh_noble_blink', 60252, C, 'A short teleport: a sharp inward suck of air, a bright crackling energy pop and a '
    'fading shimmer.', 0.9)
# War machines (V-C2): siege turret 10190, lightning turret 10191, great cannon 10193 (the Bulwark keeps hh_machine).
sfx('hh_turret_attack', 60253, C, 'A heavy alien siege cannon fires: a deep hollow thump, a burst of fire and a '
    'metallic recoil clank.', 1.2)
sfx('hh_turret_death', 60254, C, 'An alien gun turret explodes: a burst of fire, twisting metal and chitin '
    'cracking, debris falling.', 1.8)
sfx('hh_turret_wince', 60255, C, 'A hard metallic clang on an armoured turret and a servo whine.', 0.65)
sfx('hh_turret_fidget', 60256, C, 'A heavy turret turns: a slow grinding servo, a creak of organic chitin and a '
    'click of a breech.', 1.4)
sfx('hh_cannon_attack', 60257, C, 'A colossal cannon fires: a massive deep boom, a long rolling echo across open '
    'country, metal groaning under the recoil.', 2.2, variants=2)
sfx('hh_cannon_death', 60258, C, 'A gigantic cannon is destroyed: a huge explosion, a heavy barrel crashing down, '
    'fire roaring and metal shrieking.', 2.4)
sfx('hh_lturret_attack', 60259, C, 'A lightning coil turret discharges: a rising electric whine and a violent '
    'crackling bolt with a sharp snap.', 1.2, variants=2)
sfx('hh_lturret_death', 60260, C, 'A lightning coil machine shorts out: sputtering arcs, a loud electrical pop and '
    'a falling whine to silence.', 1.8)
sfx('hh_lturret_wince', 60261, C, 'A metal coil is struck: a clang and a short spitting spark.', 0.65)
sfx('hh_lturret_fidget', 60262, C, 'An electric coil charges: a soft rising hum and tiny crackling sparks.', 1.4)
# Pylons (V-C2): capacitor column 10200, throne conduit 10201.
sfx('hh_capacitor_death', 60263, C, 'A huge electrical capacitor bursts: a loud crackling discharge, glass cracking, '
    'a falling hum dying out.', 2.0)
sfx('hh_capacitor_wince', 60264, C, 'A charged metal column is struck: a dull clang and a burst of sparks.', 0.65)
sfx('hh_capacitor_fidget', 60265, C, 'A deep electrical hum swells and an arc crackles briefly across metal.', 1.6)
sfx('hh_conduit_death', 60266, C, 'A thick flesh-sheathed power cable tears apart: wet ripping, a spray of sparks, '
    'the electric hum dying with a groan.', 2.0)
sfx('hh_conduit_wince', 60267, C, 'A fleshy power cable is struck: a wet thud and a short electric buzz.', 0.65)
sfx('hh_conduit_fidget', 60268, C, 'A slow wet pulse through a fleshy cable and a low electric hum.', 1.6)
sfx('hh_arc_heal', 60269, C, 'A crackling green energy arc leaps across a room: a rising electric zap, a sizzling '
    'hum and a soft healing shimmer.', 1.4)

# --- Event sounds (60300-60319) --------------------------------------------------------------------------------------
E = 'Event sounds'
sfx('hh_crown_break', 60300, E, 'A colossal energy dome shatters: a rising electric whine, a huge glassy crack, a '
    'thunderous boom, then shards of energy raining down with a long fading rumble. Epic, wide, no music.', 5.0,
    variants=2, tail=False)
sfx('hh_hornholt_raze', 60301, E, 'An alien city collapses in flames: tall chitin towers cracking and toppling, '
    'roaring fire, a deep rolling rumble and debris raining down. Wide, distant, no music, no voices.', 5.0,
    variants=2, tail=False)
sfx('hh_implant_evolve', 60302, E, 'A living implant evolves: a wet organic pulse, a rising shimmering crystalline '
    'chime and one deep heartbeat thump. Short, clear, rewarding game feedback.', 1.6, variants=2)
sfx('hh_crater_shot', 60303, E, 'After a long battle, a storm clears over a volcanic crater: wind rising then '
    'softening, distant thunder rolling away into silence, a long low breath of calm air. Wide, slow, no music.',
    8.0, tail=False)
sfx('hh_finale_sting', 60304, E, 'A short solemn musical sting: a deep resonant tone swells softly and resolves '
    'into a warm consonant chord with gentle metallic bell tones fading out. Calm, final, triumphant but quiet.',
    6.0, tail=False)
sfx('hh_roots_crack', 60305, E, 'Enormous living roots crack and split, wet fibrous tearing, wood-like creaking and '
    'a hiss as they wither.', 2.2, variants=2)
sfx('hh_throne_rumble', 60306, E, 'A deep earthquake rumble in a vast cavern that slowly fades away, small rocks '
    'falling, settling into silence. No music.', 5.0, tail=False)
sfx('hh_geyser_burst', 60307, E, 'A fire geyser erupts: a deep gurgle, then a violent roaring burst of steam and '
    'flame shooting upward, falling spatter.', 2.5, variants=2)

# --- The Lantern's map-2 lines (60120-60139) -------------------------------------------------------------------------
lantern('hh_lantern_vharakesh', 60120, 'The Brimstone Shelf. The red dome on the horizon is the Crown: three wards '
        'hold it. A gate beacon wakes here.')
lantern('hh_lantern_gap', 60121, 'The Gap fort is broken. The jaw gate opens on the Brimstone Shelf.')
lantern('hh_lantern_forge', 60122, 'The Forgemaster is dead and his columns are dark. The Hellforge is cold.')
lantern('hh_lantern_matriarch', 60123, 'The Cinder Matriarch is dead. Her whelps will not fly over the Shelf again.')
lantern('hh_lantern_ward3', 60124, 'Ward Heart three is broken. The storm is breaking with it.')
lantern('hh_lantern_crown', 60125, "All three wards are down. The Crown's shield is falling, and Hornholt is "
        'mustering.')
lantern('hh_lantern_gate', 60126, 'The Demon Gate is shut. Nothing more comes through.')
lantern('hh_lantern_court', 60127, 'The court is deposed. The Forsaken Palace has no masters left.')
lantern('hh_lantern_hornholt', 60128, 'Hornholt burns. Its treasury is open, and the Hive Nectar in its square is '
        'yours.')
lantern('hh_lantern_ship', 60129, 'The reactor is dead. The Descent is open.')
lantern('hh_lantern_brood', 60130, 'Directive complete. The hive is silent. Hesper is yours to walk.')

# --- Music (93004-93011) ---------------------------------------------------------------------------------------------
music('hh_music_shelf', 93004,
      'A storm-lashed sulphur coast on a hostile alien hive planet, under a dark sky full of dry lightning. Slow, '
      'uneasy industrial dark ambient, very wide. A sustained low vibration with dusty, windblown upper harmonics. '
      'The hive\'s signature returns: two weathered metallic moans a semitone apart, now torn and carried by the '
      'wind, one near, one far. Bowed metal friction like a cable singing in a gale, and every so often a deep '
      'distant bell-like strike rolls away. Restless but never a beat. Leave the speech range open for wind, combat '
      'and a guide\'s voice. No orchestra, drum groove, human choir, heroic tune, swell to a climax or jump scare.'
      + SCORE, 120, -22, crossfade=5)
music('hh_music_crown', 93005,
      'Inside the caldera of an alien hive capital under an eclipsed sun, the shield around it just fallen. A slow '
      'dark processional: a deep sustained drone, low muted horn calls answering each other, the crooked low reed '
      'theme of the hive in a slower, grander form, sparse deep skin drums in a slow five-beat ostinato and bowed '
      'glass harmonics shimmering high above. Ominous, majestic, tense, with room for combat.' + SCORE, 110, -19)
music('hh_music_hornholt', 93006,
      'The assault on a fortified alien hive city. Driving war music: heavy deep skin drums in a relentless '
      'five-beat ostinato, low growling horns, harsh metallic moans a semitone apart cutting through, bowed bass '
      'pulsing, a crooked reed melody straining above. Urgent, brutal, steady intensity for a long battle.' + SCORE,
      90, -17)
music('hh_music_forge', 93007,
      'A vast alien forge deep in a volcano. Heavy anvil and hammer strikes form an uneven slow industrial rhythm, '
      'huge bellows breathe as a bass swell, a low bowed drone, molten metallic textures and a dark crooked reed '
      'phrase. Oppressive, hot, mechanical, with room for combat.' + SCORE, 100, -19)
music('hh_music_hiveship', 93008,
      'Inside a huge living alien warship, half machine, half flesh. A deep pulsing reactor drone, fragile celesta '
      'intervals bent and detuned by organic wet textures, slow suspended low strings, a pulse like a massive slow '
      'heartbeat merged with a failing electrical relay. Uneasy, vast, alien, with room for combat.' + SCORE, 100,
      -19)
music('hh_music_throne', 93009,
      'The descent into the deepest chamber of an alien hive, toward its queen. A slow deep heartbeat drum, a dark '
      'organ-like drone of bowed metal and breath, the crooked low reed theme of the hive slowed and lowered, '
      'ominous whispers of high glassy harmonics. Dread building but steady, with room for combat.' + SCORE, 100,
      -19)
music('hh_music_queen', 93010,
      'The final battle against a colossal insect queen. Frantic deep skin drums in an asymmetric five-beat '
      'pattern, massive low brass-like roars, shrill dissonant reed lines, metallic moans a semitone apart '
      'shrieking, pounding bowed bass ostinato. Huge, desperate, relentless boss battle intensity.' + SCORE, 90, -17)
music('hh_music_cleansed', 93011,
      'A volcanic alien world finally at peace after its hive has died. Calm, wide, quietly hopeful ambient: warm '
      'soft sustained pads, the two old metallic moans now resolved into a gentle consonant fifth, a slow clean '
      'celesta phrase, soft bowed strings, a light breeze of air. Serene, open sky, healing, unhurried. No drums, no '
      'heroic fanfare.' + SCORE, 110, -21, crossfade=5)

# budget: the tool checks max(reported, docs-rate estimate) per request (SFX at 40/s against ~11/s charged), so the
# cap sits above the lane's 20,000 actual-credit aim; SPENDING.md records what the API reported.
# Second takes for the weakest first takes (score under 73: mostly silence, or clipped downloads).
RETAKE = {'hh_conduit_wince', 'hh_harrower_fidget', 'hh_capacitor_wince', 'hh_turret_death', 'hh_noble_attack',
          'hh_harrower_death', 'hh_lturret_wince'}
for job in jobs:
    if job['id'] in RETAKE:
        job['variants'] = 2

# Music levels matched to map 1 by integrated loudness (output/hesper_hive/V-AU/levels.log): outdoor beds as Cinder
# Reach's 93001 (-21.4 LUFS), dungeon tracks as the hive's 93002 (-16.8), the two battles 0.8 dB hotter (-16.0).
RMS = {'hh_music_shelf': -21.9, 'hh_music_cleansed': -23.8, 'hh_music_crown': -18.1, 'hh_music_forge': -18.7,
       'hh_music_hiveship': -16.9, 'hh_music_throne': -17.3, 'hh_music_hornholt': -18.6, 'hh_music_queen': -18.7}
for job in jobs:
    if job['id'] in RMS:
        job['loop_rms_db'] = RMS[job['id']]

doc = {'schema': 'openyamm.elevenlabs.jobs.v1', 'budget': 26000, 'music': True,
       'defaults': {'variants': 1, 'formats': ['mp3_44100_192', 'mp3_44100_128']}, 'jobs': jobs}
Path(__file__).with_name('jobs.yml').write_text(
    '# Written by gen_jobs.py (lane V-AU, lanes/V-AU.md); edit there.\n'
    + yaml.safe_dump(doc, sort_keys=False, width=120, allow_unicode=True))
print(len(jobs), 'jobs')
