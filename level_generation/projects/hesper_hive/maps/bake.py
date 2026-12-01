#!/usr/bin/env python3
"""Bake the installed Hesper maps from their native geometry and original colour masters."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
OUT = REPO / 'output/hesper_hive'
# Lane V-O: HESPER_BAKE_ROOT bakes a staged root (the map and its bake then go into the root together).
# Since lane HR (2026-11-27) the world package is assets_dev's (output/hesper_hive/root links it).
ROOT = Path(os.environ.get('HESPER_BAKE_ROOT') or REPO / 'assets_dev')
# The game that exports the decoration placements and lights (HESPER_BAKE_GAME: another build's).
GAME = Path(os.environ.get('HESPER_BAKE_GAME') or REPO / 'build-hesper/game/openyamm')
sys.path.insert(0, str(PROJECT / 'art/tools'))
from hh_faces import RUNTIME_NAMES
from hh_sky import SUN_AZIMUTH, SUN_ELEVATION, VHAR_AZIMUTH, VHAR_ELEVATION

OUTDOOR = ('cinder', 'kreegfall', 'vharakesh')
INDOOR_BOUNCE = 1.0
INDOOR_AMBIENT = 0.5
# Lava lights the rooms round it from below (an area light per lava face, baked in the emitter passes; the liquid
# shader draws the lava itself, so `display` never shows).
LAVA = {'textures': ['lavatyl', 'hh_lavafl'], 'colour': [1.0, 0.34, 0.07], 'strength': 4.0, 'display': 1.0}
# The Derelict's pale alloy takes a lower floor; the Hall's dark chitin and basalt a higher one and more bounce.
# Shadows take the place's colour (the paintings' are never grey): cold blue in the Derelict, ember red in the Hall
# (`ambient_colour`, luminance about 1).
# Lane KD: the hive ichor (art/liquids_hesper.yml hh_ichor) and the Gullet's bile light their pits from below
# as the lava does.
ICHOR = {'textures': ['hh_ichor'], 'colour': [1.0, 0.3, 0.12], 'strength': 2.0, 'display': 1.0}
BILE = {'textures': ['hh_bile'], 'colour': [0.7, 0.8, 0.15], 'strength': 1.6, 'display': 1.0}
INDOOR_PROFILES = {'d04': {'emitters': [ICHOR], 'ambient_scale': 0.7, 'bounce_scale': 1.3},
                   'd06': {'emitters': [BILE, ICHOR], 'ambient_scale': 0.7, 'bounce_scale': 1.3},
                   'd07': {'emitters': [ICHOR], 'ambient_scale': 0.7, 'bounce_scale': 1.3},
                   'd01': {'emitters': [LAVA]}, 'd02': {'ambient_scale': 0.65, 'bounce_scale': 1.3},
                   'd03': {'ambient_scale': 0.25, 'ambient_colour': [0.75, 1.0, 1.5]},
                   'd05': {'ambient_scale': 0.8, 'bounce_scale': 1.5, 'ambient_colour': [1.45, 0.88, 0.8]},
                   # Lane V-D1 (map 2): the forge's channels and slag, the Roost's lake and falls light from below;
                   # the Spire's Ancient base takes D03's cold floor; the Gate yard's lava runnels.
                   'd08': {'emitters': [LAVA, ICHOR], 'ambient_scale': 0.6, 'bounce_scale': 1.2},
                   'd09': {'emitters': [LAVA, ICHOR], 'ambient_scale': 0.45, 'bounce_scale': 0.75,
                           'ambient_colour': [0.85, 0.8, 1.35]},  # V-D1: violet shadows, light pooled at the lava
                   # (V-D1 look pass: a colder, darker floor; the storm sky through the crown and the slits lights
                   # less, so the Ward Heart and the braziers carry the crown)
                   'd10': {'emitters': [ICHOR], 'ambient_scale': 0.38, 'bounce_scale': 1.1, 'sky_scale': 0.35,
                           'ambient_colour': [0.7, 0.95, 1.45]},
                   'd11': {'emitters': [LAVA, ICHOR], 'ambient_scale': 0.65, 'bounce_scale': 1.3}}
# Lane V-D2 (map 2): the Palace's lava chasm and court niches; the Hive-Ship's ichor pits, vats and bile; the
# Brood Throne's lava, ichor seeps, bile beds; shadows ember-red as the Hall's.
INDOOR_PROFILES.update({
    'd12': {'emitters': [LAVA, ICHOR], 'ambient_scale': 0.65, 'bounce_scale': 1.3, 'ambient_colour': [1.3, 0.9, 0.85]},
    'd13': {'emitters': [ICHOR, BILE], 'ambient_scale': 0.7, 'bounce_scale': 1.3},
    'd14': {'emitters': [LAVA, ICHOR, BILE], 'ambient_scale': 0.65, 'bounce_scale': 1.3,
            'ambient_colour': [1.4, 0.82, 0.78]}})   # round 10: ember shadows (the crust read grey)


def prepare_sources():
    # The bake records world-relative paths; the shared stale-bake audit resolves them in the assets_source beside the
    # asset root. Hesper's x4 face masters go into assets_source/worlds/hesper/textures_x4 under their runtime names,
    # as every world's (copies; lane HR, 2026-11-27). A staged root (HESPER_BAKE_ROOT) keeps its own assets_source
    # beside it, linking the repository's.
    import filecmp
    import shutil
    masters = PROJECT / 'art/textures/source/worlds/hesper/textures_x4'
    installed = REPO / 'assets_source/worlds/hesper/textures_x4'
    installed.mkdir(parents=True, exist_ok=True)
    for original, native in RUNTIME_NAMES.items():
        master = (masters / (original + '.png')).resolve(strict=True)
        path = installed / (native + '.png')
        if not path.is_file() or path.is_symlink() or not filecmp.cmp(master, path, shallow=False):
            temporary = path.with_name(path.name + '.tmp')
            shutil.copyfile(master, temporary)
            temporary.chmod(0o644)
            temporary.replace(path)
    if ROOT.resolve().parent == REPO:
        return
    stage = ROOT.resolve().parent / 'assets_source'
    originals = REPO / 'assets_source'
    stage.mkdir(parents=True, exist_ok=True)
    for folder in [originals / 'engine', originals / 'textures', *sorted((originals / 'worlds').iterdir())]:
        link = stage / folder.relative_to(originals)
        if folder.is_dir() and not link.exists():
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(folder, target_is_directory=True)


def install(work, stem, suffixes=('.lighting', '.bake.json')):
    for suffix in suffixes:
        target = ROOT/'worlds/hesper/maps'/(stem+suffix)
        # The comparison roots hard-link their snapshots of the installed files.
        temporary = target.with_name(target.name + '.tmp')
        shutil.copy2(work/(stem+suffix), temporary)
        temporary.replace(target)


def bake_lamps(dungeon):
    """Writes an outdoor map's lamps (<map>.lamps: the lights of the decorations that never change, summed into the
    lightmap pages so the ground and the buildings do not pay for them as dynamic lights) beside its installed bake:
    seconds, and the bake itself stays as it is (tools/lighting/bake_lamps.py). After the bake, and again whenever
    a lit decoration moved or its light changed."""
    stem = 'hh_' + dungeon
    work = OUT / ('K9/bake' if dungeon == 'kreegfall' else 'V-O/bake' if dungeon == 'vharakesh' else 'O/bake') \
        / dungeon / 'lamps'
    with (OUT / 'locks' / (stem+'.lock')).open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        subprocess.run([PROJECT/'tools/slot.sh', '8', sys.executable, REPO/'tools/lighting/bake_lamps.py',
                        '--installed', ROOT/'worlds/hesper/maps'/(stem+'.lighting'), '--output', work,
                        '--assets', ROOT, '--game-binary', GAME], check=True, cwd=REPO)
        install(work, stem, ('.lamps',))


def bake(dungeon):
    stem = 'hh_' + dungeon
    outdoor = dungeon in OUTDOOR
    work = OUT / ('K9/bake' if dungeon == 'kreegfall' else 'V-O/bake' if dungeon == 'vharakesh'
                  else 'O/bake' if outdoor else 'D/bake') / dungeon
    work.mkdir(parents=True, exist_ok=True)
    if outdoor:
        profile = dict(world='hesper', map=stem+'.odm', units_per_texel=32, samples=64,
                       azimuth=SUN_AZIMUTH, elevation=SUN_ELEVATION, sun_energy=0.86, sky_energy=0.19,
                       building_page_size=1024, terrain_size=1024, decoration_shadows=True,
                       preview_position=[11776, -512, 2250], preview_target=[0, 5000, 1200])
        if dungeon == 'kreegfall':
            # Lane K9: the arrival on Gate Mesa looking over the lowlands to Ashgate.
            # Round 3 (the orchestrator's review of K8's sheets, 41-58 against the paintings' 24-32): the land falls
            # dark; lava, ember crust, braziers and pod glow light the subjects. Below Cinder's 0.86 / 0.19.
            profile.update(sun_energy=0.5, sky_energy=0.11, preview_position=[-23808, -20480, 3800], preview_target=[-2048, -7168, 1200])
        if dungeon == 'vharakesh':
            # Lane V-O: the eclipsed sun over the Crown (V-T's 46 / 22, the storm presets); as dark as Kreegfall's so
            # the lava, crust and braziers light the subjects. From the Gap mouth toward the Crown.
            # Look pass r6: back to Kreegfall's 0.5 / 0.11 (r5's warm sky and the lava lights made the views flat and
            # bright, means 50-61 against the paintings' 39-57); the lava carries the light.
            profile.update(azimuth=VHAR_AZIMUTH, elevation=VHAR_ELEVATION, sun_energy=0.5, sky_energy=0.11,
                           preview_position=[-23552, -21504, 2600], preview_target=[11264, 0, 2000])
    else:
        # CALIBRATION.md round 3: a low ambient floor and a weak bounce, so light pools round its sources and the
        # corners go dark (the paintings' darkest cells are 17-22).
        profile = dict(world='hesper', map=stem+'.blv', units_per_texel=12, samples=64, light_size=32,
                       bounce_scale=INDOOR_BOUNCE, ambient_scale=INDOOR_AMBIENT, max_lighting=1.0)
        profile.update(INDOOR_PROFILES.get(dungeon, {}))
    with (OUT / 'locks' / (stem+'.lock')).open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        (work / 'profile.yml').write_text(json.dumps(profile, indent=2) + '\n')
        producer = 'bake_outdoor.py' if outdoor else 'bake_indoor.py'
        subprocess.run([PROJECT/'tools/slot.sh', '16', 'blender', '--background', '--factory-startup', '--threads', '8',
                        '--python-exit-code', '1', '--python', REPO/'tools/lighting'/producer, '--',
                        '--profile', work/'profile.yml', '--output', work, '--assets', ROOT,
                        '--game-binary', GAME], check=True, cwd=REPO)
        install(work, stem)
        if outdoor:
            # D-241: the land-shade states come with the bake (none when the script hides no face that stands).
            if (work / (stem+'.landshade')).exists():
                install(work, stem, ('.landshade',))
            else:
                (ROOT/'worlds/hesper/maps'/(stem+'.landshade')).unlink(missing_ok=True)
    if outdoor:
        # The lamps lie over the bake's pages: a new bake needs them anew (2026-11-30: a map's 200-380 lamps ran
        # as dynamic lights at half New Sorpigal's frame rate).
        bake_lamps(dungeon)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('maps', nargs='+', choices=['cinder', 'kreegfall', 'vharakesh', 'd01', 'd02', 'd03', 'd04', 'd05', 'd06', 'd07',
                                                         'd08', 'd09', 'd10', 'd11', 'd12', 'd13', 'd14'])
    parser.add_argument('--lamps-only', action='store_true',
                        help='outdoor maps: renew the lamps of the installed bake instead of baking again')
    arguments = parser.parse_args()
    (OUT / 'locks').mkdir(parents=True, exist_ok=True)
    if arguments.lamps_only and not set(arguments.maps) <= set(OUTDOOR):
        parser.error('--lamps-only takes outdoor maps: ' + ', '.join(OUTDOOR))
    with (OUT / 'locks/lighting-sources.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        prepare_sources()
    for key in arguments.maps:
        if arguments.lamps_only:
            bake_lamps(key)
        else:
            bake(key)
