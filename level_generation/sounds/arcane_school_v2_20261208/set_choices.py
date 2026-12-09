#!/usr/bin/env python3
"""Write the layer choices (by role, from the measurements in review/takes.txt) into picks.yml as `choice:` with a
`listening:` reason, the tool's own override (both survive the tool's reprocessing). A job left out keeps the tool's
automatic pick. Rerun the tool's `process` afterwards to refresh picks.yml's `picked`.

    python3 -I level_generation/sounds/arcane_school_v2_20261208/set_choices.py
"""
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent

CHOICES = {
    'fam_crystal_chord': ('v1.wav', 'measured: the richest chord (low-mid and mid partials, widest, longest ring); v2 '
                                    'and v3 are one mid partial each'),
    'fam_bowed_swell': ('v1.wav', 'measured: swells to its loudest at 1.0 s (a real crescendo), low-mid body'),
    'fam_glass_burst': ('v2.wav', 'measured: no clipped samples in the download, wider than v3'),
    'fw_body': ('v1.wav', 'measured: the broadest spectrum (body, mids and the glassy top), no clipping; the mix '
                          'adds the sub'),
    'mk_body': ('v3.wav', 'measured: the tonal one (a ringing chime, not only sizzle)'),
    'rv_cast': ('v3.wav', 'measured: one throw, tonal whistle, least clipping of the two tonal takes'),
    'am_launch': ('v2.wav', 'measured: a low pulse and a mid zip in 0.48 s'),
    'am_impact': ('v1.wav', 'measured: the crisp mid snap with low body and almost no clipping'),
    'wr_place': ('v1.wav', 'measured: the rising crystal tones (tonal); the mix adds the stone thump and the hum'),
    'wr_detonate': ('v1.wav', 'measured: the whine then the blast at 0.38 s as asked, more mids than v2/v3'),
    'pd_body': ('v1.wav', 'measured: tonal drone with mids and presence, builds to 0.18 s'),
    'cg_cast': ('v3.wav', 'measured: balanced clangs (low, low-mid and mid), no clipping'),
    'cg_break': ('v1.wav', 'measured: the loudest break; the mix adds the low crack and the chord'),
    'ms2_torrent': ('v2.wav', 'measured: the longest even wall with the most low-mid body; v4 is layered under it'),
    'ms2_tear': ('v3.wav', 'measured: the loudest rip, at 0.1-0.35 s; v1 is the second rip in the mix'),
    'ms2_growl': ('v3.wav', 'measured: the densest growl (crest 9 dB) with some mids'),
    'ms2_attack': ('v3.wav', 'measured: the hardest hit (punch -7.9 dBFS)'),
    'ms_body': ('v2.wav', 'measured: hits at once (0.14 s) with a heavy body; the mix adds the swirl and the top'),
    'ar_cast': ('v3.wav', 'measured: the singing tonal take (tonality 0.85) with low body'),
    'ts_impact': ('v2.wav', 'measured: one hit, the heaviest punch, no clipping (v1 is out of phase, two hits)'),
    'ts_cast_whole': ('v2.wav', 'measured: the most tonal and mid of the three, used after its hit as a middle '
                                'layer'),
    'ts_drain': ('v2.wav', 'measured: one continuous descending tone (v1 and v3 pulse)'),
    'ts_loop': ('v2.wav', 'measured: v1 has more side than mid (phasey on one speaker), v2 is centred'),
    'ts_tick': ('v3.wav', 'measured: the clunk with low-mid and mid (audible on small speakers); v1, a pure low '
                          'thump, is layered under it in the mix'),
    'ts_tick_final': ('v1.wav', 'measured: the heavy clunk with the most low-mid'),
    'ts_shatter': ('v2.wav', 'measured: one shatter at 0.10 s, the broadest top and longest ring of shards'),
    'ts_rushback': ('v3.wav', 'measured: the swell peaks soonest after its start (0.44 s), as the rush back'),
}


def main():
    path = HERE / 'picks.yml'
    text = path.read_text()
    header = ''.join(line + '\n' for line in text.split('\n') if line.startswith('#'))
    picks = yaml.safe_load(text)
    for job, (choice, reason) in CHOICES.items():
        files = [v['file'] for v in picks[job]['variants']]
        if choice not in files:
            raise SystemExit(f'{job}: no {choice}')
        picks[job] = {'choice': choice, **{k: v for k, v in picks[job].items() if k != 'choice'}}
        picks[job]['listening'] = reason
    path.write_text(header + yaml.safe_dump(picks, sort_keys=False, width=120))
    print(f'{len(CHOICES)} choices written')


if __name__ == '__main__':
    main()
