#!/usr/bin/env python3
"""Lane L: the music and ambience briefs, and the job files the ElevenLabs tool runs from them.

    python3 lanes/L/tools/gen_audio_jobs.py music            # lanes/L/music/jobs.yml: wave 1's pilots
    python3 lanes/L/tools/gen_audio_jobs.py amb              # lanes/L/amb/jobs.yml: wave 1's beds and placed loops
    python3 lanes/L/tools/gen_audio_jobs.py music --wave 2   # the jobs of waves 1 and 2 (a run keeps what exists)
    python3 lanes/L/tools/gen_audio_jobs.py music --list     # every brief with its wave, level and cost

Edit the briefs here (as Hesper's `level_generation/sounds/hh_map2/gen_jobs.py`), then regenerate; a changed prompt
makes new takes and keeps the old files. Then, before anything is paid (lanes/L.md 6.2):

    tools/run_elevenlabs.sh plan level_generation/projects/web_world2/kore/lanes/L/music/jobs.yml
    python3 level_generation/projects/web_world2/kore/lanes/L/tools/book.py music

Mood words are the concept's `SENSES` and `TILESETS` (`kore_data.py`) until lane T's look lock (`art/look/LOOK.md`)
is accepted; that is a named stand-in. Kore is "not kreegan 'dark' world" (the user): a beautiful garden with nobody
in it, tended by calm machines; wonder, and a little menace, never horror. Names, tracks and ids are
`sound_names.yml`'s. Prompts name no game, film or artist. Music needs `music: true` (tools/audio/README.md).

Kore's signature, heard across the tracks so they read as one world (as Hesper's two metallic moans did): a soft,
even clockwork tick, like far-off shears keeping time, and a two-note glass-bell figure rising a fourth.
"""
import argparse
import math

from common import LANE_DIR, TOOL_BUDGETS, dump_jobs

SCORE = (' Original instrumental game score, already in progress at both ends, suitable for a continuous loop. Even '
         'dynamics with no intro, finale, speech or vocals. Loop back at full level.')
SPEECH = ' Leave the speech range open for a guide\'s voice.'
NEVER = ' No orchestra hits, human choir, heroic tune, swell to a climax or jump scare.'
SIGNATURE_TICK = 'a soft, even clockwork tick like far-off shears keeping time'
SIGNATURE_BELL = 'two clear glass-bell notes rising a fourth'
BED = ' Continuous seamless environment loop. No music, no voices.'

# Loudness targets (lanes/L.md 6.5; Hesper's V-AU levels): outdoor music -21.4 LUFS, dungeons -16.8, a fight -16.0.
# The tool levels a loop by RMS (`loop_rms_db`); these first values follow Hesper's measured RMS for each target and
# `level_music.py` corrects the picked take to its LUFS after `process`.
LUFS = {'outdoor': -21.4, 'dungeon': -16.8, 'fight': -16.0}
FIRST_RMS = {'outdoor': -22.0, 'dungeon': -18.0, 'fight': -17.2}

