#!/usr/bin/env python3
"""Lane L, task L0.2: write `lanes/L/script.yml` v0, the frozen inventory of every clip the Lantern and the ship say
on Kore (and the three Hesper clips booked under lane L).

One entry a clip, from `lanes/L_lantern_triggers.md` section 4 (keys, class, limit, clips, what she may not say yet)
with the baseline's words from `baseline/systems/directives.yml`. A baseline line the triggers file counts as two
clips (over 110 characters) has its whole text on part 1 and an empty part 2: the writers split it. A row with no
words yet has `status: open`.

Run once; it refuses to overwrite script.yml unless given --force (after v0 the file is edited by the rounds).

    python3 level_generation/projects/web_world2/kore/lanes/L/tools/seed_script.py [--force]
"""
import argparse
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
KORE = LANE.parents[1]
DIRECTIVES = KORE / 'baseline/systems/directives.yml'
SCRIPT = LANE / 'script.yml'

STATES = {
    'S0': {'set': 121000, 'name': 'the Dock'},
    'S1': {'set': 121001, 'name': 'Look Down'},
    'S2': {'set': 121002, 'name': 'the Hail'},
    'S3': {'set': 121003, 'name': 'Firstleaf'},
    'S4': {'set': 121004, 'name': 'the Manifest (optional, any time after S0)'},
    'S5': {'set': 121011, 'name': 'Lastleaf'},
    'S6': {'set': 'kr_said_voice.regard_first', 'name': 'the Regard'},
    'S7': {'set': 121017, 'name': 'the Eye'},
    'S8': {'set': 121060, 'name': 'fallow'},
}

# The talk rules' numbers (triggers file section 2), tunable at a gate without code.
RULES = {
    'reaction_free_after_seconds': 8.0,     # rule 3: the last line ended at least this long ago
    'reaction_gap_map_seconds': 180,        # rule 4: no other reaction for this long on the map's clock
    'turn_based_clock_per_turn': 1.66,      # rule 4: the map clock in turn-based mode
    'reaction_caps': {'rind': 3, 'dungeon': 4, 'deck': 6},   # rule 4: per stay on one map
    'sprung_delay_seconds': 1.5,            # rule 6: after the ambush's open event
    'after_wait_seconds': 20,               # rule 7: an `after` line waits this long for the group's death
    'sprung_max_chars': 40,                 # rule 7 and section 6.1 rule 5
    'max_chars': 110,                       # section 6.1 rule 5
    'limit_seconds': {'lantern': 7.0, 'ship': 3.5, 'web.first_open': 6.0},
    'ship_max_chars': 30,                   # triggers file section H
    'no_reaction_rooms': ['kr_d13 Lamp approach', 'kr_d14 bridge'],   # rule 8
    'until_fallow_qbit': 121060,            # rule 10
}

VOICES = {
    'lantern': {'voice_id': 'SAz9YHcvj6GT2YYXdXww', 'name': 'River', 'model': 'eleven_multilingual_v2',
                'voice_settings': {'stability': 0.85, 'similarity_boost': 0.8}, 'takes': 3,
                'treatment': {'ring': {'hz': 78, 'mix': 0.13}, 'highpass_hz': 170, 'lowpass_hz': 6600}},
    'ship': {'voice_id': '', 'name': 'cast at G0 (lanes/L.md 6.3; candidates on output/kore/review/L/index.html)',
             'takes': 3, 'treatment': 'no ring; a public-address band, a short room, loudness matched to her clips'},
}


def baseline():
    data = yaml.safe_load(DIRECTIVES.read_text())
    text = {}
    sound = {}
    for d in data['directives']:
        for field in ('lantern', 'next', 'next_missing'):
            if d.get(field):
                key = f"directive.{d['key']}" + ('' if field == 'lantern' else '.' + field)
                text[key] = d[field]
                sound[key] = d['sound'] + ('' if field == 'lantern' else '_' + field)
    for k in data['kills']:
        text[f"kill.{k['monster']}"] = k['lantern']
        sound[f"kill.{k['monster']}"] = k['sound']
    for name, entry in data['lantern']['voice'].items():
        text[f'voice.{name}'] = entry['text']
        sound[f'voice.{name}'] = entry['sound']
    for entry in data['lantern']['enter']:
        text[f"enter.{entry['key']}"] = entry['text']
        sound[f"enter.{entry['key']}"] = entry['sound']
    for entry in data['lantern']['ship']['lines']:
        text[f"ship.{entry['ambush']}"] = entry['text']
        sound[f"ship.{entry['ambush']}"] = entry['sound']
    text['ship.standing'] = data['lantern']['ship']['standing']['text']
    sound['ship.standing'] = data['lantern']['ship']['standing']['sound']
    return text, sound


