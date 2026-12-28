"""Generate and validate the private patch. Never open live actors.yml for writing."""
from pathlib import Path
import difflib,re,yaml
P=Path(__file__).resolve().parents[1]
F=P/'ready'
F.mkdir(exist_ok=True)
path='assets_dev/worlds/mm7/models/actors.yml'
base=(P.parents[2]/path).read_text()
chunks=re.split(r'(?m)^(?=- descriptor: )',base)
names=['Elf Archer '+s for s in 'ABC']
for i,row in enumerate(chunks):
    if not any(row.startswith('- descriptor: '+name+'\n') for name in names):continue
    body,items=row.split('  attachments:')
    assert items.count('model:')==2 and 'node: Arrow' in items and 'node: Bow' in items
    chunks[i]=body.replace('stride_length: 1.4323','stride_length: 1.537').replace('stride_length: 2.4562','stride_length: 2.341').replace('degrees: 25','degrees: 15').replace('degrees: 45','degrees: 30')
target=''.join(chunks)
def rows(data):
    j=yaml.safe_load(data)
    if type(j)==dict:j=next(x for x in j.values() if isinstance(x,list))
    return {r['descriptor']:r for r in j}
a,b=rows(base),rows(target)
assert list(a)==list(b) and [k for k in a if a[k]!=b[k]]==names
for i,k in enumerate(names,247):
    row=b[k]
    anim=row['animation']
    assert anim['stride_length']==1.537 and anim['run_stride_length']==2.341
    assert [anim['look'][f'max_{n}_degrees'] for n in ('yaw','pitch')]==[30,15]
    assert 'attachments' not in row and anim['sockets']['arrow_release']=='Socket_Arrow_Release'
    assert anim['events']['attack_ranged']==dict(impact=1.1,release='arrow_release')
    assert anim['events']['attack_melee']['impact']==1.1 and row['scale']==119.54
    print(i,k,row)
(P/'work/actors.yml').write_text(target)
(F/'actors_rows.patch').write_text(''.join(difflib.unified_diff(base.splitlines(True),target.splitlines(True),'a/'+path,'b/'+path)))
