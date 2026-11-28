#!/usr/bin/env python3
"""Build output/hesper_hive/viewer.html from the retained game captures, logs and saves."""
import base64
import html
import io
import json
from pathlib import Path
import re
import subprocess

from PIL import Image
import yaml


PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
OUT = REPO / 'output/hesper_hive'
FONTS = REPO / 'assets_dev/engine/fonts/truetype'


def data_url(content, mime):
    return f'data:{mime};base64,' + base64.b64encode(content).decode('ascii')


def picture(path, width, quality, crop=None):
    with Image.open(path) as source:
        image = source.convert('RGB')
        if crop:
            image = image.crop(crop)
        image.thumbnail((width, width), Image.Resampling.LANCZOS)
        encoded = io.BytesIO()
        image.save(encoded, 'WEBP', quality=quality, method=3)
    return data_url(encoded.getvalue(), 'image/webp')


def shot(folder, name):
    path, = (OUT / folder).glob(f'[0-9]*-{name}.png')
    return path


def comparisons():
    exterior = 'O/fit_review/'
    before, after = exterior + 'baseline', exterior + 'final'
    d2, d3 = 'D/joins/d02/', 'D/joins/d03/'
    ship, bank = 'T/joins/', 'E/uv_review/'
    ground = 'O/grounding/'
    old_ground, new_ground = ground+'before/', ground+'after/'
    rows = [
        ('Palisade watchtower', 'Cinder Reach', 'The downhill edge of the old tower stood 735 units above the bank. The tower now sits 768 units inland, on dry ground within the same palisade.',
         old_ground+'photos', new_ground+'photos', 'watchtower', (95, 155, 1405, 735)),
        ('Wrecked hull', 'The Derelict ridge', 'The fore and aft hulls now extend into the ridge under their downhill corners. The pressure hatch and the route into the ship stay at walking height.',
         old_ground+'photos', new_ground+'photos', 'derelict', (105, 220, 1335, 720)),
        ('Brimstone vent', 'Cinder Reach', 'The six vents sit back from the lava cuts. This view from the bank shows the rim, the feet and the rock beneath them. The spent shell uses the same footing.',
         old_ground+'details', new_ground+'details', 'vent-upper-bank', (210, 125, 1420, 755)),
        ('Crashed pod', 'Cinder Reach', 'The worst gap under the four wrecked pods measured 126 units. Placement now uses the downhill edge of each shell at all four detail settings.',
         old_ground+'photos', new_ground+'photos', 'crash-pod', (160, 175, 1395, 730)),
        ('Anchored spawning pod', 'The Derelict ridge', 'The base uses level ground throughout the pod’s turning circle. The audit also checks the figure in its idle pose.',
         old_ground+'details', new_ground+'details', 'ridge-pod-contact', (200, 125, 1410, 755)),
        ('Palisade footing', 'Cinder Reach', 'Each section follows the ground under its load-bearing teeth. The holes between individual teeth remain open.',
         old_ground+'details', new_ground+'details', 'palisade-toes', (160, 155, 1430, 740)),
        ('Armoury light', 'The Derelict', 'The grooves in the alloy now continue behind the blue lamp. Both cast housings use the same plate as the surrounding wall.',
         d3+'before-phase-armoury', d3+'after-armoury', 'south-fixture-centred', (315, 135, 1285, 745)),
        ('Hull overgrowth', 'The Derelict', 'Individual veins cross onto the exposed bulkhead. Colour, normal, glow and parallax height meet the neighbouring tiles at the boundary.',
         ship+'old_shading', ship+'new_shading', 'command-hull-rot-0', (120, 94, 1460, 720)),
        ('Pressure hatch', 'The Derelict', 'A 192 × 256 pressure hatch uses the whole portrait painting. Follow the grilles across the hull on either side.',
         before, after, '03_derelict_front', (145, 115, 1455, 735)),
        ('Ceiling light band', 'The Derelict', 'The illuminated cornice wraps around the command deck and marks where the bulkhead meets the ceiling.',
         ship+'old_shading', ship+'new_shading', 'command-head-rail', (165, 62, 1445, 685)),
        ('Jaw gate', 'Hall of Sins', 'The complete jaw sits between the jambs. The horn standards now frame the approach and leave the door in view.',
         before, after, '05_hall_front', (180, 88, 1430, 765)),
        ('Furnace grate', 'Imp Crucible', 'A single furnace grate fills its riveted iron frame. The flue joins the chimney above it.',
         before, after, '01_crucible_front', (290, 110, 1310, 750)),
        ('Kennel entrance', 'The Kennels', 'The outer gate shows both rows of teeth within the bone frame. Its square painting fits the opening.',
         before, after, '02_kennels_front', (220, 100, 1390, 730)),
        ('Return door', 'The Kennels', 'From the dungeon side, the return door shows the teeth and surrounding chitin. The party can walk up to the door and use it.',
         d2+'before-exits', d2+'after-exits', 'close', (255, 50, 1345, 785)),
        ('Feed-store iris', 'The Kennels', 'The trophy skull sits inside the store. Neither horn crosses the closed iris, and the open door leaves the chest accessible.',
         d2+'feed-before/closed', d2+'feed-after/closed', 'iris-from-entry', (280, 89, 1330, 738)),
        ('Ash bank', 'Cinder Reach', 'The ash ridges turn over the lip into the rubble road. The new terrain projection blends across the shared triangle edge.',
         bank+'cinder_before', bank+'cinder_after', 'road-bank', (270, 245, 1390, 745)),
        ('Basalt bridge foot', 'Cinder Reach', 'The end of the natural arch meets a basalt bank. The surrounding material blends into the ash road.',
         exterior+'baseline-extra', after, 'natural_arch_east_abutment', (220, 134, 1390, 760)),
    ]
    pairs = []
    for title, place, note, old, new, stem, box in rows:
        first, last = shot(old, stem), shot(new, stem)
        pairs.append(dict(title=title, place=place, note=note, before=picture(first, 1600, 91, box),
                          after=picture(last, 1600, 91, box), originals=[str(p.relative_to(OUT)) for p in (first, last)]))
    return pairs


