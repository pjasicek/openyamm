"""One-off: l6_facts.py and l6_row_fill.py learn the 1K head set (body and head texture sizes and texture-quality
lines, head retexture credits); a family without a head set gets the same facts and row as before."""
from pathlib import Path

S = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts')
p = S / 'l6_facts.py'
t = p.read_text()
old = """texq = (G / 'texq.log').read_text().splitlines()[0] if (G / 'texq.log').exists() else ''
mt = re.search(r'atlas ([\\d.]+)%.*islands (\\d+) \\(fragments ([\\d.]+)% .*stretch p90 ([\\d.]+)', texq)
"""
new = """texq_lines = (G / 'texq.log').read_text().splitlines() if (G / 'texq.log').exists() else []
texq = texq_lines[0] if texq_lines else ''
mt = re.search(r'atlas ([\\d.]+)%.*islands (\\d+) \\(fragments ([\\d.]+)% .*stretch p90 ([\\d.]+)', texq)
# the 1K head set (a second LOD0 primitive, <Mesh>Head_<T>): its first texture-quality line
head_line = next((x for x in texq_lines if re.search(r' \\S+Head_[A-C] \\d+px', x)), '')
mh = re.search(r'Head_[A-C] (\\d+)px: atlas ([\\d.]+)%.*islands (\\d+) \\(fragments ([\\d.]+)% .*stretch p90 ([\\d.]+)',
               head_line)
mb = re.search(r' (\\d+)px:', texq)
"""
assert t.count(old) == 1
t = t.replace(old, new)
old = """    jobs = sorted(set(re.findall(r'retexture_body_[a-c]_v\\d+', text)))
    credits = 10 * len(jobs)
"""
new = """    jobs = sorted(set(re.findall(r'retexture_body_[a-c]_v\\d+', text)))
    head_jobs = sorted(set(re.findall(r'retexture_head_[a-c]_v\\d+', text)))
    credits = 10 * (len(jobs) + len(head_jobs))
"""
assert t.count(old) == 1
t = t.replace(old, new)
old = "jobs = []\n"
new = "jobs = []\nhead_jobs = []\n"
assert t.count(old) == 1
t = t.replace(old, new)
old = """         'value_ratio_maestro_over_ours': values, 'meshy_jobs': jobs, 'credits': credits}
"""
new = """         'value_ratio_maestro_over_ours': values, 'meshy_jobs': jobs, 'credits': credits}
if mh:
    facts.update(body_px=mb and int(mb.group(1)), head_px=int(mh.group(1)), head_atlas_pct=float(mh.group(2)),
                 head_islands=int(mh.group(3)), head_fragments_pct=float(mh.group(4)),
                 head_stretch_p90=float(mh.group(5)), meshy_head_jobs=head_jobs)
"""
assert t.count(old) == 1
t = t.replace(old, new)
p.write_text(t)

p = S / 'l6_row_fill.py'
t = p.read_text()
old = """                          f'{facts["fragments_pct"]} %; winding 0 inverted; shared gates: '
                          f'{facts.get("vs_base", "pending")}; value vs Maestro {vals}. Meshy {facts["credits"]} '
                          f'credits ({len(facts["meshy_jobs"])} body retexture(s)).')
        row['summary'] = (f'Candidate 2026-12-11 (lane L6, R route): the installed base retextured, one 4K Meshy paint '
                          f'per tier on one new body layout (2K after one downsample), region masks and ramps from '
                          f'the masters, graded to Maestro\\'s values; far LODs repaired. Not installed.')
"""
new = """                          f'{facts["fragments_pct"]} %; '
                          + (f'head set {facts["head_px"]} px: atlas {facts["head_atlas_pct"]} %, stretch p90 '
                             f'{facts["head_stretch_p90"]}, fragments {facts["head_fragments_pct"]} %; '
                             if 'head_px' in facts else '')
                          + f'winding 0 inverted; shared gates: '
                          f'{facts.get("vs_base", "pending")}; value vs Maestro {vals}. Meshy {facts["credits"]} '
                          f'credits ({len(facts["meshy_jobs"])} body retexture(s)'
                          + (f', {len(facts["meshy_head_jobs"])} head retexture(s)' if 'head_px' in facts else '')
                          + ').')
        if 'head_px' in facts:
            row['summary'] = (f'Candidate 2026-12-11 (lane L6, R route): the installed base retextured, one 4K Meshy '
                              f'paint per tier on one new body layout ({facts["body_px"]} px after one downsample) and '
                              f'a separate head set per head paint (head-only 4K Meshy retexture on its own layout, '
                              f'{facts["head_px"]} px, skin matched to the body in Lab), region masks and ramps from '
                              f'the masters, graded to Maestro\\'s values; far LODs repaired. Not installed.')
        else:
            row['summary'] = (f'Candidate 2026-12-11 (lane L6, R route): the installed base retextured, one 4K Meshy '
                              f'paint per tier on one new body layout (2K after one downsample), region masks and '
                              f'ramps from the masters, graded to Maestro\\'s values; far LODs repaired. Not installed.')
"""
assert t.count(old) == 1
t = t.replace(old, new)
p.write_text(t)
print('patched')