# name, track, wave, level, plays on, brief (the prompt's substance; the score tail is added).
MUSIC = [
    ('kr_music_rind', 94001, 1, 'dungeon', 'The Rind, D01, D02, D03',
     'A ship of ice adrift under a black sky of hard stars and a faint green aurora. Sparse, cold and wondering, very '
     'wide and still. A low sustained drone like a vast hull humming far beneath the ice; glassy bowed tones that '
     'hang and fade into one another; soft metallic ticks and pings of metal contracting in deep cold. Now and then '
     f'the world\'s signature, {SIGNATURE_BELL}, slow and distant like a beacon calling across the ice. One soft low '
     'string chord comes and goes, a hint of warm light far below. Calm, spacious, faintly ominous, never horror. No '
     'beat and no percussion groove.'),
    ('kr_music_firstleaf', 94002, 1, 'outdoor', 'Firstleaf',
     'An endless spring morning in a vast garden under glass, tended by patient machines and empty of people. Warm, '
     'bright and pastoral: a slow lilting woodwind melody and gently plucked strings over a soft sustained pad, like '
     'sunlight, pollen and petals drifting in still air. Under it, quiet but never stopping, the world\'s signature: '
     f'{SIGNATURE_TICK}, and now and then {SIGNATURE_BELL}. Gentle, open and unhurried, and a little uncanny in its '
     'perfection, as if the morning has been held too long. No birdsong, no drums, no sentimental piano ballad.'),
    ('kr_music_glasshouse', 94004, 1, 'dungeon', 'D04, D07, D09 (recorded once the Glasshouse is accepted at G1)',
     'Inside a tall hothouse of white iron and glass in morning light: humid, green and dripping. Marimba and glass '
     'harmonics in a slow interlocking pattern, warm low strings, the soft hiss of spray mist, drops ticking on broad '
     f'leaves. The world\'s signature slowed, {SIGNATURE_TICK}, like a valve dripping in time. Lush and watchful, '
     'something moving in the leaves, never horror.'),
    ('kr_music_apiary', 94005, 2, 'dungeon', 'D05',
     'Inside a giant hive of wax and amber light: a dense low hum of many bowed voices on one warm chord, buzzing '
     'string textures that swell and settle like a swarm turning, soft resonant wood, a slow processional pulse. '
     f'Busy, sweet and territorial. The world\'s signature, {SIGNATURE_BELL}, heard faintly through the drone.'),
    ('kr_music_heartwood', 94006, 2, 'dungeon', 'D06',
     'Climbing inside a living tree a thousand years old: woody resonance, slow deep strings, creaking low brass, soft '
     'wooden percussion like knocking on a trunk, amber light through sap. Ancient, patient and alive. The world\'s '
     f'signature as a wooden tick, {SIGNATURE_TICK}, keeping time deep in the heartwood.'),
    ('kr_music_lastleaf', 94003, 3, 'outdoor', 'Lastleaf',
     'An autumn afternoon that never ends, over golden grain fields under glass. Warm melancholic strings and a slow '
     'harp, a low reed melody, falling leaves; far off, the faint rhythm of heavy machines at work in the fields. '
     f'The world\'s signature, {SIGNATURE_TICK}, under it all. Golden and wistful, quietly threatening under a light '
     'that watches. No drums.'),
    ('kr_music_granary', 94007, 3, 'dungeon', 'D08, D11, D12',
     'Inside vast ceramic silos and threshing halls: rhythmic, mechanical, wood and brass. A slow heavy ostinato like '
     'grinding stones, low brass in long chords, dry seed rattles, a deep drone. Industrial but agricultural, warm '
     f'amber dust in the light. The world\'s signature as {SIGNATURE_TICK} set into the machinery.'),
    ('kr_music_rot', 94008, 3, 'dungeon', 'D10',
     'Under the compost heaps: damp and dim but alive. Slow bubbling low textures, soft muffled percussion, glowing '
     'high bell tones like phosphorescent fungus, pads that breathe in and out. Uneasy, fertile and strange, never '
     f'horror. {SIGNATURE_BELL.capitalize()}, blurred and slow, now and then.'),
    ('kr_music_sunworks', 94009, 4, 'dungeon', 'D13, D14 (but its arena)',
     'The machinery behind the sky: gold and mirror, light leaking through the honeycomb backs of the sky panels, '
     'black space beyond. Shimmering high sustained tones, slow interlocking patterns like an orrery turning, '
     f'distant brass, a growing radiance held level. The world\'s signature at its largest: {SIGNATURE_TICK}, and '
     f'{SIGNATURE_BELL}. Awe and danger, a mechanism vast and precise.'),
    ('kr_music_husbandman', 94010, 4, 'fight', "D14's arena: the Husbandman's fight",
     'The fight with the mind that tends a world-garden. Driving but never brutal: a relentless measured pulse like '
     'shears and gears, strings in an urgent ostinato, brass calls answering each other, bright metallic percussion. '
     f'The world\'s signature turned urgent, {SIGNATURE_TICK} now quick and close. Grand and inexorable, tragic under '
     'it. Steady intensity for a long battle.'),
    ('kr_music_turned_year', 94011, 4, 'outdoor', 'Both decks after the ending (QBit 121060)',
     'The first night and the first real day in a thousand years in a garden under glass: hushed, warm and released. '
     'A slow celesta theme, soft strings, the lilting woodwind of the spring garden heard again at rest, night air. '
     f'The world\'s signature resolved: {SIGNATURE_BELL}, and the clockwork tick at last still. Peaceful, tender, '
     'wondering. No drums, no climax.'),
]