def camera_name(path):
    name = re.sub(r'^(?:\d+-)+|^\d+_', '', path.stem)
    name = re.sub(r'^\d+_', '', name).replace('-to-', ' → ')
    name = re.sub(r'cage_([ew])(\d+)', lambda m: ('east' if m[1]=='e' else 'west')+' cage '+m[2], name)
    name = re.sub(r'hull-rot-(\d+)', r'hull, angle \1', name)
    return name.replace('_', ' ').replace('-', ' ').capitalize()


def galleries():
    route = [
        ('The Web of Worlds', 'E/real_captures/chart-fresh.png'),
        ('The Gate Mesa', 'O/native_views/02-ancient_gate.png'),
        ('The Lantern', 'E/real_captures/lantern-topics.png'),
        ('A ruptured spawning pod', 'O/native_views/13-spawn_pod_burst.png'),
        ('The Crucible Mother', 'C1/native/02-crucible-mother-close.png'),
        ('Three-Jaws', 'D/d02_final/06-alpha_den.png'),
        ('The Grafted Custodian', 'D/d03_final/07-custodian_shield_down.png'),
        ('The High Pyre', 'C1/native/02-high-pyre-close.png'),
        ('The First Ward', 'D/d05_final/06-ward_heart.png'),
        ('Home in New Sorpigal', 'review/return-to-new-sorpigal.png'),
    ]
    plates = [
        ('Cinder Reach and its minimap', 'O/cinder-reach.jpg'), ('Door paintings and frames', 'O/fit_review/exterior-doors.jpg'),
        ('Indoor return doors', 'D/joins/return-doors.jpg'), ('Bridge ends and ground contact', 'O/fit_review/exterior-joins.jpg'),
        ('Terrain materials', 'O/fit_review/terrain-joins.jpg'), ('Repeated wall and floor tiles', 'T/joins/repeating-materials.jpg'),
        ('Tile edges under magnification', 'T/joins/edge-closeups.jpg'), ('Relief and parallax', 'T/joins/relief-pair.jpg'),
        ('Cinder and New Sorpigal banks', 'E/uv_review/bank-native-comparison.jpg'), ('The open feed-store iris', 'D/joins/d02/feed-iris.jpg'),
        ('The Custodian’s shield', 'D/d03_final/shield-states.jpg'), ('The Ward cinematic', 'D/d05_final/ward-cinematic.jpg'),
        ('The outdoor Ward beam', 'E/matched-hall.jpg'), ('Props and architecture', 'M/kit-review.jpg'), ('The regional skies', 'T/sky-compare.jpg'),
    ]
    groups = []
    carbine = [('The Trooper firing at the party', 'E/trooper/trooper-energy-shot.png'),
               ('Original and revised gunner', 'E/trooper/trooper-before-after.jpg'),
               ('Aim, muzzle flash and the energy bolt on Gate Mesa', 'E/mm9_motion/selection/carbine-shot.jpg'),
               ('The Drudge attacking on the mesa', 'E/mm9_motion/selected-claw.jpg'),
               ('Corrupted Sentinel and Grafted Warden on their mounts', 'review/derelict-turrets/visual/review.jpg'),
               ('Turret spacing in saved and fresh Derelict encounters', 'review/derelict-turrets/visual/natural-spawns.jpg')]
    for title, rows in [('Story route', route), ('Material and encounter studies', plates), ('Creature combat', carbine)]:
        groups.append(dict(title=title, shots=[dict(title=name, image=picture(OUT/path, 2200, 86), original=path)
                                               for name, path in rows]))
    for title, folder, count in [('Cinder Reach', 'O/fit_review/final', 40), ('Imp Crucible', 'D/joins/d01/final', 28),
                                ('The Kennels', 'D/joins/d02/final', 47), ('The Derelict', 'D/joins/d03/final', 46),
                                ('Hall of Sins', 'D/joins/d05/final', 83), ('Outdoor prop bases', 'O/grounding/after/photos', 13),
                                ('Outdoor footings up close', 'O/grounding/after/details', 7)]:
        paths = sorted((OUT/folder).glob('[0-9]*.png'))
        if len(paths) != count:
            raise ValueError(f'{folder} contains {len(paths)} of {count} native camera positions')
        groups.append(dict(title=title, shots=[dict(title=camera_name(path), image=picture(path, 960, 75),
                                                   original=str(path.relative_to(OUT))) for path in paths]))
    paths = sorted((OUT/'review/model-quality/exterior').glob('[0-9]*.png'),
                   key=lambda path: ('-painting_' in path.name, path.name))
    if len(paths) != 16:
        raise ValueError('Expected all sixteen calibration cameras')
    groups.append(dict(title='Cinder Reach at 10:00', shots=[
        dict(title=camera_name(path), image=picture(path, 1600, 87), original=str(path.relative_to(OUT)))
        for path in paths]))
    return groups


