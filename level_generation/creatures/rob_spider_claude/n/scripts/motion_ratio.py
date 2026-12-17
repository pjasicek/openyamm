"""Attack motion ratio against the MM9 median of non-bipeds (audit_mm678_20261111/score.py: mean of the ratios of
p90 reach, moving share and peak speed), plus the worst region excess over Standing per clip.
Args: <motion_audit json> [attack clip=Attack]"""
import json, sys
from pathlib import Path

AUD = Path(__file__).resolve().parents[3] / 'audit_mm678_20261111'
data = json.loads((AUD / 'table.json').read_text())
NOT_BIPED_MM9 = {'mm9_icky', 'mm9_lobberpod'}
rows = [r for r in data['models'].values() if r['mm9'] and r['body'] == 'other' and r['model'] not in NOT_BIPED_MM9
        and 'attack_melee' in r['combat'] and r['combat']['attack_melee']['clip'].lower() not in
        ('standing', 'fidget', 'walking')]
ref = {k: sorted(r['combat']['attack_melee'][k] for r in rows)[len(rows) // 2] for k in ('amp_p90', 'body_share', 'peak_speed')}
m = json.load(open(sys.argv[1]))
clip = sys.argv[2] if len(sys.argv) > 2 else 'Attack'
clips = m['clips']
a = clips[clip]['motion'] if 'motion' in clips[clip] else clips[clip]
vals = {k: a[k] for k in ref}
ratio = sum(vals[k] / ref[k] for k in ref) / 3
print('REF mm9 other n=%d' % len(rows), {k: round(v, 4) for k, v in ref.items()})
print('OURS', clip, {k: round(v, 4) for k, v in vals.items()}, 'RATIO %.3f' % ratio)
st = clips.get('Standing', {}).get('deform', {}) or clips.get('Standing', {}).get('regions', {})
for name, c in clips.items():
    reg = c.get('deform') or c.get('regions') or {}
    worst = None
    for rg, v in reg.items():
        share = v['bad_pct'] / 100 if isinstance(v, dict) else v
        base = st.get(rg, {}).get('bad_pct', 0) / 100 if isinstance(st.get(rg), dict) else 0
        ex = share - base
        if worst is None or ex > worst[1]:
            worst = (rg, ex)
    print('CLIP', name, 'worst region excess', worst and (worst[0], round(worst[1] * 100, 1)))
