"""Rehash the rendering inputs and captures for every isolated real-game tour."""
from common import *
import hashlib,re
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
dest=Path('worlds/mm7/models/mm7_m372.glb')
record={}
for tag in ('before','native','after','levels','levels_before','princess','town','emerald','princess-before','town-before','princess-native','town-native'):
    directory=P/'review/game'/tag;r=json.loads((directory/'receipt.json').read_text())
    mount=Path(r['asset_root']);main=mount/dest;hits=r['opens'];assert sha(main)==r['model_sha256']
    opened=Path(r['opened_asset']);assert sha(opened)==r['opened_sha256'] and any(l.split()[0]==str(r['game_pid']) and str(opened) in l and re.search(r'= [0-9]+$',l) for l in hits)
    for name,digest in r['images'].items():assert sha(directory/name)==digest
    world='xeen' if tag.startswith(('town','princess')) else 'mm7'
    actor=mount/'worlds'/world/'models/actors.yml';files=[main,actor,opened]
    assert sha(actor)==r['actor_rows_sha256']
    files += [main.parent/i['uri'] for i in Glb(main).j['images']]
    if 'native' in tag:
        files += [mount/f'worlds/mm7/textures/pal{n}.act' for n in range(373,379)]
        files += [Path(re.search(r'openat(?:2)?\([^,]+, "([^"]+)"',line)[1]) for line in hits]

    hashes={str(f.relative_to(mount)):sha(f) for f in files}
    recfile=Path(r['game_record']);session=json.loads(recfile.read_text())
    assert session['pid']==r['game_pid'] and session['status']=='completed'
    log=(recfile.parent/'game.log').read_text()
    assert 'actor model load failed' not in log.lower() and 'lua failed' not in log.lower()
    record[tag]=dict(pid=r['game_pid'],map=r['map'],assets=str(mount),render_inputs_sha256=hashlib.sha256(json.dumps(hashes,sort_keys=True,separators=(',',':')).encode()).hexdigest(),input_files=hashes,actual_open=str(opened),image_count=len(r['images']),resident=[l for l in log.splitlines() if l.startswith('m372 resident')])
stage=json.loads((P/'review/gates/stage.json').read_text());contracts=json.loads((P/'review/gates/contracts.json').read_text())
assert stage['source']==sha(P/'export/mm7_m372.glb')==contracts['source'] and stage['desktop']==contracts['desktop']
for folder in (P/'review/matched',P/'work/walk_frames',P/'work/jog_frames'):
    assert json.loads((folder/'capture.json').read_text())['source']==stage['source']
receipt=json.loads((P/'review/gates/viewer-check.json').read_text());assert not receipt['consoleErrors'] and not receipt['failed'] and receipt['switched']>=72
(P/'review/gates/game-provenance.json').write_text(json.dumps(dict(source=stage['source'],desktop=stage['desktop'],tours=record),indent=1))