def audio_src(path, bitrate):
    encoded = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-map_metadata', '-1',
                                       '-c:a', 'libmp3lame', '-b:a', bitrate, '-f', 'mp3', 'pipe:1'])
    return data_url(encoded, 'audio/mpeg')


def audio_tracks():
    jobs = yaml.safe_load((REPO/'level_generation/sounds/hh_slice1/jobs.yml').read_text())['jobs']
    world = OUT/'root/worlds/hesper'
    titles = {'music_cinder': 'Cinder Reach', 'music_hive': 'Hive chambers', 'music_derelict': 'The Derelict',
              'amb_cinder': 'Cinder Reach', 'amb_crucible': 'Imp Crucible', 'amb_derelict': 'The Derelict',
              'amb_kennel': 'The Kennels', 'amb_ward': 'Hall of Sins'}
    sounds = []
    for job in sorted(jobs, key=lambda j: j['kind'] != 'music'):
        name = job['id'].removeprefix('hh_')
        music = job['kind'] == 'music'
        path = world/'music'/f"{job['track']}.mp3" if music else world/'audio/hesper'/(job['id']+'.wav')
        sounds.append(dict(title=titles.get(name, name.removeprefix('lantern_').replace('_', ' ').capitalize()),
                           group=job['group'], line=job['prompt'] if job['kind'] == 'tts' else '',
                           src=audio_src(path, '128k' if music else '64k')))
    engine = OUT/'root/engine'
    descriptors = [row.split('\t') for row in (world/'data_tables/monster_descriptors.txt').read_text().splitlines()]
    attack_ids = {int(row[0]): row[7] for row in descriptors if row[0].isdigit()}
    entries = [row.split('\t') for row in (engine/'data_tables/sounds.txt').read_text().splitlines()]
    names = {row[1]: row[0] for row in entries if len(row) > 1 and row[1].isdigit()}
    assert attack_ids[10012] == attack_ids[10019], 'The two commanders now have different voices'
    for row_id, title in [(10010, 'Drudge attack'), (10011, 'Trooper attack'), (10012, 'Overseer and Vharg attack')]:
        path = engine/'audio'/(names[attack_ids[row_id]].lower()+'.wav')
        sounds.append(dict(title=title, group='Kreegan attack voices', line='', src=audio_src(path, '96k')))
    return sounds


