#!/usr/bin/env python3
"""Hesper sky presets (lane T): the world sky file and its Codex-made horizon rings.

  hh_sky.py rings [NAME...]        Codex horizon-ring sources (art/sky/raw/hh_ring_<name>.png), through codex_slot.sh
  hh_sky.py prepare                prepare the five horizon rings and tileable painted ash ceiling
  hh_sky.py write                  art/sky/sky.yml (installs as worlds/hesper/rendering/sky/sky.yml)
  hh_sky.py cook [--output ROOT]   rings -> ROOT/engine/rendering/sky/hh_ring_<name>.oytex (BC7, one level);
                                   default art/sky/work/cooked
  hh_sky.py cook --profile android ASTC 4x4 into assets_cooked/android/worlds/hesper/rendering/sky (the packager's
                                   overlay; tools/cook_android.sh runs it)
  hh_sky.py verify [--profile P]   the cooked set (desktop: assets_dev/worlds/hesper/rendering/sky) matches the sources

Presets: hh_cinder (Cinder Reach, Kreegfall), hh_creep (Creepmire), hh_brim (Brimstone Shelf), hh_crown (the Crown),
hh_cinder_cleansed (Kreegfall after End the Brood); map 2 (Vharakesh, lane V-T): hh_vhar_storm, hh_crown_eclipse
(after Ward III), hh_vhar_cleansed (after End the Brood). Aliases of the same names without `hh_` prefix are not used:
maps name the preset through the `maps` section (stem -> theme pinning the preset) and evt.SetOutdoorSky can use the
alias names `hh_cinder` ... directly. Colours are linear RGB; times are game-clock HH:MM.
The project build installs the cooked textures beside the world sky file. The presets use world-qualified paths.
"""
import argparse
import hashlib
import concurrent.futures
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

REPO = Path(__file__).resolve().parents[5]
ART = Path(__file__).resolve().parents[1]
SKY = ART / 'sky'
# Native +X is east. The visible star and the Cinder light bake share this western horizon.
SUN_AZIMUTH, SUN_ELEVATION = 171, 12
# Vharakesh (map 2, lane V-T): the eclipsed sun stands over the Crown, north-east of the Gap mouth (design.py: the
# arrival (34, 122) to the caldera (102, 52) on the 160 grid is 46 degrees north of east), high enough to clear the
# caldera rim and the shield dome from the Shelf. All three Vharakesh presets share it, so one outdoor bake fits them.
VHAR_AZIMUTH, VHAR_ELEVATION = 46, 22
# Sky stages (H-70): Ward III's fall swaps the storm for the eclipse, the Hive Queen's death (End the Brood, 120060)
# clears it. WARD3_QBIT is lane V-T's proposal next to ward2 120070 (world/source/directives.yml); lane V-W owns it.
WARD3_QBIT, CLEANSED_QBIT = 120071, 120060
VHAR_MAPS = ['hh_vharakesh.odm', 'hh_d10.blv', 'hh_d11.blv', 'hh_d12.blv', 'hh_d13.blv', 'hh_d14.blv']
CLOUD_MASTER_LIGHT = [0.32, 0.075, 0.073]
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'

RING_PROMPT = """A continuous wide 360-degree panorama band of {what}, seen from ground level far away on the horizon, filling only
the lower half of the image. The upper half is plain flat mid-grey (#808080) with nothing in it.
Greyscale only: lit tops lighter grey to white, undersides darker grey, the flat mid-grey background; no colour at all.
The bottom 15 percent is an even light haze where everything dissolves into mist at the horizon.
Varied silhouettes along the whole width, painterly soft edges, flat even lighting with no sun direction.
The left and right edges continue naturally into each other (it wraps around 360 degrees).
No sun, no ground, no mountains, no buildings, no people, no text, no frame, no border, no watermark.
Output size: 1536x1024 (landscape)."""

RINGS = {
    'cinder': 'towering columns of volcanic ash and smoke rising from distant vents, leaning in the wind, joined by a '
              'long low ragged bank of ash cloud',
    'creep': 'low rolling banks of thick spore haze and soft mist hugging the horizon, a few low rounded domes of fog',
    'brim': 'enormous towering anvil thunderheads, dense dark cumulonimbus storm towers with flat spreading tops',
    'crown': 'a dark wall of churning storm cloud bands across the whole horizon, long swirling streaks and curls '
             'drawn sideways as if spiralling round a point',
    'cleansed': 'thin long stratus streaks and a few soft low cloud banks breaking apart, calm and quiet',
}

