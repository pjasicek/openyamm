"""Only the three descriptors, with unchanged scale and existing clip and skin names."""
from common import *
import difflib,hashlib,yaml
ready=P/'ready'
ready.mkdir(exist_ok=True)
rel=Path('worlds/mm7/models/actors.yml')
src=(ROOT/'assets_dev'/rel).read_text()
i=src.index('# MM7 Ghoul (m470,')
j=src.index('# MM7 Troglodyte',i)
rows=src[i:j]
new='# MM7 Ghoul, descriptors 454-456, mm7_m470_astra. Hair uses palettes 511, 517 and 525.\n'+rows[rows.index('# Ghast (454)'):]
for old,s in [('1.741','1.55'),('length: 1.8','length: 2.21'),('3.9194','3.919'),('0.954','0.63333'),
              ('degrees: 45','degrees: 35'),('degrees: 25','degrees: 15')]:
    assert new.count(old)==(6 if old=='0.954' else 3)
    new=new.replace(old,s)
assert [r['skin'] for r in yaml.safe_load(new)]==['m470_a','m470_b','m470_c']
after=src[:i]+new+src[j:]
name='assets_dev/'+str(rel)
(ready/'actors_rows.patch').write_text(''.join(difflib.unified_diff(src.splitlines(True),after.splitlines(True),'a/'+name,'b/'+name)))
target=W/'cand/cooked'/rel
target.parent.mkdir(parents=True,exist_ok=True)
target.write_text(after)
if MODEL.exists() and '--ready' in sys.argv:
    import shutil
    shutil.copyfile(MODEL,ready/MODEL.name)
    (ready/'sha256.txt').write_text(''.join(hashlib.sha256((ready/name).read_bytes()).hexdigest()+'  '+name+'\n' for name in (MODEL.name,'actors_rows.patch')))