def sound_comparisons():
    music = OUT/'AU/cinder_reach'
    voices = OUT/'D/attack_voice'
    rows = [
        ('Outdoor score', 'The orchestral exploration theme and its replacement, a slow hive drone with distant metallic calls. These 30-second excerpts are matched for loudness.', music/'score-before.mp3', music/'score-after.mp3'),
        ('Out on the ash plain', 'Two game recordings from the same spot in Glassfall. Ash wind and the score play together at the default desktop volume settings. Both recordings have the same playback gain.', music/'glassfall-before.mp3', music/'glassfall-after.mp3'),
        ('Drudge attack', 'The old shared cry and the MM6 Devil Spawn attack. The voices are matched for loudness.', voices/'previous.mp3', voices/'drudge.mp3'),
        ('Trooper attack', 'The gunner uses the short MM7 Devil Warrior attack. Listen for how quickly the voice makes room for the energy bolt.', voices/'previous.mp3', voices/'trooper.mp3'),
        ('Overseer and Vharg attack', 'Both commanders use the flying Devil King from MM6. Their longer call distinguishes them from the Trooper.', voices/'previous.mp3', voices/'commanders.mp3'),
    ]
    comparisons = [dict(title=title, note=note, before=data_url(old.read_bytes(), 'audio/mpeg'),
                        after=data_url(new.read_bytes(), 'audio/mpeg')) for title, note, old, new in rows]
    case = 'trooper-outdoor/attack-review.wav'
    comparisons.append(dict(title='Trooper in outdoor combat', note='A normal AI attack in Cinder Reach, captured from the game mixer. Both clips begin just before the voice and are matched for loudness.',
                            before=audio_src(voices/'recorded-before'/case, '128k'), after=audio_src(voices/case, '128k')))
    return comparisons


def motion_clips():
    rows = [
        ('Drudge claw', 'The Drudge lunges and rakes with the MM9 Lesser Demon claw. Its damage marker is 0.341 seconds into the clip.', 'E/mm9_motion/drudge-claw.mp4'),
        ('Leap and orb release', 'The Cinderling reaches at 0.733 seconds. The Pyre-Gog releases its hand-held orb at 0.800 seconds on the throw and 1.867 seconds on the cast. Each film pauses at the exact pose used by the animation marker.', 'review/motion/leap-and-orb.mp4'),
    ]
    clips = []
    for title, note, path in rows:
        file = OUT/path
        still = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', '0.25', '-i', file, '-frames:v', '1',
                                       '-vf', 'scale=960:-2', '-c:v', 'mjpeg', '-threads', '1', '-f', 'image2pipe', '-'])
        clips.append(dict(title=title, note=note, src=data_url(file.read_bytes(), 'video/mp4'),
                          poster=data_url(still, 'image/jpeg')))
    return clips


def download(path, label, mime):
    url = data_url(path.read_bytes(), mime)
    return f'<a download="{html.escape(path.name)}" href="{url}">{html.escape(label)}</a>'


def review_sheets(folder, sheets):
    return [dict(title=title, image=data_url((folder/name).read_bytes(), 'image/jpeg'),
                 original=str((folder/name).relative_to(OUT))) for title, name in sheets]


def model_review():
    return review_sheets(OUT/'review/model-quality', [
        ('Cinder Reach · outdoor structures', 'outdoor-closeups.jpg'),
        ('Hive dungeons · close surfaces', 'indoor-closeups.jpg'),
        ('Large creatures at combat distance', 'creature-closeups.jpg'),
        ('Collision · solid parts and open passages', 'collision.jpg'),
        ('Cinder Reach · footing on slopes', 'footings.jpg'),
        ('Watchtower and pod · viewing distance', 'grazing-distance.jpg'),
        ('Five close-ups on the final baked maps', 'installed-root.jpg'),
    ])


