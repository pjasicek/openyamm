"""Compare motion_audit.py reports: per clip, the worst deformation region (bad %), deform total, fold %, amp_p90,
peak speed, accel_p99, hand inside %, loop pop, side by side. Usage: motion_compare.py <a.json> <b.json> [...]"""
import json, sys

reps = [(p.rsplit('/', 1)[-1].replace('.json', ''), json.load(open(p))) for p in sys.argv[1:]]
for clip in reps[0][1]['clips']:
    print(clip)
    for name, r in reps:
        c = r['clips'].get(clip)
        if not c:
            print(f'   {name:34s} -'); continue
        reg, v = max(c['deform'].items(), key=lambda kv: kv[1]['bad_pct'])
        print(f"   {name:34s} worst {reg:5s} {v['bad_pct']:5.1f}% total {c['deform_total_pct']:5.2f} "
              f"fold {c['fold_pct']:4.2f} amp90 {c['amp_p90']:.3f} speed {c['peak_speed']:.2f} "
              f"acc99 {c['accel_p99']:.1f} hand_in {c['hand_inside_pct']:.1f} pop {c.get('loop_pop') or 0:.3f}")
