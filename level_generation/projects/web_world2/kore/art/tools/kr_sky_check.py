#!/usr/bin/env python3
"""Offline check of a world sky.yml against the keys and ranges game/render/SkyPresets.cpp accepts (lane T).

The game's loader disables the whole Enhanced sky for every world on one bad key (`kind=sky_presets`), so a Kore
sky file is checked here before any game run; the run log is still read at the first run (T.md section 6).
  kr_sky_check.py [art/sky/sky.yml]
"""
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[6]
COLOURS = ('zenith', 'horizon', 'sun_glow', 'fog', 'sun_disc', 'cloud_lit', 'cloud_shadow', 'ambient_tint',
           'water_sun', 'water_sky')
SCALARS = ('horizon_exponent', 'sun_glow_exponent', 'sun_glow_strength', 'sun_disc_visibility', 'stars',
           'moon_visibility', 'aerial_haze')
PRESET = {'inherits', 'keys', 'sun_disc_degrees', 'moon_disc_degrees', 'moon_texture', 'moon_phase_offset',
          'below_horizon', 'fog_tint_sky_mix', 'horizon_ring', 'stars', 'orbit_ring', 'clouds', 'storm', 'draw_sky',
          'void', 'eclipse', 'sun_direction'}
THEME = {'preset', 'sky_tint', 'sun_tint', 'cloud_tint', 'saturation', 'haze', 'stars', 'rim_glow', 'void'}
RIM = {'direction_deg', 'width_deg', 'height_deg', 'below_deg', 'color', 'day', 'night'}
CLOUD = {'texture', 'mode', 'scale', 'speed', 'direction_deg', 'coverage', 'softness', 'opacity', 'curvature'}
RING = {'texture', 'opacity', 'height'}
STARS = {'texture', 'density', 'brightness', 'pole_elevation_deg'}


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'sky/sky.yml'
    data = yaml.safe_load(path.read_text())
    engine = yaml.safe_load((REPO / 'assets_dev/engine/rendering/sky/sky.yml').read_text())
    problems = []

    def keys(node, allowed, where):
        for key in node:
            if key not in allowed:
                problems.append(f'{where}: unknown key {key}')

    def rng(value, low, high, where):
        if not isinstance(value, (int, float)) or not low <= value <= high:
            problems.append(f'{where}: {value} not in [{low}, {high}]')

    if data.get('version') != engine.get('version'):
        problems.append('version differs from the engine library')
    keys(data, {'version', 'aliases', 'presets', 'themes', 'maps'}, 'top')
    presets = set(engine['presets']) | set(data.get('presets', {}))
    for section in ('aliases', 'presets', 'themes'):
        for name in data.get(section, {}):
            if name in engine.get(section, {}):
                problems.append(f'{section} {name} is defined already by the engine')
    for name, preset in data.get('presets', {}).items():
        where = f'presets.{name}'
        keys(preset, PRESET, where)
        if preset.get('inherits') and preset['inherits'] not in presets:
            problems.append(f'{where}: inherits unknown {preset["inherits"]}')
        for index, key in enumerate(preset.get('keys', [])):
            kw = f'{where}.keys[{index}]'
            keys(key, set(COLOURS) | set(SCALARS) | {'time'}, kw)
            hh, mm = str(key['time']).split(':')
            if not (0 <= int(hh) < 24 and 0 <= int(mm) < 60):
                problems.append(f'{kw}: bad time')
            for colour in COLOURS:
                if colour in key and (len(key[colour]) != 3 or any(not 0 <= v <= 4 for v in key[colour])):
                    problems.append(f'{kw}.{colour}: must be three values 0..4')
        for k, low, high in (('sun_disc_degrees', 0, 20), ('moon_disc_degrees', 0, 20), ('fog_tint_sky_mix', 0, 1)):
            if k in preset:
                rng(preset[k], low, high, f'{where}.{k}')
        if 'sun_direction' in preset and (len(preset['sun_direction']) != 3
                                          or any(not -1 <= v <= 1 for v in preset['sun_direction'])):
            problems.append(f'{where}.sun_direction: three values -1..1')
        if preset.get('below_horizon', 'fog') not in ('fog', 'sky', 'flat'):
            problems.append(f'{where}.below_horizon: fog, sky or flat')
        if 'horizon_ring' in preset:
            keys(preset['horizon_ring'], RING, f'{where}.horizon_ring')
        if 'stars' in preset:
            keys(preset['stars'], STARS, f'{where}.stars')
        clouds = preset.get('clouds')
        if clouds is not None:
            if not isinstance(clouds, list) or len(clouds) > 2:
                problems.append(f'{where}.clouds: a list of at most two')
            for index, layer in enumerate(clouds or []):
                keys(layer, CLOUD, f'{where}.clouds[{index}]')
                if 'texture' not in layer:
                    problems.append(f'{where}.clouds[{index}]: requires a texture')
                if layer.get('mode', 'density') not in ('color', 'density'):
                    problems.append(f'{where}.clouds[{index}].mode: color or density')
    for name, theme in data.get('themes', {}).items():
        where = f'themes.{name}'
        keys(theme, THEME, where)
        if theme.get('preset') and theme['preset'] not in presets:
            problems.append(f'{where}: pins unknown preset {theme["preset"]}')
        if 'rim_glow' in theme:
            keys(theme['rim_glow'], RIM, f'{where}.rim_glow')
        for k, low, high in (('saturation', 0, 2), ('haze', 0, 1), ('stars', 0, 2)):
            if k in theme:
                rng(theme[k], low, high, f'{where}.{k}')
    for alias, target in data.get('aliases', {}).items():
        if target not in presets:
            problems.append(f'aliases.{alias}: unknown preset {target}')
    print(f'{path}: {len(data.get("presets", {}))} presets, {len(data.get("themes", {}))} themes')
    for line in problems:
        print('PROBLEM', line)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
