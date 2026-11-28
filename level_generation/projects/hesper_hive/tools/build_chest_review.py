"""Build the offline chest gallery, or photograph the installed map with --capture closed/open."""
import argparse
import base64
import filecmp
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

import yaml

from build_slice_viewer import FONTS, OUT, PROJECT, REPO, data_url, picture

sys.path.insert(0, str(REPO/'tools'))
from build_actor_lods import read_glb

HERE = Path(__file__).resolve().parent
GALLERY = OUT/'review/chests'
SOURCE = REPO/'assets_source/worlds/hesper/models'
KIT = REPO/'level_generation/props/hh_kit_claude'
sys.path.insert(0, str(KIT/'scripts'))
from check_chest_parts import check as check_parts
WEB = REPO/'openyamm-studio/web/node_modules'
# Use the same camera for the old chest, its replacement and the opened replacement.
CAMERAS = {
    'brimstone3': ([19044, 7681, 844], 1.94452, -.42510, 301),
    'ridge1': ([-14097, 14868, 1671], .64018, -.71189, 295),
    'fallen1': ([-3729, -364, 945], .64018, -.71189, 297),
    'pass1': ([-520, 19445, 1506], -2.02625, -.41132, 302),
    'hall2': ([2691, 14320, 1506], -1.09062, -.41431, 299),
    'hoard1': ([1433, 5468, -192], 1.09099, -.42249, 10),
    'quarters1': ([965, 354, 288], .89965, -.47631, 6),
    'relic1': ([-85, 5558, 192], 1.19902, -.44643, 12),
    'cryo2': ([-744, 1173, 0], 2.45211, -.43086, 3),
    'command1': ([-100, 3659, 0], 1.16848, -.41328, 2),
}
PREVIOUS_SEAT = {'ridge1', 'fallen1'}
DESIGNS = {
    'spoils': {
        'title': 'Spoils Cage',
        'parts': ['hh_spoils_cage', 'hh_spoils_cage_left', 'hh_spoils_cage_right'],
        'description': 'Two banks of interlocking bone ribs open along the long sides. The flesh-lined bowl and its four horn feet stay planted.',
        'material': 'Ember light shows through the veined membrane. A small, steady amber light sits inside the bowl, just above the chitin rim.',
        'placement': '8 outdoor caches in Cinder Reach and 12 dungeon chests in the Imp Crucible, the Kennels and the Hall of Sins.',
        'inspection': 'Each rib bank can be picked at its current angle. Walking into the fixed base stopped the party 87 game units from its centre in the Crucible and 87.5 on the Brimstone road. The previous terrain views at Derelict Ridge and the Fallen Pod show ash inside the bowl. The North Pass and Hall approach caches moved clear of the horn spires.',
        'materials': {'hh_spoils_cage': 'Bowl', 'hh_spoils_cage_leaf': 'rib banks'},
        'cameras': [('Cinder Reach · Brimstone road', 'cinder', 'brimstone3'),
                    ('Cinder Reach · Derelict Ridge', 'cinder', 'ridge1'), ('Cinder Reach · Fallen Pod', 'cinder', 'fallen1'),
                    ('Cinder Reach · North Pass', 'cinder', 'pass1'), ('Cinder Reach · Hall approach', 'cinder', 'hall2'),
                    ('Imp Crucible · Hoard', 'd01', 'hoard1'),
                    ('Kennels · Quarters', 'd02', 'quarters1'), ('Hall of Sins · Relic chamber', 'd05', 'relic1')],
    },
    'breach': {
        'title': 'Breach Cache',
        'parts': ['hh_breach_cache', 'hh_breach_cache_lid'],
        'description': 'A single hatch lifts from the Ancient cargo capsule. Beneath the hive growth, the scuffed alloy well still holds its shape.',
        'material': 'A cold blue emergency strip glows through gaps in the oxblood growth. The glow comes from the strip’s emissive material alone.',
        'placement': 'All 3 Derelict chests, in the Cryo Bay, Med Bay and Command Deck.',
        'inspection': 'The Cryo and Med Bay capsules moved forward so the raised hatches clear the bulkheads. The Command capsule faces the approach from the doorway. Aiming above the hull can pick the hatch, and walking into the Med Bay body stops the party 87 game units from its centre.',
        'materials': {'hh_breach_cache': 'Hull', 'hh_breach_cache_lid': 'hatch'},
        'cameras': [('Derelict · Cryo Bay', 'd03', 'cryo2'), ('Derelict · Command Deck', 'd03', 'command1')],
    },
}


def model_triangles(document):
    totals = [0] * 4
    for node in document['nodes']:
        if 'mesh' not in node:
            continue
        mesh = node['mesh']
        chain = [mesh, *document['meshes'][mesh].get('extras', {}).get('openyamm_lods', [])]
        if len(chain) != 4:
            raise ValueError(f'{node["name"]} has {len(chain)} detail levels')
        for level, index in enumerate(chain):
            for primitive in document['meshes'][index]['primitives']:
                triangles = primitive['indices'] if 'indices' in primitive else primitive['attributes']['POSITION']
                totals[level] += document['accessors'][triangles]['count'] // 3
    return totals