# key, speaker, class, limit, clips, state, wave, fired_by, extras
# class: S story, T teaching, R reaction, ship. limit: once, in_turn, pool, each_open, once_a_stay.
L, SH = 'lantern', 'ship'
ROWS = [
    # --- A. The Web, the gate, coming and going -----------------------------------------------------------------
    ('web.first_open', L, 'S', 'once', 1, '-', 1, 'engine',
     dict(world='hesper', sound='hh_lantern_wake', id=60100,
          text='Gate network online, what is left of it. Not every thread is dead.',
          source='progression.md 6.3 (K-3); Hesper directives.yml web_of_worlds.first_open',
          not_yet='Any world\'s name, any count of worlds. At most 6.0 s. Recorded in hh_vo, booked under lane L')),
    ('voice.arrival_new', L, 'S', 'once', 2, 'S0', 1, 'W',
     dict(unless=120000, must_keep='Who she is; what a Directive is', not_yet='S0')),
    ('voice.arrival_known', L, 'S', 'once', 1, 'S0', 1, 'W', dict(needs=120000, not_yet='S0')),
    ('voice.no_flight', L, 'T', 'once', 2, 'S0', 1, 'W',
     dict(must_keep='Nothing flies; Fly comes out as Fleet Foot',
          not_yet='S0: neither "ship" nor "deck" (PLAN.md 10.17: lane L rewords, lane W corrects the baseline)')),
    ('voice.first_directive', L, 'S', 'once', 1, 'S0', 1, 'W', dict(not_yet='What the glow is')),
    ('voice.return_first', L, 'S', 'once', 1, 'S0', 1, 'W',
     dict(not_yet='Must hold from S0, or carry `needs` (the baseline\'s "gardening" needs S1)')),
    ('voice.return_a', L, 'S', 'in_turn', 1, 'S0', 1, 'W', dict(until=121060, not_yet='Must hold from S0')),
    ('voice.return_b', L, 'S', 'in_turn', 1, 'S0', 1, 'W',
     dict(until=121060, not_yet='Must hold from S0, or carry `needs` (the baseline\'s "spring down there" needs S3)')),
    ('voice.return_c', L, 'S', 'in_turn', 1, 'S0', 1, 'W', dict(new=True, until=121060, not_yet='Must hold from S0')),
    ('voice.return_fallow', L, 'S', 'in_turn', 1, 'S8', 4, 'W', dict(needs=121060)),
    ('voice.return_fallow_b', L, 'S', 'in_turn', 1, 'S8', 4, 'W', dict(new=True, needs=121060)),
    ('voice.leave', L, 'S', 'in_turn', 1, 'S0', 1, 'W',
     dict(until=121060, not_yet='Must hold for a party with no tree planted')),
    ('voice.leave_b', L, 'S', 'in_turn', 1, 'S0', 1, 'W',
     dict(new=True, until=121060, not_yet='Must hold for a party with no tree planted')),
    ('voice.leave_fallow', L, 'S', 'in_turn', 1, 'S8', 4, 'W', dict(needs=121060)),
    ('hesper.beacon_home', L, 'T', 'once', 1, '-', 1, 'W',
     dict(world='hesper', sound='hh_lantern_beacon_home',
          text='This beacon answers the gate. Touch it and it sends you home, at no cost. Coming back is your spell.',
          source='progression.md 4.4 (K-22), Hesper\'s first lit beacon',
          must_keep='It sends the party home at no cost', not_yet='Hesper: nothing of Kore')),
    ('hesper.way_home_2', L, 'T', 'once', 1, '-', 1, 'W',
     dict(world='hesper', sound='hh_lantern_way_home_2', new=True,
          source='BUILD_ORDER.md counts two Hesper way-home clips; lane W names the second (request)',
          not_yet='Hesper: nothing of Kore')),
    # --- B. First entry of each dungeon -----------------------------------------------------------------------
    ('enter.d01', L, 'S', 'once', 1, 'S2', 1, 'W',
     dict(not_yet='What the ship will call the party, unless she has heard it; nothing about the ceiling')),
    ('enter.d02', L, 'S', 'once', 1, 'S1', 1, 'W', dict(not_yet="The manifest's content")),
    ('enter.d03', L, 'S', 'once', 1, 'S1', 2, 'W',
     dict(twin='early', unless=121003, sound='kr_lantern_enter_d03_early', new=True,
          not_yet='Before S3: no Almanac by name (the baseline line, on the s3 twin, names it)')),
    ('enter.d03', L, 'S', 'once', 1, 'S3', 2, 'W', dict(twin='s3', needs=121003)),
    ('enter.d04', L, 'S', 'once', 1, 'S3', 1, 'W',
     dict(not_yet='The Pale Lady as "first of her kind" (said at her death)')),
    ('enter.d05', L, 'S', 'once', 1, 'S3', 2, 'W', {}),
    ('enter.d06', L, 'S', 'once', 1, 'S3', 2, 'W', {}),
    ('enter.d08', L, 'S', 'once', 1, 'S5', 3, 'W', dict(not_yet='What is under the seed')),
    ('enter.d09', L, 'S', 'once', 1, 'S5', 3, 'W', dict(not_yet='What is under the water')),
    ('enter.d10', L, 'S', 'once', 1, 'S5', 3, 'W', {}),
    ('enter.d12', L, 'S', 'once', 1, 'S5', 3, 'W', {}),
    ('enter.d13', L, 'S', 'once', 1, 'S5', 4, 'W', dict(not_yet='No seconds (the flare cycle)')),
    ('enter.d14', L, 'S', 'once', 1, 'S7', 4, 'W', dict(not_yet='No joke')),
    ('enter.d07', L, 'S', 'once', 1, 'S3', 5, 'W', dict(new=True, sound='kr_lantern_enter_d07')),
    ('enter.d11', L, 'S', 'once', 1, 'S5', 5, 'W', dict(new=True, sound='kr_lantern_enter_d11')),
    # --- C. Directives ----------------------------------------------------------------------------------------
    ('directive.look_down', L, 'S', 'once', 1, 'S1', 1, 'W', dict(not_yet='Weight. The image of the world. No joke')),
    ('directive.look_down.next', L, 'S', 'once', 1, 'S1', 1, 'W', {}),
    ('directive.hail', L, 'S', 'once', 1, 'S2', 1, 'W', {}),
    ('directive.hail.next', L, 'S', 'once', 2, 'S2', 1, 'W', dict(not_yet='`next` is 156 characters today')),
    ('directive.lock', L, 'S', 'once', 1, 'S3', 1, 'W', dict(not_yet='First sight of Firstleaf')),
    ('directive.lock.next', L, 'S', 'once', 2, 'S3', 1, 'W', dict(not_yet='Names the Almanacs (S3 starts here)')),
    ('directive.manifest', L, 'S', 'once', 1, 'S4', 1, 'W',
     dict(must_keep='The reading stays word for word (the ship cuts in)')),
    ('directive.manifest.next', L, 'S', 'once', 2, 'S4', 1, 'W', {}),
    ('directive.manifest.next_interrupted', L, 'S', 'once', 1, 'S4', 1, 'W',
     dict(new=True, sound='kr_lantern_manifest_next_interrupted',
          not_yet='When ambush D02-3 interrupted: this twin owns the interruption, then next part 2 follows')),
    ('directive.winter', L, 'S', 'once', 1, 'S1', 2, 'W',
     dict(twin='early', unless=121003, sound='kr_lantern_winter_early', new=True,
          not_yet='Before S3: no Almanac by name, no count of Almanacs')),
    ('directive.winter', L, 'S', 'once', 1, 'S3', 2, 'W', dict(twin='s3', needs=121003, not_yet='No count of Almanacs')),
    ('directive.leaks', L, 'S', 'once', 1, 'S1', 1, 'W', {}),
    ('directive.first_planting', L, 'S', 'once', 1, 'S3', 1, 'W', {}),
    ('directive.banks_first', L, 'S', 'once', 1, 'S3', 2, 'W',
     dict(not_yet="Today repeats Hesper's pod line (\"still your problem\"): rewrite")),
    ('directive.banks_last', L, 'S', 'once', 1, 'S5', 3, 'W', {}),
    ('directive.glass', L, 'S', 'once', 1, 'S3', 1, 'W', dict(not_yet='Holotype: respect, at most a dry edge')),
    ('directive.glass.next', L, 'S', 'once', 1, 'S3', 1, 'W', {}),
    ('directive.hive', L, 'S', 'once', 1, 'S3', 2, 'W', dict(not_yet='Holotype: respect, at most a dry edge')),
    ('directive.hive.next', L, 'S', 'once', 1, 'S3', 2, 'W', {}),
    ('directive.spring', L, 'S', 'once', 1, 'S3', 2, 'W', dict(not_yet='Holotype: respect, at most a dry edge')),
    ('directive.spring.next', L, 'S', 'once', 1, 'S3', 2, 'W', {}),
    ('directive.lastleaf', L, 'S', 'once', 1, 'S5', 3, 'W', {}),
    ('directive.lastleaf.next', L, 'S', 'once', 2, 'S5', 3, 'W', {}),
    ('directive.terraces', L, 'S', 'once', 1, 'S5', 3, 'W', {}),
    ('directive.silos', L, 'S', 'once', 1, 'S5', 3, 'W', {}),
    ('directive.rot', L, 'S', 'once', 1, 'S5', 3, 'W', {}),
    ('directive.harvest', L, 'S', 'once', 1, 'S5', 3, 'W', {}),
    ('directive.harvest.next', L, 'S', 'once', 1, 'S5', 3, 'W', dict(needs=121051)),
    ('directive.harvest.next_missing', L, 'S', 'once', 2, 'S5', 3, 'W', dict(unless=121051)),
    ('directive.eye', L, 'S', 'once', 1, 'S7', 4, 'W', dict(not_yet='Weight')),
    ('directive.eye.next', L, 'S', 'once', 1, 'S7', 4, 'W', dict(not_yet='Weight')),
    ('directive.year', L, 'S', 'once', 2, 'S8', 4, 'W', dict(not_yet='The finale. The slowest line. No joke')),
    ('directive.thawed', L, 'S', 'once', 1, 'S1', 1, 'W',
     dict(not_yet='True whether or not the party already has Implants')),
    ('directive.white_hart', L, 'S', 'once', 1, 'S3', 2, 'W',
     dict(not_yet='True whether or not the party already has Implants')),
    ('directive.sire', L, 'S', 'once', 1, 'S5', 3, 'W', dict(not_yet='True whether or not the party already has Implants')),
    ('directive.old_share', L, 'S', 'once', 1, 'S5', 3, 'W', {}),
    ('directive.orchard', L, 'S', 'once', 1, 'S5', 3, 'W', {}),
    ('directive.catalogue', L, 'S', 'once', 1, 'S5', 3, 'W', {}),
    ('directive.sunbird', L, 'S', 'once', 1, 'S3', 5, 'W', {}),
    ('directive.first_bull', L, 'S', 'once', 1, 'S5', 5, 'W', {}),
    # --- D. Kills that are no Directive's ---------------------------------------------------------------------
    ('kill.hatch_warden', L, 'S', 'once', 1, 'S2', 1, 'W', {}),
    ('kill.archivist', L, 'S', 'once', 1, 'S1', 1, 'W', {}),
    ('kill.first_griffin', L, 'S', 'once', 1, 'S1', 1, 'W', {}),
    ('kill.islandback', L, 'S', 'once', 1, 'S3', 2, 'W', {}),
    ('kill.husbandman', L, 'S', 'once', 1, 'S7', 4, 'W', dict(not_yet='Plain: the helm follows. No joke')),
    # --- E. Teaching lines ------------------------------------------------------------------------------------
    ('voice.break_first', L, 'T', 'once', 2, 'S0', 1, 'D',
     dict(must_keep='The plate with the blinking lamp; hit the shelf', not_yet='S0: not "hull", not "the Gardeners"')),
    ('voice.break_rule', L, 'T', 'once', 2, 'S0', 1, 'D',
     dict(must_keep='What wears a fault tag breaks; nothing else does (K-25)',
          not_yet='S0: not "hull", not "the Gardeners"')),
    ('voice.spell_wasted', L, 'T', 'once', 1, 'S3', 2, 'W', dict(must_keep='It wants a blow or an arrow')),
    ('voice.drop_after', L, 'T', 'once', 1, 'S2', 1, 'W', dict(must_keep='The lit frame, named after the fact')),
    ('voice.burst_after', L, 'T', 'once', 1, 'S1', 1, 'W', dict(must_keep='The panel wore a tag; it can be opened first')),
    ('voice.broke_first', L, 'T', 'once', 1, 'S1', 1, 'W', dict(must_keep='They were slow to react. No number')),
    ('voice.swim_first', L, 'T', 'once', 1, 'S5', 3, 'D', dict(must_keep='The surface costs nothing')),
    ('voice.dive_first', L, 'T', 'once', 2, 'S1', 1, 'D',
     dict(must_keep='Air is short, the bar counts it, bows do not fire, nothing there outswims the party')),
    ('voice.valve_kill', L, 'T', 'once', 1, 'S5', 3, 'W', dict(must_keep='No experience; the body can be searched')),
    ('voice.hazard_kill', L, 'T', 'once', 1, 'S1', 1, 'W', dict(must_keep='No experience; the body can be searched')),
    ('voice.watched_kill', L, 'T', 'once', 1, 'S1', 1, 'W', dict(must_keep='No experience; the body can be searched')),
    ('voice.other_side_kill', L, 'T', 'once', 1, 'S1', 1, 'W',
     dict(must_keep='No experience; the body can be searched (a boss: its Directive still completes)')),
    ('voice.sweep_first', L, 'T', 'once', 2, 'S3', 1, 'W', dict(must_keep='It prunes stock as readily as the party')),
    ('voice.regard_first', L, 'T', 'once', 1, 'S5', 3, 'W',
     dict(must_keep='Walk out of it; a roof or a windbreak hides the party')),
    ('voice.cradle_first', L, 'T', 'once', 2, 'S3', 1, 'O', dict(must_keep='A seed grows a tree; the canister')),
    ('voice.planted', L, 'T', 'once', 1, 'S3', 1, 'W', dict(must_keep='One day, four fruit')),
    ('voice.halt_first', L, 'T', 'once', 1, 'S3', 1, 'O', dict(must_keep='The handcar runs to any halt stood on')),
    ('voice.food_free', L, 'T', 'once', 1, 'S3', 1, 'W', dict(must_keep='A rest on the decks costs no food')),
    ('voice.beacon_home', L, 'T', 'once', 1, 'S3', 1, 'W', dict(must_keep='It sends the party home at no cost')),
    ('voice.tall_drawers', L, 'T', 'once', 1, 'S1', 1, 'D', dict(must_keep='One line; nothing opens (K-6)')),
    ('voice.night_first', L, 'T', 'once', 1, 'S8', 4, 'W', dict(not_yet='Weight; wonder under the deadpan')),
    ('voice.dawn_first', L, 'T', 'once', 1, 'S8', 4, 'W', dict(not_yet='Weight; wonder under the deadpan')),
    # --- F. Surprises: own lines, then the pools --------------------------------------------------------------
    ('surprise.D02-1', L, 'S', 'once', 1, 'S1', 1, 'W', dict(new=True, moment='after')),
    ('surprise.D04-2', L, 'S', 'once', 1, 'S3', 1, 'W', dict(new=True, moment='after')),
    ('surprise.D06-1', L, 'S', 'once', 1, 'S3', 2, 'W',
     dict(new=True, moment='sprung', not_yet='Sprung: at most 40 characters (the treant never leaves its cell)')),
    ('surprise.D08-1', L, 'S', 'once', 1, 'S5', 3, 'W', dict(new=True, moment='after')),
    ('surprise.D09-2', L, 'S', 'once', 1, 'S5', 3, 'W',
     dict(new=True, moment='after', not_yet='After the wheel is turned or the koi are dead')),
    ('surprise.F-2', L, 'S', 'once', 1, 'S3', 2, 'W', dict(new=True, moment='after')),
    ('surprise.D14', L, 'S', 'once', 1, 'S7', 4, 'W',
     dict(new=True, moment='after', not_yet='One line after the first of D14-1 and D14-2: the ship kept a spare of '
          'everything. Then silence')),
    ('pool.drop.sprung', L, 'R', 'pool', 2, 'S3', 1, 'W',
     dict(new=True, chance=2, moment='sprung', batch=1,
          not_yet='No lit frame unless drop_after was said. Names no place and no story fact')),
    ('pool.drop.after', L, 'R', 'pool', 3, 'S3', 1, 'W',
     dict(new=True, chance=2, moment='after', batch=1,
          not_yet='No lit frame unless drop_after was said. Names no place and no story fact')),
    ('pool.burst.sprung', L, 'R', 'pool', 2, 'S1', 1, 'W',
     dict(new=True, chance=2, moment='sprung', batch=1, not_yet='Fits a wall, a pane, wax and a silo alike')),
    ('pool.burst.after', L, 'R', 'pool', 2, 'S1', 1, 'W',
     dict(new=True, chance=2, moment='after', batch=1, not_yet='Fits a wall, a pane, wax and a silo alike')),
    ('pool.hatch.sprung', L, 'R', 'pool', 2, 'S0', 1, 'W',
     dict(new=True, chance=2, moment='sprung', batch=1, not_yet='R-2 can fire at S0: two of the four hold there')),
    ('pool.hatch.after', L, 'R', 'pool', 2, 'S0', 1, 'W',
     dict(new=True, chance=2, moment='after', batch=1, not_yet='R-2 can fire at S0: two of the four hold there')),
    ('pool.cells.sprung', L, 'R', 'pool', 1, 'S5', 3, 'W', dict(new=True, chance=2, moment='sprung', batch=1)),
    ('pool.cells.after', L, 'R', 'pool', 1, 'S5', 3, 'W', dict(new=True, chance=2, moment='after', batch=1)),
    ('pool.thaw.sprung', L, 'R', 'pool', 1, 'S0', 1, 'W',
     dict(new=True, chance=2, moment='sprung', batch=1, not_yet='R-1 can fire at S0')),
    ('pool.thaw.after', L, 'R', 'pool', 1, 'S0', 1, 'W',
     dict(new=True, chance=2, moment='after', batch=1, not_yet='R-1 can fire at S0')),
    ('pool.reveal.sprung', L, 'R', 'pool', 1, 'S3', 2, 'W',
     dict(new=True, chance=2, moment='sprung', batch=1, not_yet='Fits compost, water and leaves')),
    ('pool.reveal.after', L, 'R', 'pool', 1, 'S3', 2, 'W',
     dict(new=True, chance=2, moment='after', batch=1, not_yet='Fits compost, water and leaves')),
    ('pool.broke.after', L, 'R', 'pool', 3, 'S1', 1, 'W',
     dict(new=True, chance=2, moment='after', batch=1, needs_said='voice.broke_first',
          not_yet='Praise, dry. The party did something clever')),
    # --- G. Things that happen to the party -------------------------------------------------------------------
    ('event.threeway_first', L, 'R', 'once', 1, 'S1', 1, 'D', dict(new=True)),
    ('pool.threeway', L, 'R', 'pool', 3, 'S1', 1, 'W', dict(new=True, chance=6)),
    ('pool.sweep', L, 'R', 'pool', 2, 'S3', 1, 'W',
     dict(new=True, chance=3, until=121060, needs_said='voice.sweep_first')),
    ('event.decant_first', L, 'R', 'once', 1, 'S3', 1, 'W', dict(new=True)),
    ('event.bank_first', L, 'R', 'once', 1, 'S3', 1, 'W', dict(new=True, not_yet='No halfway line (cut 3 of 3 on Hesper)')),
    ('event.post_first', L, 'R', 'once', 1, 'S5', 3, 'W', dict(new=True)),
    ('event.leak_thrown', L, 'R', 'once', 1, 'S0', 1, 'D', dict(new=True)),
    ('event.regard_hit', L, 'R', 'once', 1, 'S6', 3, 'W', dict(new=True, until=121061)),
    ('pool.regard_dodged', L, 'R', 'pool', 2, 'S6', 3, 'W', dict(new=True, chance=4, until=121061)),
    ('event.flour_lit', L, 'R', 'once', 1, 'S5', 3, 'D', dict(new=True)),
    ('event.spore', L, 'R', 'once', 1, 'S5', 3, 'D', dict(new=True)),
    ('event.mill_sweep', L, 'R', 'once', 1, 'S5', 3, 'D', dict(new=True)),
    ('event.drum', L, 'R', 'once', 1, 'S5', 3, 'D', dict(new=True)),
    ('event.flare', L, 'R', 'once', 1, 'S5', 4, 'D', dict(new=True)),
    ('event.coolant', L, 'R', 'once', 1, 'S1', 2, 'D', dict(new=True)),
    ('event.honey_wade', L, 'R', 'once', 1, 'S3', 2, 'D', dict(new=True)),
    ('event.mist', L, 'R', 'once', 1, 'S3', 1, 'D', dict(new=True)),
    ('event.breath_out', L, 'R', 'once', 1, 'S1', 1, 'D', dict(new=True, not_yet='After the engine\'s "You are drowning!"')),
    ('event.honey_tap', L, 'R', 'once', 1, 'S3', 2, 'D', dict(new=True)),
    ('event.sap_tap', L, 'R', 'once', 1, 'S3', 2, 'D', dict(new=True)),
    ('event.dew_basin', L, 'R', 'once', 1, 'S3', 1, 'O', dict(new=True)),
    ('event.windfall_drunk', L, 'R', 'once', 1, 'S5', 3, 'O', dict(new=True)),
    ('event.smoker', L, 'R', 'once', 1, 'S3', 2, 'D', dict(new=True)),
    ('event.handcar', L, 'R', 'once', 1, 'S3', 1, 'W', dict(new=True)),
    ('voice.ripe_a', L, 'S', 'in_turn', 1, 'S3', 1, 'W',
     dict(new=True, not_yet='The unvoiced ripe_one or ripe_many follows as text, with the place or the count')),
    ('voice.ripe_b', L, 'S', 'in_turn', 1, 'S3', 1, 'W',
     dict(new=True, not_yet='The unvoiced ripe_one or ripe_many follows as text, with the place or the count')),
    ('event.fruit_first', L, 'R', 'once', 1, 'S3', 1, 'W', dict(new=True)),
    ('event.fruit_full', L, 'R', 'once', 1, 'S3', 1, 'W', dict(new=True)),
    ('event.tree_bare', L, 'R', 'once', 1, 'S3', 1, 'W', dict(new=True)),
    ('event.type_planted', L, 'R', 'once', 1, 'S3', 1, 'W', dict(new=True)),
    ('event.seed_first', L, 'R', 'once', 1, 'S1', 1, 'W', dict(new=True)),
    ('event.griffin_tube', L, 'R', 'once', 1, 'S1', 1, 'W', dict(new=True, moment='sprung')),
    ('event.thawed_wakes', L, 'R', 'once', 1, 'S1', 1, 'W', dict(new=True, moment='sprung')),
    ('event.shelves', L, 'R', 'once', 1, 'S1', 1, 'W', dict(new=True, moment='sprung')),
    ('event.engine_start', L, 'R', 'once', 1, 'S5', 3, 'W', dict(new=True, moment='sprung')),
    ('event.island', L, 'R', 'once', 1, 'S3', 2, 'W', dict(new=True, moment='sprung')),
    ('event.rebirth', L, 'R', 'once', 1, 'S3', 5, 'W', dict(new=True)),
    ('event.death_wake', L, 'R', 'in_turn', 2, 'S0', 1, 'W',
     dict(new=True, not_yet='Needs lane W to say whether the on-load hook can tell a death; cut if not')),
    ('event.manifest_skipped', L, 'S', 'once', 1, 'S5', 3, 'W',
     dict(new=True, unless=121004,
          not_yet='The Sun Rail door\'s short reason (progression.md 2); lane W adds the key (PLAN.md 10.17)')),
    ('event.fallow_first', L, 'S', 'once', 1, 'S8', 4, 'W', dict(new=True, not_yet='Summer on the other deck')),
    ('event.fallow_last', L, 'S', 'once', 1, 'S8', 4, 'W', dict(new=True, not_yet='Snow that does not settle')),
    ('event.gardeners_neutral', L, 'R', 'once', 1, 'S8', 4, 'W', dict(new=True)),
    ('twin.known', L, 'S', 'once', 2, 'S0', 1, 'W',
     dict(new=True, needs=120000, not_yet='At most two rows besides arrival_known get a twin that mentions Hesper; '
          'the writers choose which')),
    ('place.limb', L, 'R', 'once', 1, 'S1', 1, 'D', dict(new=True, needs=121001)),
    ('place.glass', L, 'R', 'once', 1, 'S1', 1, 'D', dict(new=True, not_yet='The Skylight\'s glass on a later visit')),
    ('place.lift', L, 'R', 'once', 1, 'S2', 1, 'D', dict(new=True)),
    ('place.tree', L, 'R', 'once', 1, 'S3', 2, 'O', dict(new=True)),
    ('place.fall', L, 'R', 'once', 1, 'S3', 1, 'O', dict(new=True)),
    ('place.season_lock', L, 'R', 'once', 1, 'S3', 2, 'O', dict(new=True)),
    ('place.swath', L, 'R', 'once', 1, 'S5', 3, 'O', dict(new=True)),
    ('place.midden', L, 'R', 'once', 1, 'S5', 3, 'O', dict(new=True)),
    # --- H. The ship ------------------------------------------------------------------------------------------
    ('ship.D01-1', SH, 'ship', 'each_open', 1, 'S2', 1, 'D', dict(also='ship.standing')),
    ('ship.D02-3', SH, 'ship', 'each_open', 1, 'S1', 1, 'D', {}),
    ('ship.D04-2', SH, 'ship', 'each_open', 1, 'S3', 1, 'D', {}),
    ('ship.D06-3', SH, 'ship', 'each_open', 1, 'S3', 2, 'D', {}),
    ('ship.D12-3', SH, 'ship', 'each_open', 1, 'S5', 3, 'D', {}),
    ('ship.D03-1', SH, 'ship', 'each_open', 1, 'S1', 2, 'D', dict(new=True, standin='ship.standing')),
    ('ship.D08-1', SH, 'ship', 'each_open', 1, 'S5', 3, 'D', dict(new=True, standin='ship.standing')),
    ('ship.D12-1', SH, 'ship', 'each_open', 1, 'S5', 3, 'D', dict(new=True, standin='ship.standing')),
    ('ship.D13-1', SH, 'ship', 'each_open', 1, 'S5', 4, 'D', dict(new=True, standin='ship.standing')),
    ('ship.D13-2', SH, 'ship', 'each_open', 1, 'S5', 4, 'D', dict(new=True, standin='ship.standing')),
    ('ship.D14-3', SH, 'ship', 'each_open', 1, 'S7', 4, 'D', dict(new=True, standin='ship.standing')),
    ('ship.F-2', SH, 'ship', 'each_open', 1, 'S3', 2, 'O', dict(new=True, standin='ship.standing')),
    ('ship.L-1', SH, 'ship', 'each_open', 1, 'S5', 3, 'O', dict(new=True, standin='ship.standing')),
    ('ship.sweep_a', SH, 'R', 'once_a_stay', 1, 'S3', 1, 'W', dict(new=True)),
    ('ship.sweep_b', SH, 'R', 'once_a_stay', 1, 'S3', 1, 'W', dict(new=True)),
    ('ship.decant', SH, 'R', 'once', 1, 'S3', 1, 'W', dict(new=True, chance=3)),
    ('ship.season_lock', SH, 'R', 'once', 1, 'S3', 2, 'W', dict(new=True)),
    ('ship.lift', SH, 'R', 'once', 1, 'S2', 1, 'D', dict(new=True)),
    ('ship.flare', SH, 'R', 'once', 1, 'S5', 4, 'D', dict(new=True)),
    ('ship.helm', SH, 'R', 'once', 1, 'S7', 4, 'W', dict(new=True)),
]

