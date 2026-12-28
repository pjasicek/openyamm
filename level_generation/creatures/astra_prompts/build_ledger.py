#!/usr/bin/env python3
"""Writes ../HUMANOID_LEDGER.md: which MM6-MM8 characters of the rebuild are done, which are missing, with links to their documents, and all other creature models.

The list of characters and their state come from README.md here (edit the State column there, never the ledger); triangles, shadow
points and the walk check are read from the installed models. Run it after an install: python3 build_ledger.py
"""
import json, os, re, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent; CREATURES = HERE.parent; ROOT = CREATURES.parents[1]
SECTIONS = {'A': 'Do first', 'B': 'Good candidates', 'C': 'Little to gain', 'D': 'Human-shaped monsters', 'E': 'Poor fit'}
# Finished before the prompts were written, so without a row in README.md: stem, name, project, installed file.
FIRST = [('mm6_pfem', 'Peasant woman', 'mm6_pfem_astra', 'mm6_pfem'), ('mm6_gua', 'New Sorpigal guard', 'mm6_gua_astra', 'mm6_gua'),
         ('mm6_pman', 'Peasant man', 'mm6_pman_astra', 'mm6_pman_v2')]


def rows():
    game = None
    for line in (HERE / 'README.md').read_text().splitlines():
        if m := re.match(r'## (MM[678]) \(', line): game = m[1]
        cells = [c.strip() for c in line.strip('|').split(' | ')]
        if not game or len(cells) != 6: continue
        job = re.match(r'\[([A-E]\d+)\]\((\S+?)\) `(\w+)`', cells[0]); alias = re.match(r'`(\w+)`$', cells[0])
        if job: yield dict(game=game, job=job[1], prompt=job[2], stem=job[3], name=cells[1], today=cells[2], maps=int(cells[3]), placed=int(cells[4]), state=cells[5].strip('| '))
        elif alias: yield dict(game=game, job='-', prompt=None, stem=alias[1], name=cells[1], today=cells[2], maps=int(cells[3]), placed=int(cells[4]), state=cells[5].strip('| '))