def density_rows():
    folder = OUT/'review/model-quality'
    kit = json.loads((REPO/'level_generation/props/hh_kit_claude/props.json').read_text())
    def near(path):
        return {r['name']: r['lods'][0] for r in json.loads(path.read_text()) if r['group'] == 'decorations'}
    baseline, installed = near(folder/'before-density.json'), near(folder/'density.json')
    rows = []
    for name, old in baseline.items():
        new = installed[name]
        if old is None or new is None or new['width'] == old['width']:
            continue
        rows.append((old['density'][1], new['density'][1], new['width'], kit[name]['title']))
    return ''.join(f'<tr><th scope="row">{html.escape(title)}</th><td>{old:.3f}</td>'
                   f'<td>{new:.3f}</td><td>{width:,}</td></tr>' for old, new, width, title in sorted(rows))


def calibration():
    folder = OUT / 'review/calibration'
    sheets = [
        ('Arrival on Gate Mesa', 'r1-arrival.jpg'), ('Road to the Kennels', 'r1-road.jpg'),
        ('Ridge below the Derelict', 'r1-ridge.jpg'), ('Before and after at the three viewpoints', 'r1-before-after.jpg'),
        ('All sixteen Cinder Reach views', 'r1-tour.jpg'), ('All sixteen views before and after', 'r1-tour-before-after.jpg'),
        ('Regional skies, eclipse and night', 'r1-skies.jpg'),
        ('Round 0 engine comparison', 'r0-before-after.jpg'), ('Original outdoor appearance', 'r0-outdoor.jpg'),
        ('Round 0 cleansing in an open-sky dungeon fixture', 'r0-open-sky.jpg'),
        ('Four dungeon paintings and their native views', 'r0-indoor.jpg'),
    ]
    return review_sheets(folder, sheets)