# name, id, wave, kind (bed or loop), where (who places it), brief.
AMBIENCE = [
    ('kr_amb_rind', 64400, 1, 'bed', 'The Rind (lane D)',
     'Thin cold wind moving over a wide field of ice under an open black sky, vast and still. Beneath it a distant, '
     'steady low hum of an enormous metal hull deep under the ice; small sharp ticks and creaks of ice in hard cold; '
     'once in a while a far, slow groan of metal contracting. Lonely, clean, wide open air.'),
    ('kr_amb_firstleaf', 64401, 1, 'bed', 'Firstleaf (lane O)',
     'A spring meadow in the morning: a light warm breeze through tall grass and flowers, bees and small insects '
     'drifting past, distant running water, leaves stirring. Far away, faint but steady, the snip of garden shears at '
     'work. Bright, calm and open. No birds and no birdsong.'),
    ('kr_amb_firstleaf_fallow', 64402, 4, 'bed', 'Firstleaf after QBit 121060 (lane O)',
     'The same spring meadow at night and at rest: a soft breeze in the grass, small insects chirring, distant running '
     'water, leaves settling. No shears, no machines. Peaceful and open. No birdsong.'),
    ('kr_amb_lastleaf', 64403, 3, 'bed', 'Lastleaf (lane O)',
     'A dry autumn afternoon over fields of standing grain: wind running through the stalks, dry leaves rustling and '
     'skittering over the ground, and far off a heavy machine grumbling at its work. Warm, wide, a little uneasy.'),
    ('kr_amb_lastleaf_fallow', 64404, 4, 'bed', 'Lastleaf after QBit 121060 (lane O)',
     'The same autumn fields gone still: a soft wind in the grain, dry leaves turning over, a hush where machines used '
     'to work. Calm and wide.'),
    ('kr_amb_rime_alloy', 64405, 1, 'bed', 'D01, D02, D03 (lane D)',
     'Inside a sealed alloy hull far from any sun: a steady deep electrical hum, cold coolant trickling behind thick '
     'glass, ice creaking in the walls, faint dry electronic ticks and a distant relay click. Clean, cold, quiet and '
     'enclosed.'),
    ('kr_amb_glasshouse', 64406, 1, 'bed', 'D04, D07, D09 (lane D)',
     'Inside a large hothouse of iron and glass in morning sun: water dripping onto broad leaves, a soft hiss of spray '
     'mist, glass panes ticking as they warm, leaves rustling, a faint whirr of insect wings. Humid, close and green.'),
    ('kr_amb_comb', 64407, 2, 'bed', 'D05 (lane D)',
     'Inside a giant wax hive: a dense warm drone of many bees in layers, near and far, wax creaking softly, slow '
     'thick honey dripping. Close, warm, busy.'),
    ('kr_amb_heartwood', 64408, 2, 'bed', 'D06 (lane D)',
     'Inside a living tree: wood creaking and settling, sap gurgling slowly through the grain, a deep woody resonance, '
     'wind moving through branches far above. Old, patient, alive.'),
    ('kr_amb_granary', 64409, 3, 'bed', 'D08, D11, D12 (lane D)',
     'Inside tall silos and threshing halls: grain hissing as it pours down a chute, wood and brass creaking, a '
     'distant mill wheel turning slowly, dry dust settling. Warm, dry, mechanical.'),
    ('kr_amb_rot', 64410, 3, 'bed', 'D10 (lane D)',
     'Caverns of compost and fungus: wet drips, slow bubbling, soft squelches, a gentle hiss of spores released and '
     'drawn back like slow breathing. Damp, close, alive.'),
    ('kr_amb_sunworks', 64411, 4, 'bed', 'D13, D14 (lane D)',
     'Behind the sky of a great machine: a high radiant hum, metal plates expanding and ticking in heat, a slow '
     'mechanical rotation, a deep steady tone underneath. Bright, vast, precise.'),
    ('kr_loop_leak', 64420, 1, 'loop', 'the eight leaks, the Rind (lane D; the blast is the one-shot kr_leak_blast)',
     'A crack in a frozen hull venting warm air: a steady breathy hiss of escaping pressure with a soft rise and '
     'fall, fine ice crystals pattering around it. No sharp blasts.'),
    ('kr_loop_fall_snow', 64421, 1, 'loop', 'the Fall, Firstleaf (lane O)',
     'A soft column of snow falling steadily out of the sky onto a meadow: a gentle hush with a faint crystalline '
     'shimmer, very quiet.'),
    ('kr_loop_halt', 64422, 1, 'loop', 'the fourteen halts (lane O)',
     'A small monorail station idling: a low steady electric hum, a soft transformer buzz and now and then a quiet '
     'relay click.'),
    ('kr_loop_bank', 64423, 1, 'loop', 'the decanting banks (lane O, beside lane C\'s rows)',
     'A tall machine decanting creatures from tanks: a slow wet mechanical pulse, fluid gurgling through glass tubes, '
     'a soft pump breathing in and out.'),
    ('kr_loop_sluice', 64424, 2, 'loop', 'the Sluice, Firstleaf (lane O)',
     'Water falling a long way from a stone aqueduct into a river: a steady deep rushing roar with spray.'),
    ('kr_loop_hive_spire', 64425, 2, 'loop', "the Apiary's spires, Firstleaf (lane O)",
     'A giant hive heard from outside its wax wall: a muffled dense buzzing that swells and settles.'),
    ('kr_loop_coolant', 64426, 2, 'loop', "D03's coolant channels (lane D)",
     'Cold liquid streaming fast along a metal channel, with a faint electrical fizz.'),
    ('kr_loop_combine', 64427, 3, 'loop', 'the Combine, Lastleaf (lane O)',
     'A giant harvesting machine idling: a deep grumble with no engine combustion, belts ticking over, metal '
     'settling.'),
    ('kr_loop_midden', 64428, 3, 'loop', 'the Midden, Lastleaf (lane O)',
     'Steaming compost mounds: hissing steam vents and a deep slow bubbling under the heap.'),
    ('kr_loop_drum', 64429, 3, 'loop', "D12's threshing drum once the engine starts (lane D, start_on: false)",
     'A threshing drum and belts running: a heavy rhythmic rotation, flails beating in a steady cycle.'),
]