WORKER = """You are an image-generation worker. Do exactly this and nothing else:
1. Call the built-in image_gen tool ONCE with the IMAGE PROMPT below (no reference images).
2. Copy the generated PNG file unchanged to {target}.
3. Reply with only the absolute path of the copied file.
Do not read other files, do not inspect, edit, resize or retry the result.

IMAGE PROMPT:
{prompt}
"""


def cmd_rings(args):
    (SKY / 'raw').mkdir(parents=True, exist_ok=True)
    names = args.names or list(RINGS)

    def one(name):
        target = SKY / 'raw' / f'hh_ring_{name}.png'
        prompt = RING_PROMPT.format(what=RINGS[name])
        started = time.time()
        with open(target.with_suffix('.log'), 'w') as log:
            code = subprocess.run([str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(SKY),
                                   '--skip-git-repo-check'], input=WORKER.format(target=target, prompt=prompt),
                                  text=True, stdout=log, stderr=subprocess.STDOUT, timeout=1800).returncode
        return name, code == 0 and target.exists(), round(time.time() - started)

    with concurrent.futures.ThreadPoolExecutor(len(names)) as pool:
        for name, ok, seconds in pool.map(one, names):
            print(f'ring {name}: {"ok" if ok else "FAILED"} {seconds}s', flush=True)


def cmd_prepare(args):
    sys.path.insert(0, str(REPO / 'tools/sky'))
    import prepare_sky_art
    (SKY / 'source').mkdir(parents=True, exist_ok=True)
    for raw in sorted((SKY / 'raw').glob('hh_ring_*.png')):
        pixels = prepare_sky_art.horizon_ring(raw)
        out = SKY / 'source' / raw.name
        Image.fromarray(np.clip(np.round(pixels), 0, 255).astype(np.uint8), 'RGBA').save(out)
        print('prepared', out)

    # A painted layer is multiplied by the keyframed cloud light in linear space. Remove that daylight
    # tint from the master once so the billows retain their painted relief at dusk and at night.
    with Image.open(SKY / 'raw/hh_ash_ceiling.png') as image:
        rgb = np.asarray(image.convert('RGB'), dtype=np.float32)
    rgb = prepare_sky_art.wrap_blend(rgb, 96)
    rgb = prepare_sky_art.wrap_blend(rgb.transpose(1, 0, 2), 96).transpose(1, 0, 2)
    red, green, blue = rgb.transpose(2, 0, 1)
    thin = np.clip((red - (green + blue) * 0.5 - 12) / 33, 0, 1)
    alpha = 244 - 135 * thin * np.clip((119 - red) / 30, 0, 1)
    # The dense, cooler soot absorbs more of the uplight than the incandescent edges.
    paint = 61 * (rgb / 61) ** 1.45 * [1.28, 0.87, 0.90]
    colour = paint / (np.asarray(CLOUD_MASTER_LIGHT) ** (1 / 2.2))
    rgba = np.dstack((colour, alpha)).clip(0, 255).round().astype(np.uint8)
    Image.fromarray(rgba).resize((1024, 1024), Image.Resampling.LANCZOS).save(SKY / 'source/hh_ash_ceiling.png')


# Codec and cooked folder per profile: desktop into the art delivery build.py installs (or --output ROOT's
# engine/rendering/sky), Android into the packager's overlay for worlds/hesper (lane HR).
SKY_PROFILES = {'desktop': ('bc7', None),
                'android': ('astc_4x4', REPO / 'assets_cooked/android/worlds/hesper/rendering/sky')}


def sky_folder(profile, output=None):
    if profile == 'android':
        return Path(output).resolve() if output else SKY_PROFILES['android'][1]
    return Path(output or SKY / 'work/cooked').resolve() / 'engine/rendering/sky'


def cmd_cook(args):
    codec = SKY_PROFILES[args.profile][0]
    folder = sky_folder(args.profile, args.output)
    cooker = REPO / 'build/game/openyamm_model_texture_cook'
    lines = []
    for source in sorted((SKY / 'source').glob('*.png')):
        target = folder / f'{source.stem}.oytex'
        target.parent.mkdir(parents=True, exist_ok=True)
        mips = '0' if source.stem.startswith('hh_ring_') else '1'
        lines.append('\t'.join((str(source), str(target), codec, 'linear', '0', mips, '8192', '0',
                                hashlib.sha256(source.read_bytes()).hexdigest()[:16], 'model')) + '\n')
    jobs = SKY / 'work' / f'jobs_{args.profile}.tsv'
    jobs.parent.mkdir(parents=True, exist_ok=True)
    jobs.write_text(''.join(lines))
    result = subprocess.run([str(cooker), str(jobs)], text=True, capture_output=True, check=True)
    print(result.stdout.strip(), result.stderr.strip())


