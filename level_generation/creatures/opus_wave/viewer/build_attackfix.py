"""data_attackfix.js: motion before the repair (left) against the repaired one, installed 2026-12-24 (right) of the elf and the mercenary; page: index.html?set=attackfix"""
import copy, json, re
from pathlib import Path
H = Path(__file__).resolve().parent; text = (H / 'data_batch2.js').read_text()
roles = re.search(r'^export const ROLES = .*$', text, re.M)[0]; rows = json.loads(text[text.index('export const DATA = ') + 20:].rstrip().rstrip(';'))
FIX = {'mm7_m218': (.867, {'Attack': 1.5333}, 'Only the attack differs: a lunge with the spear straight at the victim.'), 'mm8_m656': (.60, {}, 'All movements differ except the dead pose: chop at the victim, looser walk, run and stand, new idle move.')}
OLD = {'mm7_m218': (.767, {'Attack': 1.4}), 'mm8_m656': (.63, {})}      # data_batch2.js follows actors.yml, so the old values stand here
out = []
for r in rows:
    if r['id'] not in FIX: continue
    impact, seconds, look = FIX[r['id']]; r['old'] = copy.deepcopy(r['new']); n = r['new']; m = r['id']
    r['old']['url'] = f'../../../../level_generation/creatures/{m}_opus/work/before_attack_install/source_{m}.glb'; r['old']['impact'] = {k: OLD[m][0] for k in n['impact']}; r['old']['seconds'].update(OLD[m][1])
    n['url'] = f'../../../../level_generation/creatures/{m}_opus/work/attack_fix/{m}.glb'; n['impact'] = {k: impact for k in n['impact']}; n['seconds'].update(seconds)
    r['look'] = 'Before the repair on the left, installed now on the right. ' + look; r['pictures'] = []; out.append(r)
(H / 'data_attackfix.js').write_text(roles + '\nexport const DATA = ' + json.dumps(out, indent=1) + ';\n'); print([(r['id'], r['old']['url'], r['new']['url']) for r in out])
