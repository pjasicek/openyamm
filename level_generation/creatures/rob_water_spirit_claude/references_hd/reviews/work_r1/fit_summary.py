import json

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd'
for tier, folder in {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}.items():
    d = json.load(open(folder + '/outline_fit.json'))
    for v in d['views']:
        c = v.get('conform', {})
        bands = ' '.join(f"{k}:{b['out_px']}/{b['in_px']}" for k, b in v['bands'].items())
        print(tier, v['view'], 'iou', v['iou'], 'full', v['iou_full'], '|', bands)
        print('   flags:', c.get('flags'), 'warp max', c.get('warp', {}).get('max_shift_px'),
              'fill', c.get('fill_px'), 'codex_region_px', c.get('codex_region_px'))