def cmd_verify(args):
    """Every source has a cooked file of the current source in the profile's folder, and nothing else is there."""
    sys.path.insert(0, str(REPO / 'tools'))
    from cook_surface_textures import header_source_hash
    folder = (REPO / 'assets_dev/worlds/hesper/rendering/sky' if args.profile == 'desktop' and not args.output
              else sky_folder(args.profile, args.output))
    sources = {source.stem: source for source in sorted((SKY / 'source').glob('*.png'))}
    problems = []
    for stem, source in sources.items():
        target = folder / f'{stem}.oytex'
        if not target.is_file():
            problems.append(f'missing {target}')
        elif header_source_hash(target) != int(hashlib.sha256(source.read_bytes()).hexdigest()[:16], 16):
            problems.append(f'stale {target}')
    problems += [f'orphaned {path}' for path in sorted(folder.glob('*.oytex')) if path.stem not in sources]
    for problem in problems:
        print(problem)
    print(f'{args.profile}: {len(sources)} Hesper sky textures, {len(problems)} problems')
    sys.exit(1 if problems else 0)


# ------------------------------------------------------------------------------------------------ presets

def key(time_, zenith, horizon, fog, sun_glow, sun_glow_strength, sun_disc, sun_vis, cloud_lit, cloud_shadow,
        ambient, stars, haze=None, glow_exp=5.0, horizon_exp=3.4):
    entry = {'time': time_, 'zenith': zenith, 'horizon': horizon, 'horizon_exponent': horizon_exp, 'fog': fog,
             'sun_glow': sun_glow, 'sun_glow_exponent': glow_exp, 'sun_glow_strength': sun_glow_strength,
             'sun_disc': sun_disc, 'sun_disc_visibility': sun_vis, 'cloud_lit': cloud_lit,
             'cloud_shadow': cloud_shadow, 'ambient_tint': ambient,
             'water_sun': [round(min(1.0, c * 0.9), 3) for c in sun_glow],
             'water_sky': [round(c * 0.8, 3) for c in horizon], 'stars': stars, 'moon_visibility': 0.0}
    if haze is not None:
        entry['aerial_haze'] = haze
    return entry


def blend(a, b, t):
    return [round(x * (1 - t) + y * t, 4) for x, y in zip(a, b)]


def day_cycle(night, day, dusk, scalars):
    """Keys from a night look, a day look and a dawn/dusk accent (horizon and glow), at base's times.
    Each look is a dict of the colour keys; scalars per phase: (sun_vis, glow_strength, stars, haze)."""
    phases = [('02:00', 'night', 0.0), ('05:00', 'dusk', 0.94), ('06:30', 'dusk', 0.98), ('12:00', 'day', 1.0),
              ('19:00', 'day', 1.0), ('20:00', 'dusk', 0.65), ('21:15', 'dusk', 0.35), ('22:00', 'night', 0.0)]
    keys = []
    for time_, phase, t in phases:
        look = {k: blend(night[k], day[k], t) for k in day}
        if phase == 'dusk':
            for k, v in dusk.items():
                look[k] = blend(look[k], v, 1 - abs(t - 0.6))
        sun_vis, glow, stars, haze = scalars[phase]
        keys.append(key(time_, look['zenith'], look['horizon'], look['fog'], look['sun_glow'], glow,
                        look['sun_disc'], sun_vis, look['cloud_lit'], look['cloud_shadow'], look['ambient'], stars,
                        haze))
    return keys


# The cleansed planet (o06, s3; both maps after End the Brood): one look, each map with its own sun.
CLEANSED_LOOK = dict(
    night=dict(zenith=[0.004, 0.002, 0.014], horizon=[0.04, 0.016, 0.04], fog=[0.022, 0.012, 0.03],
               sun_glow=[0.7, 0.3, 0.12], sun_disc=[1.0, 0.6, 0.3], cloud_lit=[0.05, 0.02, 0.045],
               cloud_shadow=[0.010, 0.005, 0.020], ambient=[0.85, 0.78, 0.98]),
    day=dict(zenith=[0.024, 0.006, 0.060], horizon=[0.42, 0.11, 0.030], fog=[0.06, 0.026, 0.060],
             sun_glow=[0.95, 0.30, 0.05], sun_disc=[0.9, 0.42, 0.14], cloud_lit=[0.32, 0.075, 0.060],
             cloud_shadow=[0.020, 0.008, 0.050], ambient=[1.0, 0.84, 0.86]),
    dusk=dict(horizon=[0.50, 0.13, 0.032], cloud_lit=[0.36, 0.08, 0.06]),
    scalars={'night': (0.0, 0.0, 1.0, 0.6), 'dusk': (0.60, 0.40, 0.45, 0.55), 'day': (0.58, 0.36, 0.35, 0.5)})


