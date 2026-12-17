import json

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
for proj in ('rob_rat_claude', 'rob_bat_claude', 'rob_serpentfly_claude'):
    for sub in ('', 'tier_c/'):
        d = json.load(open(C + proj + '/references_hd/' + sub + 'outline_fit.json'))
        for v in d['views']:
            c = v.get('conform', {})
            print(proj, sub or 'A', v['view'], 'add', c.get('added_pct'), 'drop', c.get('dropped_pct'),
                  'codex_px', c.get('codex_region_px'), 'shift', c.get('warp', {}).get('max_shift_px'),
                  'largest_drop', c.get('largest_dropped', {}).get('band'), c.get('largest_dropped', {}).get('box'),
                  'flags', c.get('flags'), 'pre_iou', v.get('iou_pre') or c.get('iou_before'))