def main():
    handoff = (REPO/'devdocs/hesper/HANDOFF.md').read_text()
    launch = handoff.split('```sh\n', 1)[1].split('\n```', 1)[0]
    world = OUT/'root/worlds/hesper/icons_x2'
    saves = OUT/'W/final_playthrough/saves'
    metrics = (OUT/'review/calibration/r1-metrics.txt').read_text()
    logs = [('Full route with current models and collision', 'review/model-quality/slice-route.log'),
            ('Current map and save checksums', 'review/model-quality/play.sha256'),
            ('Current lighting dependencies', 'review/model-quality/lighting.txt'),
            ('Current outdoor camera measurements', 'review/model-quality/outdoor-check.txt'),
            ('Round 1 route', 'review/calibration/r1-route.log'),
            ('Round 1 camera measurements', 'review/calibration/r1-metrics.txt'),
            ('Round 1 bake sources', 'review/calibration/r1-lighting.txt'),
            ('Maps and saves from the calibration route', 'review/calibration/r1-play.sha256'),
            ('Round 0 route', 'review/calibration/r0-route.log'), ('Round 0 outdoor measurements', 'review/calibration/r0-metrics.txt'),
            ('Round 0 dungeon measurements', 'review/calibration/r0-indoor-metrics.txt'),
            ('Stock release scenarios before and after', 'E/calibration/comparison.log'),
            ('Headless model and icon reads', 'E/calibration/io-counts.log'),
            ('Calibration unit tests', 'E/calibration/units-all.log'),
            ('Regional sky selections', 'review/calibration/work/region-review/selection/selected.txt'),
            ('Original slice route', 'W/final_playthrough/native_slice.log'), ('Texture measurements', 'T/joins/native-uv.log'),
            ('Exterior wall joins', 'O/fit_review/panels-final.log'), ('Lighting checks', 'D/bake/verification.log'),
            ('Prepared-party combat on the western flats', 'review/model-quality/work/final/party-combat/run.log'),
            ('Engine tests', 'E/surface_detail/production/all-units.log'),
            ('Map Studio tests', 'E/bridge_feet/all-studio-tests.log'),
            ('Studio tests', 'O/grounding/studio-tests.log'), ('Prop base measurements', 'O/grounding/after/support.log'),
            ('Footprints at every detail level', 'O/grounding/after/support.json'),
            ('Trooper decision and damage', 'E/trooper/trooper-combat.log'), ('Outdoor mix', 'AU/cinder_reach/audio-checks.log'),
            ('Derelict turret movement and energy fire', 'review/derelict-turrets/combat.txt'),
            ('Derelict turret head, base and muzzle measurements', 'E/sentinel/final-ordinary-rig-probe.log'),
            ('Derelict turret positions across an older save and reload', 'review/derelict-turrets/saves/migration-old-active.log'),
            ('Leap, swipe and orb timings', 'review/motion-selection/attack-timing.log'),
            ('Leap, orb throw and spell in combat', 'review/motion-selection/native-cues.log'),
            ('Installed creature animation keys', 'review/motion-selection/clip-hashes.log'),
            ('Drudge and Trooper combat checks', 'E/mm9_motion/selection/README.md'),
            ('Model texture measurements', 'review/model-quality/audit.md'),
            ('Texture density by model and detail level', 'review/model-quality/density.json'),
            ('Walking and collision checks', 'review/model-quality/collision.txt'),
            ('Outdoor footings on the physical and rendered terrain', 'review/model-quality/grounding.txt'),
            ('Maximum gap at every terrain subdivision', 'review/model-quality/terrain-clearance.json'),
            ('Model close-ups on the final baked maps', 'review/model-quality/installed-root.txt'),
            ('Cinder walking, combat, vent and cache tests', 'review/model-quality/map-playtests.txt'),
            ('Party contact with six large creatures', 'review/model-quality/creature-contacts.txt'),
            ('Combat on the western flats and mesa road', 'review/pod-duel/combat-results.log')]
    values = {
        'HERO': picture(world/'hh_load_cinder.png', 1280, 85),
        'PLANET': picture(world/'hh_web_planet_hesper.png', 70, 87),
        'DENSITY_ROWS': density_rows(),
        'GROUND_GAP': str(json.loads((OUT/'review/model-quality/terrain-clearance.json').read_text())['max_gap']),
        'FONT': data_url((FONTS/'fondamento_regular.ttf').read_bytes(), 'font/ttf'),
        'FONT_LICENSE': html.escape((FONTS/'fondamento_ofl.txt').read_text()),
        'LAUNCH': html.escape(launch),
        'START_SAVE': download(saves/'hh_finished_mm6.oysav', 'MM6 ending save', 'application/octet-stream'),
        'END_SAVE': download(OUT/'review/chests/saves/hh_slice_done.oysav', 'Completed Hesper save', 'application/octet-stream'),
        'CALIBRATION_NOTES': '\n'.join('<p>' + html.escape(line) + '</p>' for line in
                                      (OUT/'review/calibration/r1-review.txt').read_text().splitlines() if line),
        'CALIBRATION_METRICS': html.escape(metrics),
        'CALIBRATION_RESULT': html.escape(metrics.strip().splitlines()[-1]),
        'ENGINE_NOTES': '\n'.join('<p>' + html.escape(line) + '</p>' for line in
                                 (OUT/'review/calibration/r0-review.txt').read_text().splitlines() if line),
        'LOGS': '\n'.join(download(OUT/path, label, 'application/json' if path.endswith('.json') else 'text/plain')
                         for label, path in logs),
        'DATA': json.dumps(dict(calibration=calibration(), models=model_review(), pairs=comparisons(), groups=galleries(), sounds=audio_tracks(),
                                listens=sound_comparisons(), motion=motion_clips()),
                           ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c'),
    }
    template = Path(__file__).with_name('slice_viewer.html').read_text()
    assert set(re.findall(r'@@([A-Z_]+)@@', template)) == values.keys()
    page = re.sub(r'@@([A-Z_]+)@@', lambda m: values[m[1]], template)
    target = OUT/'viewer.html'
    tmp = target.with_suffix('.html.tmp')
    tmp.write_text(page)
    tmp.replace(target)
    print(f'Wrote {target} ({target.stat().st_size / 2**20:.1f} MiB)')


if __name__ == '__main__':
    main()
