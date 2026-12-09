#!/usr/bin/env python3
"""Lane L: write `lanes/L/sound_names.yml`, every sound Kore promises by name before it exists (lanes/L.md 4):
the Lantern's and the ship's clips (from script.yml), the music tracks, the beds and placed loops, each monster
family's four slots, the missiles, hazards, breaks, tells and things (from AUDIO_PLAN.md). Lanes C, D, O and W wire
these names; lane W's build resolves them to files and ids.

    python3 lanes/L/tools/make_sound_names.py

Ids come from the blocks lane W and lane L agreed (PLAN.md 10.19), read from `world/source/sound_ids.yml`: voice
ids are script.yml's own; beds and loops, missiles and things are numbered here in a fixed order (never renumber:
append); a monster family's four slots are 64500 + (its block - 12000) + n (0 attack, 1 death, 2 wince, 3 fidget).
Boss sets wait for ids from lane W's reserve (request). `stand_in` is what plays until the sound is made.
"""
from common import KORE, LANE_DIR, dump_yaml, load_script, load_yaml

SOUND_IDS = KORE / 'world/source/sound_ids.yml'

MONSTERS = KORE / 'baseline/combat/monsters.yml'
SLOTS = ('attack', 'death', 'wince', 'fidget')

# family -> (plan: own | pitch:<family> | borrow, wave)
FAMILIES = {
    'pruners': ('own', 1), 'arborists': ('own', 1), 'sowers': ('own', 1), 'misters': ('own', 1),
    'tillers': ('own', 3), 'heliostats': ('own', 3), 'pruners2': ('pitch:pruners', 3),
    'arborists2': ('pitch:arborists', 3), 'sowers2': ('pitch:sowers', 3), 'turrets': ('own', 1),
    'wardens': ('own', 2), 'great_machines': ('own', 1), 'husbandman': ('own', 4),
    'weavers': ('borrow', 1), 'rime_walkers': ('borrow', 1), 'yetis': ('own', 1), 'bloomstags': ('own', 2),
    'snapdragons': ('own', 2), 'pollinators': ('borrow', 2), 'mantises': ('own', 1), 'treants': ('borrow', 2),
    'unicorns': ('borrow', 2), 'griffins': ('borrow', 1), 'damselflies': ('borrow', 2), 'koi': ('borrow', 2),
    'islandback': ('borrow', 2), 'couatls': ('borrow', 2), 'seedlights': ('borrow', 1), 'banks1': ('own', 1),
    'shrikes': ('own', 2), 'hydras': ('borrow', 3), 'treants2': ('borrow', 3), 'furrowbacks': ('own', 3),
    'greenwolves': ('borrow', 3), 'basilisks': ('own', 3), 'bulls': ('own', 5), 'mycoids': ('own', 3),
    'culls': ('own', 3), 'gleaners': ('own', 3), 'seedlights2': ('borrow', 3), 'koi2': ('borrow', 3),
    'banks2': ('pitch:banks1', 3), 'banks3': ('pitch:banks1', 3), 'sire': ('borrow', 3),
    'sensor_posts': ('fixture', 3), 'hung': ('fixture', 2), 'breakables': ('fixture', 1),
}
# Bosses with a set of their own (the family's spare slots): name -> (family, wave)
BOSSES = {'hatch_warden': ('great_machines', 1), 'miller': ('great_machines', 3), 'lamplighter': ('great_machines', 4),
          'winter_warden': ('wardens', 2), 'spring_warden': ('wardens', 2), 'harvest_warden': ('wardens', 3),
          'comb_queen': ('pollinators', 2)}

MUSIC = [('kr_music_rind', 94001, 'The Rind, D01, D02, D03', 1), ('kr_music_firstleaf', 94002, 'Firstleaf', 1),
         ('kr_music_lastleaf', 94003, 'Lastleaf', 3), ('kr_music_glasshouse', 94004, 'D04, D07, D09', 1),
         ('kr_music_apiary', 94005, 'D05', 2), ('kr_music_heartwood', 94006, 'D06', 2),
         ('kr_music_granary', 94007, 'D08, D11, D12', 3), ('kr_music_rot', 94008, 'D10', 3),
         ('kr_music_sunworks', 94009, 'D13, D14', 4), ('kr_music_husbandman', 94010, "D14's arena", 4),
         ('kr_music_turned_year', 94011, 'both decks from QBit 121060', 4)]