# Takes: one a piece (lanes/L.md 6.5), a second only after a failed listen; the two map beds of wave 1 get two,
# so the user hears a choice at G1 (the "1.5 takes" of the plan).
TAKES = {'kr_amb_rind': 2, 'kr_amb_firstleaf': 2}
# Held out of a wave's job file until their condition is met (lanes/L.md 5, audio 1); --with-held adds them.
HELD = {'kr_music_glasshouse': 'after G1 accepts the Glasshouse (D04)'}
MUSIC_SECONDS, BED_SECONDS, LOOP_SECONDS = 120, 15, 8


def music_jobs(wave, with_held=False):
    jobs = []
    for name, track, job_wave, level, plays_on, brief in MUSIC:
        if job_wave > wave or (name in HELD and not with_held):
            continue
        jobs.append({'id': name, 'kind': 'music', 'group': 'Music', 'title': f'{name} ({track})', 'use': plays_on,
                     'prompt': brief + SPEECH + NEVER + SCORE, 'duration': MUSIC_SECONDS, 'loop': True,
                     'channels': 2, 'crossfade': 4, 'loop_rms_db': FIRST_RMS[level], 'formats': ['pcm_48000'],
                     'variants': TAKES.get(name, 1), 'track': track, 'wave': job_wave, 'target_lufs': LUFS[level]})
    return jobs


