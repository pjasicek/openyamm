"""Serve this checkout on a temporary loopback port for the house viewer tests."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json
from pathlib import Path
import os, subprocess, sys
from threading import Thread

P = Path(__file__).resolve().parents[1]
repo = P.parents[2]
review = P / 'review'

os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
# Chrome's temporary Unix socket must fit in sockaddr_un. The checkout path exceeds 108 bytes.
os.environ.pop('TMPDIR',None)

class Local(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

with ThreadingHTTPServer(('127.0.0.1', 0), partial(Local, directory=str(repo))) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    def capture(*args):
        return subprocess.check_output(['timeout','--kill-after=10s','600s',sys.executable,
                                        repo/'tools/run_creature_review.py','--project',P,
                                        '--port',str(server.server_port),*args], text=True)
    try:
        check = json.loads(capture('check'))
        assert check['switched'] == 16*9 and not check['failed'] and not check['consoleErrors']
        (review/'viewer_check.json').write_text(json.dumps(check,indent=2)+'\n')
        print('Viewer passed',check['switched'],'switches',flush=True)
        # Reuse captures only when the corresponding GLB and viewer are byte-identical.
        import hashlib
        viewer=review/'viewer'
        manifest=json.loads((viewer/'manifest.json').read_text())
        geometry={m['id']:m['sha256'] for m in manifest['models']}
        assets=hashlib.sha256((viewer/'index.html').read_bytes()+(viewer/'review.js').read_bytes()).hexdigest()
        receipts=review/'shots/hashes.json'
        previous=json.loads(receipts.read_text()) if receipts.exists() else {}
        for level in range(4):
            for tier in 'abc':
                shots = [f'{tier}{level}:Standing:0:front:body']
                if tier == 'a':shots.append(f'rear{level}:Standing:0:rear:body')
                if level == 0 and tier == 'a':shots.append('portrait:Standing:0:quarter:head')
                model=f'dru1_{tier}_lod{level}'
                key=[assets,geometry[model]]
                if previous.get(model)==key and all((review/'shots'/(s.split(':')[0]+'.png')).is_file() for s in shots):
                    continue
                capture('--tier',model,'shots',*shots)
                previous[model]=key
                receipts.write_text(json.dumps(previous,indent=2))
        print('Captured review views',flush=True)
    finally:
        server.shutdown()
