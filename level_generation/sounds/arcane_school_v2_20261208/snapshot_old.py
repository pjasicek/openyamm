#!/usr/bin/env python3
"""Keep the v1 Arcane sounds as the game played them (IMA ADPCM 22 050 Hz mono, decoded to 16-bit PCM WAV so a
browser plays them) in old_installed/, for the old-vs-new review pairs and the measurements. Run once, before
install.py overwrites assets_dev/engine/audio; an existing snapshot is never replaced. Also keeps the engine's old
Magic Arrow pair (35magicarrow01/03), which Magic Arrow played before 47020/47021.

    python3 -I level_generation/sounds/arcane_school_v2_20261208/snapshot_old.py
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
AUDIO = REPO / 'assets_dev/engine/audio'
NAMES = ['arcane_force_wave', 'arcane_silence', 'arcane_mark', 'arcane_reaver_cast', 'arcane_reaver_impact',
         'arcane_missiles_charge', 'arcane_missile_launch', 'arcane_missile_impact', 'arcane_rune_place',
         'arcane_rune_detonate', 'arcane_power_draw', 'arcane_cage_cast', 'arcane_cage_break', 'arcane_mana_storm',
         'time_stop_cast', 'time_stop_loop', 'time_stop_tick', 'time_stop_tick_final', 'time_stop_end',
         '35magicarrow01', '35magicarrow03']


def main():
    target = HERE / 'old_installed'
    target.mkdir(exist_ok=True)
    for name in NAMES:
        out = target / f'{name}.wav'
        if out.exists():
            continue
        source = AUDIO / f'{name}.wav'
        codec = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                                'stream=codec_name,sample_rate', '-of', 'csv=p=0', str(source)],
                               capture_output=True, text=True, check=True).stdout.strip()
        if not name.startswith('35') and codec != 'adpcm_ima_wav,22050':
            raise SystemExit(f'{source} is {codec}, not the v1 install: snapshot it from git instead')
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(source), '-map_metadata', '-1', '-c:a', 'pcm_s16le',
                        '-fflags', '+bitexact', '-flags', '+bitexact', str(out)], check=True)
        print(f'kept {out.relative_to(REPO)} ({codec})')


if __name__ == '__main__':
    main()