BEDS = [('kr_amb_rind', 'The Rind', 'D', 1), ('kr_amb_firstleaf', 'Firstleaf', 'O', 1),
        ('kr_amb_firstleaf_fallow', 'Firstleaf after 121060', 'O', 4), ('kr_amb_lastleaf', 'Lastleaf', 'O', 3),
        ('kr_amb_lastleaf_fallow', 'Lastleaf after 121060', 'O', 4), ('kr_amb_rime_alloy', 'D01, D02, D03', 'D', 1),
        ('kr_amb_glasshouse', 'D04, D07, D09', 'D', 1), ('kr_amb_comb', 'D05', 'D', 2),
        ('kr_amb_heartwood', 'D06', 'D', 2), ('kr_amb_granary', 'D08, D11, D12', 'D', 3),
        ('kr_amb_rot', 'D10', 'D', 3), ('kr_amb_sunworks', 'D13, D14', 'D', 4)]
LOOPS = [('kr_loop_leak', 'the eight leaks, the Rind', 'D', 1), ('kr_loop_fall_snow', 'the Fall, Firstleaf', 'O', 1),
         ('kr_loop_halt', 'the fourteen halts', 'O', 1), ('kr_loop_bank', 'the decanting banks', 'O', 1),
         ('kr_loop_sluice', 'the Sluice, Firstleaf', 'O', 2), ('kr_loop_hive_spire', "the Apiary's spires", 'O', 2),
         ('kr_loop_coolant', "D03's coolant", 'D', 2), ('kr_loop_combine', 'the Combine, Lastleaf', 'O', 3),
         ('kr_loop_midden', 'the Midden, Lastleaf', 'O', 3), ('kr_loop_drum', "D12's drum and belts", 'D', 3)]
MISSILES = ['KRSawDisc', 'KRSeedPod', 'KRSpit', 'KRSunbeam', 'KRHoney']
THINGS = [
    # name, what, who calls it, wave
    ('kr_regard_warn', "the Regard's rising tone", 'W', 3), ('kr_regard_burn', "the Regard's burn", 'W', 3),
    ('kr_flour_ignite', 'the dust loft igniting', 'D', 3), ('kr_spore_burst', 'a spore sac bursting', 'D', 3),
    ('kr_flare_rise', "the lamp's flare rising", 'D', 4), ('kr_flare_sear', "the lamp's flare", 'D', 4),
    ('kr_mill_sweep', "the mill sweep's arm passing", 'D', 3), ('kr_coolant_hurt', 'coolant on a member', 'D', 2),
    ('kr_break_ice', 'an ice shelf or block breaking', 'D, O', 1), ('kr_break_alloy', 'an alloy panel breaking', 'D', 1),
    ('kr_break_glass', 'a glass pane breaking', 'D, O', 1), ('kr_break_tube', 'a specimen tube breaking', 'D', 1),
    ('kr_break_hedge', 'a hedge panel breaking', 'O', 2), ('kr_break_wax', 'a wax cap breaking', 'D, O', 2),
    ('kr_break_ceramic', 'a ceramic silo wall breaking', 'O, D', 3), ('kr_break_crust', 'a crust plate breaking', 'O', 3),
    ('kr_break_wood', 'a log or pier breaking', 'O', 3), ('kr_break_veil', 'a fungus veil torn', 'D', 3),
    ('kr_tell_scratch', 'a panel scratched from inside', 'D, O', 1), ('kr_tell_grate', "a grate's rattle", 'D', 1),
    ('kr_tell_scan', "the scan bars' sweep", 'D', 1), ('kr_tell_ticking', 'ticking on fogged panes', 'D, O', 1),
    ('kr_tell_shears', 'shears growing near under the wind', 'O', 2), ('kr_tell_siphon', "the siphon's gurgle", 'D', 3),
    ('kr_fault_tag', "the fault tag's blink chirp (very quiet)", 'D, O', 1), ('kr_cradle_plant', 'a seed planted', 'W', 1),
    ('kr_cradle_ripe', 'a tree ripening', 'W', 1), ('kr_cradle_eat', 'a fruit eaten', 'W', 1),
    ('kr_handcar_ride', "the handcar's ride", 'W', 1), ('kr_halt_lit', 'a halt lit', 'W', 1),
    ('kr_beacon_lit', 'a beacon lamp lit', 'W', 1), ('kr_gate_ring', 'the gate ring opening (the way home)', 'W', 1),
    ('kr_canister_open', 'a canister opening', 'D, O', 1), ('kr_lever', 'a valve, lever or wheel', 'D', 1),
    ('kr_smoker_lit', 'a smoker lit', 'D', 2), ('kr_drawer_sealed', "a tall drawer's sealed knock", 'D', 1),
    ('kr_implant_evolve', 'a graft grows (Kore\'s three grafts)', 'W', 1), ('kr_implant_fit', 'a graft fitted', 'W', 1),
    ('kr_implant_remove', 'a graft removed', 'W', 1),
    # Stint 2: the leak's placed loop is a steady hiss; the map Lua plays this at each 6 s blast.
    ('kr_leak_blast', "a hull leak's blast (played by the map Lua at each blast)", 'D', 1),
]
LOOP_FIRST = 20       # beds from the beds block's start, loops from its start + 20
THING_FIRST = 10      # missiles take the things block's first ten ids, things follow