def description(design, row):
    light = row.get('light')
    locations = []
    for display, key, shot in design['cameras']:
        views = {}
        for state, folder, caption in [('before', 'before', 'Previous chest'), ('closed', 'closed', 'Closed'),
                                       ('open', 'open', 'Open')]:
            capture, = (GALLERY/'work'/folder/key).glob(f'[0-9]*-{shot}.png')
            if state == 'before' and shot in PREVIOUS_SEAT:
                caption = 'Before terrain repair · open'
            if state == 'before' and shot in ('pass1', 'hall2'):
                caption = 'Before relocation'
            if light and state in ('closed', 'open'):
                earlier = GALLERY/'work/unlit'/folder/key/capture.name
                if filecmp.cmp(capture, earlier, shallow=False):
                    caption += ' · core light off'
                else:
                    views[state+'_unlit'] = [picture(earlier, 1600, 89), caption+' · core light off']
            views[state] = [picture(capture, 1600, 89), caption]
        locations.append(dict(name=display, views=views))
    triangles = [0] * 4
    for name in design['parts']:
        model = SOURCE/(name+'.glb')
        document, _ = read_glb(model)
        triangles = [a+b for a, b in zip(triangles, model_triangles(document))]
        # Classic script sidecars also load from an unpacked file:// gallery.
        content = base64.b64encode(model.read_bytes()).decode('ascii')
        (GALLERY/'parts'/(name+'.js')).write_text(f'hesperChestFiles["{name}"]="{content}";\n')
    atlases = check_parts(design['parts'])['combined_lod0_atlases']
    coverage = [f"{design['materials'][atlas['materials'][0]]} {atlas['occupied_pct']:.1f}%" for atlas in atlases]
    body = design['parts'][0]
    suffix = '_core' if light else ''
    stills = {state: picture(KIT/'review'/f'{body}_{state}{suffix}.png', 1152, 90) for state in ('closed', 'open')}
    if light:
        for state in ('closed', 'open'):
            stills[state+'_unlit'] = picture(KIT/'review'/f'{body}_{state}_core_off.png', 1152, 90)
    concept = PROJECT/'concept/kreegan-chests-claude'/(body.removeprefix('hh_') + '.png')
    return {k: v for k, v in design.items() if k not in ('cameras', 'materials')} | {
        'locations': locations, 'coverage': ', '.join(coverage),
        'core': dict(color=light['color'], height=row['height'] * .5 / 80, radius=light['radius'] / 80) if light else None,
        'stills': stills, 'concept': picture(concept, 1536, 90),
        'triangles': ' / '.join(f'{n:,}' for n in triangles)}


def capture(state, selected):
    from capture_dungeons import capture_tour
    tours = {}
    for design in DESIGNS.values():
        for _, key, shot in design['cameras']:
            if selected and key not in selected:
                continue
            position, yaw, pitch, entity = CAMERAS[shot]
            view = dict(name=shot, position=position, yaw=yaw, pitch=pitch, time='10:00')
            if state != 'before' or shot in PREVIOUS_SEAT:
                clip = 'close' if state == 'closed' else 'open'
                view['commands'] = [f"lua evt.PlayDecorationClip({entity}, '{clip}', 'end')"]
            tours.setdefault(key, []).append(view)
    for key, shots in tours.items():
        folder = GALLERY/'work'/state/key
        folder.mkdir(parents=True, exist_ok=True)
        filename = 'hh_' + key + ('.odm' if key == 'cinder' else '.blv')
        capture_tour(key, REPO/'build-hesper/game/openyamm', folder,
                     dict(exit=True, settle_seconds=.55, shots=shots), ['--map', filename])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture', choices=['before', 'closed', 'open'])
    cli.add_argument('--maps', nargs='+', choices=['cinder', 'd01', 'd02', 'd03', 'd05'])
    args = cli.parse_args()
    if args.capture:
        capture(args.capture, args.maps)
        return
    if args.maps:
        cli.error('--maps selects cameras for --capture')
    (GALLERY/'parts').mkdir(parents=True, exist_ok=True)
    rows = {entry['name']: entry['row'] for entry in yaml.safe_load((KIT/'binding.yml').read_text())['decorations']}
    content = {key: description(design, rows[design['parts'][0]]) for key, design in DESIGNS.items()}
    with tempfile.TemporaryDirectory() as tmp:
        build = Path(tmp)
        (build/'node_modules').symlink_to(WEB, target_is_directory=True)
        (build/'review.mjs').write_bytes((HERE/'chest_review.js').read_bytes())
        subprocess.run([WEB/'.bin/rolldown', 'review.mjs', '--format', 'iife', '--minify', '--file', 'review.js'],
                       cwd=build, check=True)
        script = (build/'review.js').read_text().replace('</script', '<\\/script')
    values = {
        'SCRIPT': script,
        'FONT': data_url((FONTS/'fondamento_regular.ttf').read_bytes(), 'font/ttf'),
        'DATA': json.dumps(content, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c'),
    }
    page = re.sub(r'@@([A-Z]+)@@', lambda m: values[m[1]], (HERE/'chest_review.html').read_text())
    (GALLERY/'viewer.html').write_text(page)
    (GALLERY/'licenses.txt').write_text((WEB/'three/LICENSE').read_text()+'\n'+(FONTS/'fondamento_ofl.txt').read_text())
    files = [GALLERY/'viewer.html', GALLERY/'licenses.txt']
    files += [GALLERY/'parts'/(name+'.js') for design in DESIGNS.values() for name in design['parts']]
    with ZipFile(GALLERY.parent/'hesper-loot-chests.zip', 'w', ZIP_DEFLATED, compresslevel=6) as archive:
        for path in files:
            archive.write(path, path.relative_to(GALLERY))


if __name__ == '__main__':
    main()