def presets():
    out = {}
    # The ash is grey. The ceiling is oxidised red, with a narrow warm band just over the land.
    out['hh_cinder'] = {
        'inherits': 'base',
        'keys': day_cycle(
            night=dict(zenith=[0.004, 0.001, 0.003], horizon=[0.034, 0.0058, 0.0051], fog=[0.027, 0.006, 0.006],
                       sun_glow=[0.14, 0.012, 0.006], sun_disc=[1.65, 0.12, 0.075], cloud_lit=[0.0264, 0.0037, 0.0048],
                       cloud_shadow=[0.012, 0.003, 0.007], ambient=[0.66, 0.36, 0.53]),
            day=dict(zenith=[0.016, 0.0018, 0.0045], horizon=[0.0914, 0.0101, 0.0088], fog=[0.074, 0.013, 0.011],
                     sun_glow=[0.40, 0.056, 0.017], sun_disc=[1.65, 0.15, 0.075], cloud_lit=[0.256, 0.0398, 0.0387],
                     cloud_shadow=[0.018, 0.004, 0.010], ambient=[1.08, 0.30, 0.58]),
            dusk=dict(horizon=[0.0887, 0.0094, 0.0080], cloud_lit=[0.248, 0.0360, 0.0350]),
            scalars={'night': (0, 0, 1, 0.64), 'dusk': (0.43, 0.085, 0, 0.64), 'day': (0.43, 0.09, 0, 0.64)}),
        # The horizon uses the night weight. The opaque ash ceiling hides the stars.
        'stars': {'brightness': 0},
        'sun_disc_degrees': 5.1,
        'horizon_ring': {'texture': 'worlds/hesper/rendering/sky/hh_ring_cinder', 'opacity': 0.92, 'height': 0.32},
        'clouds': [
            {'texture': 'clouds_storm', 'scale': 0.16, 'speed': 0.0012, 'direction_deg': 255, 'coverage': 0.59,
             'softness': 0.42, 'opacity': 0.48, 'curvature': 0.19},
            {'texture': 'worlds/hesper/rendering/sky/hh_ash_ceiling', 'mode': 'color',
             'scale': 0.195, 'speed': 0.0007, 'direction_deg': 246, 'opacity': 0.95, 'curvature': 0.15}],
    }
    # Spore haze catches muted violet in the shadow and a weak sulphurous light around the sun.
    out['hh_creep'] = {
        'inherits': 'base',
        'keys': day_cycle(
            night=dict(zenith=[0.005, 0.001, 0.005], horizon=[0.030, 0.006, 0.016], fog=[0.021, 0.005, 0.012],
                       sun_glow=[0.19, 0.08, 0.022], sun_disc=[0.75, 0.36, 0.13], cloud_lit=[0.033, 0.006, 0.019],
                       cloud_shadow=[0.011, 0.002, 0.010], ambient=[0.66, 0.40, 0.68]),
            day=dict(zenith=[0.030, 0.004, 0.032], horizon=[0.14, 0.024, 0.063], fog=[0.073, 0.012, 0.037],
                     sun_glow=[0.75, 0.25, 0.055], sun_disc=[1.3, 0.62, 0.16], cloud_lit=[0.205, 0.036, 0.143],
                     cloud_shadow=[0.023, 0.003, 0.038], ambient=[0.81, 0.48, 0.83]),
            dusk=dict(horizon=[0.14, 0.024, 0.055]),
            scalars={'night': (0, 0, 0, 0.76), 'dusk': (0.39, 0.17, 0, 0.76), 'day': (0.40, 0.18, 0, 0.76)}),
        'sun_disc_degrees': 3.1,
        'horizon_ring': {'texture': 'worlds/hesper/rendering/sky/hh_ring_creep', 'opacity': 0.9, 'height': 0.22},
        'clouds': [{'texture': 'clouds_stratus', 'scale': 0.15, 'speed': 0.0009, 'direction_deg': 20,
                    'coverage': 0.72, 'softness': 0.32, 'opacity': 0.70, 'curvature': 0.15},
                   {'texture': 'worlds/hesper/rendering/sky/hh_ash_ceiling', 'mode': 'color',
                    'scale': 0.14, 'speed': 0.0005, 'direction_deg': 25, 'opacity': 0.72, 'curvature': 0.23}],
    }
    for entry in out['hh_creep']['keys']:
        entry['sun_glow_exponent'] = 42
    out['hh_brim'] = {
        'inherits': 'base', 'storm': True,
        'keys': day_cycle(
            night=dict(zenith=[0.004, 0.001, 0.006], horizon=[0.036, 0.008, 0.012], fog=[0.024, 0.006, 0.009],
                       sun_glow=[0.15, 0.07, 0.017], sun_disc=[1.3, 0.30, 0.10], cloud_lit=[0.039, 0.009, 0.012],
                       cloud_shadow=[0.014, 0.002, 0.011], ambient=[0.69, 0.39, 0.65]),
            day=dict(zenith=[0.014, 0.003, 0.013], horizon=[0.12, 0.066, 0.012], fog=[0.052, 0.016, 0.019],
                     sun_glow=[0.80, 0.55, 0.061], sun_disc=[1.5, 0.7, 0.1], cloud_lit=[0.15, 0.11, 0.015],
                     cloud_shadow=[0.014, 0.002, 0.018], ambient=[0.80, 0.49, 0.73]),
            dusk=dict(horizon=[0.12, 0.064, 0.014]),
            scalars={'night': (0, 0, 0, 0.68), 'dusk': (0.34, 0.16, 0, 0.68), 'day': (0.36, 0.17, 0, 0.68)}),
        'sun_disc_degrees': 3.7,
        'horizon_ring': {'texture': 'worlds/hesper/rendering/sky/hh_ring_brim', 'opacity': 0.95, 'height': 0.32},
        'clouds': [
            {'texture': 'clouds_storm', 'scale': 0.20, 'speed': 0.0022, 'direction_deg': 60, 'coverage': 0.63,
             'softness': 0.25, 'opacity': 0.93, 'curvature': 0.18},
            {'texture': 'worlds/hesper/rendering/sky/hh_ash_ceiling', 'mode': 'color',
             'scale': 0.17, 'speed': 0.0014, 'direction_deg': 74, 'opacity': 0.76, 'curvature': 0.14}],
    }
    for entry in out['hh_brim']['keys']:
        entry['horizon_exponent'] = 8
        entry['sun_glow_exponent'] = 50
    # The Crown: a black eclipsed sun with an ember corona, crimson clouds, heavy fog. The opaque disc occludes the bright corona.
    out['hh_crown'] = {
        'inherits': 'base',
        'keys': day_cycle(
            night=dict(zenith=[0.003, 0.001, 0.001], horizon=[0.06, 0.008, 0.006], fog=[0.04, 0.008, 0.006],
                       sun_glow=[1.0, 0.18, 0.04], sun_disc=[0.03, 0.006, 0.004], cloud_lit=[0.08, 0.01, 0.008],
                       cloud_shadow=[0.02, 0.003, 0.003], ambient=[0.9, 0.6, 0.58]),
            day=dict(zenith=[0.015, 0.002, 0.006], horizon=[0.105, 0.013, 0.012], fog=[0.065, 0.011, 0.009],
                     sun_glow=[1.5, 0.20, 0.027], sun_disc=[0.03, 0.006, 0.004], cloud_lit=[0.24, 0.028, 0.035],
                     cloud_shadow=[0.04, 0.006, 0.006], ambient=[1.0, 0.62, 0.56]),
            dusk=dict(horizon=[0.108, 0.014, 0.012]),
            scalars={'night': (0, 0, 0, 0.70), 'dusk': (1, 0.65, 0, 0.70), 'day': (1, 0.70, 0, 0.70)}),
        'sun_disc_degrees': 5.6,
        'eclipse': True,
        'horizon_ring': {'texture': 'worlds/hesper/rendering/sky/hh_ring_crown', 'opacity': 1.0, 'height': 0.22},
        'clouds': [
            {'texture': 'worlds/hesper/rendering/sky/hh_ash_ceiling', 'mode': 'color',
             'scale': 0.23, 'speed': 0.0009, 'direction_deg': 90, 'opacity': 0.46, 'curvature': 0.14}],
    }
    for entry in out['hh_crown']['keys']:
        entry['sun_glow_exponent'] = 160
    # Cinder Reach cleansed (concept o06): a long amber-to-violet dusk, the overcast torn open, the first stars.
    out['hh_cinder_cleansed'] = {
        'inherits': 'base',
        'keys': day_cycle(**CLEANSED_LOOK),
        'sun_disc_degrees': 2.0,
        'horizon_ring': {'texture': 'worlds/hesper/rendering/sky/hh_ring_cleansed', 'opacity': 0.8, 'height': 0.15},
        'stars': {'texture': 'night_sky', 'density': 0.7, 'brightness': 1.2, 'pole_elevation_deg': 55},
        'clouds': [
            {'texture': 'clouds_cirrus', 'scale': 0.07, 'speed': 0.0012, 'direction_deg': 260, 'coverage': 0.35,
             'softness': 0.45, 'opacity': 0.7, 'curvature': 0.1},
            {'texture': 'clouds_stratus', 'scale': 0.09, 'speed': 0.0014, 'direction_deg': 255, 'coverage': 0.4,
             'softness': 0.55, 'opacity': 0.75, 'curvature': 0.16}],
    }
    for entry in out['hh_cinder_cleansed']['keys']:
        entry['horizon_exponent'] = 8
        entry['sun_glow_exponent'] = 42
    out.update(vharakesh_presets())
    for name, preset in out.items():
        sun = (VHAR_AZIMUTH, VHAR_ELEVATION) if name in VHARAKESH else (SUN_AZIMUTH, SUN_ELEVATION)
        preset['sun_direction'] = sun_direction(*sun)
    return out


