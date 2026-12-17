"""L6 head route: requests/retexture_head_<t>.json and work/head_submit.sh per family (the Soldier's pattern), never
overwriting an existing file. The masters folder requests/head_masters_<t>/ is filled later from L1's head masters
(01_front, 02_back, 03_left, 04_right; RGB zeroed under alpha 0 before upload). Usage: write_requests.py"""
import json
from pathlib import Path

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
FAMILIES = {'servant': ('a', '67189d5cb3c743fdbbd677aed32b466a'), 'devotee': ('a', '2b5b383759b74adc9942cbf2a99ecf87'),
            'prophet': ('a', 'c8653e63de0a47fdbc5429ed100811ae'),
            'recruit': ('a b c', '76fda30d7d5c485abd574a6b70efa60c'),
            'crossbowman': ('a b c', 'bda5969569514413a3834b423d6eed3e')}
SUBMIT = '''#!/usr/bin/env bash
# rob_{f}: submit the head retextures ({tiers}) once each (10 credits each), then poll each to the end and download.
# Never resubmits: a job already in creature_3d_progress.json is only polled. Needs requests/head_masters_<t>/ (from
# L1's head masters, RGB zeroed under alpha 0) and texturing/uv_head1_body_upload.glb (l6_head_layout.sh).
# Afterwards: l6_head_paint.sh {f} <t> per tier, then the build (rise_of_baa/scripts/l6_build.sh).
M=/home/pjasicek/github/OpenYAMM/tools/run_creature_meshy.sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_{f}_claude
A="--project $P --token {token}"
for t in {tiers}; do
    job=retexture_head_${{t}}_v1
    for v in 01_front 02_back 03_left 04_right; do
        [ -f $P/requests/head_masters_$t/$v.png ] || {{ echo "$job: requests/head_masters_$t/$v.png missing"; exit 1; }}
    done
    [ -f $P/texturing/uv_head1_body_upload.glb ] || {{ echo "no head upload"; exit 1; }}
done
for t in {tiers}; do
    job=retexture_head_${{t}}_v1
    if grep -q "\\"$job\\"" $P/creature_3d_progress.json; then
        echo "$job already recorded: poll only"
    else
        $M $A submit --job $job --kind retexture --request requests/retexture_head_$t.json --credits 10 2>&1 | tail -2 | cut -c1-300
    fi
done
for t in {tiers}; do
    job=retexture_head_${{t}}_v1
    OUT=$P/work/poll_head_$t.txt
    for i in $(seq 1 60); do
        $M $A poll --job $job --wait-seconds 40 2>&1 | tail -1 > $OUT
        if grep -q -E '"(SUCCEEDED|FAILED|CANCELED|EXPIRED)"' $OUT; then
            break
        fi
    done
    echo "$job: $(cut -c1-200 $OUT)"
    if grep -q SUCCEEDED $OUT; then
        $M $A download --job $job 2>&1 | tail -1 | cut -c1-200
    fi
done
'''
for f, (tiers, token) in FAMILIES.items():
    P = C / f'rob_{f}_claude'
    for t in tiers.split():
        out = P / 'requests' / f'retexture_head_{t}.json'
        req = {'model_url': '@file:texturing/uv_head1_body_upload.glb',
               'multiview_image_urls': [f'@file:requests/head_masters_{t}/01_front.png',
                                        f'@file:requests/head_masters_{t}/03_left.png',
                                        f'@file:requests/head_masters_{t}/02_back.png',
                                        f'@file:requests/head_masters_{t}/04_right.png'],
               'ai_model': 'meshy-7', 'enable_original_uv': True, 'enable_pbr': True, 'texture_resolution': '4k',
               'target_formats': ['glb']}
        if out.exists():
            print('exists', out)
        else:
            out.write_text(json.dumps(req, indent=1) + '\n')
            print('WROTE', out)
    sh = P / 'work' / 'head_submit.sh'
    if sh.exists():
        print('exists', sh)
    else:
        sh.write_text(SUBMIT.format(f=f, tiers=tiers, token=token))
        print('WROTE', sh)
