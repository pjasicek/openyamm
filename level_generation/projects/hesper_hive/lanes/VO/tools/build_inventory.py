#!/usr/bin/env python3
"""Lane VO-0: the inventory of every Lantern line and every Hesper.say / status text, with its trigger, source,
audio and playback; the triggers with no Lantern line; the engine's support. Writes lanes/VO/inventory.json and
copies the installed Lantern clips to lanes/VO/current_audio/. Read-only everywhere else.

Run from anywhere: python3 level_generation/projects/hesper_hive/lanes/VO/tools/build_inventory.py
"""
import json
import re
import shutil
import wave
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[6]
PROJECT = ROOT / 'level_generation/projects/hesper_hive'
VO = PROJECT / 'lanes/VO'
DIRECTIVES = PROJECT / 'world/source/directives.yml'
COMMON = PROJECT / 'world/events/common/hesper_common.lua'
CROWN = PROJECT / 'world/events/common/hesper_crown.lua'
WORLD = ROOT / 'assets_dev/worlds/hesper'
AUDIO = WORLD / 'audio/hesper'
MAP_LUA = WORLD / 'events/maps'
SOUNDS_TXT = WORLD / 'data_tables/sounds.txt'
JOBS = [ROOT / 'level_generation/sounds/hh_slice1/jobs.yml', ROOT / 'level_generation/sounds/hh_map2/jobs.yml']
INSTALLS = [ROOT / 'level_generation/sounds/hh_slice1/install.yml', ROOT / 'level_generation/sounds/hh_map2/install.yml']
WEB_ENGINE = ROOT / 'game/ui/GameplayWebOfWorlds.cpp'

MAP_NAMES = {
    'kreegfall': 'Kreegfall', 'vharakesh': 'Vharakesh', 'cinder': 'Cinder Reach (retired, H-45)',
    'd01': 'Imp Crucible', 'd02': 'The Kennels', 'd03': 'The Derelict', 'd04': 'Spawning Pits', 'd05': 'Hall of Sins',
    'd06': 'The Gullet', 'd07': 'Ossuary of the Eaten', 'd08': 'The Hellforge', 'd09': 'Hellwyrm Roost',
    'd10': 'Storm Spire', 'd11': 'The Demon Gate', 'd12': 'The Forsaken Palace', 'd13': 'The Hive-Ship',
    'd14': 'The Brood Throne',
}


def rel(path):
    return str(Path(path).relative_to(ROOT))


def lines_of(path):
    return Path(path).read_text(encoding='utf-8').splitlines()


def find_line(path, needle, after=0):
    for number, line in enumerate(lines_of(path), 1):
        if number > after and needle in line:
            return number
    return None


def loc(path, needle, after=0):
    number = find_line(path, needle, after)
    return f'{rel(path)}:{number}' if number else None


# --- audio ----------------------------------------------------------------------------------------------------------

def wav_seconds(path):
    with wave.open(str(path)) as handle:
        return round(handle.getnframes() / handle.getframerate(), 2)


JOB_BY_ID = {}
for jobs_file in JOBS:
    for job in yaml.safe_load(jobs_file.read_text(encoding='utf-8'))['jobs']:
        JOB_BY_ID[job['id']] = (jobs_file, job)

INSTALL_FILE = {}
for install in INSTALLS:
    for row in yaml.safe_load(install.read_text(encoding='utf-8')).get('sounds', []) or []:
        INSTALL_FILE[row['name']] = (install, row['file'])


def sound_row(name):
    for number, line in enumerate(lines_of(SOUNDS_TXT), 1):
        if line.startswith(name + '\t'):
            return number, int(line.split('\t')[1])
    return None, None


def norm(text):
    text = text.lower().replace(' one ', ' i ').replace(' three ', ' iii ')
    return re.sub(r'[^a-z0-9 ]+', '', text).strip()


def audio_for(name, text):
    if not name:
        return None
    path = AUDIO / f'{name}.wav'
    jobs_file, job = JOB_BY_ID.get(name, (None, None))
    row_line, sound_id = sound_row(name)
    install, source_file = INSTALL_FILE.get(name, (None, None))
    spoken = job['prompt'] if job else None
    if name == 'hh_lantern_high_pyre':
        spoken = 'The High Pyre is ash.'   # install.yml: the H-102 cut of the take ("Take his crown." trimmed)
    matches = spoken is not None and text is not None and norm(spoken) == norm(text)
    return {
        'sound': name,
        'sound_id': sound_id,
        'installed': rel(path) if path.exists() else None,
        'copy': f'current_audio/{name}.wav' if path.exists() else None,
        'seconds': wav_seconds(path) if path.exists() else None,
        'sounds_txt': f'{rel(SOUNDS_TXT)}:{row_line}' if row_line else None,
        'job': loc(jobs_file, f'- id: {name}') if jobs_file else None,
        'take': (f'{rel(install.parent)}/{source_file}' if install else None),
        'spoken_text': spoken,
        'matches_text': matches,
        'voice_id': job.get('voice_id') if job else None,
        'model': job.get('model') if job else None,
    }


# --- playback -------------------------------------------------------------------------------------------------------

