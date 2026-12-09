"""Cross-check link targets, the files served to WebGL, mounted rows and the media actually decoded for review."""
from common import *
from html.parser import HTMLParser
from urllib.request import urlopen, Request
from urllib.parse import urljoin
import subprocess
base='http://127.0.0.1:8912/'+str(ROOT.relative_to(REPO))+'/'
review=ROOT/'review'
class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('href','src'):links.add(urljoin(base+'review/evidence.html',v))
links=set();Links().feed((review/'evidence.html').read_text())
for url in sorted(links):
    with urlopen(Request(url,method='HEAD'),timeout=15) as result:assert result.status==200,url
verdict=json.loads((review/'after/check-viewer.json').read_text())
assert verdict['switched']==33 and verdict['ready']=='true' and not verdict['failed'] and not verdict['consoleErrors']
manifest=json.loads((review/'viewer/manifest.json').read_text())['models'][0];served={}
for rel in [manifest['before'],manifest['after'],manifest['tiers'][0]['after']['attachments'][0]['url']]:
    url=urljoin(base+'review/viewer/',rel)
    with urlopen(url,timeout=20) as r:digest=hashlib.sha256(r.read()).hexdigest()
    served[url]=digest
assert set(served.values())=={sha(BODY),sha(EXPORT),sha(SWORD)}
shots=json.loads((review/'shots/index.json').read_text())
assert shots['sha']==sha(EXPORT) and len(shots['rows'])==81
assert all((review/'viewer'/r['native']).is_file() and (review/'shots'/r['file']).is_file() for r in shots['rows'])
media={}
for side in ('before','candidate'):
    root=ROOT/'work/stage/roots-mounted'/side;src=sha(BODY if side=='before' else EXPORT)
    lod=review/'game'/side/'lod'
    levels=json.loads((lod/'capture.json').read_text())
    assert levels['source']==src and levels['camera_axis']=='+X'
    assert levels['bound_manifest']==sha(root/'worlds/mm7/models/actors.yml')
    assert all((lod/f'p{px}-lod{level}.jpg').is_file() for px in (450,180,72) for level in range(4))
    for place in ('out','in'):
        dest=review/'game'/side/place;info=json.loads((dest/'phases.json').read_text())
        assert info['source']==src and info['bound_manifest']==sha(root/'worlds/mm7/models/actors.yml')
        if place=='in':assert info['facing_target']=='752,2739,0'
        assert len(info['recordings'])==2 and all('0 dropped' in x for x in info['recordings'])
    for action,state in [('wander','Walking'),('combat','Jog'),('maw','Sprint')]:
        dest=review/'game'/side/action;trace=(dest/'ai_trace.log').read_text()
        assert 'main='+state+' ' in trace
        if action!='wander':assert 'decision=attack_melee' in trace and 'event=impact' in trace
        assert str(root) in (dest/'run.json').read_text()
for f in sorted((review/'game').rglob('*.mp4')):
    probe=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,nb_frames,duration','-of','json',f],text=True)
    stream=json.loads(probe)['streams'][0];assert int(stream['nb_frames'])>90
    media[str(f.relative_to(ROOT))]=dict(sha256=sha(f),**stream)
for f in sorted([*(review/'shots').glob('*.jpg'),*review.glob('*.jpg'),*(review/'game').rglob('*.png'),*(review/'game').rglob('*.jpg')]):
    media[str(f.relative_to(ROOT))]=sha(f)
assert sum(k.endswith('.mp4') for k in media)==14
assert len((ROOT/'REPORT.md').read_text().split())<300
assert '647 descriptors on 185 models, 0 failed' in (review/'after/every-binding.log').read_text()
assert '276 descriptors on 71 models, 0 refused' in (review/'after/mm7-validate.log').read_text()
scenario=(review/'after/summon.log').read_text()
assert 'Scenario passed:' in scenario and all('AI TRACE decision attack_ranged actor '+str(i) in scenario for i in [3,4,5])
save(review/'handoff.json',dict(body=sha(EXPORT),sword=sha(SWORD),served=served,links_ok=len(links),viewer=verdict,
    manifests=json.loads((review/'checksums.json').read_text())['mounted'],media=media,report_words=len((ROOT/'REPORT.md').read_text().split())))