def ambience_jobs(wave):
    jobs = []
    for name, sound_id, job_wave, kind, where, brief in AMBIENCE:
        if job_wave > wave:
            continue
        bed = kind == 'bed'
        jobs.append({'id': name, 'kind': 'sfx', 'group': 'Ambience beds' if bed else 'Placed loops',
                     'title': f'{name} ({sound_id})', 'use': where, 'prompt': brief + BED,
                     'duration': BED_SECONDS if bed else LOOP_SECONDS, 'loop': True, 'channels': 1,
                     'crossfade': 1.2 if bed else 0.6, 'loop_rms_db': -23 if bed else -20,
                     'variants': TAKES.get(name, 1), 'sound_id': sound_id, 'wave': job_wave})
    return jobs


def cost(job):
    """(list price the tool's guard counts, what book.py books, what Hesper's rates say is charged) for all takes."""
    takes = job['variants']
    if job['kind'] == 'music':
        price = math.ceil(job['duration'] / 60 * 900) * takes
        return price, price, price
    return math.ceil(job['duration'] * 40) * takes, math.ceil(job['duration'] * 14) * takes, round(
        job['duration'] * 11 * takes)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('delivery', choices=('music', 'amb'))
    parser.add_argument('--wave', type=int, default=1, help='write the jobs of this wave and the earlier ones')
    parser.add_argument('--list', action='store_true', help='print every brief and its cost, write nothing')
    parser.add_argument('--with-held', action='store_true', help=f'also the held jobs: {HELD}')
    args = parser.parse_args()
    jobs = music_jobs(99 if args.list else args.wave, args.list or args.with_held) if args.delivery == 'music' \
        else ambience_jobs(99 if args.list else args.wave)
    if args.list:
        for job in jobs:
            price, booked, charged = cost(job)
            held = f"  HELD: {HELD[job['id']]}" if job['id'] in HELD else ''
            print(f"wave {job['wave']}  {job['id']:<26} x{job['variants']}  list {price:>5}  booked {booked:>5}  "
                  f"charged about {charged:>5}  {job['use']}{held}")
        totals = [sum(cost(j)[i] for j in jobs) for i in range(3)]
        print(f'all waves: list {totals[0]}, booked {totals[1]}, charged about {totals[2]}')
        return
    document = {'schema': 'openyamm.elevenlabs.jobs.v1', 'budget': TOOL_BUDGETS[args.delivery]}
    if args.delivery == 'music':
        document['music'] = True
    document['defaults'] = {'variants': 1, 'formats': ['wav_48000', 'mp3_44100_192']}
    document['jobs'] = jobs
    target = LANE_DIR / args.delivery / 'jobs.yml'
    target.parent.mkdir(exist_ok=True)
    flags = f"{args.delivery} --wave {args.wave}{' --with-held' if args.with_held else ''}"
    dump_jobs(target, document, f'# Written by lanes/L/tools/gen_audio_jobs.py {flags}; '
              'edit the briefs there, not this.\n', args.delivery)
    totals = [sum(cost(j)[i] for j in jobs) for i in range(3)]
    print(f'{target}: {len(jobs)} jobs, {sum(j["variants"] for j in jobs)} takes; list {totals[0]}, '
          f'booked {totals[1]}, charged about {totals[2]}')


if __name__ == '__main__':
    main()