def measure(row):
    path = next((p for g in ('mm6', 'mm7', 'mm8') if (p := ROOT / f'assets_source/worlds/{g}/models/{row.get("file", row["stem"])}.glb').exists()), None)
    row['levels'], row['walk'] = '?', '?'
    if not path: return row
    data = path.read_bytes(); j = json.loads(data[20:20 + struct.unpack('<I', data[12:16])[0]])
    best = []
    for node in j['nodes']:
        if 'mesh' not in node: continue
        extras = j['meshes'][node['mesh']].get('extras') or {}
        levels = [sum(j['accessors'][p['indices']]['count'] // 3 for p in j['meshes'][i]['primitives']) for i in [node['mesh']] + extras.get('openyamm_lods', [])]
        best = [a + b for a, b in zip(best, levels)] if len(best) == len(levels) else max(best, levels, key=sum)
    row['levels'] = ' / '.join(f'{n:,}' for n in best)
    lines = subprocess.run([sys.executable, str(CREATURES / 'claude_shared/gait_gate.py'), str(path)], capture_output=True, text=True).stdout.splitlines()
    clips = {m[1]: m[2].endswith('ok') for l in lines if (m := re.match(r'\S+\s+(\S+)\s+((?:walk|run) .*\S)', l))}
    used = [ok for clip, ok in clips.items() if clip in PLAYED.get(path.name, ())]
    row['walk'] = 'not measured' if not used else 'ok' if all(used) else 'over the limit'
    return row


def played():
    """The walk and run clips each model really plays, from every world's and layer's actors.yml."""
    out = {}
    for f in [*ROOT.glob('assets_dev/worlds/*/models/actors.yml'), *ROOT.glob('assets_dev/engine/layers/*/actors.yml')]:
        for r in yaml.load(f.read_text(), yaml.CSafeLoader)['actors']:
            motion = r.get('animation') or {}
            out.setdefault(Path(str(r.get('model', ''))).name, set()).update({(r.get('clips') or {}).get('walking'), motion.get('run'), motion.get('sprint')} - {None})
    return out


def link(text, path): return f'[{text}]({os.path.relpath(path, CREATURES)})'


def verdict(state):
    if state == 'reference': return 'used as the example'
    if re.search(r'accepted|much better', state): return 'accepted'
    return 'reviewed, committed' if 'committed' in state else 'not given yet'


PLAYED = played()
todo = [r for r in rows()]
for r in todo:
    folder = next((CREATURES / (r['stem'] + s) for s in ('_opus', '_astra') if (CREATURES / (r['stem'] + s) / 'README.md').exists()), None)
    r['project'] = folder if 'installed' in r['state'] else None; r['done'] = 'installed' in r['state']
    if folder and not r['done']: r['state'] += f' (started: {folder.name})'
for stem, name, project, file in FIRST:
    todo.append(dict(game='MM6', job='-', prompt=None, stem=stem, name=name, file=file, maps=0, placed=0, state='reference' if stem != 'mm6_pman' else 'installed', project=CREATURES / project, done=True, today=''))
with ThreadPoolExecutor(6) as pool: todo = list(pool.map(measure, todo))
done = [r for r in todo if r['done']]; missing = [r for r in todo if not r['done']]

out = ['# MM6–MM8 humanoids: what is rebuilt and what is missing', '',
       f'Written by `astra_prompts/build_ledger.py` on {date.today()} from the [job list](astra_prompts/README.md) and the installed models. Do not edit it here: change the',
       'State column of the job list and run the script again.', '', '## At a glance', '', '| Section | MM6 | MM7 | MM8 | Done | Missing |', '|---|---:|---:|---:|---:|---:|']
count = lambda rs: f"{sum(r['done'] for r in rs)} of {len(rs)}"
for s, title in SECTIONS.items():
    rs = [r for r in todo if r['job'][0] == s]
    out.append(f'| {s}. {title} | ' + ' | '.join(count([r for r in rs if r['game'] == g]) for g in ('MM6', 'MM7', 'MM8')) + f" | {sum(r['done'] for r in rs)} | {sum(not r['done'] for r in rs)} |")
rs = [r for r in todo if r['job'] == '-']
out.append('| Without an own job | ' + ' | '.join(count([r for r in rs if r['game'] == g]) if any(r['game'] == g for r in rs) else '-' for g in ('MM6', 'MM7', 'MM8')) + f" | {sum(r['done'] for r in rs)} | {sum(not r['done'] for r in rs)} |")
out.append('| **All** | ' + ' | '.join(f"**{count([r for r in todo if r['game'] == g])}**" for g in ('MM6', 'MM7', 'MM8')) + f' | **{len(done)}** | **{len(missing)}** |')
out += ['', 'Brief = the job description of one character. Project = its README; handoff = the state notes of the maker. Triangles are near / middle / far / farthest.',
        'Walk check = `claude_shared/gait_gate.py` on the walks and runs the game plays (sway and head bobbing; the limits are for people, so they say little about section E). Maps = random spawn lists, placed = set by hand.', '', '## Done', '']
for g in ('MM6', 'MM7', 'MM8'):
    out += [f'### {g}', '', '| Character | Model | Documents | Made by | Triangles | Walk check | User |', '|---|---|---|---|---|---|---|']
    for r in sorted((r for r in done if r['game'] == g), key=lambda r: (r['job'] == '-', r['job'])):
        p = r['project']; docs = ([link('brief ' + r['job'], HERE / r['prompt'])] if r['prompt'] else []) + ([link('project', p / 'README.md')] if p else [])
        if p and (p / 'HANDOFF.md').exists(): docs.append(link('handoff', p / 'HANDOFF.md'))
        out.append(f"| {r['name']} | `{r.get('file', r['stem'])}` | {', '.join(docs)} | {'Claude' if p and p.name.endswith('_opus') else 'Astra'} | {r['levels']} | {r['walk']} | {verdict(r['state'])} |")
    out.append('')
out += ['## Missing', '', 'In the order of the job list: the section first, then how often you meet the character.', '']
for s, title in SECTIONS.items():
    rs = sorted((r for r in missing if r['job'][0] == s), key=lambda r: -(r['placed'] + 10 * r['maps']))
    out += [f'### {s}. {title} ({len(rs)})', '']
    if not rs: out += ['Nothing missing.', '']; continue
    out += ['| Character | Game | Model | Brief | State | Today | Placed | Maps | Walk check |', '|---|---|---|---|---|---|---:|---:|---|']
    out += [f"| {r['name']} | {r['game']} | `{r['stem']}` | {link(r['job'], HERE / r['prompt'])} | {r['state']} | {r['today']} | {r['placed']} | {r['maps']} | {r['walk']} |" for r in rs] + ['']
rs = [r for r in missing if r['job'] == '-']
if rs: out += ['### Without an own job', ''] + [f"- {r['name']} (`{r['stem']}`, {r['game']}): {r['today'].replace('](mm', '](astra_prompts/mm')}" for r in rs] + ['']
# Every other creature model the three worlds play, straight from actors.yml: no brief yet.
known = {r.get('file', r['stem']) for r in todo}; others = {}
for g in ('mm6', 'mm7', 'mm8'):
    for r in yaml.load((ROOT / f'assets_dev/worlds/{g}/models/actors.yml').read_text(), yaml.CSafeLoader)['actors']:
        path = Path(r['model'])
        if path.stem not in known: others.setdefault((path.parts[1].upper(), path.stem), []).append(re.sub(r' [A-E]$', '', r['descriptor']))
out += [f'## Other creatures ({len(others)})', '', 'Not human-shaped: animals, insects, dragons, oozes, machines, elementals and the like. The user wants every creature hand-made in Blender in the end (2026-12-23);',
        'these have no brief yet, and the human clips and the limits of the walk check do not apply to them.', '', '| Creature (name in `actors.yml`) | Game | Model | Projects so far |', '|---|---|---|---|']
for (g, stem), names in sorted(others.items()):
    projects = sorted(d.name for d in CREATURES.glob(stem + '*') if (d / 'README.md').exists())
    out.append(f"| {', '.join(dict.fromkeys(names))} | {g} | `{stem}` | {', '.join(link(n, CREATURES / n / 'README.md') for n in projects) or '-'} |")
out.append('')
print(len(others), 'other creatures')
(CREATURES / 'HUMANOID_LEDGER.md').write_text('\n'.join(out))
print(len(done), 'done', len(missing), 'missing'); print('done over the limit:', [r['stem'] for r in done if r['walk'] != 'ok'], '| missing over the limit:', sum(r['walk'] == 'over the limit' for r in missing)); print('no model file:', [r['stem'] for r in todo if r['levels'] == '?'])