def sun_direction(azimuth, elevation):
    azimuth, elevation = math.radians(azimuth), math.radians(elevation)
    return [round(v, 6) for v in (math.cos(elevation) * math.cos(azimuth), math.cos(elevation) * math.sin(azimuth),
                                  math.sin(elevation))]


VHARAKESH = ['hh_vhar_storm', 'hh_vhar_storm_indoor', 'hh_crown_eclipse', 'hh_vhar_cleansed']
# The storm seen through a dungeon's open roof (D10's Storm Crown, painting d10_d): the same sky much darker, because
# indoors it fills the upper half of the view (mean luma 55 against the painting's 23). The eclipse glow is kept.
INDOOR_STORM_SCALE = 0.4


def vharakesh_presets():
    """Map 2's three sky stages (concept/map2/art s1-s3)."""
    out = {}
    # s1: a permanent purple-black storm, its cloud bellies lit from below by the lava, a red glow along the horizon,
    # the black eclipsed sun with a thin ember corona over the Crown. The disc stays at night (the black sun never sets).
    out['hh_vhar_storm'] = {
        'inherits': 'base', 'storm': True,
        'keys': day_cycle(
            # Lane V-O look pass (2026-11-26, the orchestrator): the paintings' storm is red-orange cloud lit from
            # below with an ember glow at the horizon, not purple-maroon; the ambient lost its blue (structures read
            # lilac under it). Was: day zenith [0.008, 0.0015, 0.020], horizon [0.15, 0.022, 0.026], cloud_lit
            # [0.10, 0.012, 0.030], ambient [0.86, 0.40, 0.78].
            night=dict(zenith=[0.004, 0.0008, 0.003], horizon=[0.06, 0.008, 0.008], fog=[0.02, 0.004, 0.005],
                       sun_glow=[0.9, 0.12, 0.02], sun_disc=[0.01, 0.002, 0.003],
                       cloud_lit=[0.07, 0.008, 0.010], cloud_shadow=[0.005, 0.0012, 0.0016], ambient=[0.62, 0.29, 0.20]),
            # Lane V-O2 round 7: the sky measured twice the paintings' brightness and brown (green near half the
            # red); the paintings' storm is near-black purple with red-lit bellies (top quarter about [63, 22, 31]).
            # Was: day zenith [0.012, 0.0025, 0.004], horizon [0.26, 0.055, 0.012], fog [0.045, 0.012, 0.008],
            # cloud_lit [0.17, 0.036, 0.010], cloud_shadow [0.010, 0.0025, 0.003].
            day=dict(zenith=[0.010, 0.0015, 0.009], horizon=[0.09, 0.010, 0.012], fog=[0.03, 0.005, 0.007],
                     sun_glow=[1.6, 0.24, 0.03], sun_disc=[0.01, 0.002, 0.003],
                     cloud_lit=[0.14, 0.014, 0.018], cloud_shadow=[0.005, 0.0008, 0.004], ambient=[0.78, 0.36, 0.24]),
            dusk=dict(horizon=[0.12, 0.014, 0.012]),   # V-O2 round 7 (was [0.28, 0.06, 0.012])
            scalars={'night': (1, 0.34, 0, 0.5), 'dusk': (1, 0.6, 0, 0.5), 'day': (1, 0.65, 0, 0.5)}),
        'sun_disc_degrees': 4.6,
        'eclipse': True,
        'horizon_ring': {'texture': 'worlds/hesper/rendering/sky/hh_ring_brim', 'opacity': 0.95, 'height': 0.30},
        'clouds': [
            {'texture': 'clouds_storm', 'scale': 0.19, 'speed': 0.0026, 'direction_deg': 226, 'coverage': 0.56,
             'softness': 0.24, 'opacity': 0.88, 'curvature': 0.18},
            {'texture': 'worlds/hesper/rendering/sky/hh_ash_ceiling', 'mode': 'color',
             'scale': 0.17, 'speed': 0.0015, 'direction_deg': 236, 'opacity': 0.12, 'curvature': 0.14}],   # V-O2: 0.30
    }
    for entry in out['hh_vhar_storm']['keys']:
        entry['horizon_exponent'] = 7
        entry['sun_glow_exponent'] = 220
    indoor = {**out['hh_vhar_storm'], 'keys': [dict(entry) for entry in out['hh_vhar_storm']['keys']]}
    for entry in indoor['keys']:
        for name in ('zenith', 'horizon', 'fog', 'cloud_lit', 'cloud_shadow', 'water_sky'):
            entry[name] = [round(c * INDOOR_STORM_SCALE, 5) for c in entry[name]]
    indoor['clouds'] = [dict(layer) for layer in out['hh_vhar_storm']['clouds']]
    indoor['clouds'][1]['opacity'] = 0.6
    out['hh_vhar_storm_indoor'] = indoor
    # s2: the storm gone, a deep red sky with thin dark streaks, the black sun larger in its full ember corona.
    out['hh_crown_eclipse'] = {
        'inherits': 'base',
        # Judged against s2 side by side (output/hesper_hive/V-T/ecl-final.jpg): crimson with almost no green in the
        # sky (green made it orange-brown), a dark red zenith, a tight bright ember ring rather than a wide halo.
        'keys': day_cycle(
            night=dict(zenith=[0.005, 0.0002, 0.0008], horizon=[0.135, 0.0035, 0.0032], fog=[0.03, 0.0014, 0.0021],
                       sun_glow=[1.4, 0.12, 0.015], sun_disc=[0.01, 0.002, 0.002],
                       cloud_lit=[0.04, 0.005, 0.004], cloud_shadow=[0.006, 0.001, 0.0015], ambient=[0.9, 0.38, 0.43]),
            day=dict(zenith=[0.012, 0.0001, 0.0012], horizon=[0.375, 0.0032, 0.0056], fog=[0.050, 0.001, 0.0028],
                     sun_glow=[2.8, 0.18, 0.02], sun_disc=[0.01, 0.002, 0.002],
                     cloud_lit=[0.05, 0.004, 0.005], cloud_shadow=[0.008, 0.0008, 0.0015], ambient=[1.0, 0.40, 0.39]),
            dusk=dict(horizon=[0.42, 0.0042, 0.0056]),
            scalars={'night': (1, 0.5, 0, 0.5), 'dusk': (1, 0.8, 0, 0.5), 'day': (1, 0.8, 0, 0.5)}),
        'sun_disc_degrees': 6.8,
        'eclipse': True,
        'horizon_ring': {'texture': 'worlds/hesper/rendering/sky/hh_ring_crown', 'opacity': 0.9, 'height': 0.20},
        'clouds': [
            {'texture': 'clouds_stratus', 'scale': 0.10, 'speed': 0.0011, 'direction_deg': 236, 'coverage': 0.40,
             'softness': 0.30, 'opacity': 0.6, 'curvature': 0.14}],
    }
    for entry in out['hh_crown_eclipse']['keys']:
        entry['horizon_exponent'] = 7
        entry['sun_glow_exponent'] = 200
    # s3 and the finale (o06): a violet dusk sky torn open, orange-lit cloud streaks, an amber band over the Crown,
    # the first stars. The black sun is gone: a small low amber sun.
    out['hh_vhar_cleansed'] = {
        'inherits': 'base',
        'keys': day_cycle(**CLEANSED_LOOK),
        'sun_disc_degrees': 2.0,
        'horizon_ring': {'texture': 'worlds/hesper/rendering/sky/hh_ring_cleansed', 'opacity': 0.8, 'height': 0.15},
        'stars': {'texture': 'night_sky', 'density': 0.7, 'brightness': 1.2, 'pole_elevation_deg': 55},
        'clouds': [
            {'texture': 'clouds_cirrus', 'scale': 0.07, 'speed': 0.0012, 'direction_deg': 226, 'coverage': 0.35,
             'softness': 0.45, 'opacity': 0.7, 'curvature': 0.1},
            {'texture': 'clouds_stratus', 'scale': 0.09, 'speed': 0.0014, 'direction_deg': 236, 'coverage': 0.4,
             'softness': 0.55, 'opacity': 0.75, 'curvature': 0.16}],
    }
    for entry in out['hh_vhar_cleansed']['keys']:
        entry['horizon_exponent'] = 8
        entry['sun_glow_exponent'] = 42
    return out