def say_seconds(text):
    """Hesper.say asks 2 s (<= 30 characters) or 2 + len // 15 capped at 6; the status bar holds a line at least its
    reading time (12 characters a second, at most 12 s): GameplayUiController::setStatusBarEvent."""
    if text is None:
        return None
    asked = 2 if len(text) <= 30 else max(2, min(6, 2 + len(text) // 15))
    return round(max(asked, min(len(text) / 12.0, 12.0)), 1)


def status_seconds(text, asked):
    return round(max(asked or 2, min(len(text) / 12.0, 12.0)), 1)


SAY_AUDIO = ('Hesper.say -> evt.PlaySoundName(name) without a position: a non-positional sound in the Ui playback '
             'group (sound-effects volume, not the voice slider), party scope')

entries = []


def add(**entry):
    entry.setdefault('speaker', 'lantern')
    entry.setdefault('audio', None)
    entries.append(entry)
    return entry


# --- the Lantern: scripted lines (directives.yml) -------------------------------------------------------------------

data = yaml.safe_load(DIRECTIVES.read_text(encoding='utf-8'))
lantern = data['lantern']

CALL_SITES = {
    'derelict': loc(MAP_LUA / 'hh_d03.lua', 'Hesper.armouryReached()'),
    'ward1': loc(MAP_LUA / 'hh_d05.lua', 'Hesper.wardBroken(1)'),
    'ward2': loc(MAP_LUA / 'hh_d07.lua', 'Hesper.wardBroken(2)'),
    'ward3': loc(MAP_LUA / 'hh_d10.lua', 'Hesper.wardBroken(3)'),
    'raze': loc(MAP_LUA / 'hh_kreegfall.lua', 'Hesper.complete("raze")'),
    'crown': loc(CROWN, 'return Hesper.complete("crown")'),
    'hornholt': loc(CROWN, 'return Hesper.complete("hornholt")'),
    'ship': loc(MAP_LUA / 'hh_d13.lua', 'Hesper.shipKilled()'),
    'brood': loc(MAP_LUA / 'hh_d14.lua', 'Hesper.broodEnded()'),
}

DIRECTIVE_MAP = {
    'beachhead': 'kreegfall', 'crucible': 'd01', 'kennels': 'd02', 'derelict': 'd03', 'ward1': 'd05', 'pods': 'kreegfall',
    'raze': 'kreegfall', 'clutch': 'd04', 'gullet': 'd06', 'ward2': 'd07', 'tyrant': 'd07', 'ashjaw': 'kreegfall',
    'gapfort': 'kreegfall', 'guns': 'vharakesh', 'shelf_pods': 'vharakesh', 'ruins': 'vharakesh', 'forge': 'd08',
    'matriarch': 'd09', 'ward3': 'd10', 'crown': 'd10', 'gate': 'd11', 'court': 'd12', 'hornholt': 'vharakesh',
    'ship': 'd13', 'brood': 'd14', 'vreth': 'vharakesh',
}


def directive_trigger(directive):
    when = directive.get('when', {})
    if 'killed' in when:
        return f"boss kill: {', '.join(when['killed'])} (kill hook, hesper_common.lua bossKilled)"
    if 'group_killed' in when:
        return f"last of monster group {when['group_killed']} on {when.get('map')} dies (kill hook, checkGroups)"
    if 'area_cleared' in when:
        return f"no Hesper monster alive in the Gap fort box on {when.get('map')} (kill hook, checkGroups)"
    if 'pods' in when:
        return f"last pod ({when['pods']}) destroyed (kill hook, podKilled)"
    if 'bits' in when:
        return f"all of QBits {when['bits']} set: the three lords dead (kill hook, checkBits)"
    if 'called' in when:
        return f"map Lua calls it ({when['called']})"
    return str(when)


key_line = {}
for number, line in enumerate(lines_of(DIRECTIVES), 1):
    match = re.match(r'\s+- key: (\w+)', line)
    if match:
        key_line[match.group(1)] = number

for directive in data['directives']:
    key = directive['key']
    start = key_line[key]
    text = directive['lantern']
    sound = directive.get('sound')
    implant = directive.get('carried')
    implant = implant if isinstance(implant, str) else None
    add(id=f'directive.{key}', category='directive_complete', trigger='Directive complete: ' + directive['name'],
        trigger_detail=directive_trigger(directive), map=DIRECTIVE_MAP.get(key),
        optional=bool(directive.get('optional')), qbit_done=directive['done'],
        source=[f'{rel(DIRECTIVES)}:{find_line(DIRECTIVES, "lantern:", start)}',
                loc(COMMON, 'Hesper.say(withImplants(directive.lantern, implants), directive.sound)')]
        + ([CALL_SITES[key]] if key in CALL_SITES else []),
        text=text,
        text_suffix=(f'(Implant: <{implant}>.) appended: the boss carries it (H-106)' if implant else None),
        audio=audio_for(sound, text),
        plays=f'status line ~{say_seconds(text)} s' + ('; voice: ' + SAY_AUDIO if sound else '; no voice'))
    add(id=f'hint.{key}', category='topic_directives', trigger='Lantern topic "Directives" (50001) while open',
        source=[f'{rel(DIRECTIVES)}:{find_line(DIRECTIVES, "hint:", start)}', loc(COMMON, '{directive}: {hint}')],
        text=f"{directive['name']}: {directive['hint']}",
        plays='NPC dialogue text (evt.SetMessage), one line in the list; no voice')

for kill in data['kills']:
    monster = kill['monster']
    text = kill['lantern']
    sound = kill.get('sound')
    start = find_line(DIRECTIVES, f'- monster: {monster}')
    implant = kill.get('carried')
    implant = implant if isinstance(implant, str) else None   # 867, the Custodian's rifle, is no implant
    add(id=f'kill.{monster}', category='boss_kill', trigger=f'Boss kill: {monster} (no Directive; marks a dungeon)',
        trigger_detail='kill hook, hesper_common.lua bossKilled (once: kills[].sets[1])',
        source=[f'{rel(DIRECTIVES)}:{find_line(DIRECTIVES, "lantern:", start)}',
                loc(COMMON, 'Hesper.say(withImplants(kill.lantern, implants), kill.sound)')],
        text=text,
        text_suffix=(f'(Implant: <{implant}>.) appended (H-106)' if implant else None),
        audio=audio_for(sound, text),
        plays=f'status line ~{say_seconds(text)} s' + ('; voice: ' + SAY_AUDIO if sound else '; no voice'))

arrival = lantern['lines']['arrival']
add(id='arrival.hesper', category='arrival', trigger='First landing on Hesper (QBit 120000; in practice the Gate Mesa, '
    'Kreegfall)', trigger_detail='Hesper on_load hook 64101 -> arrive(); every Hesper map load runs it',
    source=[loc(DIRECTIVES, '    arrival: '), loc(COMMON, 'Hesper.say(lantern.lines.arrival, lantern.arrival_sound)')],
    text=arrival, audio=audio_for(lantern['arrival_sound'], arrival),
    plays=f'status line ~{say_seconds(arrival)} s; voice: ' + SAY_AUDIO)
vh = lantern['lines']['vharakesh_arrival']
add(id='arrival.vharakesh', category='arrival', trigger='First landing on Vharakesh (QBit 120056)',
    trigger_detail='arrive() -> Hesper.map2OnLoad() -> applyMap2State(); sound name hard-coded in Lua',
    source=[loc(DIRECTIVES, 'vharakesh_arrival: '), loc(CROWN, 'Hesper.say(data().lantern.lines.vharakesh_arrival')],
    text=vh, audio=audio_for('hh_lantern_vharakesh', vh),
    plays=f'status line ~{say_seconds(vh)} s; voice: ' + SAY_AUDIO)
add(id='counter.pod', category='objective_progress', trigger='Kreegfall pod destroyed (1-11 of 12)',
    source=[loc(DIRECTIVES, '    pod: '), loc(COMMON, 'local line = data().lantern.lines.pod')],
    text=lantern['lines']['pod'], plays='status line 2 s; no voice')
add(id='counter.shelf_pod', category='objective_progress', trigger='Vharakesh Shelf pod destroyed (1-7 of 8)',
    source=[loc(DIRECTIVES, '    shelf_pod: '), loc(COMMON, 'lantern.lines.shelf_pod')],
    text=lantern['lines']['shelf_pod'], plays='status line ~3.3 s; no voice')

web = data['web_of_worlds']
add(id='web.first_open', category='web_of_worlds', trigger='Web of Worlds screen first opened (QBit 120061)',
    trigger_detail='engine: greetOnFirstOpen, GameplayWebOfWorlds.cpp',
    source=[loc(DIRECTIVES, 'first_open:'), loc(WEB_ENGINE, 'void greetOnFirstOpen')],
    text=web['first_open']['message'], audio=audio_for(web['first_open']['sound'], web['first_open']['message']),
    plays='status bar 5 s (setStatusBarEvent); voice in the Speech playback group (voice volume), non-positional')
for key, label in (('locked_hint', 'Web tab locked hint'), ('open_hint', 'Web tab open hint')):
    add(id=f'web.{key}', category='web_of_worlds', speaker='ui', trigger=label, source=[loc(DIRECTIVES, f'{key}:')],
        text=web[key], plays='UI text on the Town Portal Web button/screen; no voice')
for planet in web['planets']:
    for signal in planet.get('signals', []):
        add(id='web.signal_message', category='web_of_worlds', speaker='ui', trigger='Web screen: Signal II selected',
            source=[loc(DIRECTIVES, 'message: "A faint answer')], text=signal['message'],
            plays='UI text in the star chart panel; no voice')

# Dialogue
add(id='dialog.greeting', category='dialog', trigger='Clicking the Lantern portrait (followers panel)',
    source=[loc(DIRECTIVES, '  greeting: '), f'{rel(WORLD / "data_tables/npc_greet.txt")}:3'],
    text=lantern['greeting'], plays='NPC dialogue greeting; no voice')
for topic in lantern['topics']:
    add(id=f'dialog.topic_{topic["id"]}_offworld', category='dialog',
        trigger=f'Lantern topic "{topic["title"]}" ({topic["id"]}) off Hesper (no live Lua)',
        source=[loc(DIRECTIVES, f'{{id: {topic["id"]}'), f'{rel(WORLD / "data_tables/npc_topic_text.txt")}'],
        text=topic['text'], plays='NPC dialogue text (table fallback); no voice')

LIVE = [
    ('dialog.directives_done', 'Directives topic, all done', COMMON, 'Every Directive on this world is complete.'),
    ('dialog.directives_list', 'Directives topic header', COMMON, 'Open Directives.\\n{list}'),
    ('dialog.status_purged', 'Planet status topic: region purged', COMMON, '{region}: purged (100%).'),
    ('dialog.status_pods', 'Planet status topic: region with pods',
     COMMON, '{region}: infested ({percent}% purged, {count} of {total} pods destroyed).'),
    ('dialog.status_none', 'Planet status topic: region without pod count', COMMON, '{region}: infested (0% purged).'),
    ('dialog.status_cleansed', 'Planet status topic: headline, cleansed', COMMON, 'Hesper: cleansed.'),
    ('dialog.status_infested', 'Planet status topic: headline, infested', COMMON, 'Hesper: infested.'),
    ('dialog.signal_open', 'Signal topic, hive alive', COMMON,
     'A second signal answers on the web. It is too faint to follow while this hive lives.'),
    ('dialog.signal_cleansed', 'Signal topic, after End the Brood', COMMON,
     'The second signal is clear now: a frozen moon, further out on the web.'),
    ('dialog.implants_none', 'Implants topic, member without the skill', COMMON,
     'You carry no grafts I can read. The Archive of the Eaten keeps that knowledge.'),
    ('dialog.implants_level', 'Implants topic, member with the skill', COMMON,
     'No one teaches grafts. They grow with your skill, up to level 50, and with the blood they see: '),
    ('dialog.crown_down', 'Crown topic', CROWN, "The Crown's shield is down."),
    ('dialog.crown_holds', 'Crown topic', CROWN, "The Crown's shield holds: {count} of 3 wards broken."),
    ('dialog.crown_hornholt_ash', 'Crown topic', CROWN, 'Hornholt is ash.'),
    ('dialog.crown_gate_shut', 'Crown topic', CROWN, 'The Demon Gate is shut.'),
    ('dialog.crown_gate_open', 'Crown topic', CROWN, 'The Demon Gate is open and surging.'),
    ('dialog.crown_brood', 'Crown topic', CROWN, 'The Brood is ended.'),
    ('dialog.crown_descent', 'Crown topic', CROWN, 'The reactor is dead; the Descent into the Brood Throne is open.'),
    ('dialog.crown_vault', 'Crown topic', CROWN, "The Archive spire's vault is open."),
]
for entry_id, trigger, path, text in LIVE:
    shown = text.replace('\\n', '\n')
    if entry_id == 'dialog.implants_level':
        shown = text + 'after enough kills each one evolves. (Implants {level}.)'
    plays = 'NPC dialogue text (evt.SetMessage); no voice'
    if entry_id.startswith('dialog.implants'):
        plays += '; also shown as a status line (Hesper.say in lanternImplants)'
    add(id=entry_id, category='dialog', trigger=trigger, source=[loc(path, text)], text=shown, plays=plays)

# The Lantern's other status lines (Hesper.say), the Lantern's own voice or about it.
OTHER = [
    ('objective.hornholt_muster', 'Crown shield down, next Vharakesh load: Hornholt musters', CROWN,
     'Hornholt is mustering. Every defender of the hive city stands to arms.', 'lantern'),
    ('objective.hornholt_counter', 'Each kill while Hornholt is mustered (count changes)', CROWN,
     'Hornholt: {defenders} defenders, {spires} spires left.', 'lantern'),
    ('objective.hornholt_radar', 'Ten or fewer Hornholt defenders + spires left (Wizard Eye + Detect Life)', CROWN,
     "The Lantern marks the last of Hornholt's defenders for you.", 'narration_about_lantern'),
    ('objective.creep_beacon_lit', 'Kreegfall Creep beacon clicked with its creep dead (QBit 120052, Web beacon 2)',
     PROJECT / 'maps/kreegfall/gen.py', 'The Lantern reaches into the pylon. The beacon wakes: a second gate on the web.',
     'narration_about_lantern'),
    ('objective.creep_beacon_refused', 'Kreegfall Creep beacon clicked while its creep lives',
     PROJECT / 'maps/kreegfall/gen.py', 'Living creep chokes the pylon. Burn it away first.', 'lantern'),
    ('objective.relay', 'Kreegfall Ancient relay clicked (once): +5 to the lowest stat',
     PROJECT / 'maps/kreegfall/gen.py', 'The Lantern wakes the relay. +5 {stat} (permanent).',
     'narration_about_lantern'),
    ('implant.suffix_alone', 'Boss/Directive line with an implant and no line of its own', COMMON, 'Implant: {item}.',
     'lantern'),
    ('implant.suffix', 'Boss/Directive line with an implant', COMMON, '{line} (Implant: {item}.)', 'lantern'),
    ('implant.drop', 'Random implant cut from a marked Kreegan caste (H-100)', COMMON,
     'Cut from the {monster}: {implant}.', 'lantern'),
    ('implant.vault', "Vharakesh Archive spire vault first opened (Mirror Carapace)", CROWN,
     "An Ancient graft rests in the vault's cradle. (Implant: {item}.)", 'narration'),
    ('implant.lectern_first', 'D05 Archive lectern first use (Implants learned, four implants)', COMMON,
     'The lectern wakes. Ancient grafts slide out of the cradles, and the knowledge of fitting them ', 'narration'),
    ('implant.lectern_new', 'D05 Archive lectern, new members', COMMON,
     'The lectern teaches the newcomers what it taught you. (Implants learned.)', 'narration'),
    ('implant.lectern_none', 'D05 Archive lectern, nothing to teach', COMMON, 'The lectern has nothing more to teach.',
     'narration'),
    ('gate.gap_shut', 'Kreegfall jaw gate clicked before Break the Gap Fort', CROWN,
     'The jaw gate of the Brimstone Gap is shut and fused with brimstone. The fort', 'narration'),
]
for entry_id, trigger, path, text, speaker in OTHER:
    shown = text
    if entry_id == 'implant.lectern_first':
        shown = text + 'burns into your minds. (Implants learned.)'
    if entry_id == 'gate.gap_shut':
        shown = "The jaw gate of the Brimstone Gap is shut and fused with brimstone. The fort's garrison holds it."
    category = entry_id.split('.')[0]
    where = 'kreegfall' if 'kreegfall' in str(path) else None
    add(id=entry_id, map=where, category={'objective': 'objective_progress', 'implant': 'implant', 'gate': 'refusal'}[category],
        speaker=speaker, trigger=trigger, source=[loc(path, text[:60])], text=shown,
        plays=f'status line ~{say_seconds(shown)} s (Hesper.say); no voice')

# Hesper.say narration in the common Lua (fonts, casks, boss mechanics).
NARRATION_SCAN = [COMMON, CROWN]
taken = {e['text'] for e in entries}
say_re = re.compile(r'(?:Hesper\.say|evt\.StatusText)\(\s*tr\("((?:[^"\\]|\\.)*)"|return tr\("((?:[^"\\]|\\.)*)"|'
                    r'line = "((?:[^"\\]|\\.)*)"')
for path in NARRATION_SCAN:
    for number, line in enumerate(lines_of(path), 1):
        for match in say_re.finditer(line):
            text = next(group for group in match.groups() if group)
            if text in taken or text.startswith(('Unknown ', 'Open Directives')) or any(text in t for t in taken) or len(text) < 12:
                continue
            if any(t.startswith(text) for t in taken):
                continue
            taken.add(text)
            add(id=f'narration.{path.stem}.{number}', category='narration_say', speaker='narration',
                trigger='Hesper.say narration (font/cask/boss mechanic); see source', source=[f'{rel(path)}:{number}'],
                text=text, plays=f'status line ~{say_seconds(text)} s (Hesper.say); no voice')

# --- map Lua: evt.StatusText / Hesper.say / SimpleMessage / cinematic subtitles --------------------------------------

status_re = re.compile(r'(evt\.StatusText|Hesper\.say|evt\.SimpleMessage)\((?:tr\()?(?:string\.format\()?"((?:[^"\\]|\\.)*)"'
                       r'(?:[^)]*?\)?\s*,\s*(\d+))?')


def map_source(key, text):
    folder = PROJECT / 'maps' / key
    needle = text[:50].replace('\\"', '"')
    for name in ('gen.py', 'wiring.yml', 'sketch.yml'):
        path = folder / name
        if path.exists():
            number = find_line(path, needle)
            if number:
                return f'{rel(path)}:{number}'
    return None


arrival_text = {}
for lua in sorted(MAP_LUA.glob('hh_*.lua')):
    key = lua.stem[3:]
    source_lines = lines_of(lua)
    current_event = None
    for number, line in enumerate(source_lines, 1):
        header = re.match(r'-- (evt:\S+|thing:\S+)', line)
        if header:
            current_event = header.group(1)
        for match in status_re.finditer(line):
            kind, text, seconds = match.group(1), match.group(2), match.group(3)
            text = text.replace('\\"', '"')
            if any(e['text'] == text and e.get('map') == key for e in entries):
                continue
            is_arrival = current_event in ('evt:arrive', 'evt:arrival')
            speaker = 'narration'
            if 'Lantern' in text:
                speaker = 'narration_about_lantern'
            if re.search(r"[.:,] ['\"][A-Z]", text):
                speaker = 'narration_with_boss_quote'
            category = 'dungeon_arrival' if is_arrival and key.startswith('d') else 'map_narration'
            if kind == 'evt.SimpleMessage':
                category = 'finale' if key == 'd14' else 'map_message'
            entry = add(id=f'map.{key}.{number}', category=category, speaker=speaker, map=key,
                        retired=(key == 'cinder'),
                        trigger=f'{MAP_NAMES.get(key, key)}: {current_event or "event"}',
                        source=[x for x in (map_source(key, text), f'{rel(lua)}:{number}') if x], text=text,
                        plays=('message box (evt.SimpleMessage), no voice' if kind == 'evt.SimpleMessage' else
                               f'status line ~{status_seconds(text, int(seconds) if seconds else None)} s; no voice'))
            if category == 'dungeon_arrival':
                arrival_text[key] = entry

for cine in sorted((WORLD / 'maps').glob('*.cinematics.yml')):
    for number, line in enumerate(lines_of(cine), 1):
        match = re.search(r'subtitle: (.+)', line)
        if match:
            key = cine.name.split('.')[0][3:]
            add(id=f'cinematic.{key}.{number}', category='cinematic_subtitle', speaker='narration', map=key,
                trigger=f'{MAP_NAMES.get(key, key)} cinematic', source=[f'{rel(cine)}:{number}'],
                text=match.group(1).strip(), plays='cinematic subtitle cue (3 s); no voice')

# --- gaps: triggers with no Lantern line ----------------------------------------------------------------------------

gaps = []
ARRIVE_HOOK = loc(COMMON, 'RegisterMapOnLoadEvent(events.on_load, "Hesper arrival", arrive)')
for number in range(1, 15):
    key = f'd{number:02d}'
    lua = MAP_LUA / f'hh_{key}.lua'
    arrive = arrival_text.get(key)
    guard = None
    if arrive:
        line_no = int(arrive['source'][-1].rsplit(':', 1)[1])
        window = lines_of(lua)[max(0, line_no - 6):line_no]
        guard = next((re.search(r'MapVar\(\d+\)', l).group(0) for l in window if 'IsAtLeast(MapVar' in l), None)
    gaps.append({
        'trigger': f'{key.upper()} {MAP_NAMES[key]}: first entry', 'map': key, 'lantern_line': None,
        'existing': ({'text': arrive['text'], 'source': arrive['source'], 'speaker': 'narration',
                      'guard': f'{guard} (a map variable: a refill resets it, so it plays again after a refill)'}
                     if arrive else None),
        'hooks': [f'the map\'s evt:arrive load event ({arrive["source"][0] if arrive else "maps/" + key + "/gen.py"})',
                  f'the world on_load hook 64101 arrive() for every Hesper map ({ARRIVE_HOOK}), keyed by '
                  'evt.GetCurrentMapName()'],
        'missing': 'a Lantern line and sound per map (e.g. directives.yml lantern.lines.map_<key>), a once-per-game guard '
                   '(QBit or global var; the map-var guard re-fires after a refill), and an order with the map\'s own '
                   'arrival status text (both show the same frame; the later one wins the status bar)',
    })
gaps.append({
    'trigger': 'Kreegfall: first arrival', 'map': 'kreegfall', 'lantern_line': 'arrival.hesper (planet-level, voiced)',
    'existing': {'text': arrival, 'note': 'the only Hesper first-landing line; it names no place. Kreegfall has no '
                 'evt:arrive status of its own'},
    'hooks': [ARRIVE_HOOK, 'Kreegfall map on_load events (maps/kreegfall/gen.py events(): evt:arrival)'],
    'missing': 'a Kreegfall-specific line is optional (the Gate Mesa first landing is always Kreegfall); no line for '
               'returning to Hesper after a trip home (arrive() runs on every load; needs a "left Hesper" flag set in '
               'the on_leave hook 64103)',
})
gaps.append({
    'trigger': 'Vharakesh: first arrival', 'map': 'vharakesh',
    'lantern_line': 'arrival.vharakesh (voiced: hh_lantern_vharakesh)', 'existing': {'text': vh},
    'hooks': [loc(CROWN, 'function Hesper.applyMap2State')], 'missing': 'nothing: the line exists and is voiced',
})

# Named bosses and whether the Lantern speaks on their death.
boss_lines = {}
for directive in data['directives']:
    for monster in directive.get('when', {}).get('killed', []):
        boss_lines[monster] = (f'directive.{directive["key"]}', directive.get('sound'))
for kill in data['kills']:
    boss_lines[kill['monster']] = (f'kill.{kill["monster"]}', kill.get('sound'))
BOSSES = [
    ('vharg', 'Kennelmaster Vharg', 'd02'), ('three_jaws', 'Three-Jaws', 'd02'), ('ashjaw', 'Ashjaw', 'kreegfall'),
    ('crucible_mother', 'The Crucible Mother', 'd01'), ('high_pyre', 'The High Pyre', 'd05'),
    ('custodian', 'The Custodian', 'd03'), ('brood_mother', 'The Brood Mother (D04; D05 places a second)', 'd04'),
    ('the_swollen', 'The Swollen (Bile Bloat C)', 'd06'), ('gullet_maw', 'The Gullet Maw', 'd06'),
    ('ossuary_tyrant', 'The Ossuary Tyrant', 'd07'), ('sin_harvester', 'The Sin-Harvester', 'd05'),
    ('forgemaster', 'The Forgemaster', 'd08'), ('vreth', 'Huntmaster Vreth', 'vharakesh'),
    ('hierarch', 'The Hierarch', 'd13'), ('conductor', 'The Conductor', 'd10'), ('ssekh', 'Lady Ssekh', 'd12'),
    ('mraal', 'Lord Mraal', 'd12'), ('xith', 'Lord Xith', 'd12'), ('gatekeeper', 'The Gatekeeper', 'd11'),
    ('cinder_matriarch', 'The Cinder Matriarch', 'd09'), ('hive_queen', 'The Hive Queen', 'd14'),
    ('ruin_warden', 'The Ruin Warden', 'vharakesh'),
]
KILL_HOOK = loc(COMMON, 'RegisterMonsterKilledHook(events.monster_killed')
for monster, name, key in BOSSES:
    line = boss_lines.get(monster)
    entry = {'trigger': f'Boss kill: {name}', 'map': key, 'monster': monster,
             'lantern_line': line[0] if line else None, 'voiced': bool(line and line[1])}
    if monster == 'hive_queen':
        entry.update(lantern_line='directive.brood (after the queen_dies cinematic, D14 evt:queen_done)',
                     voiced=True, note='the cinematic has no Lantern voice; evt.SimpleMessage follows the voiced line')
    entry['hooks'] = [f'world kill hook 64102 ({KILL_HOOK}): add a kills[] row or a `sound:` in directives.yml']
    entry['missing'] = ('nothing' if line and line[1] else
                        ('a voice clip (text exists)' if line else 'a kills[] row (needs a once-bit in `sets`) with '
                         'line and sound; Vharg and the Swollen have no QBit of their own yet'))
    gaps.append(entry)

for directive in data['directives']:
    if not directive.get('sound'):
        gaps.append({'trigger': f'Directive complete: {directive["name"]}', 'map': DIRECTIVE_MAP.get(directive['key']),
                     'lantern_line': f'directive.{directive["key"]}', 'voiced': False,
                     'hooks': ['directives.yml `sound:` on the entry; Hesper.complete plays it'],
                     'missing': 'a voice clip (text exists)'})

SPECIAL = [
    ('Ward Heart II broken (D07) with the Tyrant alive', 'd07', 'directive.ward2 (unvoiced)'),
    ('Creep beacon lit (Web beacon 2, Kreegfall)', 'kreegfall', 'objective.creep_beacon_lit (third person, unvoiced)'),
    ('Ancient relay restored (Kreegfall)', 'kreegfall', 'objective.relay (third person, unvoiced)'),
    ('Implants learned at the D05 Archive lectern', 'd05', 'narration only'),
    ('Archive spire vault opened (Vharakesh)', 'vharakesh', 'narration only'),
    ('Ashgate tent burned (1-3 of 4)', 'kreegfall', 'narration only'),
    ('Hornholt mustering / last ten marked', 'vharakesh', 'Lantern status text, unvoiced'),
    ('Brood heart / spire falls (1-5 of 6)', 'vharakesh', 'narration only'),
    ('D05 pyres lit (1-4), High Pyre ward', 'd05', 'narration only'),
    ('D06 ganglion cut (1-4)', 'd06', 'narration only'),
    ('D08 capacitor column (1-4)', 'd08', 'narration only'),
    ('D11 anchor horn (1-4), Gatekeeper appears', 'd11', 'narration only'),
    ('D12 Great Doors bolts, each lord rises', 'd12', 'narration + two boss quotes'),
    ('D13 throne conduits (1-4), Hierarch falters', 'd13', 'narration only'),
    ('D14 root hearts (1-2), egg sacs (1-4), Queen phases', 'd14', 'narration only'),
    ('Kreegfall pod 1-11 of 12 / Shelf pod 1-7 of 8', None, 'Lantern counter text, unvoiced'),
    ('Leaving Hesper (on_leave 64103 removes the Lantern)', None, 'none'),
    ('Planet cleansed: every region\'s sky clears (End the Brood)', 'd14', 'directive.brood (voiced) + message box'),
]
for trigger, key, have in SPECIAL:
    gaps.append({'trigger': f'Special objective: {trigger}', 'map': key, 'lantern_line': have,
                 'hooks': ['the map event that already shows the narration (its source line in the entries)'],
                 'missing': 'a Lantern line (Hesper.say with a sound) beside or instead of the narration'})

# --- copy the clips -------------------------------------------------------------------------------------------------

copied = []
for clip in sorted(AUDIO.glob('hh_lantern_*.wav')):
    target = VO / 'current_audio' / clip.name
    shutil.copyfile(clip, target)
    copied.append(clip.name)

ENGINE = {
    'hesper_say': f'{loc(COMMON, "function Hesper.say(text, sound)")}: evt.StatusText(text[, 2 + len // 15 capped 6 s]) '
                  'then evt.PlaySoundName(sound). One status line plus one non-positional sound; no subtitle object.',
    'status_bar': 'game/events/EventRuntime.cpp luaStatusText (1-15 s); game/ui/GameplayUiController.cpp '
                  'setStatusBarEvent: a line is held at least its reading time (12 characters a second, at most 12 s); '
                  'every status message of one event is applied in order at High priority, so the last one wins and '
                  'a later status (a map timer, a counter) replaces a Lantern line at once while its voice plays on.',
    'status_layout': 'game/ui/GameplayHudRenderer.cpp:440-500: one HUD layout keeps a single line and shrinks the text '
                     'to at most 75 % before it overflows; the other wraps into at most 8 lines in a 330 px plate.',
    'say_audio_group': 'game/gameplay/GameplayScreenRuntime.cpp:3718-3760: an event sound without a position plays in '
                       'the Ui group (the sound-effects volume); with x, y, z it is positional in the World group.',
    'web_greeting': f'{loc(WEB_ENGINE, "void greetOnFirstOpen")}: status bar 5 s and playSoundByName(..., Speech): the '
                    'only Lantern clip on the voice volume.',
    'cinematics': 'game/gameplay/CinematicLibrary.cpp: cues `sound:` and `subtitle:` (with `seconds:`); `ambient: true` '
                  'cinematics (MM9 overheard talk, e.g. assets_dev/worlds/mm9/maps/guberland.cinematics.yml '
                  'newgame_talk) play voice with subtitles over the HUD without locking input. A cinematic belongs to '
                  'one map (<stem>.cinematics.yml, evt.PlayCinematic(id[, doneEvent])); the HUD and its status bar are '
                  'hidden while a non-ambient one plays.',
    'message_box': 'evt.SimpleMessage(text): a modal message box, no voice (the finale, three first-look scenes).',
    'no_queue': 'Nothing queues or ducks Lantern clips: two Hesper.say calls in one event start both sounds together.',
    'hooks': ['RegisterMapOnLoadEvent (Hesper 64101 arrive(), every Hesper map load)',
              'RegisterMapOnLeaveEvent (64103, removes the Lantern)',
              'RegisterMonsterKilledHook (64102, Directives, kills, pods, implant drops)',
              'RegisterMapTimerEvent (64110, one-second meteor/map-2 clock)',
              'map events from each map gen.py/wiring.yml (evt:arrive load events, timers, clicks)',
              'also available, unused by Hesper: RegisterMonsterDamageHook, RegisterMapTransitionHook, '
              'RegisterMapRefillHook, RegisterChestOpenHook, RegisterGameplayActionHook '
              '(assets_dev/engine/scripts/common/event_support.lua:1690-1705)'],
    'line_length': 'Installed Lantern clips run 1.3-7.0 s for 21-110 characters (about 15-20 characters a second after '
                   'the ring treatment). A status-bar line reads well up to about 90-110 characters (one line; the '
                   'reading rule holds 110 characters 9 s). Longer speech needs an ambient cinematic with timed '
                   'subtitle cues, or a message box.',
}

FINDINGS = [
    'hh_lantern_pods speaks the retired Cinder Reach text ("Last pod burned. Cinder Reach is purged; its beacon is lit '
    'and nothing new will hatch here.") while the status shows "Last pod burned. Kreegfall is purged and nothing new '
    'will hatch here." (H-45).',
    'hh_lantern_ashjaw says "The nights in Cinder Reach will be quieter."; the text says Glassfall.',
    'hh_lantern_high_pyre is the H-102 cut ("The High Pyre is ash."); the full take with "Take his crown." stays in '
    'level_generation/sounds/hh_slice1/out/hh_lantern_high_pyre/.',
    'Map boss-death narration on a 2-second map timer replaces the Lantern\'s status text within 2 s for 13 bosses '
    '(D01-D08, D10, D12 x3, D13: e.g. hh_d01.lua:48 "The Crucible Mother is dead. The seal on the hoard softens.").',
    'The last Ward Heart broken completes two Directives in one event: the ward line and the Crown line both start '
    'their clips together; on D10 the map\'s own status ("The egg clusters split...", hh_d10.lua:292) then replaces '
    'both texts. On D07 "Ward II is broken..." (hh_d07.lua:241) replaces the Lantern\'s Second Ward text at once.',
    'Ward I (hh_d05.lua:83) and Ward II start a cinematic in the same event: the HUD (and the Lantern\'s text) is '
    'hidden while the voice plays.',
    'Hesper.say clips play on the sound-effects volume; only the Web greeting uses the voice volume.',
    'Dungeon arrival narration is guarded by a map variable, so it plays again after the dungeon refills.',
    'The Lantern\'s 22 clips are all flat report-style lines (the user\'s brief asks for dry, ironic humour); 9 '
    'Directive lines and 6 kill lines have text and no clip.',
]

LORE = {
    'current_design': ['devdocs/hesper/README.md:21 ("One guide. The Lantern, an Ancient seeker AI, joins as a '
                       'follower and issues Directives")',
                       'level_generation/projects/hesper_hive/concept/site/index.html (card "Follower · the Lantern")',
                       'level_generation/projects/hesper_hive/concept/README.md:5',
                       'level_generation/projects/hesper_hive/DECISIONS.md H-15, H-23, H-91, H-102, H-106'],
    'dropped_design': 'design/kreegan_world/ (STORY.md, LORE.md) is the dropped Landfall campaign: it has no Lantern '
                      '(its guides were the Pilot, Aster and the Voice). Only its Canon section (LORE.md:14-76) still '
                      'applies.',
}

out = {
    'schema': 'hesper.vo.inventory.v1',
    'generated_by': rel(Path(__file__)),
    'voice': {
        'elevenlabs_voice_id': 'SAz9YHcvj6GT2YYXdXww',
        'voice_name': 'River (ElevenLabs premade; "a calm neutral announcer", design/kreegan_world/audio/BOSS_LINES.md:57)',
        'model': 'eleven_multilingual_v2',
        'voice_settings': {'stability': 0.85, 'similarity_boost': 0.8},
        'post': {'ring_modulation_hz': 78, 'ring_mix': 0.13, 'highpass_hz': 170, 'lowpass_hz': 6600},
        'format': 'WAV 48 kHz mono, trimmed, peak -1 dBFS (picks.yml)',
        'jobs': [rel(p) for p in JOBS], 'generator': 'level_generation/sounds/hh_map2/gen_jobs.py:10',
        'spending': 'level_generation/projects/hesper_hive/SPENDING.md:60-70 (AU, 11 lines, 351 credits), :313-323 '
                    '(V-AU, 11 lines, 336 credits)',
    },
    'engine': ENGINE,
    'findings': FINDINGS,
    'lore': LORE,
    'copied_clips': copied,
    'entries': entries,
    'gaps': gaps,
}
(VO / 'inventory.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
voiced = [e for e in entries if e.get('audio')]
print(f'{len(entries)} entries, {len(voiced)} voiced, {len(gaps)} gaps, {len(copied)} clips copied')