TEXT_ONLY = ['voice.ripe_one', 'voice.ripe_many', 'voice.leak_plugged', 'voice.sun_rail_shut']


def sound_name(key, speaker, part, variant, base):
    if base:
        stem = base
    elif speaker == 'ship':
        stem = 'kr_ship_' + key.split('.', 1)[1].lower().replace('-', '_').replace('.', '_')
    else:
        group, rest = key.split('.', 1)
        rest = rest.lower().replace('-', '_').replace('.', '_')
        prefix = {'voice': '', 'directive': '', 'kill': '', 'enter': 'enter_', 'pool': 'pool_',
                  'surprise': 'surprise_', 'event': 'event_', 'place': 'place_', 'twin': 'twin_'}[group]
        stem = 'kr_lantern_' + prefix + rest
    if variant:
        stem += f'_{variant}'
    if part > 1:
        stem += f'_{part}'
    return stem


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()
    if SCRIPT.exists() and not args.force:
        raise SystemExit(f'{SCRIPT} exists; v0 is seeded once (use --force to rewrite it)')
    text, sounds = baseline()
    used = set()
    lines = []
    for key, speaker, klass, limit, clips, state, wave, fired, extra in ROWS:
        pooled = limit == 'pool' or key in ('twin.known', 'event.death_wake')
        for index in range(1, clips + 1):
            part = 1 if pooled else index
            variant = index if pooled else 0
            base = None if pooled else (extra.get('sound') or sounds.get(key))
            sound = sound_name(key, speaker, part, variant, base)
            if sound in used:
                raise SystemExit(f'sound {sound} twice')
            used.add(sound)
            words = extra.get('text') if part == 1 else None
            if words is None and part == 1 and not pooled and not extra.get('new'):
                words = text.get(key, '')
            words = words or ''
            entry = {
                'key': key,
                'speaker': speaker,
                'class': klass,
                'limit': limit,
                'text': words,
                'must_keep': extra.get('must_keep', ''),
                'state': state,
                'needs': extra.get('needs'),
                'unless': extra.get('unless'),
                'until': extra.get('until'),
                'note': '',
                'prompt': '',
                'sound': sound,
                'id': extra.get('id'),
                'wave': wave,
                'status': 'baseline' if words else 'open',
            }
            if part > 1 or clips > 1 and not pooled:
                entry['part'] = part
            if variant:
                entry['variant'] = variant
            for field in ('twin', 'moment', 'chance', 'needs_said', 'world', 'standin', 'also'):
                if extra.get(field) is not None:
                    entry[field] = extra[field]
            if extra.get('batch') is not None and extra['batch'] != wave:
                entry['batch'] = extra['batch']
            entry['fired_by'] = fired
            if extra.get('new'):
                entry['new_key'] = True
            if extra.get('not_yet'):
                entry['not_yet'] = extra['not_yet']
            if part > 1 and not words:
                entry['note'] = 'Second clip of a baseline line over 110 characters: the writers split part 1.'
            if part == 1 and len(words) > 110 and clips > 1:
                entry['note'] = f'{len(words)} characters: split across the {clips} parts.'
            elif part == 1 and len(words) > 110:
                entry['note'] = f'{len(words)} characters, one clip: cut to 110.'
            entry['source'] = extra.get('source', 'baseline/systems/directives.yml' if key in text and part == 1
                                        and not pooled else 'lanes/L_lantern_triggers.md section 4')
            lines.append(entry)
    text_only = [{'key': key, 'text': text[key], 'status': 'baseline'} for key in TEXT_ONLY]
    document = {
        'schema': 'kore.lantern.script.v1',
        'version': 0,
        'states': STATES,
        'rules': RULES,
        'voices': VOICES,
        'ship_format': 'The ship: "{line}"',
        'lines': lines,
        'text_only': text_only,
    }
    header = ('# Kore: every spoken line of the Lantern and the ship (lane L). Read by lane W\'s build.py.\n'
              '# v0 (2026-12-05) seeded by tools/seed_script.py from lanes/L_lantern_triggers.md and the baseline.\n'
              '# One entry a clip; `sound` is its unique name. status: open (no words yet), baseline (the baseline\'s\n'
              '# words), agreed (the writers\' rounds), recorded, installed. `id` is the sound id from lane L\'s block\n'
              '# (agreed with lane W; empty until then). `needs`/`unless`/`until` are QBits; `needs_said` a said-once\n'
              '# flag. `state` is the earliest state the line can fire in (triggers file section 3); `wave` the wave of\n'
              '# the first map it fires on; `batch` (when it differs) the recording batch (lanes/L.md section 5).\n'
              '# Check with tools/check_script.py.\n')
    SCRIPT.write_text(header + yaml.safe_dump(document, sort_keys=False, width=118, allow_unicode=True))
    voiced = [e for e in lines]
    print(f'{SCRIPT}: {len(voiced)} clips ({sum(e["speaker"] == "lantern" for e in voiced)} the Lantern, '
          f'{sum(e["speaker"] == "ship" for e in voiced)} the ship), '
          f'{sum(e["status"] == "baseline" for e in voiced)} with baseline words, '
          f'{sum(e["status"] == "open" for e in voiced)} open')


if __name__ == '__main__':
    main()