def main():
    script = load_script()
    families = load_yaml(MONSTERS)['families']
    blocks = load_yaml(SOUND_IDS)['blocks']
    beds_at, things_at, monsters_at = blocks['beds']['begin'], blocks['things']['begin'], blocks['monsters']['begin']
    voice = [{'name': r['sound'], 'key': r['key'], 'speaker': r['speaker'], 'wave': r['wave'], 'id': r.get('id'),
              'status': r['status'], 'stand_in': 'text only (the voice queue shows the line)'}
             for r in script['lines'] if r['status'] != 'cut']
    monsters = []
    for family, entry in families.items():
        plan, wave = FAMILIES.get(family, ('borrow', 1))
        row = {'family': family, 'block': entry.get('block'), 'borrow': entry.get('borrow'), 'plan': plan,
               'wave': wave}
        if plan == 'fixture':
            row['note'] = 'no voice: the break sound of its material (things)'
        else:
            row['sounds'] = {slot: (f'kr_{family}_{slot}' if plan != 'borrow' else None) for slot in SLOTS}
            row['ids'] = {slot: monsters_at + (entry['block'] - 12000) + n for n, slot in enumerate(SLOTS)}
            row['stand_in'] = f"the borrow's sounds ({entry.get('borrow')})"
        monsters.append(row)
    # Lane W's boss_sets (stint 2): each boss's first id, four in a row (attack, death, wince, fidget).
    boss_first = load_yaml(SOUND_IDS).get('boss_sets') or {}
    bosses = [{'name': name, 'family': family, 'wave': wave,
               'sounds': {slot: f'kr_{name}_{slot}' for slot in SLOTS},
               'ids': {slot: (boss_first[name] + n if name in boss_first else None) for n, slot in enumerate(SLOTS)},
               'stand_in': "its family's set"} for name, (family, wave) in BOSSES.items()]
    document = {
        'schema': 'kore.sound_names.v1',
        'version': 0,
        'blocks': {'source': 'world/source/sound_ids.yml (lane W with lane L, PLAN.md 10.19, 2026-12-05)',
                   **{k: [v['begin'], v['end']] for k, v in blocks.items()}},
        'voice': voice,
        'music': [{'name': n, 'track': t, 'plays_on': where, 'wave': w, 'stand_in': 'silence (the map has no track)'}
                  for n, t, where, w in MUSIC],
        'beds': [{'name': n, 'where': where, 'placed_by': who, 'wave': w, 'id': beds_at + i, 'stand_in': 'none'}
                 for i, (n, where, who, w) in enumerate(BEDS)],
        'loops': [{'name': n, 'where': where, 'placed_by': who, 'wave': w, 'id': beds_at + LOOP_FIRST + i,
                   'stand_in': 'none'} for i, (n, where, who, w) in enumerate(LOOPS)],
        'monsters': monsters,
        'bosses': bosses,
        'missiles': [{'missile': m, 'launch': f'kr_missile_{m[2:].lower()}_launch',
                      'impact': f'kr_missile_{m[2:].lower()}_impact', 'wave': 2,
                      'ids': [things_at + 2 * i, things_at + 2 * i + 1],
                      'stand_in': 'the `like` object\'s sound'} for i, m in enumerate(MISSILES)],
        'things': [{'name': n, 'what': what, 'called_by': who, 'wave': w, 'id': things_at + THING_FIRST + i}
                   for i, (n, what, who, w) in enumerate(THINGS)],
    }
    dump_yaml(LANE_DIR / 'sound_names.yml', document,
              '# Kore: every sound promised by name (lane L). Written by lanes/L/tools/make_sound_names.py from\n'
              '# script.yml and AUDIO_PLAN.md; ids inside the blocks of world/source/sound_ids.yml. Wire by name.\n')
    print(f"sound_names.yml: {len(voice)} voice clips, {len(MUSIC)} tracks, {len(BEDS)} beds, {len(LOOPS)} loops, "
          f"{len(monsters)} families, {len(bosses)} boss sets, {len(MISSILES)} missiles, {len(THINGS)} things")


if __name__ == '__main__':
    main()