def cmd_write(args):
    data = {
        'version': 1,
        'aliases': {name: name for name in presets()},
        'presets': presets(),
        'themes': {'hh_cinder': {'preset': 'hh_cinder', 'stars': 0, 'rim_glow': {
            'direction_deg': 310, 'width_deg': 153, 'height_deg': 8, 'below_deg': 1.5,
            'color': [0.58, 0.245, 0.03], 'day': 0.34, 'night': 0.018}},
                   'hh_cinder_cleansed': {'preset': 'hh_cinder_cleansed'},
                   # Vharakesh (map 2): each theme pins its stage's preset; the map rule below picks the stage.
                   'hh_vhar_storm': {'preset': 'hh_vhar_storm', 'stars': 0},
                   'hh_vhar_storm_indoor': {'preset': 'hh_vhar_storm_indoor', 'stars': 0},
                   'hh_crown_eclipse': {'preset': 'hh_crown_eclipse', 'stars': 0},
                   'hh_vhar_cleansed': {'preset': 'hh_vhar_cleansed'}},
        'maps': {'hh_cinder.odm': {'theme': 'hh_cinder',
                                  'when_qbit': [{'qbit': 120060, 'theme': 'hh_cinder_cleansed'}]},
                 # Lane K9: Kreegfall (map 1) under Cinder's tuned sky (CALIBRATION r1).
                 'hh_kreegfall.odm': {'theme': 'hh_cinder',
                                      'when_qbit': [{'qbit': 120060, 'theme': 'hh_cinder_cleansed'}]}},
    }
    # Vharakesh and its open-sky dungeons: storm, then the eclipse after Ward III, then cleansed (the last
    # matching rule wins, so the cleansed rule comes last).
    for stem in VHAR_MAPS:
        # Open-sky dungeons see the storm through a roof: the darker indoor storm (the theme pins it over the
        # scene's sky_texture); eclipse and cleansed as outdoors.
        storm = 'hh_vhar_storm_indoor' if stem.endswith('.blv') else 'hh_vhar_storm'
        data['maps'][stem] = {'theme': storm,
                              'when_qbit': [{'qbit': WARD3_QBIT, 'theme': 'hh_crown_eclipse'},
                                            {'qbit': CLEANSED_QBIT, 'theme': 'hh_vhar_cleansed'}]}
    header = ('# Hesper sky presets, written by level_generation/projects/hesper_hive/art/tools/hh_sky.py write:\n'
              '# do not edit by hand. Installs as worlds/hesper/rendering/sky/sky.yml (a world adds aliases, presets,\n'
              '# themes and maps). Schema: level_generation/lighting/SKY_RENDERING.md. Colours linear RGB.\n')
    # Studio reads the alias names from the indented keys of the aliases block.
    aliases = {key: data.pop(key) for key in ('version', 'aliases')}
    (SKY / 'sky.yml').write_text(header + yaml.safe_dump(aliases, sort_keys=False)
                                + yaml.safe_dump(data, sort_keys=False, width=118, default_flow_style=None))
    print('wrote', SKY / 'sky.yml')


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    rings = sub.add_parser('rings')
    rings.add_argument('names', nargs='*')
    sub.add_parser('prepare')
    sub.add_parser('write')
    for name in ('cook', 'verify'):
        command = sub.add_parser(name)
        command.add_argument('--profile', choices=sorted(SKY_PROFILES), default='desktop')
        command.add_argument('--output')
    args = parser.parse_args()
    {'rings': cmd_rings, 'prepare': cmd_prepare, 'write': cmd_write, 'cook': cmd_cook,
     'verify': cmd_verify}[args.command](args)


if __name__ == '__main__':
    main()
